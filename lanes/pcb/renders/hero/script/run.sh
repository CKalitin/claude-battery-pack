#!/bin/bash
# PCB-16 hero renders. Board files in the repo are not modified: prep.py writes
# recoloured copies with stand-in 3D models to work/, KiCad renders them on a
# transparent background, compose.py puts them on a light studio backdrop.
set -e
H=$(cd "$(dirname "$0")" && pwd)
OUT=${OUT:-$H/out}; mkdir -p "$OUT" "$H/work/raw"
export TMPDIR=${TMPDIR:-/home/claude/pcb-work/tmp}; mkdir -p "$TMPDIR"
export HEAVY_TMPDIR=$TMPDIR
python3 "$H/prep.py"
# Private KiCad config (v3). KiCad 10 reads these flags from the nested "render" object; v2 wrote
# them at the top level, where KiCad ignored them, so v2 actually rendered with post-processing ON
# and the floor OFF (that is why the floor shadow vanished). The J206 sawtooth was fixed by the
# solder-filled pins in prep.py, not by turning post-processing off: checked at full res 2026-12-04
# with post-processing on. KiCad only draws the soft floor shadow in its post-processing pass, so
# both stay on: floor + shadows + reflections + refractions + AA + procedural textures + post.
mk() { CFGD=$H/work/cfg-$1; rm -rf "$CFGD"; mkdir -p "$CFGD"; cp -r ~/.config/kicad/10.0 "$CFGD/"
python3 - "$CFGD/10.0/3d_viewer.json" "$2" <<'PY2'
import json, sys
p = sys.argv[1]; d = json.load(open(p))
for k in [k for k in d if k.startswith('raytrace_')]: d.pop(k)       # v2 leftovers, ignored by KiCad
d['render'].update(raytrace_backfloor=True, raytrace_shadows=True, raytrace_reflections=True,
                   raytrace_refractions=True, raytrace_anti_aliasing=True,
                   raytrace_procedural_textures=True, raytrace_post_processing=(sys.argv[2] == 'on'))
json.dump(d, open(p, 'w'), indent=2)
PY2
}
mk render on
R="kicad-cli pcb render -w 3600 -h 2250 --quality user --perspective --use-board-stackup-colors --background transparent"
r() { name=$1; board=$2; fill=$3; shift 3
      wait_mem
      KICAD_CONFIG_HOME=$H/work/cfg-render $R "$@" -o "$H/work/raw/$name.png" "$H/work/$board" >/dev/null 2>&1
      python3 "$H/compose.py" "$H/work/raw/$name.png" "$OUT/$name.jpg" "$fill"; }
# ops: run kicad-cli directly, one at a time, only while >= 4 GB is available
wait_mem() { while [ "$(free -g | awk '/Mem:/{print $7}')" -lt 4 ]; do echo "waiting for memory"; sleep 20; done; }
r bms_hero   bms.kicad_pcb  0.84 --rotate '-42,0,-28' --zoom 1.0
r bms_top    bms.kicad_pcb  0.88 --side top
r led_hero   led.kicad_pcb  0.80 --rotate '-40,0,-28' --zoom 0.8
r led_back   led.kicad_pcb  0.80 --rotate '-40,180,28' --zoom 0.8
r led_top    led.kicad_pcb  0.88 --side top
r flex_hero  flex.kicad_pcb 0.86 --rotate '-50,0,-18' --zoom 1.0
r flex_top   flex.kicad_pcb 0.88 --side top
python3 "$H/group.py" "$H" "$OUT/group_top.jpg"
