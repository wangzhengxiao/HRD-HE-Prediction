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

# HRD score
#cut -d ',' -f2 $CLAM_ROOT/dataset_csv/HRDState_BLCA_test.csv | grep TCGA > BLCA_hrd.list
# h5 list
#ls $WORKDIR/03_results/02_features/filtered/*/BLCA/h5_files/* > all_BLCA_h5.list
# overlap
#grep -f BLCA_hrd.list all_BLCA_h5.list | while read line; do ln -s $line $WORKDIR/03_results/02_features/filtered_hrd/BLCA/h5_files/; done


#!/bin/bash

# Define base paths (modify according to actual paths)
HRD_CSV_DIR="$CLAM_ROOT/dataset_csv"
H5_SOURCE_DIR="$WORKDIR/03_results/02_features/filtered"
TARGET_DIR="$WORKDIR/03_results/02_features/filtered_hrd"

# Function to process cancer type
# Arguments:
# $1: cancer type (e.g., BLCA, BRCA)
process_cancer_type() {
    local cancer_type=$1
    
    # Step 1: Extract HRD sample list
    cut -d ',' -f2 "${HRD_CSV_DIR}/HRDState_${cancer_type}_test.csv" | grep TCGA > "${cancer_type}_hrd.list"
    
    # Step 2: Generate h5 file list (safer than ls for recursive search)
    find "${H5_SOURCE_DIR}/"*/${cancer_type}/h5_files/ -name "*.h5" > "all_${cancer_type}_h5.list"
    find "${H5_SOURCE_DIR}/"*/${cancer_type}/pt_files/ -name "*.pt" > "all_${cancer_type}_pt.list"
    
    # Step 3: Create symbolic links
    mkdir -p "${TARGET_DIR}/${cancer_type}/h5_files"
    grep -F -f "${cancer_type}_hrd.list" "all_${cancer_type}_h5.list" | while read h5_path; do
        ln -sf "$h5_path" "${TARGET_DIR}/${cancer_type}/h5_files/"
    done
    
    mkdir -p "${TARGET_DIR}/${cancer_type}/pt_files"
    grep -F -f "${cancer_type}_hrd.list" "all_${cancer_type}_pt.list" | while read pt_path; do
        ln -sf "$pt_path" "${TARGET_DIR}/${cancer_type}/pt_files/"
    done

    # Cleanup temporary files
    rm -f "${cancer_type}_hrd.list" "all_${cancer_type}_h5.list" "all_${cancer_type}_pt.list"
}

#process_cancer_type "BRCA"

# Usage example: Process multiple cancer types
for ct in BLCA BRCA HNSC LUAD LUSC OV SARC STAD UCEC; do
    echo "Processing ${ct}..."
    process_cancer_type "$ct"
done

echo "Processing completed. Results in: ${TARGET_DIR}"

