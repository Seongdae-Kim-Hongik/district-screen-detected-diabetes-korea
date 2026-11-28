#!/bin/bash
# Part of the public analysis code for suspected diabetes and hypertension flagged at health screening in Korean districts, 2011-2024 (MIT licence). Inputs are read from environment variables; see README.md.
source ${ST_PROJECT}/env.sh; RCLOG="$L/run_undx_rc.log"; rcl(){ echo "$(date '+%F %T') rc=$2 $1" >> "$RCLOG"; }
cd "$SC"
for T in UNDXD UNDXH; do for V in sexE sc smaid; do TAG=$T ST_VER=$V ST_GRAPH="$SK/04_분석/$T/graph_593.graph" ST_SENS_LITE=1 ST_MV_N=2 ST_MV_DEFER=1 ./rslot.sh Rscript 81_fit_inla_undx.R $T > "$SK/04_분석/$T/logs/81_$V.log" 2>&1; rcl "81_component_${T}_$V" $?; done; done
