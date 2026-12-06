#!/bin/bash
# FU-A: history encoders on the 16 registered sessions. 8 array tasks x 2 sessions (i and i + 8).
# Submit from the repo root: sbatch slurm/fu_history.sbatch
#SBATCH --job-name=pns-fuA
#SBATCH --partition=coc-cpu
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --time=05:00:00
#SBATCH --array=0-7
#SBATCH --output=slurm/logs/%x-%A_%a.out
set -euo pipefail
source slurm/fu_env.sh
for i in $SLURM_ARRAY_TASK_ID $((SLURM_ARRAY_TASK_ID + 8)); do
  python scripts/75_fu_history.py --eid "${EIDS[$i]}" --n-jobs 16
done
echo "done $(date -Is)"
