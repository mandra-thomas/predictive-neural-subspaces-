#!/bin/bash
# A21 post hoc rerun with the fixed in-fold detrend (pns.a21.DETREND_RIDGE = 1.0) and fold scaling (pns.a21.FOLD_SCALE =
# "all", Note 14): simulation gate, development set
# and pool, into results_a21_{sim,dev,pool}_fixed/. The committed results_a21_* outputs are not touched. About 1.5 to
# 2 hours on 14 cores (the gate sweep about 50 min, the pool about 45 min). The per-unit calibration is reused from
# the committed run (it uses the full-population decoder, which has no in-fold detrend).
# Run from the repository root:  nohup bash scripts/run_A21_fixed_overnight.sh > logs/a21_fixed/driver.log 2>&1 &
cd "$(dirname "$0")/.."
export PNS_A21_SUFFIX=_fixed OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
P=${PYTHON:-/opt/miniconda3/envs/pns/bin/python}
L=logs/a21_fixed
mkdir -p $L results_a21_sim_fixed
cp -n results_a21_sim/perunit_calibration.json results_a21_sim_fixed/
run() { echo "== $* $(date)"; "$@"; local s=$?; echo "== exit=$s $(date)"; return $s; }
run $P scripts/33_sim_gate_A21.py --stage sweep --n-jobs ${NJ:-14} > $L/gate_sweep.log 2>&1 || exit 1
run $P scripts/33_sim_gate_A21.py --stage gate > $L/gate.log 2>&1 || exit 1
run $P scripts/34_run_A21.py --set dev --n-jobs ${NJ:-14} > $L/dev_run.log 2>&1 || exit 1
run $P scripts/35_confirm_A21.py --set dev > $L/dev_confirm.log 2>&1
run $P scripts/34_run_A21.py --set pool --n-jobs ${NJ:-14} > $L/pool_run.log 2>&1 || exit 1
run $P scripts/35_confirm_A21.py --set pool > $L/pool_confirm.log 2>&1
echo "ALL DONE $(date)"
