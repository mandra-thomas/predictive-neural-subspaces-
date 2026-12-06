#!/bin/bash
# FU-PSID on real sessions k and k+8 (submit with --dependency=afterok:<validation job>).
#SBATCH --job-name=pns-fuPSID
#SBATCH --partition=coc-cpu
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --time=08:00:00
#SBATCH --array=0-7
#SBATCH --output=slurm/logs/%x-%A_%a.out
set -euo pipefail
source slurm/fu_env.sh
export PYTHONPATH="$PWD/.pylib:$PYTHONPATH"
for i in $SLURM_ARRAY_TASK_ID $((SLURM_ARRAY_TASK_ID + 8)); do
  python scripts/80_fu_psid.py --part session --eid "${EIDS[$i]}" --n-jobs 16
done
echo "done $(date -Is)"
