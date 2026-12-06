#!/bin/bash
# FU-PSID validation on simulated linear dynamical systems; exits non-zero if any check fails (session jobs use afterok).
#SBATCH --job-name=pns-fuPSIDv
#SBATCH --partition=coc-cpu
#SBATCH --cpus-per-task=4
#SBATCH --mem=8G
#SBATCH --time=01:00:00
#SBATCH --output=slurm/logs/%x-%j.out
set -euo pipefail
source slurm/fu_env.sh
export PYTHONPATH="$PWD/.pylib:$PYTHONPATH"
python scripts/80_fu_psid.py --part validate
python -c "import json,sys; sys.exit(0 if json.load(open('results_fu/psid/validation.json'))['all_pass'] else 3)"
echo "done $(date -Is)"
