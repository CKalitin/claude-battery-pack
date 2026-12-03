#!/bin/bash
# Flex gates: regenerate, DRC with every severity (mask bridges included), zero violations and zero open. Run after the LAST edit.
set -eo pipefail; cd "$(dirname "$0")"; for g in flex coupon; do [ -f ${g}_gen.py ] || continue; python3 ${g}_gen.py 2>/dev/null | tail -1
kicad-cli pcb drc --severity-all --exit-code-violations -o /tmp/$g-drc.rpt $g.kicad_pcb | tail -3 || { echo "$g: GATE FAILED"; exit 1; }; done
python3 - <<'P' 2>/dev/null
import pcbnew
b = pcbnew.LoadBoard("flex.kicad_pcb")
bad = [t for t in b.GetTracks() if (t.GetClass() == "PCB_VIA" or t.GetLayer() == pcbnew.B_Cu) and t.GetPosition().x / 1e6 - 340 < -135]
print("vias or B.Cu in the tail:", len(bad)); assert not bad
P
python3 dfm_gates.py flex.kicad_pcb 2>/dev/null || { echo "flex: DFM GATE FAILED"; exit 1; }   # DFM review 2026-12-03; prove with: python3 dfm_gates.py --plant 1..8
echo "flex gates OK"
