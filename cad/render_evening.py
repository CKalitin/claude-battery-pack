"""Three pictures of the one-evening order: the wired unit in layers, landed on the cells, the inner pack into the shell. xvfb-run -a python cad/render_evening.py"""
import os, sys, shutil
import render_tower17_plain as R
from assembly_evening_groups import MODULE, D1, BAY, F2151, D2, RELAY, LEADS, IN_SHELL
OUT = os.path.join(R.D, "..", "docs", "build-plan", "one-night", "evening", "fig")
M = R.load(); G = lambda pre: [n for n in M if n.startswith(pre)]
SHELL = ("body_half", "side_pads", "pem_body_lid", "pem_bond_clinch")
def scene(groups):
    seen, out = set(), {}
    for pre, dz in groups:
        for n in G(pre):
            if n in seen: continue
            seen.add(n); out[n] = M[n].translate((0, 0, dz), inplace=False) if dz else M[n]
    return out
def go(name, meshes, labels, **k):
    old = R.LABELS; R.LABELS = labels
    R.shot(name + ".png", "", meshes, labels=True, **k); R.LABELS = old
    src = next(p for p in (os.path.join(R.JPG, name + ".jpg"), os.path.join(R.IMG, name + ".jpg"), os.path.join(R.IMG, name + ".png")) if os.path.exists(p))
    shutil.move(src, os.path.join(OUT, name + os.path.splitext(src)[1])); print(name, len(meshes), "parts")
W = LEADS
want = sys.argv[1:] or ["1", "2", "3"]
if "1" in want:
    go("evening_1_unit_layers", scene([(D1, 0), (BAY + F2151, 110), (D2 + RELAY, 230)]),
       [("inverter_nts400p", "Inverter"), ("bms_pcb", "Control board"), ("deck2", "Deck 2"), ("contactor", "Contactor"), ("sb175_housing", "SB175 DC outlet"), ("shunt_bar", "Shunt"),
        ("g10_bay", "Power bay plate"), ("charger_npb360", "Charger"), ("deck1", "Deck 1"), ("fan_8015", "Fan"), ("relay_body", "Charger relay")],
       focal=(-5, 0, 385), dist=1350, size=(1700, 1700))
if "2" in want:
    go("evening_2_unit_onto_cells", scene([(MODULE, 0), (D1 + BAY + F2151 + D2 + RELAY + W, 130)]),
       [("inverter_nts400p", "Inverter"), ("contactor", "Contactor"), ("sb175_housing", "SB175 DC outlet"), ("charger_npb360", "Charger"), ("deck1", "Deck 1"), ("cell_4", "Cells, clamped, bars on and covered"),
        ("bolt_nodeA", "Bolt that guides it"), ("module_endplates", "End plate")],
       focal=(-5, 0, 235), dist=1450, size=(1700, 1900))
if "3" in want:
    go("evening_3_into_shell", {k: v for k, v in scene([(MODULE + D1 + BAY + F2151 + D2 + RELAY + W + IN_SHELL, 330), (SHELL, 0)]).items() if not k.startswith("bs5191_fuse")},
       [("inverter_nts400p", "Inverter"), ("contactor", "Contactor"), ("bs5191_body", "Main fuse block, no fuse in it yet"), ("cell_4", "Cells"), ("body_half", "Shell, both ends open"), ("deck1", "Deck 1")],
       focal=(-5, 0, 370), dist=1900, size=(1700, 2100))
