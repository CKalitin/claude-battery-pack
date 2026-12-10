#!/bin/bash
# LED REV C hero renders (the ordered board, 617 px). Same pipeline as run.sh, LED only, source led/revc.
set -e
H=$(cd "$(dirname "$0")" && pwd)
OUT=${OUT:-$H/out}; mkdir -p "$OUT" "$H/work/raw"
export TMPDIR=${TMPDIR:-/home/claude/pcb-work/tmp}; mkdir -p "$TMPDIR"
python3 - "$H" <<'PY'
import sys, os; sys.path.insert(0, sys.argv[1]); import prep
s = open(os.path.join(prep.REPO, 'led/revc/led.kicad_pcb')).read()
s, n = prep.fix_models(s); s, npl = prep.add_plugs(s, 'led'); s = prep.recolour_rigid(s)
# REV C's board file has no (stackup) block, so KiCad renders default green: add a render-only
# 4-layer 1.6 mm stack-up with the ordered colours (black mask, white silk, ENIG; fab-notes.md).
ST = """		(stackup
			(layer "F.SilkS" (type "Top Silk Screen") (color "#F7F7F7FF"))
			(layer "F.Paste" (type "Top Solder Paste"))
			(layer "F.Mask" (type "Top Solder Mask") (color "#0B0B0CF2") (thickness 0.01))
			(layer "F.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 1" (type "prepreg") (thickness 0.2) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
			(layer "In1.Cu" (type "copper") (thickness 0.0175))
			(layer "dielectric 2" (type "core") (thickness 1.065) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
			(layer "In2.Cu" (type "copper") (thickness 0.0175))
			(layer "dielectric 3" (type "prepreg") (thickness 0.2) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
			(layer "B.Cu" (type "copper") (thickness 0.035))
			(layer "B.Mask" (type "Bottom Solder Mask") (color "#0B0B0CF2") (thickness 0.01))
			(layer "B.Paste" (type "Bottom Solder Paste"))
			(layer "B.SilkS" (type "Bottom Silk Screen") (color "#F7F7F7FF"))
			(copper_finish "ENIG")
			(dielectric_constraints no)
		)
"""
assert '(stackup' not in s and s.count('\t(setup\n') == 1
s = s.replace('\t(setup\n', '\t(setup\n' + ST, 1)
open(os.path.join(prep.WORK, 'led.kicad_pcb'), 'w').write(s); print('led revc models', n, 'plugs', npl)
PY
eval "$(sed -n '/^mk() {/,/^}/p' "$H/run.sh")"
mk render on
R="kicad-cli pcb render -w 3600 -h 2250 --quality user --perspective --use-board-stackup-colors --background transparent"
r() { name=$1; board=$2; fill=$3; shift 3
      KICAD_CONFIG_HOME=$H/work/cfg-render $R "$@" -o "$H/work/raw/$name.png" "$H/work/$board" >/dev/null 2>&1
      python3 "$H/compose.py" "$H/work/raw/$name.png" "$OUT/$name.jpg" "$fill"; }
r led_hero   led.kicad_pcb  0.80 --rotate '-40,0,-28' --zoom 0.8
r led_back   led.kicad_pcb  0.80 --rotate '-40,180,28' --zoom 0.8
r led_top    led.kicad_pcb  0.88 --side top
echo done
