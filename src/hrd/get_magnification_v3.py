import os
import openslide
import pandas as pd
import warnings

def process_svs_files(svs_path):
    """
    - svs_path (str):
    
    - None
    """
    warnings.filterwarnings("ignore")
    
    try:
        svs_list = pd.read_csv(svs_path, sep=' ', header=None).iloc[:, 0].tolist()
    except Exception as e:
        print(f"Error reading {svs_path}: {e}")
        return
    
    print(f"Total SVS files: {len(svs_list)}")
    
    result_df = pd.DataFrame(columns=['path', 'level0_magnification', 'downsample_factor'])
    missing_info_files = []
    
    prefix = os.path.basename(svs_path).split('.')[0]
    
    result_path = os.path.join('../03_results', f'all_{prefix}_sample_magnification.csv')
    missing_info_path = os.path.join('../03_results', f'{prefix}_missing_info_svs_files.txt')
    
    for svs in svs_list:
        svs_name = os.path.basename(svs)
        print(f"Processing: {svs_name}")
        
        try:
            slide = openslide.OpenSlide(svs)
            
            if openslide.PROPERTY_NAME_OBJECTIVE_POWER not in slide.properties:
                print(f"Warning: {svs_name} lacks magnification info. Skipping.")
                missing_info_files.append(svs)
                continue
            
            objective_power = int(slide.properties[openslide.PROPERTY_NAME_OBJECTIVE_POWER])
            downsample_factor = int(slide.level_downsamples[1])
            
            new_row = pd.DataFrame({
                'path': [svs],
                'level0_magnification': [objective_power],
                'downsample_factor': [downsample_factor]
            })
            result_df = pd.concat([result_df, new_row], ignore_index=True)
            
        except Exception as e:
            print(f"Error processing {svs_name}: {e}")
            missing_info_files.append(svs)
            continue
    
    try:
        result_df.to_csv(result_path, sep=',', index=False)
        print(f"Results saved to {result_path}")
    except Exception as e:
        print(f"Error saving results to {result_path}: {e}")
    
    if missing_info_files:
        try:
            with open(missing_info_path, 'w') as f:
                for file in missing_info_files:
                    f.write(file + '\n')
            print(f"List of SVS files missing magnification info saved to {missing_info_path}")
        except Exception as e:
            print(f"Error saving missing info to {missing_info_path}: {e}")
"""
svs_path = 'ov_svs.list'
process_svs_files(svs_path)

svs_path_prad = 'prad_svs.list'
process_svs_files(svs_path_prad)

svs_path_brca = 'brca_svs.list'
process_svs_files(svs_path_brca)
"""

cancer_list = [
'OV_svs.list',
'BRCA_svs.list',
'BLCA_svs.list',
'HNSC_svs.list',
'LUAD_svs.list',
'LUSC_svs.list',
'SARC_svs.list',
'STAD_svs.list',
'UCEC_svs.list'
]

for cancer_svs in cancer_list:
    print(f'cancer_svs: {cancer_svs}')
    process_svs_files(cancer_svs)

