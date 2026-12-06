# Shared environment for the FU-A/B/C jobs (FOLLOWUPS_2026-12-06.md). Sourced by the sbatch scripts.
# Repo checkout at $SLURM_SUBMIT_DIR (~/scratch/pns_fu); data/interim is a symlink to ~/scratch/pns/data/interim
# (identical files, checked by md5 on 2026-12-06). The venv is the project's pinned one (scripts in slurm/pilot_A14).
module load python/3.12.5
source "$HOME/scratch/venvs/pns/bin/activate"
export PYTHONPATH="$PWD/src:${PYTHONPATH:-}"
export MPLBACKEND=Agg OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
echo "host $(hostname)  commit $(git rev-parse --short HEAD)  start $(date -Is)"
EIDS=($(python -c "import json;[print(s['eid']) for s in json.load(open('data/meta/frozen.json'))['sessions']]"))
