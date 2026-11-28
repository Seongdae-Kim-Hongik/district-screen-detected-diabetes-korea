#!/bin/bash
# Part of the public analysis code for suspected diabetes and hypertension flagged at health screening in Korean districts, 2011-2024 (MIT licence). Inputs are read from environment variables; see README.md.
source ${ST_PROJECT}/env.sh
T=UNDX; M=std3; RS="$SC/rslot.sh"; RCLOG="$L/run_undx_rc.log"; LG="$L/logs"; rcl(){ echo "$(date '+%F %T') rc=$2 $1" >> "$RCLOG"; }
export TAG=$T ST_VER=$M ST_THREADS=1 ST_GRAPH="$L/graph_593.graph" SK_RSLOTS=1 NCO=PERIO
cd "$SC"
test -s "$L/results_$M/S7_multiverse_summary.csv" || { rcl tail_S7_missing 1; exit 1; }
for G in 2 3 4 5 6; do GROUP=$G $RS Rscript 88g_sens_suite.R > "$LG/88g_$G.log" 2>&1; rcl "88g_$G(재)" $?; done
$RS Rscript 88h_ppc_varpart.R > "$LG/88h.log" 2>&1; rcl "88h(재)" $?
$RS Rscript 88k_struct_kh.R review > "$LG/88k_review.log" 2>&1; rcl "88k_review(재)" $?
(cd "$SK" && TAG=$T ST_VER=$M python3 01_스크립트/89g_sens_combine.py $T $M) > "$LG/89g.log" 2>&1; rcl "89g_sens_combine(재)" $?
rcl TAIL_DONE 0
