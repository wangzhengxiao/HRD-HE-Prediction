import os
from functools import partial
import timm
from .timm_wrapper import TimmCNNEncoder
import torch
from utils.constants import MODEL2CONSTANTS
from utils.transform_utils import get_eval_transforms

def has_CONCH():
    HAS_CONCH = False
    CONCH_CKPT_PATH = ''
    # check if CONCH_CKPT_PATH is set and conch is installed, catch exception if not
    try:
        from conch.open_clip_custom import create_model_from_pretrained
        # check if CONCH_CKPT_PATH is set
        if 'CONCH_CKPT_PATH' not in os.environ:
            raise ValueError('CONCH_CKPT_PATH not set')
        HAS_CONCH = True
        CONCH_CKPT_PATH = os.environ['CONCH_CKPT_PATH']
    except Exception as e:
        print(e)
        print('CONCH not installed or CONCH_CKPT_PATH not set')
    return HAS_CONCH, CONCH_CKPT_PATH

def has_UNI():
    HAS_UNI = False
    UNI_CKPT_PATH = ''
    # check if UNI_CKPT_PATH is set, catch exception if not
    try:
        # check if UNI_CKPT_PATH is set
        if 'UNI_CKPT_PATH' not in os.environ:
            raise ValueError('UNI_CKPT_PATH not set')
        HAS_UNI = True
        UNI_CKPT_PATH = os.environ['UNI_CKPT_PATH']
    except Exception as e:
        print(e)
    return HAS_UNI, UNI_CKPT_PATH

def has_VIRCHOW2():
    HAS_VIRCHOW2 = False
    VIRCHOW2_CKPT_PATH = ''
    # check if VIRCHOW2_CKPT_PATH is set, catch exception if not
    try:
        # check if VIRCHOW2_CKPT_PATH is set
        if 'VIRCHOW2_CKPT_PATH' not in os.environ:
            raise ValueError('VIRCHOW2_CKPT_PATH not set')
        HAS_VIRCHOW2 = True
        VIRCHOW2_CKPT_PATH = os.environ['VIRCHOW2_CKPT_PATH']
    except Exception as e:
        print(e)
        print('VIRCHOW2_CKPT_PATH not set')
    return HAS_VIRCHOW2, VIRCHOW2_CKPT_PATH
        
def has_HOPTIMUS():
    HAS_HOPTIMUS = False
    HOPTIMUS_CKPT_PATH = ''
    # check if HOPTIMUS_CKPT_PATH is set, catch exception if not
    try:
        # check if HOPTIMUS_CKPT_PATH is set
        if 'HOPTIMUS_CKPT_PATH' not in os.environ:
            raise ValueError('HOPTIMUS_CKPT_PATH not set')
        HAS_HOPTIMUS = True
        HOPTIMUS_CKPT_PATH = os.environ['HOPTIMUS_CKPT_PATH']
    except Exception as e:
        print(e)
        print('HOPTIMUS_CKPT_PATH not set')
    return HAS_HOPTIMUS, HOPTIMUS_CKPT_PATH

def has_H0_MINI():
    HAS_H0_MINI = False
    H0_MINI_CKPT_PATH = ''
    # check if H0_MINI_CKPT_PATH is set, catch exception if not
    try:
        # check if H0_MINI_CKPT_PATH is set
        if 'H0_MINI_CKPT_PATH' not in os.environ:
            raise ValueError('H0_MINI_CKPT_PATH not set')
        HAS_H0_MINI = True
        H0_MINI_CKPT_PATH = os.environ['H0_MINI_CKPT_PATH']
    except Exception as e:
        print(e)
        print('H0_MINI_CKPT_PATH not set')
    return HAS_H0_MINI, H0_MINI_CKPT_PATH
        
def get_encoder(model_name, target_img_size=224):
    print('loading model checkpoint')
    if model_name == 'resnet50_trunc':
        model = TimmCNNEncoder()
    elif model_name == 'uni_v1':
        HAS_UNI, UNI_CKPT_PATH = has_UNI()
        assert HAS_UNI, 'UNI is not available'
        model = timm.create_model("vit_large_patch16_224",
                            init_values=1e-5, 
                            num_classes=0, 
                            dynamic_img_size=True)
        model.load_state_dict(torch.load(UNI_CKPT_PATH, map_location="cpu"), strict=True)
    elif model_name == 'conch_v1':
        HAS_CONCH, CONCH_CKPT_PATH = has_CONCH()
        assert HAS_CONCH, 'CONCH is not available'
        from conch.open_clip_custom import create_model_from_pretrained
        model, _ = create_model_from_pretrained("conch_ViT-B-16", CONCH_CKPT_PATH)
        model.forward = partial(model.encode_image, proj_contrast=False, normalize=False)
    elif model_name == 'virchow2':
        HAS_VIRCHOW2, VIRCHOW2_CKPT_PATH = has_VIRCHOW2()
        assert HAS_VIRCHOW2, 'VIRCHOW2 is not available'
        
        # Create base ViT model
        model = timm.create_model("vit_huge_patch14_224", 
                                init_values=1e-5, 
                                num_classes=0, 
                                dynamic_img_size=False)
        
        # Load checkpoint to get the architecture information
        checkpoint = torch.load(VIRCHOW2_CKPT_PATH, map_location="cpu")
        
        # Create custom SwiGLU MLP for Virchow2
        class SwiGLU_MLP(torch.nn.Module):
            def __init__(self, in_features=1280, hidden_features=6832, out_features=1280, drop=0.):
                super().__init__()
                self.fc1 = torch.nn.Linear(in_features, hidden_features, bias=True)
                self.act = torch.nn.SiLU()
                self.drop1 = torch.nn.Dropout(drop)
                self.norm = torch.nn.Identity()
                # For SwiGLU, fc2 input is half of fc1 output
                self.fc2 = torch.nn.Linear(hidden_features // 2, out_features, bias=True)
                self.drop2 = torch.nn.Dropout(drop)
                
            def forward(self, x):
                x = self.fc1(x)  # 1280 -> 6832
                # Split for SwiGLU gating
                gate, up = x.chunk(2, dim=-1)  # Each becomes 3416
                gate = self.act(gate)  # Apply SiLU to gate
                x = gate * up  # Element-wise gating
                x = self.drop1(x)
                x = self.norm(x)
                x = self.fc2(x)  # 3416 -> 1280
                x = self.drop2(x)
                return x
        
        # Replace MLP layers BEFORE loading weights
        for i, block in enumerate(model.blocks):
            block.mlp = SwiGLU_MLP(in_features=1280, hidden_features=6832, out_features=1280)
        
        # Handle register tokens and pos_embed
        if 'reg_token' in checkpoint:
            model.reg_token = torch.nn.Parameter(checkpoint['reg_token'])
            if model.pos_embed.shape != checkpoint['pos_embed'].shape:
                model.pos_embed = torch.nn.Parameter(checkpoint['pos_embed'])
        
        # Load the weights
        missing_keys, unexpected_keys = model.load_state_dict(checkpoint, strict=False)
        print(f"Missing keys: {len(missing_keys)}")
        print(f"Unexpected keys: {len(unexpected_keys)}")
    elif model_name == 'h_optimus_0':
        HAS_HOPTIMUS, HOPTIMUS_CKPT_PATH = has_HOPTIMUS()
        assert HAS_HOPTIMUS, 'H-optimus-0 is not available'
        
        # Load checkpoint first to get the architecture information
        checkpoint = torch.load(HOPTIMUS_CKPT_PATH, map_location="cpu")
        
        # Create base ViT model for H-optimus-0 (ViT-Large/14 with 1536 dims)
        model = timm.create_model("vit_large_patch14_224", 
                                init_values=1e-5, 
                                num_classes=0, 
                                dynamic_img_size=False,
                                embed_dim=1536,
                                num_heads=24,
                                img_size=224)
        
        # Create custom SwiGLU MLP for H-optimus-0
        class HOptimus_SwiGLU_MLP(torch.nn.Module):
            def __init__(self, in_features=1536, hidden_features=8192, out_features=1536, drop=0.):
                super().__init__()
                self.fc1 = torch.nn.Linear(in_features, hidden_features, bias=True)
                self.act = torch.nn.SiLU()
                self.drop1 = torch.nn.Dropout(drop)
                self.norm = torch.nn.Identity()
                # For SwiGLU, fc2 input is half of fc1 output
                self.fc2 = torch.nn.Linear(hidden_features // 2, out_features, bias=True)
                self.drop2 = torch.nn.Dropout(drop)
                
            def forward(self, x):
                x = self.fc1(x)  # 1536 -> 8192
                # Split for SwiGLU gating
                gate, up = x.chunk(2, dim=-1)  # Each becomes 4096
                gate = self.act(gate)  # Apply SiLU to gate
                x = gate * up  # Element-wise gating
                x = self.drop1(x)
                x = self.norm(x)
                x = self.fc2(x)  # 4096 -> 1536
                x = self.drop2(x)
                return x
        
        # Replace MLP layers BEFORE loading weights
        for i, block in enumerate(model.blocks):
            block.mlp = HOptimus_SwiGLU_MLP(in_features=1536, hidden_features=8192, out_features=1536)
        
        # H-optimus-0 position embedding strategy: extend pos_embed to match model structure
        # Original: [1, 256, 1536] for patches only
        # Need: [1, 261, 1536] for CLS + patches + register tokens
        
        # Create extended position embedding: CLS(1) + patches(256) + register(4) = 261
        original_pos_embed = checkpoint['pos_embed']  # [1, 256, 1536]
        
        # Add zeros for CLS token position (beginning)
        cls_pos = torch.zeros(1, 1, 1536)
        # Add zeros for register token positions (end)  
        reg_pos = torch.zeros(1, 4, 1536)
        
        # Combine: CLS + patches + register = [1, 261, 1536]
        extended_pos_embed = torch.cat([cls_pos, original_pos_embed, reg_pos], dim=1)
        
        # Load the weights first, excluding problematic keys
        checkpoint_filtered = {k: v for k, v in checkpoint.items() 
                             if k not in ['pos_embed', 'cls_token', 'reg_token']}
        missing_keys, unexpected_keys = model.load_state_dict(checkpoint_filtered, strict=False)
        
        # Then manually set the special tokens
        model.cls_token = torch.nn.Parameter(checkpoint['cls_token'])
        model.pos_embed = torch.nn.Parameter(extended_pos_embed)
        if 'reg_token' in checkpoint:
            model.reg_token = torch.nn.Parameter(checkpoint['reg_token'])
        print(f"Missing keys: {len(missing_keys)}")
        print(f"Unexpected keys: {len(unexpected_keys)}")
    elif model_name == 'h0_mini':
        HAS_H0_MINI, H0_MINI_CKPT_PATH = has_H0_MINI()
        assert HAS_H0_MINI, 'H0-mini is not available'
        
        # Load checkpoint first to detect architecture
        checkpoint = torch.load(H0_MINI_CKPT_PATH, map_location="cpu")
        
        # Detect model architecture from checkpoint
        sample_keys = list(checkpoint.keys())
        embed_dim = None
        num_heads = None
        
        # Auto-detect embedding dimension from patch_embed
        if 'patch_embed.proj.weight' in checkpoint:
            embed_dim = checkpoint['patch_embed.proj.weight'].shape[0]
        if 'blocks.0.attn.qkv.weight' in checkpoint:
            qkv_dim = checkpoint['blocks.0.attn.qkv.weight'].shape[0]
            num_heads = qkv_dim // (embed_dim * 3) if embed_dim else 12
            
        # Auto-detect MLP dimensions
        mlp_hidden = None
        if 'blocks.0.mlp.fc1.weight' in checkpoint:
            mlp_hidden = checkpoint['blocks.0.mlp.fc1.weight'].shape[0]
            
        print(f"Auto-detected H0-mini: embed_dim={embed_dim}, num_heads={num_heads}, mlp_hidden={mlp_hidden}")
        
        # Create model based on detected dimensions
        if embed_dim <= 768:
            base_model = "vit_base_patch14_224"
        else:
            base_model = "vit_large_patch14_224"
            
        model = timm.create_model(base_model,
                                init_values=1e-5, 
                                num_classes=0, 
                                dynamic_img_size=False,
                                embed_dim=embed_dim or 768,
                                num_heads=num_heads or 12,
                                img_size=224)
        
        # Create custom SwiGLU MLP for H0-mini
        class H0Mini_SwiGLU_MLP(torch.nn.Module):
            def __init__(self, in_features, hidden_features, out_features, drop=0.):
                super().__init__()
                self.fc1 = torch.nn.Linear(in_features, hidden_features, bias=True)
                self.act = torch.nn.SiLU()
                self.drop1 = torch.nn.Dropout(drop)
                self.norm = torch.nn.Identity()
                # For SwiGLU, fc2 input is half of fc1 output
                self.fc2 = torch.nn.Linear(hidden_features // 2, out_features, bias=True)
                self.drop2 = torch.nn.Dropout(drop)
                
            def forward(self, x):
                x = self.fc1(x)  # embed_dim -> mlp_hidden
                # Split for SwiGLU gating
                gate, up = x.chunk(2, dim=-1)  # Each becomes mlp_hidden//2
                gate = self.act(gate)  # Apply SiLU to gate
                x = gate * up  # Element-wise gating
                x = self.drop1(x)
                x = self.norm(x)
                x = self.fc2(x)  # (mlp_hidden//2) -> embed_dim
                x = self.drop2(x)
                return x
        
        # Replace MLP layers BEFORE loading weights
        for i, block in enumerate(model.blocks):
            block.mlp = H0Mini_SwiGLU_MLP(in_features=embed_dim or 768, 
                                         hidden_features=mlp_hidden or 3072, 
                                         out_features=embed_dim or 768)
        
        # Handle position embeddings and special tokens
        original_pos_embed = checkpoint['pos_embed'] if 'pos_embed' in checkpoint else None
        
        if original_pos_embed is not None and 'reg_token' in checkpoint:
            # Create extended position embedding for register tokens
            cls_pos = torch.zeros(1, 1, embed_dim or 768)
            reg_pos = torch.zeros(1, checkpoint['reg_token'].shape[1], embed_dim or 768)
            extended_pos_embed = torch.cat([cls_pos, original_pos_embed, reg_pos], dim=1)
            
            # Set tokens
            model.cls_token = torch.nn.Parameter(checkpoint['cls_token'])
            model.pos_embed = torch.nn.Parameter(extended_pos_embed)
            model.reg_token = torch.nn.Parameter(checkpoint['reg_token'])
            
            # Load weights excluding special tokens
            checkpoint_filtered = {k: v for k, v in checkpoint.items() 
                                 if k not in ['pos_embed', 'cls_token', 'reg_token']}
        else:
            # Standard loading for models without register tokens
            checkpoint_filtered = checkpoint
            
        missing_keys, unexpected_keys = model.load_state_dict(checkpoint_filtered, strict=False)
        print(f"Missing keys: {len(missing_keys)}")
        print(f"Unexpected keys: {len(unexpected_keys)}")
    else:
        raise NotImplementedError('model {} not implemented'.format(model_name))
    
    print(model)
    constants = MODEL2CONSTANTS[model_name]
    img_transforms = get_eval_transforms(mean=constants['mean'],
                                         std=constants['std'],
                                         target_img_size = target_img_size)

    return model, img_transforms