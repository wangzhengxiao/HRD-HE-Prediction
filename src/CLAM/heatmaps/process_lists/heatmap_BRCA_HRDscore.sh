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

grep pos $CLAM_ROOT/dataset_csv/HRDState_BRCA.csv | cut -d ',' -f2,3 > heatmap_BRCA_HRDscore.csv
sed -i '1i slide_id,label' heatmap_BRCA_HRDscore.csv
