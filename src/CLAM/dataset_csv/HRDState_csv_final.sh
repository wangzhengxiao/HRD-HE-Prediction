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


input_file="$WORKDIR_LEGACY/01_data_new/filtered_final_merged_data.tsv"
cancer_types=("BRCA" "OV" "PRAD" "UCS" "LUSC" "SARC" "ESCA" "STAD" "BLCA" "LUAD" "HNSC" "UCEC" "PAAD" "PRAD")

process_cancer_type() {
    local cancer_type="$1"
    local output_file="HRDState_${cancer_type}.csv"
    local tmp_data=$(mktemp)  # Temporary file for intermediate data

    # Core processing: extract rows, strip .svs, and deduplicate
    grep "$cancer_type" "$input_file" | awk -F '\t' '
    {
        # Strip .svs from all fields
        for (i=1; i<=NF; i++) {
            gsub(/\.svs/, "", $i)
        }
        # Determine label
        label = ($14 == 1.0 ? "pos" : ($14 == 0.0 ? "neg" : ""))
        # Build output row (after cleaning .svs)
        print $6 "," $2 "," label
    }' | sort -u > "$tmp_data"  # Deduplicate

    # Write header + data
    echo "case_id,slide_id,label" > "$output_file"
    cat "$tmp_data" >> "$output_file"

    rm "$tmp_data"
    echo "Done: $cancer_type -> $output_file"
}

# Process all cancer types
for cancer_type in "${cancer_types[@]}"; do
    process_cancer_type "$cancer_type"
done

echo "All cancer types processed. Output files are de-duplicated and have .svs removed."
