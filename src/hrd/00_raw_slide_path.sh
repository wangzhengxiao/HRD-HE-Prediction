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

ls $DATA_ROOT/TCGA/BRCA/Slides/*/*svs  > BRCA_svs.list
ls $DATA_ROOT/TCGA/01_OV/Slides/*/*svs  > OV_svs.list
ls $DATA_ROOT/TCGA/05_BLCA/Slides/*/*svs  > BLCA_svs.list
ls $DATA_ROOT/TCGA/06_UCEC/Slides/*/*svs  > UCEC_svs.list
ls $DATA_ROOT/TCGA/08_SARC/Slides/*/*svs  > SARC_svs.list
ls $DATA_ROOT/TCGA/09_STAD/Slides/*/*svs  > STAD_svs.list
ls $DATA_ROOT/TCGA/11_HNSC/Slides/*/*svs  > HNSC_svs.list
ls $DATA_ROOT/TCGA/12_LUSC/Slides/*/*svs  > LUSC_svs.list
ls $DATA_ROOT/TCGA/13_LUAD/Slides/*/*svs  > LUAD_svs.list
