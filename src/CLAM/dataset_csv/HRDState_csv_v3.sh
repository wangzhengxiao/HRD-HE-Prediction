#!/bin/bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$SCRIPT_DIR"
while [[ "$REPO_ROOT" != "/" && ! -d "$REPO_ROOT/CLAM" ]]; do
  REPO_ROOT="$(dirname "$REPO_ROOT")"
done
CLAM_ROOT="${CLAM_ROOT:-$REPO_ROOT/CLAM}"
WORKDIR="${WORKDIR:-$REPO_ROOT/workdir}"
DATA_ROOT="${DATA_ROOT:-$WORKDIR/data}"
PROJECTS_ROOT="${PROJECTS_ROOT:-$WORKDIR/projects}"
WORKDIR_LEGACY="${WORKDIR_LEGACY:-$WORKDIR}"
CELLVIT_OUTPUT_DIR="${CELLVIT_OUTPUT_DIR:-$WORKDIR/cellvit_outputs}"


process_hrd() {
    local cancer=$1
    #local input_file="$WORKDIR_LEGACY/01_data_new/filtered_final_merged_data.tsv"
    #local input_file="./filtered_final_merged.tsv"
	local input_file="./filtered_final_merged_data.tsv"
    local output_file="HRDState_${cancer}.csv"
    
    grep "$cancer" "$input_file" | awk -F '\t' '{print $7","$2","$14}' > "$output_file"
    
    sed -i 's/\.svs//g' "$output_file" 
	sort $output_file | uniq > temp0.csv && mv temp0.csv $output_file
    
    awk 'BEGIN{print "case_id,slide_id,label"} {print}' "$output_file" > temp.csv && mv temp.csv "$output_file"
    
    sed -i "s/,1.0/,pos/g" "$output_file"
    sed -i "s/,0.0/,neg/g" "$output_file"

	grep -E 'TS|BS|case_id' "$output_file" > "HRDState_${cancer}_FF.csv"
	grep -E 'DX|case_id' "$output_file" > "HRDState_${cancer}_FFPE.csv"
}
#ls $WORKDIR_LEGACY/03_results/02_features_v2/filtered_hrd/*/h5_files/*h5 | cut -d '/' -f12 > all_filtered_hrd.list
#grep -f all_filtered_hrd.list "$input_file" > "filtered_final_merged.tsv"

process_hrd BLCA
process_hrd BRCA
process_hrd OV
process_hrd PRAD
process_hrd HNSC
process_hrd LUAD
process_hrd LUSC
process_hrd PAAD
process_hrd PRAD
process_hrd RSCA
process_hrd SARC
process_hrd STAD
process_hrd UCEC
process_hrd UCS
process_hrd ESCA

