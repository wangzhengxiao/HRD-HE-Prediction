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

# BRCA
grep BRCA $WORKDIR_LEGACY/01_data_new/filtered_final_merged_data.tsv | awk -F '\t' '{print $7","$2","$14}' | sort | uniq > HRDState_BRCA.csv 
sed -i 's/\.svs//g' HRDState_BRCA.csv
awk 'BEGIN{print "case_id,slide_id,label"} {print}' HRDState_BRCA.csv > temp.csv && mv temp.csv HRDState_BRCA.csv
sed -i 's/,1.0/,pos/g' HRDState_BRCA.csv
sed -i 's/,0.0/,neg/g' HRDState_BRCA.csv

# has_hrd_score sample
grep TCGA $WORKDIR_LEGACY/01_data_new/HRDScore2018.txt | awk -F '\t' '{print $1}' > has_hrd_score_sample.list

# has_h5_files_list
ls $WORKDIR/03_results/02_features/filtered/*/BRCA/h5_files/ | grep TCGA | cut -d '.' -f1-2 > BRCA_has_h5.list

# has HRDscore, h5
grep -f has_hrd_score_sample.list BRCA_has_h5.list 

