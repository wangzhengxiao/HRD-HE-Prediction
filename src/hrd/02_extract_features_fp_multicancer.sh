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

mag=40
cuda_devices=1
batch_size=512
model_name=uni_v1
slide_ext=.svs
cancers=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --mag)
      mag="$2"
      shift 2
      ;;
    --cuda)
      cuda_devices="$2"
      shift 2
      ;;
    --batch-size)
      batch_size="$2"
      shift 2
      ;;
    --model-name)
      model_name="$2"
      shift 2
      ;;
    --slide-ext)
      slide_ext="$2"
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

if [[ -z "$cancers" ]]; then
  cancers="BLCA BRCA ESCA HNSC LUAD LUSC OV SARC STAD UCEC"
else
  cancers="${cancers//,/ }"
fi

data_h5_base="$WORKDIR/03_results/01_patches/filtered/${mag}x"
data_slide_base="$WORKDIR/01_data/${mag}x"
feat_base="$WORKDIR/03_results/02_features/filtered/${mag}x"
csv_base="$WORKDIR/03_results/01_patches/filtered/${mag}x"

for cancer in $cancers; do
  CUDA_VISIBLE_DEVICES="$cuda_devices" \
  python3 "$CLAM_ROOT/extract_features_fp.py" \
    --data_h5_dir "$data_h5_base/$cancer" \
    --data_slide_dir "$data_slide_base/$cancer" \
    --csv_path "$csv_base/$cancer/process_list_autogen.csv" \
    --feat_dir "$feat_base/$cancer" \
    --batch_size "$batch_size" \
    --slide_ext "$slide_ext" \
    --model_name "$model_name"
done
