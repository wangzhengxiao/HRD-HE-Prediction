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

cancer=BRCA
cuda_devices=1
pretrained_model=""
results_dir=""
task=task_1_tumor_vs_normal
exp_code=task_1_tumor_vs_normal
split_dir=""
data_root_dir=""
dataset_csv=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --cancer)
      cancer="$2"
      shift 2
      ;;
    --cuda)
      cuda_devices="$2"
      shift 2
      ;;
    --pretrained-model)
      pretrained_model="$2"
      shift 2
      ;;
    --results-dir)
      results_dir="$2"
      shift 2
      ;;
    --task)
      task="$2"
      exp_code="$2"
      shift 2
      ;;
    --split-dir)
      split_dir="$2"
      shift 2
      ;;
    --data-root-dir)
      data_root_dir="$2"
      shift 2
      ;;
    --dataset-csv)
      dataset_csv="$2"
      shift 2
      ;;
    *)
      echo "Unknown arg: $1"
      exit 2
      ;;
  esac
done

if [[ -z "$data_root_dir" ]]; then
  data_root_dir="$WORKDIR/03_results/02_features/filtered_hrd/${cancer}/"
fi
if [[ -z "$dataset_csv" ]]; then
  dataset_csv="dataset_csv/HRDState_${cancer}.csv"
fi
if [[ -z "$split_dir" ]]; then
  split_dir="${task}_${cancer}_byCaseID_0.2"
fi
if [[ -z "$results_dir" ]]; then
  results_dir="$WORKDIR/03_results/03_filtered_hrd/${cancer}"
fi

cd "$CLAM_ROOT" || exit 1

cmd=(
  python3 main_HRDState_byCaseID.py
  --drop_out 0.25
  --early_stopping
  --lr 2e-4
  --k 5
  --exp_code "$exp_code"
  --weighted_sample
  --bag_loss ce
  --inst_loss svm
  --task "$task"
  --model_type clam_sb
  --log_data
  --data_root_dir "$data_root_dir"
  --dataset_csv "$dataset_csv"
  --embed_dim 1024
  --split_dir "$split_dir"
  --results_dir "$results_dir"
)

if [[ -n "$pretrained_model" ]]; then
  cmd+=(--pretrained_model "$pretrained_model")
fi

CUDA_VISIBLE_DEVICES="$cuda_devices" "${cmd[@]}"
