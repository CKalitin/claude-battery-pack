#!/bin/bash
# LED board gates, run on the saved board: DRC all severities + parity (only the J1 silk note allowed), sync, no via in SMD pad, edge rules.
set -eo pipefail; cd "$(dirname "$0")"
kicad-cli pcb drc --severity-all --schematic-parity --format json -o /tmp/led.json led.kicad_pcb | grep Found
python3 - <<'P'
import json, sys
d = json.load(open("/tmp/led.json")); bad = [v for v in d["violations"] if not (v["type"] == "lib_footprint_mismatch" and "J1" in v["items"][0]["description"])]
print("violations beyond the J1 note:", len(bad), "unconnected", len(d["unconnected_items"]), "parity", len(d.get("schematic_parity", []))); sys.exit(bool(bad or d["unconnected_items"] or d.get("schematic_parity")))
P
/usr/bin/python3 led_sync.py 2>/dev/null
/usr/bin/python3 - <<'P' 2>/dev/null
import pcbnew, sys, math
b = pcbnew.LoadBoard("led.kicad_pcb"); P = [p for f in b.GetFootprints() for p in f.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD]; n = 0
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        c = t.GetPosition(); r = t.GetWidth(pcbnew.F_Cu) // 2
        for p in P:
            bb = p.GetBoundingBox(); dx = max(bb.GetLeft() - c.x, c.x - bb.GetRight(), 0); dy = max(bb.GetTop() - c.y, c.y - bb.GetBottom(), 0); n += dx * dx + dy * dy < r * r
E = [d for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
def ds(p, s, e):
    dx, dy = e.x - s.x, e.y - s.y; l = dx * dx + dy * dy; k = 0 if l == 0 else max(0, min(1, ((p.x - s.x) * dx + (p.y - s.y) * dy) / l)); return math.hypot(p.x - s.x - k * dx, p.y - s.y - k * dy) / 1e6
low = []
for t in b.GetTracks():
    w = (t.GetWidth(pcbnew.F_Cu) if t.GetClass() == "PCB_VIA" else t.GetWidth()) / 2e6; power = t.GetNetname() in ("+5V", "GND", "/GND_IN")
    for p in (t.GetStart(), t.GetEnd()):
        d = min(ds(p, e.GetStart(), e.GetEnd()) for e in E) - w; z = 350.9 - p.y / 1e6; notch = z < 47.5 or 176 < z < 199
        if d < (0.99 if power else 0.49) - (0.3 if notch and power else 0.0): low.append((t.GetNetname(), round(d, 2), round(p.x / 1e6 - 130, 1), round(z, 1)))
print("vias in SMD pads", n, "copper under the edge rule", len(low), low[:5]); sys.exit(bool(n or low))
P
echo "LED gates OK"
