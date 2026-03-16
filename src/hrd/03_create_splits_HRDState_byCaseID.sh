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


# Define the directory and script path
cd $CLAM_ROOT
script_path="$CLAM_ROOT/create_splits_HRDState_byCaseID.py"

# Define cancer types directly in the script
cancer_types=(
    "BLCA"
    "BRCA"
    "HNSC"
    "LUAD"
    "LUSC"
    "OV"
    "SARC"
    "STAD"
    "UCEC"
	"CPTAC_LUAD"
	"CPTAC_LSCC"
	"CPTAC_UCEC"
)

# Common arguments
task="task_1_tumor_vs_normal"
seed=1
k=5
val_frac=0.2
test_frac=0.2

# Loop through each cancer type and run the script
for cancer in "${cancer_types[@]}"; do
    dataset_csv="HRDState_${cancer}.csv"
    split_dir_postfix="_${cancer}_byCaseID_0.2"

    echo "Processing cancer type: $cancer"
    python3 "$script_path" \
        --task "$task" \
        --seed "$seed" \
        --k "$k" \
        --val_frac "$val_frac" \
        --test_frac "$test_frac" \
        --dataset_csv "$dataset_csv" \
        --split_dir_postfix "$split_dir_postfix"
done

echo "All cancer types have been processed successfully!"
