#!/bin/bash
# Part of the public analysis code for suspected diabetes and hypertension flagged at health screening in Korean districts, 2011-2024 (MIT licence). Inputs are read from environment variables; see README.md.
source ${ST_PROJECT}/env.sh; export TAG=UNDX ST_VER=std3 ST_THREADS=1 ST_GRAPH="$L/graph_593.graph" SK_RSLOTS=2
R="$L/results_std3"; RC="$L/run_undx_rc.log"
cd "$SC"; ST_MV_RANGE=111-200 ./rslot.sh Rscript 81_fit_inla_undx.R UNDX > "$L/logs/81_mv_111-200.log" 2>&1; echo "$(date '+%F %T') rc=$? 81_mv_111-200(슬롯2)" >> "$RC"
until python3 -c "import pandas as pd,sys;d=pd.read_csv('$R/S7_multiverse_results_part_1_200.csv');sys.exit(0 if d.spec.max()>=110 else 1)" 2>/dev/null; do sleep 20; done
date > "$R/S7_multiverse_results_part_1_200.csv.done"; P=$(ps -eo pid,command | grep 'file=81_fit_inla_undx.R' | grep -v grep | while read pid cmd; do if ps eww -p $pid | grep -q 'ST_MV_RANGE=1-200'; then echo $pid; fi; done); [ -n "$P" ] && kill $P
echo "$(date '+%F %T') rc=0 81_mv_split_main_stopped_at110(pid $P, .done 생성, 병합이 두 부분 합침)" >> "$RC"
echo 1 > "$HW_ROOT/02_분석/rslot_cap"
