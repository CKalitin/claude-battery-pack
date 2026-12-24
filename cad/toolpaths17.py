"""Leads against the bay's tool paths and fuse lift-outs, from the lead centrelines (harness17_paths.json) and the fastener STLs. Seconds.
Independent of assembly_v17.py, whose solid booleans missed w_p2 over the - rail screw (24 Dec: overlap volume read 0). Usage: toolpaths17.py"""
import json, os, sys
import numpy as np, pyvista as pv
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
import wire_router as wr
P = json.load(open("harness17_paths.json")); GAP = 0.3
b = lambda n: pv.read(f"out_tower17/stl/{n}.stl").bounds
mid = lambda n: ((b(n)[0] + b(n)[1]) / 2, (b(n)[2] + b(n)[3]) / 2, b(n)[5])
# leads that may be there: fitted under that nut, or fitted after it (assembly_v17.py step 14), or lifted off with the lid (coax)
LATER = ("w_h1", "w_h2", "w_h3", "w_h4", "w_h5", "w_h7_coax", "w_a", "w_ring")
TOOLS = [("18 mm socket", "nut_nodeB", 9.0), ("driver", "screw_nodeC", 4.3), ("18 mm socket", "nut_2151_inv", 9.0), ("18 mm socket", "nut_2151_chg", 9.0)]
FUSES = [("50 A inverter fuse", "bs2151_fuse_0_body", ("w_p3", "w_p3b", "w_h2_load_a", "w_ring_load", "w_h7_coax", "w_a")), ("30 A charger fuse", "bs2151_fuse_1_body", ("w_p1b", "w_h7_coax", "w_a"))]
bad = 0
for tool, part, R in TOOLS:
    x, y, z = mid(part); worst = (99.0, "")
    for n, v in P.items():
        if n.startswith(LATER) or (part == "screw_nodeC" and n in ("w_p1b", "w_p2", "w_p3", "w_p3b", "w_p4", "w_p4b")): continue      # that screw goes in first (step 12), its own lead still loose at the far end
        q = wr.resample(v["pts"], 0.5); m = q[:, 2] + v["r"] > z - 5.0 if tool != "driver" else q[:, 2] + v["r"] > z
        if m.any(): worst = min(worst, (float((np.hypot(q[m, 0] - x, q[m, 1] - y) - R - v["r"]).min()), n))
    ok = worst[0] >= GAP; bad += not ok; print(f"{tool} on {part}: nearest lead {worst[1]} {worst[0]:.1f} mm" + ("" if ok else "  BLOCKED"))
for name, part, own in FUSES:
    x0, x1, y0, y1, _, z = b(part); worst = (99.0, "")
    for n, v in P.items():
        if n in own or n.startswith(tuple(o for o in own if o in ("w_a", "w_h7_coax"))): continue
        q = wr.resample(v["pts"], 0.5); m = q[:, 2] + v["r"] > z
        if not m.any(): continue
        dx = np.maximum(x0 - q[m, 0], q[m, 0] - x1); dy = np.maximum(y0 - q[m, 1], q[m, 1] - y1)
        worst = min(worst, (float((np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - v["r"]).min()), n))
    ok = worst[0] >= GAP; bad += not ok; print(f"{name} lift-out: nearest lead {worst[1]} {worst[0]:.1f} mm" + ("" if ok else "  BLOCKED"))
print("tool paths and fuse lift-outs:", "PASS" if not bad else f"FAIL ({bad})"); sys.exit(1 if bad else 0)
