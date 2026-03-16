echo "BLCA"
cut -d ',' -f1,3 HRDState_BLCA.csv | sort | uniq | grep pos | wc -l
cut -d ',' -f1,3 HRDState_BLCA.csv | sort | uniq | grep neg | wc -l

echo "\nBRCA"
cut -d ',' -f1,3 HRDState_BRCA.csv | sort | uniq | grep pos | wc -l
cut -d ',' -f1,3 HRDState_BRCA.csv | sort | uniq | grep neg | wc -l

echo "\nUCEC"
cut -d ',' -f1,3 HRDState_UCEC.csv | sort | uniq | grep pos | wc -l
cut -d ',' -f1,3 HRDState_UCEC.csv | sort | uniq | grep neg | wc -l

echo "\nSARC"
cut -d ',' -f1,3 HRDState_SARC.csv | sort | uniq | grep pos | wc -l
cut -d ',' -f1,3 HRDState_SARC.csv | sort | uniq | grep neg | wc -l

echo "\nSTAD"
cut -d ',' -f1,3 HRDState_STAD.csv | sort | uniq | grep pos | wc -l
cut -d ',' -f1,3 HRDState_STAD.csv | sort | uniq | grep neg | wc -l

echo "\nLUAD"
cut -d ',' -f1,3 HRDState_LUAD.csv | sort | uniq | grep pos | wc -l
cut -d ',' -f1,3 HRDState_LUAD.csv | sort | uniq | grep neg | wc -l

echo "\nHNSC"
cut -d ',' -f1,3 HRDState_HNSC.csv | sort | uniq | grep pos | wc -l
cut -d ',' -f1,3 HRDState_HNSC.csv | sort | uniq | grep neg | wc -l

echo "\nOV"
cut -d ',' -f1,3 HRDState_OV.csv | sort | uniq | grep pos | wc -l
cut -d ',' -f1,3 HRDState_OV.csv | sort | uniq | grep neg | wc -l

echo "\nLUSC"
cut -d ',' -f1,3 HRDState_LUSC.csv | sort | uniq | grep pos | wc -l
cut -d ',' -f1,3 HRDState_LUSC.csv | sort | uniq | grep neg | wc -l

echo "\nCPTAC_UCEC"
cut -d ',' -f1,3 HRDState_CPTAC_UCEC.csv | sort | uniq | grep pos | wc -l
cut -d ',' -f1,3 HRDState_CPTAC_UCEC.csv | sort | uniq | grep neg | wc -l

echo "\nCPTAC_LUAD"
cut -d ',' -f1,3 HRDState_CPTAC_LUAD.csv | sort | uniq | grep pos | wc -l
cut -d ',' -f1,3 HRDState_CPTAC_LUAD.csv | sort | uniq | grep neg | wc -l

echo "\nCPTAC_LSCC"
cut -d ',' -f1,3 HRDState_CPTAC_LSCC.csv | sort | uniq | grep pos | wc -l
cut -d ',' -f1,3 HRDState_CPTAC_LSCC.csv | sort | uniq | grep neg | wc -l

