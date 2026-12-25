#!/bin/bash
# Full check run; unfiltered stage output; verdict by run_summary.py. heavy-run bash cad/full_run.sh [cad_dir] [log]
D=${1:-$HOME/agents/main-battery/cad}; LOG=${2:-$HOME/renders/full_run.log}; mkdir -p "$(dirname $LOG)"; rm -f "$LOG.summary"; export TMPDIR=$HOME/.cache/heavy-tmp; mkdir -p $TMPDIR
cd "$D"; P=~/.venvs/cad/bin/python; export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2; cp -f harness17_ties.json $TMPDIR/ties_before.json 2>/dev/null
{ echo "=== export"; $P run_tower17.py --export || { echo "FAIL: export crashed, run stopped (24 Dec: the later stages went on with old STLs)"; exit 1; }; echo "=== route"; [ -n "$SKIP_ROUTE" ] && echo "router skipped: paths unchanged" || timeout 900 $P wire_router.py 8; $P ties17.py
cmp -s harness17_ties.json $TMPDIR/ties_before.json || { echo "ties moved: export again with the new ones"; $P run_tower17.py --export || { echo "FAIL: export crashed, run stopped"; exit 1; }; }
echo "=== bends"; $P bends17.py; echo "=== plugs"; $P plugaudit17.py; $P toolpaths17.py
} > $LOG 2>&1
# The last four groups (24 Dec: interference too, --fast = read-only: the export above wrote the same STLs and STEP) only read the model, the paths and the STLs written above, and write separate files: run them side by side (20 Dec).
# Each waits for 4 GB of free memory; a stage killed by a signal prints FAIL. The log keeps the old order.
st() { "$@"; local e=$?; [ $e -lt 128 ] || echo "FAIL: ${*: -1} killed, exit $e"; }
export PAR_JOBS=${PAR_JOBS:-2}                          # forked workers per check (cad/par17.py)
mem() { until [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -ge 4 ]; do sleep 5; done; }
{ echo "=== flats"; for f in flats17 foldcheck17 bendcheck17 bom_v17 fasteners17 features17 makers17; do st $P $f.py; done; } > $LOG.a 2>&1 &
{ echo "=== run"; st $P run_tower17.py --fast; } > $LOG.r 2>&1 &
sleep 20; mem
{ echo "=== clearance"; V17_WIRES=poly st $P clearance_v17.py; st $P worst_gaps17.py; } > $LOG.b 2>&1 &
sleep 45; mem
{ echo "=== assembly"; V17_WIRES=poly st $P assembly_v17.py; } > $LOG.c 2>&1 &
wait; cat $LOG.r $LOG.a $LOG.b $LOG.c >> $LOG; echo ALLDONE >> $LOG; rm -f $LOG.r $LOG.a $LOG.b $LOG.c
$P run_summary.py $LOG | tee $LOG.summary
# 3D page (MB-46)
# every build is published, clean or not (Chris, 19 Dec: hours of fixes were invisible because only CLEAN builds were published); the verdict is in the log
{ echo "=== web3d"; $P export_web17.py && project model battery "$D/../versions/v17-option-d/web3d/pack3d.json"; } >> $LOG 2>&1; tail -1 $LOG
