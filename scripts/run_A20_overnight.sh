#!/bin/bash
# A20 (AMENDMENTS.md): every A20 stage in order, unattended. Each stage's output goes to logs/a20/<stage>.log and its
# exit status to logs/a20/status.txt; a failed stage does not stop the later, independent ones (each stage that needs
# an earlier output checks for it and stops on its own). Keeps the machine awake while it runs (macOS caffeinate).
# Run from the repository root:  nohup bash scripts/run_A20_overnight.sh > logs/a20/driver.log 2>&1 &
set -u
cd "$(dirname "$0")/.."
PY=/opt/miniconda3/envs/pns/bin/python
NJ=${NJ:-14}
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p logs/a20
STATUS=logs/a20/status.txt
: > "$STATUS"

run() {   # run <name> <command...>
  local name=$1; shift
  echo "$(date '+%F %T') start $name" >> "$STATUS"
  "$@" > "logs/a20/$name.log" 2>&1
  local rc=$?   # read before the date substitution below, which would reset $?
  echo "$(date '+%F %T') end   $name exit=$rc" >> "$STATUS"
}

caffeinate -i -s -w $$ &

# part 2: raw recordings at long lags (new root), then the three-root summary
run 04_longlag_raw env PNS_RESULTS=results_a20_longlag_raw PNS_FIGURES=figures/a20_longlag_raw \
    $PY scripts/04_fit_subspaces.py --config config_a17_longlag.yaml --n-jobs $NJ
run 05_longlag_raw env PNS_RESULTS=results_a20_longlag_raw PNS_FIGURES=figures/a20_longlag_raw \
    $PY scripts/05_decode.py --config config_a17_longlag.yaml --n-jobs $NJ
run longlag_summary      $PY scripts/29_A20.py --stage longlag_summary
# part 3: power and intervals (committed results only)
run reanalysis           $PY scripts/29_A20.py --stage reanalysis
# part 1: simulation at long lags
run sim_longlag          $PY scripts/29_A20.py --stage sim_longlag --n-jobs $NJ
run sim_longlag_summary  $PY scripts/29_A20.py --stage sim_longlag_summary
# part 6: subspaces fitted inside the folds
run infold               $PY scripts/29_A20.py --stage infold --n-jobs $NJ
# part 4: longer stimulus memory
run memory_calibrate     $PY scripts/29_A20.py --stage memory_calibrate --n-jobs $NJ
run memory_sweep         $PY scripts/29_A20.py --stage memory_sweep --n-jobs $NJ
run memory_summary       $PY scripts/29_A20.py --stage memory_summary
# part 5: latent model without history inputs (recordings only if the gate passes)
run lds_refit            $PY scripts/29_A20.py --stage lds_refit --n-jobs $NJ
run lds_summary          $PY scripts/29_A20.py --stage lds_summary
run lds_real             $PY scripts/29_A20.py --stage lds_real --n-jobs $NJ
echo "$(date '+%F %T') ALL DONE" >> "$STATUS"
