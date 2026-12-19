"""MB-45 B (Chris 2026-12-18): charger relay TE V23134-B1052-C642 standing upright in the +y rear corner, tabs up, bracket ear bolted to the +y wall;
charger slid 4 mm forward (CHG_X0 -122). Renders straight from the v17 model (run run_tower17.py first).
Run: xvfb-run -a ~/.venvs/cad/bin/python cad/render_relay_b.py"""
import os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_tower17_plain as R

base = R.mat
def mat(n):
    if n.startswith("relay_body"):
        return ("#E0701A", 0.4, 1)                       # the subject
    return base(n)
R.mat = mat
R.LABELS = [("relay_body", "Charger relay, upright, tabs up"), ("relay_bracket", "Relay ear on the side wall"), ("screws_relay", "M4 through the wall, nut inside"),
            ("charger_npb360", "Charger (slid 4 mm forward)"), ("term_chg_tb", "Charger + terminal"), ("w_p1a", "C10: charger + to relay pin 30"),
            ("w_p1b", "C11: relay pin 87 to the 30 A fuse"), ("w_h5", "Charger-sense wire to the BMS"), ("w_h3_relay_85", "Relay coil wires to the BMS"),
            ("fan_8015", "Fan (rear wall)"), ("deck2", "Deck 2")]
M = R.load()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "versions", "v17-option-d", "renders", "relay")
os.makedirs(OUT, exist_ok=True)
HIDE = ("lid", "screws_lid", "pem_lid_panel", "screws_panel", "panel_", "inverter", "screws_inv", "bms_", "plug_j", "screws_bms", "ring_chassis_bms",
        "ant_", "plug_cn", "plug_pp45", "w_a2", "w_h4", "w_h7", "w_h1", "w_h2", "w_h3_coil", "w_h3_cn301", "tie_w_h3_coil", "tie_w_h3_cn301")
for fname, view, focal, dist, hide, labels in (
        ("relay_b_side", (-0.35, 1.0, 0.55), (-128, 55, 262), 330, HIDE + ("body_half_B", "pem_body_lid", "pe_nut_BR", "pe_ring_BR", "w_pe_brl_BR", "plate_front", "feet"),
         ("relay_body", "relay_bracket", "charger_npb360", "term_chg_tb", "w_p1a", "w_p1b", "w_h5", "w_h3_relay_85", "fan_8015")),
        ("relay_b_top", (0.0001, 0.0001, 1.0), (-118, 40, 270), 300, HIDE + ("deck2", "posts_d2", "screws_d2"),
         ("relay_body", "screws_relay", "charger_npb360", "term_chg_tb", "w_p1a", "w_p1b", "w_h5", "fan_8015"))):
    R.shot(fname + ".png", "Charger relay (option B): upright beside the charger", M, hide=hide, view=view, focal=focal, dist=dist,
           edges=False, labels=labels, badges=True, sub="Orange: relay. Hidden: lid, inverter, BMS" + (", +y wall." if "side" in fname else ", deck 2."))
    im = Image.open(os.path.join(R.IMG, fname + ".png")).convert("RGB")
    im.resize((2400, round(2400 * im.size[1] / im.size[0])), Image.LANCZOS).save(os.path.join(OUT, fname + ".png"), optimize=True)
    print("wrote", os.path.join(OUT, fname + ".png"))
