#!/bin/bash
# Full check run; unfiltered stage output; verdict by run_summary.py. heavy-run bash cad/full_run.sh [cad_dir] [log]
D=${1:-$HOME/agents/main-battery/cad}; LOG=${2:-$HOME/renders/full_run.log}; mkdir -p "$(dirname $LOG)"; export TMPDIR=$HOME/.cache/heavy-tmp; mkdir -p $TMPDIR
cd "$D"; P=~/.venvs/cad/bin/python; export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2; rm -f harness17_ties.json
{ echo "=== export"; $P run_tower17.py --export; echo "=== route"; timeout 900 $P wire_router.py 8; $P ties17.py
echo "=== bends"; $P bends17.py; echo "=== plugs"; $P plugaudit17.py; echo "=== run"; $P run_tower17.py
echo "=== flats"; $P flats17.py; $P bendcheck17.py; $P bom_v17.py; $P fasteners17.py; $P features17.py; $P makers17.py; export V17_WIRES=poly
echo "=== clearance"; $P clearance_v17.py; echo "=== assembly"; $P assembly_v17.py; echo ALLDONE; } > $LOG 2>&1
$P run_summary.py $LOG | tee $LOG.summary
# 3D page (MB-46)
# every build is published, clean or not (Chris, 19 Dec: hours of fixes were invisible because only CLEAN builds were published); the verdict is in the log
{ echo "=== web3d"; $P export_web17.py && project model battery "$D/../versions/v17-option-d/web3d/pack3d.json"; } >> $LOG 2>&1; tail -1 $LOG
