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

export UNI_CKPT_PATH="${UNI_CKPT_PATH:-$CLAM_ROOT/checkpoints/uni/pytorch_model.bin}"

cuda_devices=0
config=config_BRCA_HRDscore.yaml

while [[ $# -gt 0 ]]; do
  case "$1" in
    --cuda)
      cuda_devices="$2"
      shift 2
      ;;
    --config)
      config="$2"
      shift 2
      ;;
    *)
      echo "Unknown arg: $1"
      exit 2
      ;;
  esac
done

cd "$CLAM_ROOT" || exit 1
CUDA_VISIBLE_DEVICES="$cuda_devices" python3 create_heatmaps_BRCA_HRDscore.py --config "$config"
