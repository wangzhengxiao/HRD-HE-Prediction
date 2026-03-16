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


# Define the input file path
input_file="$WORKDIR_LEGACY/01_data_new/filtered_final_merged_data.tsv"

# Define an array of cancer types
#cancer_types=("BRCA" "OV" "PRAD" "UCS" "LUSC" "SARC" "ESCA" "STAD" "BLCA" "LUAD" "HNSC" "UCEC" "PAAD" "PRAD")
cancer_types=("BRCA")

# Define a function to process each cancer type
process_cancer_type() {
    local cancer_type="$1"
    local output_file="HRDState_${cancer_type}.csv"

    # Extract data and process it
    grep "$cancer_type" "$input_file" | awk -F '\t' 'BEGIN{print "case_id,slide_id,label"} {gsub(/\.svs/,"",$6); label=($14==1.0?"pos":($14==0.0?"neg":"")); print $6","$2","label}' > "$output_file"
	sed -i 's/\.svs//g' "$output_file"
}

# Iterate through each cancer type and process it
for cancer_type in "${cancer_types[@]}"; do
    process_cancer_type "$cancer_type"
done

echo "Processing for all cancer types is complete!"
