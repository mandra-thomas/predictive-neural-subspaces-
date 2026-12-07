#!/bin/bash
# FU-PSID2: supervised PSID with per-null refits on four targets, one session per task (8 cores; resubmitted 2026-12-07 because no node had 16 idle cores).
#SBATCH --job-name=pns-fuPSID2
#SBATCH --partition=coc-cpu,ice-cpu
#SBATCH --cpus-per-task=8
#SBATCH --mem=24G
#SBATCH --time=12:00:00
#SBATCH --array=0-15
#SBATCH --output=slurm/logs/%x-%A_%a.out
set -euo pipefail
source slurm/fu_env.sh
export PYTHONPATH="$PWD/.pylib:$PYTHONPATH"
python scripts/82_fu_psid2.py --part session --eid "${EIDS[$SLURM_ARRAY_TASK_ID]}" --n-jobs "$SLURM_CPUS_PER_TASK"
echo "done $(date -Is)"
