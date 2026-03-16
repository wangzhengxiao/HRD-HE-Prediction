import json
import ast
import argparse
import os
import csv
import glob
from typing import Dict, List, Tuple

def parse_geojson_file(file_path: str) -> List[Dict]:
    """Parse GeoJSON data from file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read().strip()
        
        # Try standard JSON parsing
        try:
            data = json.loads(content)
        except json.JSONDecodeError:
            # If standard parsing fails, try safe parsing
            try:
                # Clean possible format issues
                cleaned_content = content.replace('{{', '{').replace('}}', '}')
                data = ast.literal_eval(cleaned_content)
            except:
                # Last try: line by line parsing
                lines = content.split('\n')
                json_str = ''
                for line in lines:
                    line = line.strip()
                    if line and not line.startswith('//'):
                        json_str += line
                data = json.loads(json_str)
        
        # Return unified list format
        if isinstance(data, dict) and data.get('type') == 'FeatureCollection':
            return data.get('features', [])
        elif isinstance(data, list):
            return data
        else:
            return [data]
            
    except Exception as e:
        print(f"Error parsing GeoJSON file {file_path}: {e}")
        return []

def read_regions_from_csv(csv_file: str) -> List[Tuple[float, float, float]]:
    """Read region coordinates from CSV file"""
    regions = []
    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row_num, row in enumerate(reader, 1):
                try:
                    region_x = float(row['top_left'])
                    region_y = float(row['bottom_right'])
                    score = round(float(row.get('Normalized_Attention_Score', 0)), 2)
                    regions.append((region_x, region_y, score))
                except (KeyError, ValueError) as e:
                    print(f"Warning: Invalid data in CSV row {row_num}: {e}")
                    continue
    except Exception as e:
        print(f"Error reading CSV file {csv_file}: {e}")
    return regions

def count_cells_by_type(features: List[Dict]) -> Dict[str, int]:
    """Count cells by type"""
    cell_counts = {}
    
    for feature in features:
        if not isinstance(feature, dict):
            continue
            
        # Support different GeoJSON structures
        properties = feature.get('properties', {})
        classification = properties.get('classification', {})
        
        # If classification is string, try to parse
        if isinstance(classification, str):
            try:
                classification = json.loads(classification.replace("'", '"'))
            except:
                classification = {'name': classification}
        
        cell_type = classification.get('name', 'Unknown') if isinstance(classification, dict) else 'Unknown'
        
        geometry = feature.get('geometry', {})
        geometry_type = geometry.get('type', '')
        coordinates = geometry.get('coordinates', [])
        
        cell_count = 0
        
        if geometry_type == 'MultiPoint':
            if isinstance(coordinates, list) and len(coordinates) > 0:
                # Check if it's a list of coordinate points
                if (len(coordinates) > 0 and isinstance(coordinates[0], list) and 
                    len(coordinates[0]) > 0 and isinstance(coordinates[0][0], (int, float))):
                    cell_count = len(coordinates)
                else:
                    cell_count = 1
        elif geometry_type == 'Point':
            cell_count = 1
        
        if cell_count > 0:
            cell_counts[cell_type] = cell_counts.get(cell_type, 0) + cell_count
    
    return cell_counts

def get_cells_in_region(features: List[Dict], region_top_left: Tuple[float, float], region_size: float) -> Dict:
    """Get cells in specified region"""
    region_x, region_y = region_top_left
    region_cells = {
        'all_cells': [],  # All cell coordinates
        'by_type': {}     # Cells grouped by type
    }
    
    for feature in features:
        if not isinstance(feature, dict):
            continue
            
        properties = feature.get('properties', {})
        classification = properties.get('classification', {})
        
        if isinstance(classification, str):
            try:
                classification = json.loads(classification.replace("'", '"'))
            except:
                classification = {'name': classification}
        
        cell_type = classification.get('name', 'Unknown') if isinstance(classification, dict) else 'Unknown'
        
        geometry = feature.get('geometry', {})
        geometry_type = geometry.get('type', '')
        coordinates = geometry.get('coordinates', [])
        
        if geometry_type == 'MultiPoint':
            if isinstance(coordinates, list):
                for coord in coordinates:
                    if (isinstance(coord, list) and len(coord) >= 2 and 
                        isinstance(coord[0], (int, float)) and isinstance(coord[1], (int, float))):
                        
                        x, y = coord[0], coord[1]
                        if (region_x <= x <= region_x + region_size and
                            region_y <= y <= region_y + region_size):
                            
                            region_cells['all_cells'].append(coord)
                            
                            if cell_type not in region_cells['by_type']:
                                region_cells['by_type'][cell_type] = []
                            region_cells['by_type'][cell_type].append(coord)
        
        elif geometry_type == 'Point':
            if (isinstance(coordinates, list) and len(coordinates) >= 2 and
                isinstance(coordinates[0], (int, float)) and isinstance(coordinates[1], (int, float))):
                
                x, y = coordinates[0], coordinates[1]
                if (region_x <= x <= region_x + region_size and
                    region_y <= y <= region_y + region_size):
                    
                    region_cells['all_cells'].append(coordinates)
                    
                    if cell_type not in region_cells['by_type']:
                        region_cells['by_type'][cell_type] = []
                    region_cells['by_type'][cell_type].append(coordinates)
    
    return region_cells

def get_all_cell_types_from_files(geojson_files: List[str]) -> List[str]:
    """Get all unique cell types from all GeoJSON files"""
    all_cell_types = set()
    
    for geojson_file in geojson_files:
        features = parse_geojson_file(geojson_file)
        for feature in features:
            if not isinstance(feature, dict):
                continue
                
            properties = feature.get('properties', {})
            classification = properties.get('classification', {})
            
            if isinstance(classification, str):
                try:
                    classification = json.loads(classification.replace("'", '"'))
                except:
                    classification = {'name': classification}
            
            cell_type = classification.get('name', 'Unknown') if isinstance(classification, dict) else 'Unknown'
            all_cell_types.add(cell_type)
    
    return sorted(list(all_cell_types))

def find_matching_files(geojson_dir: str, csv_base_dir: str) -> List[Tuple[str, str, str]]:
    """Find matching geojson and csv file pairs"""
    matches = []
    
    # Find all geojson files
    geojson_pattern = os.path.join(geojson_dir, "*_cell_detection.geojson")
    geojson_files = glob.glob(geojson_pattern)
    
    if not geojson_files:
        print(f"No geojson files found matching pattern: {geojson_pattern}")
        return matches
    
    print(f"Found {len(geojson_files)} geojson files")
    
    for geojson_file in geojson_files:
        # Extract sample_id from geojson filename
        base_name = os.path.basename(geojson_file)
        sample_id = base_name.replace("_cell_detection.geojson", "")
        
        # Find matching csv file in subdirectories
        # Look for csv files in any subdirectory under csv_base_dir
        csv_pattern = os.path.join(csv_base_dir, "**", f"{sample_id}_attention_score.csv")
        csv_files = glob.glob(csv_pattern, recursive=True)
        
        if csv_files:
            # Use the first matching CSV file found
            csv_file = csv_files[0]
            relative_path = os.path.relpath(csv_file, csv_base_dir)
            matches.append((sample_id, geojson_file, csv_file))
            print(f"  Matched: {sample_id} -> {geojson_file} + {relative_path}")
        else:
            print(f"  Warning: No matching CSV file found for {sample_id}")
            # Try alternative search patterns
            # Pattern 1: look in immediate subdirectories
            alt_pattern1 = os.path.join(csv_base_dir, "*", f"{sample_id}_attention_score.csv")
            alt_files1 = glob.glob(alt_pattern1)
            
            # Pattern 2: look in any subdirectory with sample_id in the name
            alt_pattern2 = os.path.join(csv_base_dir, "**", f"*{sample_id}*_attention_score.csv")
            alt_files2 = glob.glob(alt_pattern2, recursive=True)
            
            if alt_files1:
                csv_file = alt_files1[0]
                relative_path = os.path.relpath(csv_file, csv_base_dir)
                matches.append((sample_id, geojson_file, csv_file))
                print(f"  Matched (alt1): {sample_id} -> {geojson_file} + {relative_path}")
            elif alt_files2:
                csv_file = alt_files2[0]
                relative_path = os.path.relpath(csv_file, csv_base_dir)
                matches.append((sample_id, geojson_file, csv_file))
                print(f"  Matched (alt2): {sample_id} -> {geojson_file} + {relative_path}")
    
    return matches

def load_sample_magnifications(magnification_csv: str) -> Dict[str, int]:
    magnifications: Dict[str, int] = {}
    with open(magnification_csv, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        for row in reader:
            if not row or len(row) < 2:
                continue
            sample_id = str(row[0]).strip()
            if not sample_id:
                continue
            try:
                mag = int(float(str(row[1]).strip()))
            except ValueError:
                continue
            magnifications[sample_id] = mag
    return magnifications

def find_magnification_fuzzy(sample_id: str, magnifications: Dict[str, int]):
    if not sample_id or not magnifications:
        return None
    mag = magnifications.get(sample_id)
    if mag is not None:
        return mag
    if '.' in sample_id:
        mag = magnifications.get(sample_id.split('.', 1)[0])
        if mag is not None:
            return mag
    best_key = None
    for key in magnifications.keys():
        if not key:
            continue
        if sample_id in key or key in sample_id:
            if best_key is None or len(key) > len(best_key):
                best_key = key
    if best_key is None:
        return None
    return magnifications.get(best_key)

def region_size_from_magnification(magnification: int, default_region_size: float) -> float:
    if magnification == 20:
        return 256.0
    if magnification == 40:
        return 512.0
    if magnification > 0:
        return float(256.0 * (magnification / 20.0))
    return default_region_size


def main():
    # Set up command line arguments
    parser = argparse.ArgumentParser(description='Batch analyze cell information in GeoJSON files')
    parser.add_argument('--geojson-dir', required=True, help='Directory containing GeoJSON files')
    parser.add_argument('--regions-csv-dir', required=True, help='Base directory containing CSV files with region coordinates (will search in subdirectories)')
    parser.add_argument('--region-size', type=float, default=1024, help='Region size')
    parser.add_argument('--magnification-csv', default=None, help='CSV file containing sample_id,magnification per row')
    parser.add_argument('--output', default='batch_analysis_results', help='Output file name')
    parser.add_argument('--tag', required=True, help='Group tag for the analysis (e.g., HRD-H, HRD-L, etc.)')
    
    args = parser.parse_args()
    
    # Check if directories exist
    if not os.path.exists(args.geojson_dir):
        print(f"Error: Directory {args.geojson_dir} does not exist")
        return
    
    if not os.path.exists(args.regions_csv_dir):
        print(f"Error: Directory {args.regions_csv_dir} does not exist")
        return
    
    print("=== Batch GeoJSON Cell Analysis ===")
    print(f"GeoJSON directory: {args.geojson_dir}")
    print(f"CSV base directory: {args.regions_csv_dir}")
    print(f"Region size: {args.region_size}x{args.region_size}")
    print(f"Group tag: {args.tag}")
    print()

    sample_magnifications: Dict[str, int] = {}
    if args.magnification_csv:
        if not os.path.exists(args.magnification_csv):
            print(f"Error: Magnification CSV {args.magnification_csv} does not exist")
            return
        sample_magnifications = load_sample_magnifications(args.magnification_csv)
        print(f"Loaded magnifications for {len(sample_magnifications)} samples")
        print()
    
    # Find matching file pairs
    file_matches = find_matching_files(args.geojson_dir, args.regions_csv_dir)
    
    if not file_matches:
        print("Error: No matching file pairs found")
        return
    
    print(f"\nFound {len(file_matches)} matching file pairs")
    
    # Get all unique cell types from all files
    all_geojson_files = [match[1] for match in file_matches]
    all_cell_types = get_all_cell_types_from_files(all_geojson_files)
    print(f"Found cell types across all samples: {', '.join(all_cell_types)}")
    
    # Process each sample
    all_region_stats = []
    
    for sample_id, geojson_file, csv_file in file_matches:
        print(f"\nProcessing sample: {sample_id}")
        print(f"  GeoJSON: {geojson_file}")
        print(f"  CSV: {csv_file}")
        
        mag = None
        region_size = args.region_size
        if sample_magnifications:
            mag = find_magnification_fuzzy(sample_id, sample_magnifications)
            if mag is not None:
                region_size = region_size_from_magnification(mag, args.region_size)
        if mag is None:
            print(f"  Magnification: not found, Region size: {region_size}x{region_size}")
        else:
            print(f"  Magnification: {mag}, Region size: {region_size}x{region_size}")

        # Read regions from CSV
        regions = read_regions_from_csv(csv_file)
        if not regions:
            print(f"  Warning: No valid regions found in CSV file")
            continue
        
        print(f"  Found {len(regions)} regions in CSV")
        
        # Parse GeoJSON file
        features = parse_geojson_file(geojson_file)
        
        if not features:
            print(f"  Warning: Unable to parse GeoJSON file or file is empty")
            continue
        
        print(f"  Successfully parsed {len(features)} features")
        
        # Count cells by type for this sample
        cell_counts = count_cells_by_type(features)
        total_cells = sum(cell_counts.values())
        print(f"  Total cells: {total_cells}")
        
        # Analyze each region in this sample
        for i, (region_x, region_y, score) in enumerate(regions, 1):
            # Get cells in this region
            region_cells = get_cells_in_region(features, (region_x, region_y), region_size)
            region_total = len(region_cells['all_cells'])
            
            # Create region statistics row
            region_stat = {
                'sample_id': sample_id,
                'region_index': i,
                'region_x': region_x,
                'region_y': region_y,
                'attention_score': round(score, 2),
                'group_tag': args.tag  # Add group tag from command line argument
            }
            
            # Add counts for each cell type
            for cell_type in all_cell_types:
                count = len(region_cells['by_type'].get(cell_type, []))
                region_stat[cell_type] = count
            
            all_region_stats.append(region_stat)
        
        print(f"  Processed {len(regions)} regions for sample {sample_id}")
    
    # Save all region statistics to a single CSV file
    if all_region_stats:
        stats_filename = f"{args.output}.csv"
        
        # Define column order with group_tag as the last column
        columns = ['sample_id', 'region_index', 'region_x', 'region_y', 'attention_score'] + all_cell_types + ['group_tag']
        
        with open(stats_filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=columns)
            writer.writeheader()
            
            for region_stat in all_region_stats:
                writer.writerow(region_stat)
        
        print(f"\nAll region statistics saved: {stats_filename}")
        print(f"Total samples processed: {len(file_matches)}")
        print(f"Total regions analyzed: {len(all_region_stats)}")
        print(f"Group tag applied: {args.tag}")
        print("Batch analysis completed!")
    else:
        print("Error: No valid data found to process")

if __name__ == "__main__":
    main()
