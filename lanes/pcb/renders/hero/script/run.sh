#!/bin/bash
# PCB-16 hero renders. Board files in the repo are not modified: prep.py writes
# recoloured copies with stand-in 3D models to work/, KiCad renders them on a
# transparent background, compose.py puts them on a light studio backdrop.
set -e
H=$(cd "$(dirname "$0")" && pwd)
OUT=${OUT:-$H/out}; mkdir -p "$OUT" "$H/work/raw"
export TMPDIR=${TMPDIR:-/home/claude/pcb-work/tmp}; mkdir -p "$TMPDIR"
python3 "$H/prep.py"
R="kicad-cli pcb render -w 3600 -h 2250 --quality high --floor --perspective --use-board-stackup-colors --background transparent"
r() { name=$1; board=$2; fill=$3; shift 3
      $R "$@" -o "$H/work/raw/$name.png" "$H/work/$board" >/dev/null
      python3 "$H/compose.py" "$H/work/raw/$name.png" "$OUT/$name.jpg" "$fill"; }
r bms_hero   bms.kicad_pcb  0.84 --rotate '-42,0,-28' --zoom 1.0
r bms_top    bms.kicad_pcb  0.88 --side top
r led_hero   led.kicad_pcb  0.80 --rotate '-40,0,-28' --zoom 0.8
r led_back   led.kicad_pcb  0.80 --rotate '-40,180,28' --zoom 0.8
r led_top    led.kicad_pcb  0.88 --side top
r flex_hero  flex.kicad_pcb 0.86 --rotate '-50,0,-18' --zoom 1.0
r flex_top   flex.kicad_pcb 0.88 --side top
python3 "$H/group.py" "$H" "$OUT/group_top.jpg"
