#!/bin/bash
# Third-round summaries (submit with --dependency=afterany on the FU-PSID2 and FU-B3 arrays); compresses per-cell JSONs.
#SBATCH --job-name=pns-fuR3-an
#SBATCH --partition=coc-cpu,ice-cpu
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=00:40:00
#SBATCH --output=slurm/logs/%x-%j.out
set -uo pipefail
source slurm/fu_env.sh
export PYTHONPATH="$PWD/.pylib:$PYTHONPATH"
python scripts/82_fu_psid2.py --part analyse || echo "FU-PSID2 analyse failed"
python scripts/83_fu_b3_segments.py --analyse || echo "FU-B3 analyse failed"
gzip -f results_fu/psid2/cells.csv 2>/dev/null
tar czf results_fu/b3/cell_jsons.tar.gz -C results_fu/b3 C100 C75 C50 C25 I50 F100s units && \
  rm -rf results_fu/b3/C100 results_fu/b3/C75 results_fu/b3/C50 results_fu/b3/C25 results_fu/b3/I50 results_fu/b3/F100s
du -sh results_fu/psid2 results_fu/b3
echo "done $(date -Is)"
