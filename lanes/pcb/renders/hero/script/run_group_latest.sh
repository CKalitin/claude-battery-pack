#!/bin/bash
# Group shot of the latest boards (Chris, PCB-16, 14 Dec): BMS rev C1 (bms/hw), LED rev C (led/revc),
# flex (flex/). prep.py writes BMS and flex (and the old LED rev B), then the LED rev C prep from
# run_led_revc.sh overwrites work/led.kicad_pcb. Renders all three top views fresh, then group.py.
set -e
H=$(cd "$(dirname "$0")" && pwd)
OUT=${OUT:-$H/out}; mkdir -p "$OUT" "$H/work/raw"
export TMPDIR=${TMPDIR:-/home/claude/pcb-work/tmp}; mkdir -p "$TMPDIR"
python3 "$H/prep.py"
sed -n "/^python3 - \"\$H\" <<'PY'/,/^PY\$/p" "$H/run_led_revc.sh" > "$TMPDIR/ledrevc_prep.sh"
H=$H bash -c "H='$H'; . '$TMPDIR/ledrevc_prep.sh'"
eval "$(sed -n '/^mk() {/,/^}/p' "$H/run.sh")"
mk render on
R="kicad-cli pcb render -w 3600 -h 2250 --quality user --perspective --use-board-stackup-colors --background transparent"
r() { name=$1; board=$2; fill=$3; shift 3
      KICAD_CONFIG_HOME=$H/work/cfg-render $R "$@" -o "$H/work/raw/$name.png" "$H/work/$board" >/dev/null 2>&1
      python3 "$H/compose.py" "$H/work/raw/$name.png" "$OUT/$name.jpg" "$fill"; }
r bms_top    bms.kicad_pcb  0.88 --side top
r led_top    led.kicad_pcb  0.88 --side top
r flex_top   flex.kicad_pcb 0.88 --side top
python3 "$H/group.py" "$H" "$OUT/group_latest.jpg"
echo done
