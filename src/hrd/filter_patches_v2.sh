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


# Generic processing function
process_cancer_type() {
    local magnification="$1"   # Magnification (e.g., "20x", "40x")
    local cancer_type="$2"     # Cancer type (e.g., "BRCA", "OV", "PRAD")
    local operation="$3"       # File operation ("cp" or "ln")

    # Generate file list
    local list_file="${cancer_type}_${magnification}_patches.list"
    ls "$WORKDIR/03_results/01_patches/${magnification}/${cancer_type}/patches/" \
        | cut -d '.' -f1-2 > "$list_file"

    # Create target directories
    local base_dir="$WORKDIR/03_results/01_patches/filtered/${magnification}/${cancer_type}"
    mkdir -p "${base_dir}/patches" "${base_dir}/masks" "${base_dir}/stitches"

    # Define file operation function
    create_file() {
        local src="$1"
        local dst="$2"
        if [ -e "$src" ]; then
            [ -L "$dst" ] && rm "$dst"
            case "$operation" in
                "cp") cp "$src" "$dst" ;;
                "ln") ln -s "$src" "$dst" ;;
            esac
        fi
    }

    # Process three types of files
    while read -r line; do
        # Handle patches
        create_file "$WORKDIR/03_results/01_patches/${magnification}/${cancer_type}/patches/${line}.h5" \
                    "${base_dir}/patches/${line}.h5"
        # Handle masks
        create_file "$WORKDIR/03_results/01_patches/${magnification}/${cancer_type}/masks/${line}.jpg" \
                    "${base_dir}/masks/${line}.jpg"
        # Handle stitches
        create_file "$WORKDIR/03_results/01_patches/${magnification}/${cancer_type}/stitches/${line}.jpg" \
                    "${base_dir}/stitches/${line}.jpg"
    done < "$list_file"

    # Process CSV file
    local input_csv="$WORKDIR/03_results/01_patches/${magnification}/${cancer_type}/process_list_autogen.csv"
    local output_csv="${base_dir}/process_list_autogen.csv"
    (head -n 1 "$input_csv" && tail -n +2 "$input_csv" | grep -F -f "$list_file") > "$output_csv"
}

# Main execution
#process_cancer_type "20x" "OV"    "ln"  # use symlink
#process_cancer_type "20x" "LUSC" "ln"  
#process_cancer_type "20x" "SARC" "ln"  
#process_cancer_type "20x" "STAD" "ln"  
process_cancer_type "20x" "BLCA" "ln"  
#process_cancer_type "20x" "BRCA" "ln"  
#process_cancer_type "20x" "LUAD" "ln"  
#process_cancer_type "20x" "HNSC" "ln"  
#process_cancer_type "20x" "UCEC" "ln"  
process_cancer_type "40x" "OV"    "ln"  # use symlink
process_cancer_type "40x" "LUSC" "ln"  
process_cancer_type "40x" "SARC" "ln"  
process_cancer_type "40x" "STAD" "ln"  
process_cancer_type "40x" "BLCA" "ln"  
process_cancer_type "40x" "BRCA" "ln"  
process_cancer_type "40x" "LUAD" "ln"  
process_cancer_type "40x" "HNSC" "ln"  
process_cancer_type "40x" "UCEC" "ln"  
