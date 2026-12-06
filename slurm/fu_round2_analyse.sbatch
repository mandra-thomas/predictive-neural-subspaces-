#!/bin/bash
# Second-round summaries (submit with --dependency=afterany:<all second-round jobs>). Removes nothing but its own pycache.
#SBATCH --job-name=pns-fuR2-an
#SBATCH --partition=coc-cpu
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=00:40:00
#SBATCH --output=slurm/logs/%x-%j.out
set -uo pipefail
source slurm/fu_env.sh
export PYTHONPATH="$PWD/.pylib:$PYTHONPATH"
python scripts/78_fu_history_fine.py --analyse || echo "FU-A2 analyse failed"
python scripts/79_fu_b2_horizon.py --analyse || echo "FU-B2 analyse failed"
python scripts/80_fu_psid.py --part analyse || echo "FU-PSID analyse failed"
python scripts/81_fu_d1_prevtrial.py --stage analyse || echo "FU-D1 analyse failed"
du -sh results_fu/* 
echo "done $(date -Is)"
