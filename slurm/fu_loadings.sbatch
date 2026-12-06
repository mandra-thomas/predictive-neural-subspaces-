#!/bin/bash
# FU-B: realistic loadings (part 1, both halves) and the P2 horizon-difference test (part 2) for sessions i and i + 8.
# Submit from the repo root: sbatch slurm/fu_loadings.sbatch
#SBATCH --job-name=pns-fuB
#SBATCH --partition=coc-cpu
#SBATCH --cpus-per-task=16
#SBATCH --mem=32G
#SBATCH --time=05:00:00
#SBATCH --array=0-7
#SBATCH --output=slurm/logs/%x-%A_%a.out
set -euo pipefail
source slurm/fu_env.sh
for j in $SLURM_ARRAY_TASK_ID $((SLURM_ARRAY_TASK_ID + 8)); do
  python scripts/76_fu_loadings.py --half $((2 * j)) --n-jobs 16
  python scripts/76_fu_loadings.py --half $((2 * j + 1)) --n-jobs 16
  python scripts/76_fu_loadings.py --session "$j" --n-jobs 16
done
echo "done $(date -Is)"
