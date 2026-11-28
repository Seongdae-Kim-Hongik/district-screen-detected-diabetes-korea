#!/bin/bash
# Part of the public analysis code for suspected diabetes and hypertension flagged at health screening in Korean districts, 2011-2024 (MIT licence). Inputs are read from environment variables; see README.md.
source ${ST_PROJECT}/env.sh; RCLOG="$L/run_undx_rc.log"; rcl(){ echo "$(date '+%F %T') rc=$2 $1" >> "$RCLOG"; }
cd "$SC"
for T in UNDXD UNDXH; do TAG=$T ST_VER=std3 ST_THREADS=1 ST_GRAPH="$SK/04_분석/$T/graph_593.graph" ./rslot.sh Rscript 88k_struct_kh.R kh > "$SK/04_분석/$T/logs/88k_kh.log" 2>&1; rcl "88k_kh_component_$T" $?; done
