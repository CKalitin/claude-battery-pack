#!/bin/bash
# LED board gates on the saved board. DRC all severities + parity (only the J1 silk note allowed), sync, no via in SMD pads, and every piece of copper against the outline.
set -eo pipefail; cd "$(dirname "$0")"; F="${1:-led.kicad_pcb}"; J=$(mktemp)
kicad-cli pcb drc --severity-all --schematic-parity --format json -o "$J" "$F" | grep Found
python3 - "$J" <<'P'
import json, sys
d = json.load(open(sys.argv[1])); bad = [v for v in d["violations"] if not (v["type"] == "lib_footprint_mismatch" and "J1" in v["items"][0]["description"])]
print("violations beyond the J1 note:", len(bad), "unconnected", len(d["unconnected_items"]), "parity", len(d.get("schematic_parity", []))); sys.exit(bool(bad or d["unconnected_items"] or d.get("schematic_parity")))
P
[ "$F" = led.kicad_pcb ] && /usr/bin/python3 led_sync.py 2>/dev/null
/usr/bin/python3 led_edge.py "$F" 2>/dev/null
/usr/bin/python3 led_rods.py "$F" 2>/dev/null
rm -f "$J"; echo "LED gates OK"
