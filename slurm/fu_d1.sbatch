#!/bin/bash
# FU-D1: previous-trial covariates for J0 on the pool (456 pairs split over 4 tasks). Needs data_pool/{interim,meta,movement}.
#SBATCH --job-name=pns-fuD1
#SBATCH --partition=coc-cpu
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --time=08:00:00
#SBATCH --array=0-3
#SBATCH --output=slurm/logs/%x-%A_%a.out
set -euo pipefail
source slurm/fu_env.sh
python scripts/81_fu_d1_prevtrial.py --stage run --task "$SLURM_ARRAY_TASK_ID" --n-tasks 4 --n-jobs 16
echo "done $(date -Is)"
