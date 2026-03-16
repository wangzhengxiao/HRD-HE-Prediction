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

create_patches_fp="$CLAM_ROOT/create_patches_fp.py"
preset="$CLAM_ROOT/presets/tcga.csv"

mag=40
patch_size=""
step_size=""
patch_level=0
save_dir=""
cancers=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --mag)
      mag="$2"
      shift 2
      ;;
    --patch-size)
      patch_size="$2"
      shift 2
      ;;
    --step-size)
      step_size="$2"
      shift 2
      ;;
    --patch-level)
      patch_level="$2"
      shift 2
      ;;
    --save-dir)
      save_dir="$2"
      shift 2
      ;;
    --cancers)
      cancers="$2"
      shift 2
      ;;
    *)
      echo "Unknown arg: $1"
      exit 2
      ;;
  esac
done

if [[ "$mag" != "20" && "$mag" != "40" ]]; then
  echo "--mag must be 20 or 40"
  exit 2
fi

if [[ -z "$patch_size" ]]; then
  if [[ "$mag" == "20" ]]; then
    patch_size=256
  else
    patch_size=512
  fi
fi
if [[ -z "$step_size" ]]; then
  step_size="$patch_size"
fi

if [[ -z "$save_dir" ]]; then
  save_dir="$WORKDIR/03_results/01_patches/${mag}x"
fi

if [[ -z "$cancers" ]]; then
  cancers="BLCA BRCA HNSC LUAD LUSC OV SARC STAD UCEC"
else
  cancers="${cancers//,/ }"
fi

source_base="$WORKDIR/01_data/${mag}x"

for cancer in $cancers; do
  python3 "$create_patches_fp" \
    --preset "$preset" \
    --source "$source_base/$cancer" \
    --save_dir "$save_dir/$cancer" \
    --patch_size "$patch_size" \
    --step_size "$step_size" \
    --patch_level "$patch_level" \
    --seg \
    --patch \
    --stitch
done
