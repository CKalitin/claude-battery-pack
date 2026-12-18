"""Where the charger relay would sit: front of the pack, under deck 2, lying on its side with its ear bolted to deck 1 (MB-45, 18 Dec).
Relay envelope = the helper's pose-search envelope from TE V23134 Rev 0217 p.3 (body 25.9 x 25.9 x 24.9 from the tab face, ear 1 mm plate
22 mm past the top, tab zone 20 mm). Pose: tabs toward -x (the rear, where the charger terminal is), ear down on deck 1; the pose search
found this free with today's wiring (x 78-88, y -6..24). Old relay parts and the wires that will be re-routed are hidden.
Run: xvfb-run -a ~/.venvs/cad/bin/python cad/render_relay_front.py"""
import os, sys
import numpy as np, pyvista as pv
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_tower17_plain as R

T = np.array([83.0, 9.0, 238.57])          # relay origin (tab-face centre); ear underside on deck-1 top 221.62
def world(a, b, c):                        # relay frame (a ear side, b, c tab axis) -> world: u = +z, v = +y, w = -x
    return T + np.array([-c, b, a])
def boxmesh(a, b, c):
    p0 = world(a[0], b[0], c[1]); p1 = world(a[1], b[1], c[0])
    lo, hi = np.minimum(p0, p1), np.maximum(p0, p1)
    return pv.Box(bounds=(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
NEW = {
    "relay_new_body": boxmesh((-12.95, 12.95), (-12.95, 12.95), (-24.9, 0.0)),
    "relay_new_ear": boxmesh((-16.95, -15.95), (-7.5, 7.5), (-46.9, -12.9)) + boxmesh((-15.95, -12.95), (-7.5, 7.5), (-24.9, -12.9)),
    "relay_new_tabs": boxmesh((-9.0, 9.0), (-9.0, 9.0), (0.0, 20.0)),
}
hole = world(-16.45, 0.0, -40.9)
NEW["relay_new_bolt"] = pv.Cylinder(center=(hole[0], hole[1], hole[2] - 2.0), direction=(0, 0, 1), radius=3.5, height=9.0)
print("ear bolt hole at", np.round(hole, 1), "relay body x", T[0], "to", T[0] + 24.9)

OLD = ("relay_", "plug_relay", "nut_relay", "screws_relay", "w_p1a", "w_p1b", "w_h3_relay", "w_h5", "tie_w_h3_relay")
HIDE = ("lid", "screws_lid", "pem_body_lid", "pem_lid_panel", "screws_panel", "feet", "diffuser", "body_half_B", "plate_front", "screws_front",
        "deck2", "inverter", "posts_d2", "screws_d2", "screws_inv", "bms_", "plug_j", "screws_bms", "ring_chassis_bms", "panel_", "ledboard", "plug_led",
        "ant_", "plug_cn", "plug_pp45", "w_a2", "w_p3", "w_p4", "w_h4", "w_h7", "tie_shelf")
NEWCOL = "#E0701A"
def mat(n):
    if n.startswith("relay_new"):
        return ("#C9CCD1", 0.4, 1) if n == "relay_new_bolt" else (NEWCOL, 0.4, 1)
    if n.startswith(("term_chg_tb",)):
        return ("#E0701A", 0.3, 1)
    if n.startswith(("bs2151",)):
        return ("#2A6FD0", 0.3, 1)
    if n.startswith(("deck1",)):
        return ("#8A8D92", 0.2, 1)
    return ("#5E6166", 0.15, 1) if n.startswith(("cell_", "body_half", "plate_", "g10", "module_end", "mylar")) else ("#7A7D82", 0.2, 1)
R.mat = mat
R.LABELS = [("relay_new_body", "Relay, new spot (tabs toward the charger)"), ("relay_new_bolt", "Ear bolt: M4 through deck 1"),
            ("term_chg_tb", "Charger + terminal (C10 starts here)"), ("bs2151_body", "Fuse block 2151 (C11 ends on its stud)"), ("contactor", "Main contactor GV14"),
            ("charger_npb360", "Charger NPB-360"), ("fan_8015", "Fan (rear)")]
M = R.load()
M = {n: m for n, m in M.items() if not n.startswith(OLD)}
M.update(NEW)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "versions", "v17-option-d", "renders", "relay")
os.makedirs(OUT, exist_ok=True)
HIDE = HIDE + ("w_", "tie_", "pe_ring", "ring_")
for fname, view, focal, dist, labels in (
        ("relay_front_top", (0.0001, 0.0001, 1.0), (-10, 0, 240), 520, ("relay_new_body", "relay_new_bolt", "term_chg_tb", "bs2151_body", "fan_8015", "charger_npb360", "contactor")),
        ("relay_front_side", (0.45, 1.0, 0.35), (60, 0, 238), 420, ("relay_new_body", "relay_new_bolt", "charger_npb360", "bs2151_body", "contactor"))):
    R.shot(fname + ".png", "Charger relay: proposed spot at the front, under deck 2", M, hide=HIDE, view=view, focal=focal, dist=dist,
           edges=False, labels=labels, badges=True, sub="Orange: relay. Hidden: lid, deck 2, inverter, BMS, wires.")
    im = Image.open(os.path.join(R.IMG, fname + ".png")).convert("RGB")
    im.resize((2400, round(2400 * im.size[1] / im.size[0])), Image.LANCZOS).save(os.path.join(OUT, fname + ".png"), optimize=True)
    print("wrote", os.path.join(OUT, fname + ".png"))
