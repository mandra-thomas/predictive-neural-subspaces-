#!/bin/bash
# FU-B3: segment conditions C100, C75, C50, C25, I50, F100s for sessions k, k+4, k+8, k+12.
#SBATCH --job-name=pns-fuB3
#SBATCH --partition=coc-cpu
#SBATCH --cpus-per-task=16
#SBATCH --mem=32G
#SBATCH --time=04:00:00
#SBATCH --array=0-3
#SBATCH --output=slurm/logs/%x-%A_%a.out
set -euo pipefail
source slurm/fu_env.sh
for q in 0 4 8 12; do
  python scripts/83_fu_b3_segments.py --session $((SLURM_ARRAY_TASK_ID + q)) --n-jobs 16
done
echo "done $(date -Is)"
