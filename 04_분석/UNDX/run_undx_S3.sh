#!/bin/bash
# Part of the public analysis code for suspected diabetes and hypertension flagged at health screening in Korean districts, 2011-2024 (MIT licence). Inputs are read from environment variables; see README.md.
source ${ST_PROJECT}/env.sh
RCLOG="$L/run_undx_rc.log"; rcl(){ echo "$(date '+%F %T') rc=$2 $1" >> "$RCLOG"; }
F=$(python3 -c "import pandas as pd;J=pd.read_csv('$L/gate/tables/G02_cell_jump_flags.csv');print(int(J['var'].isin(['undx_cases','undx_exam']).sum()))"); [ "$F" = 0 ] || { rcl B7_assert 1; exit 1; }
cd "$SC"; ST_VER=std3 ST_SENS_LITE=1 ST_MV_N=2 ST_MV_DEFER=1 ./rslot.sh Rscript 81_fit_inla_undx.R UNDX > "$L/logs/81_S3lite.log" 2>&1; rc=$?; rcl 81_S3lite $rc; exit $rc
