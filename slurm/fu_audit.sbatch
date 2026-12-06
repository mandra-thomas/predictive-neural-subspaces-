#!/bin/bash
# FU-C: mathematical audit (population exact, small finite-sample checks) and the multi-horizon positive control.
#SBATCH --job-name=pns-fuC
#SBATCH --partition=coc-cpu
#SBATCH --cpus-per-task=16
#SBATCH --mem=16G
#SBATCH --time=03:00:00
#SBATCH --output=slurm/logs/%x-%j.out
set -euo pipefail
source slurm/fu_env.sh
python scripts/77_fu_audit.py --part multi --n-jobs 16
python scripts/77_fu_audit.py --part attrib --n-jobs 16
python scripts/77_fu_audit.py --part finite --n-jobs 16
python scripts/77_fu_audit.py --part analyse
echo "done $(date -Is)"
