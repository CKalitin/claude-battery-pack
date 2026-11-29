#!/bin/bash
# render_pcb.sh OUT.png [layers]  -- top view of bms.kicad_pcb as PNG
L=${2:-F.Cu,F.Fab,F.CrtYd,Edge.Cuts}
D=$(mktemp -d)
kicad-cli pcb export svg --layers $L --mode-single --fit-page-to-board --exclude-drawing-sheet -o $D/x.svg "$(dirname $0)/../bms.kicad_pcb" >/dev/null 2>&1
rsvg-convert -w ${3:-1800} -b white $D/x.svg -o "$1"
rm -rf $D
