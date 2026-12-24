# routes adopted, short leads that touch them rerouted, then the fast checks (seconds each)
cd /home/claude/agents/main-battery/cad; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; P="$HOME/.venvs/cad/bin/python -W ignore"; S=/tmp/claude-1001/s/865490562701/scratchpad
cp -n harness17_paths.json $S/paths_before_swap.json; cp $S/arcs_E3.json harness17_arcs.json
$P $S/parts2.py > $S/parts2.txt 2>&1; grep -c valid $S/parts2.txt
for k in "" _k _cu; do $P $S/sdf.py "$k" & done; wait
ROUTE_ONLY=${1:-w_p1a,w_a1_ac_in,w_p1b,w_p2,w_p3,w_p3b,w_p4b,w_h2_load_a,w_pe_bf,w_a3_pe_ch,w_h2b_chassis,w_h2_gnd,w_h2_bplus_a,w_pe_la,w_pe_lb,w_h3_relay_85,w_h5_acsense_a} SDF_CACHE=1 $P wire_router.py 3 > $S/wr.txt 2>&1; grep -E "Error|clearance" $S/wr.txt | tail -20 | cut -c1-200; echo router $SECONDS
$P $S/wpairs.py 2>&1 | grep -v "ends moved"; $P toolpaths17.py; echo $SECONDS
