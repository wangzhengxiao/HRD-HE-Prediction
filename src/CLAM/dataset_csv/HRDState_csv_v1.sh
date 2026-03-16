#!/bin/bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$SCRIPT_DIR"
while [[ "$REPO_ROOT" != "/" && ! -d "$REPO_ROOT/src/CLAM" ]]; do
  REPO_ROOT="$(dirname "$REPO_ROOT")"
done
CLAM_ROOT="${CLAM_ROOT:-$REPO_ROOT/src/CLAM}"
WORKDIR="${WORKDIR:-$REPO_ROOT/workdir}"
DATA_ROOT="${DATA_ROOT:-$WORKDIR/data}"
PROJECTS_ROOT="${PROJECTS_ROOT:-$WORKDIR/projects}"
WORKDIR_LEGACY="${WORKDIR_LEGACY:-$WORKDIR}"
CELLVIT_OUTPUT_DIR="${CELLVIT_OUTPUT_DIR:-$WORKDIR/cellvit_outputs}"


process_hrd_data() {
    local cancer_type=$1
    local input_file="$WORKDIR_LEGACY/01_data_new/filtered_final_merged_data.tsv"
    local output_file="HRDState_${cancer_type}.csv"

    # Extract data
    grep "$cancer_type" "$input_file" | \
    awk -F '\t' '{print $7","$2","$14}' | \
    sort | uniq > "$output_file"

    # Post-processing
    sed -i 's/\.svs//g' "$output_file"
    awk 'BEGIN{print "case_id,slide_id,label"} {print}' "$output_file" > temp.csv && \
    mv temp.csv "$output_file"
    sed -i 's/,1.0/,pos/g' "$output_file"
    sed -i 's/,0.0/,neg/g' "$output_file"
}

# Process cancer types
process_hrd_data "BRCA"
process_hrd_data "OV"
process_hrd_data "PRAD"
