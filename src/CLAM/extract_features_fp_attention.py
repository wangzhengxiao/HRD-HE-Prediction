import time
import os
import argparse
import pdb
from functools import partial

import torch
import torch.nn as nn
import torch.nn.functional as F
import timm
from torch.utils.data import DataLoader
from PIL import Image
import h5py
import openslide
from tqdm import tqdm

import numpy as np

from utils.file_utils import save_hdf5
from dataset_modules.dataset_h5 import Dataset_All_Bags, Whole_Slide_Bag_FP
from models import get_encoder

device = torch.device('cuda') if torch.cuda.is_available() else torch.device('cpu')

# Define Attention Mechanism Module
class AttentionPooling(nn.Module):
    def __init__(self, feature_dim):
        super(AttentionPooling, self).__init__()
        # Attention weight calculation layer
        self.attention = nn.Sequential(
            nn.Linear(feature_dim, 128),  # Map features to hidden layer
            nn.Tanh(),
            nn.Linear(128, 1)  # Output attention score for each Tile
        )

    def forward(self, features):
        """
        Args:
            features: (B, N, D), where B is batch size, N is number of Tiles, D is feature dimension
        Returns:
            weighted_feature: (B, D), weighted Slide-level feature
            attention_weights: (B, N), attention weights for each Tile
        """
        # Compute attention scores
        attention_scores = self.attention(features)  # (B, N, 1)
        attention_weights = F.softmax(attention_scores, dim=1)  # (B, N, 1)

        # Weighted sum
        weighted_feature = torch.sum(attention_weights * features, dim=1)  # (B, D)
        return weighted_feature, attention_weights.squeeze(-1)

def compute_w_loader(output_path, loader, model, attention_pooling, verbose=0):
    """
    Args:
        output_path: directory to save computed features (.h5 file)
        model: pytorch model
        attention_pooling: attention pooling module
        verbose: level of feedback
    """
    if verbose > 0:
        print(f'processing a total of {len(loader)} batches'.format(len(loader)))

    mode = 'w'
    all_features = []  # Store features of all Tiles
    all_coords = []    # Store coordinates of all Tiles

    for count, data in enumerate(tqdm(loader)):
        with torch.inference_mode():    
            batch = data['img']
            coords = data['coord'].numpy().astype(np.int32)
            batch = batch.to(device, non_blocking=True)
            
            features = model(batch)
            features = features.cpu().numpy().astype(np.float32)

            all_features.append(features)
            all_coords.append(coords)

    # Concatenate features and coordinates of all Tiles
    all_features = np.concatenate(all_features, axis=0)  # (N, D)
    all_coords = np.concatenate(all_coords, axis=0)      # (N, 2)

    # Convert features to Tensor and move to device
    all_features_tensor = torch.from_numpy(all_features).to(device)  # (N, D)
    all_features_tensor = all_features_tensor.unsqueeze(0)  # (1, N, D), add batch dimension

    # Use attention mechanism to aggregate features
    slide_feature, attention_weights = attention_pooling(all_features_tensor)  # (1, D), (1, N)
    slide_feature = slide_feature.cpu().detach().numpy().astype(np.float32)  # (1, D)
    attention_weights = attention_weights.cpu().detach().numpy().astype(np.float32)  # (1, N)

    # Save Slide-level features, Tile-level features, coordinates, and attention weights
    asset_dict = {
        'slide_features': slide_feature,  # Slide-level features
        'tile_features': all_features,    # Tile-level features
        'coords': all_coords,             # Coordinates of Tiles
        'attention_weights': attention_weights  # Attention weights
    }
    save_hdf5(output_path, asset_dict, attr_dict=None, mode=mode)

    return output_path

if __name__ == '__main__':
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Feature Extraction with Attention')
    parser.add_argument('--data_h5_dir', type=str, default=None)
    parser.add_argument('--data_slide_dir', type=str, default=None)
    parser.add_argument('--slide_ext', type=str, default='.svs')
    parser.add_argument('--csv_path', type=str, default=None)
    parser.add_argument('--feat_dir', type=str, default=None)
    parser.add_argument('--model_name', type=str, default='resnet50_trunc', choices=['resnet50_trunc', 'uni_v1', 'conch_v1'])
    parser.add_argument('--batch_size', type=int, default=256)
    parser.add_argument('--no_auto_skip', default=False, action='store_true')
    parser.add_argument('--target_patch_size', type=int, default=224)
    args = parser.parse_args()

    print('initializing dataset')
    csv_path = args.csv_path
    if csv_path is None:
        raise NotImplementedError

    bags_dataset = Dataset_All_Bags(csv_path)
    
    os.makedirs(args.feat_dir, exist_ok=True)
    os.makedirs(os.path.join(args.feat_dir, 'pt_files'), exist_ok=True)
    os.makedirs(os.path.join(args.feat_dir, 'h5_files'), exist_ok=True)
    dest_files = os.listdir(os.path.join(args.feat_dir, 'pt_files'))

    # Load model
    model, img_transforms = get_encoder(args.model_name, target_img_size=args.target_patch_size)
    _ = model.eval()
    model = model.to(device)

    # Dynamically infer feature dimension
    with torch.inference_mode():
        dummy_input = torch.randn(1, 3, args.target_patch_size, args.target_patch_size).to(device)
        dummy_output = model(dummy_input)
        feature_dim = dummy_output.shape[1]  # Get the feature dimension dynamically
    print(f'Feature dimension: {feature_dim}')

    # Initialize attention pooling module with the correct feature dimension
    attention_pooling = AttentionPooling(feature_dim).to(device)

    total = len(bags_dataset)
    loader_kwargs = {'num_workers': 8, 'pin_memory': True} if device.type == "cuda" else {}

    for bag_candidate_idx in tqdm(range(total)):
        slide_id = bags_dataset[bag_candidate_idx].split(args.slide_ext)[0]
        bag_name = slide_id + '.h5'
        h5_file_path = os.path.join(args.data_h5_dir, 'patches', bag_name)
        slide_file_path = os.path.join(args.data_slide_dir, slide_id + args.slide_ext)
        print('\nprogress: {}/{}'.format(bag_candidate_idx, total))
        print(slide_id)

        if not args.no_auto_skip and slide_id + '.pt' in dest_files:
            print('skipped {}'.format(slide_id))
            continue 

        output_path = os.path.join(args.feat_dir, 'h5_files', bag_name)
        time_start = time.time()
        wsi = openslide.open_slide(slide_file_path)
        dataset = Whole_Slide_Bag_FP(file_path=h5_file_path, 
                                     wsi=wsi, 
                                     img_transforms=img_transforms)

        loader = DataLoader(dataset=dataset, batch_size=args.batch_size, **loader_kwargs)
        output_file_path = compute_w_loader(output_path, loader=loader, model=model, attention_pooling=attention_pooling, verbose=1)

        time_elapsed = time.time() - time_start
        print('\ncomputing features for {} took {} s'.format(output_file_path, time_elapsed))

        with h5py.File(output_file_path, "r") as file:
            slide_features = file['slide_features'][:]
            tile_features = file['tile_features'][:]
            coords = file['coords'][:]
            attention_weights = file['attention_weights'][:]
            print('Slide feature size: ', slide_features.shape)
            print('Tile feature size: ', tile_features.shape)
            print('Coordinates size: ', coords.shape)
            print('Attention weights size: ', attention_weights.shape)

        # Save Slide-level features as .pt file
        slide_features_tensor = torch.from_numpy(slide_features)
        bag_base, _ = os.path.splitext(bag_name)
        torch.save(slide_features_tensor, os.path.join(args.feat_dir, 'pt_files', bag_base + '.pt'))
