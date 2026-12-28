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
BARE = ("bus_", "bolt_nodeA", "bolt_5191", "screws_term", "screws_tap", "flex_ccs")
if "2" in want:
    go("evening_2_cells_into_shell", {k: v for k, v in scene([(MODULE, 330), (SHELL, 0)]).items() if not k.startswith(BARE)},
       [("cell_4", "Eight cells, clamped, no bars on them"), ("body_half", "Shell, both ends open"), ("module_endplates", "End plate"), ("rods", "Clamp rod"), ("so_deck1", "Post for deck 1")],
       focal=(-5, 0, 310), dist=1750, size=(1700, 1900))
if "3" in want:
    U = [n for n in scene([(D1 + BAY + F2151 + D2 + RELAY + W, 0)]) if not n.startswith("screws_fan")]
    sc = {k: v for k, v in scene([(MODULE + SHELL, 0)]).items() if not k.startswith("pem_")}; sc.update({n: M[n].translate((0, 0, 215), inplace=False) for n in U})
    go("evening_3_unit_into_shell", sc,
       [("inverter_nts400p", "Inverter"), ("contactor", "Contactor"), ("sb175_housing", "SB175 DC outlet"), ("deck1", "Deck 1"), ("charger_npb360", "Charger"), ("bus_pack_pos", "Pack + bar"), ("bus_pack_neg", "Pack - bar"), ("body_half", "Shell, near wall not shown"), ("cell_4", "Cells")],
       focal=(-5, 0, 290), dist=1700, size=(1700, 2000), clip=((0, -1, 0), (0, -70, 0), ("body_half", "side_pads", "pem_body_lid", "pem_bond_clinch")))
