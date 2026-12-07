#!/bin/bash
# FU-PSID2: supervised PSID with per-null refits on four targets, sessions k and k+8.
#SBATCH --job-name=pns-fuPSID2
#SBATCH --partition=coc-cpu
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --time=10:00:00
#SBATCH --array=0-7
#SBATCH --output=slurm/logs/%x-%A_%a.out
set -euo pipefail
source slurm/fu_env.sh
export PYTHONPATH="$PWD/.pylib:$PYTHONPATH"
for i in $SLURM_ARRAY_TASK_ID $((SLURM_ARRAY_TASK_ID + 8)); do
  python scripts/82_fu_psid2.py --part session --eid "${EIDS[$i]}" --n-jobs 16
done
echo "done $(date -Is)"
