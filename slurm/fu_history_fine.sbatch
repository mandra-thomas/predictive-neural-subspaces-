#!/bin/bash
# FU-A2: finer grid for the history encoders. 4 array tasks x 4 sessions (k, k+4, k+8, k+12).
#SBATCH --job-name=pns-fuA2
#SBATCH --partition=coc-cpu
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --time=04:00:00
#SBATCH --array=0-3
#SBATCH --output=slurm/logs/%x-%A_%a.out
set -euo pipefail
source slurm/fu_env.sh
for q in 0 4 8 12; do
  python scripts/78_fu_history_fine.py --eid "${EIDS[$((SLURM_ARRAY_TASK_ID + q))]}" --n-jobs 16
done
echo "done $(date -Is)"
