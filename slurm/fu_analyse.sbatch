#!/bin/bash
# Summaries for FU-A and FU-B after their arrays (submitted with --dependency=afterany:...).
# Usage: sbatch --dependency=afterany:<A>:<B> slurm/fu_analyse.sbatch
#SBATCH --job-name=pns-fuAB-an
#SBATCH --partition=coc-cpu
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=00:30:00
#SBATCH --output=slurm/logs/%x-%j.out
set -euo pipefail
source slurm/fu_env.sh
python scripts/75_fu_history.py --analyse || echo "FU-A analyse failed"
python scripts/76_fu_loadings.py --analyse || echo "FU-B analyse failed"
echo "done $(date -Is)"
