#!/bin/bash
# review_pack.sh: layer renders + copper report + DRC for the layout reviewer, into route-work/review/
set -e
G=$(cd "$(dirname "$0")" && pwd)
O=$G/../route-work/review
mkdir -p "$O"
r() { "$G/render_pcb.sh" "$O/$1.png" "$2" 2400; }
r top-assembly   F.Fab,F.Silkscreen,F.CrtYd,Edge.Cuts
r F-Cu           F.Cu,Edge.Cuts
r In1-Cu-GND     In1.Cu,Edge.Cuts
r In2-Cu-BATT    In2.Cu,Edge.Cuts
r B-Cu           B.Cu,Edge.Cuts
r F-silk-mask    F.Silkscreen,F.Mask,Edge.Cuts
r B-silk-mask    B.Silkscreen,B.Mask,Edge.Cuts
python3 "$G/copper_report.py" "$O"
cp "$G/../route-work/drc.json" "$O/" 2>/dev/null || true
ls "$O"
