"""Harness renders for PCB-33: one fast render per quoted cable assembly (pcb rev W), that cable in a bright colour, the
rest of the pack in grey, the parts that block the view hidden, both ends labelled with what they land on.
Reads cad/out_tower17/stl (model d96ec21c, 17 Dec). Uses shot() from render_tower17_plain.py (depth-checked anchors: a label
is skipped when its part is not visible; numbered markers with the key in a band below the render; 10.5 pt at 5.2 in).
Run: xvfb-run -a ~/.venvs/cad/bin/python cad/render_harness17.py [C02 C03 ...]
Writes versions/v17-option-d/renders/harness/Cxx_*.png (2400 px wide)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_tower17_plain as R
from PIL import Image

OUTD = os.path.join(R.D, "..", "versions", "v17-option-d", "renders", "harness"); os.makedirs(OUTD, exist_ok=True)
SHELL = ("lid", "screws_lid", "pem_body_lid", "pem_lid_panel", "screws_panel", "feet", "diffuser")
WALLA, WALLB, FRONTP, REARP = ("body_half_A",), ("body_half_B",), ("plate_front", "screws_front"), ("plate_rear",)

# cid: (file, title, colour name, colour, parts of the cable (mesh-name prefixes), labels [(mesh prefix, text)], hide, view, focal, dist)
CABLES = {
 "C02": ("C02_power_taps", "C02 power taps: three 18 AWG leads from BMS J3 to M8 rings on B+, LOAD+ and pack negative",
         "Orange", "#FF7A1A", ("w_h2_bplus", "w_h2_load", "w_h2_gnd", "w_ring_bplus", "w_ring_load", "w_ring_gnd",
                               "ring_pos_bplus", "ring_pos_load", "ring_neg_gnd", "plug_j3"),
         [("plug_j3", "BMS J3 (Mini-Fit 2x3)"), ("w_ring_bplus", "B+ ring: Z-strap top nut, 5191 M8 stud"),
          ("w_ring_load", "LOAD+ ring: 2151 inverter stud (M8)"), ("w_ring_gnd", "GND ring: pack negative nut (node A)")],
         SHELL + WALLA + FRONTP + ("panel_",), (0.25, -0.75, 1.0), (-5, -15, 290), 400),
 "C03": ("C03_imd_chassis", "C03 IMD chassis reference: one 22 AWG green/yellow lead from BMS hole H201 to the rear-plate bond nut",
         "Green", "#39E05A", ("w_h2b_chassis", "w_ring_chassis_bms", "ring_chassis_bms", "pe_ring_RA1", "w_pe_brl_RA1"),
         [("ring_chassis_bms", "BMS H201 (M3 ring)"), ("pe_ring_RA1", "Rear plate -y bond nut (M3 ring)")],
         SHELL + WALLA + FRONTP, (0.9, -0.55, 0.75), (-135, -40, 315), 260),
 "C04": ("C04_gv14_coil", "C04 GV14 coil adapter: BMS J4 to the contactor's own coil leads, joined by solder sleeves",
         "Magenta", "#FF3DD8", ("w_h3_coil", "plug_j4", "tie_w_h3_coil"),
         [("plug_j4", "BMS J4 (Mini-Fit 2x1)"), ("contactor", "GV141BAX coil leads (X1, X2)")],
         SHELL + WALLA + FRONTP + ("panel_",), (0.15, -0.85, 0.9), (75, -50, 295), 420),
 "C06": ("C06_inverter_remote", "C06 inverter remote: two 22 AWG leads from BMS J7 to the inverter's CN301 remote input",
         "Cyan", "#22D8FF", ("w_h3_cn301", "plug_j7", "plug_cn301", "tie_w_h3_cn301"),
         [("plug_j7", "BMS J7 (Mini-Fit 2x1)"), ("plug_cn301", "NTS-400P CN301 (JST XHP-2)")],
         SHELL + WALLB + REARP, (0.25, 0.9, 0.85), (-75, 55, 310), 300),
 "C07": ("C07_lid_button", "C07 lid button: BMS J8 to the wake button in the lid (vendor solders and boots the button)",
         "Orange", "#FF7A1A", ("w_h4_btn", "plug_j8", "tie_w_h4_btn"),
         [("plug_j8", "BMS J8 (Mini-Fit 2x1)"), ("panel_pushbutton", "Lid wake button (PV1F240SS)")],
         SHELL + WALLA + REARP, (0.45, -0.95, 0.75), (-115, -25, 315), 330),
 "C08": ("C08_led_link", "C08 LED link: BMS J5 to the front LED board's J1 (5 V, data, two grounds)",
         "Cyan", "#22D8FF", ("w_h4_led", "plug_j5", "plug_led", "tie_w_h4_led"),
         [("plug_j5", "BMS J5 (Mini-Fit 2x2)"), ("plug_led", "LED board J1 (Mini-Fit 2x2)")],
         SHELL + WALLA + ("panel_",), (-0.55, -0.9, 0.8), (130, -55, 315), 300),
 "C09": ("C09_inverter_fan", "C09 inverter fan: the 80 mm fan's own leads, crimped into a plug for the inverter's CN100",
         "Magenta", "#FF3DD8", ("w_h6_fan", "plug_cn100"),
         [("plug_cn100", "NTS-400P CN100 (JST XHP-3)"), ("fan_8015", "80 mm fan (CFM-8015, own leads)")],
         SHELL + WALLB + ("bms_", "plug_j", "screws_bms", "ring_chassis_bms", "w_h3", "w_h5", "tie_w_h3", "relay_", "plug_relay"),
         (0.3, 0.9, 0.9), (-120, 30, 295), 300),
 "C15": ("C15_mains_in", "C15 mains in: lid IEC C14 inlet to a right-angle C13 plugged into the charger's inlet",
         "Orange", "#FF7A1A", ("w_a1_ac_in", "plug_c13", "tie_w_a1_ac_in"),
         [("panel_inlet", "Lid IEC C14 inlet (6100-3)"), ("plug_c13", "C13 into NPB-360 AC inlet")],
         SHELL + WALLB + FRONTP + ("ledboard",), (1.0, 0.35, 0.3), (115, 35, 280), 380),
 "C16": ("C16_mains_out", "C16 mains out: inverter CN500 L and N to a WAGO pair, then 65 mm solid tails to the outlet; FG to the outlet ground",
         "Cyan", "#22D8FF", ("w_a2_ac_out", "panel_wago", "plug_cn500"),
         [("plug_cn500", "NTS-400P CN500 (JST VHR-6N)"), ("panel_wago_a", "WAGO 221-412 (L)"), ("panel_wago_b", "WAGO 221-412 (N)"),
          ("panel_outlet", "Lid NEMA 5-15R outlet (739W)")],
         SHELL + WALLB + FRONTP + ("ledboard",), (0.55, 1.0, 0.6), (125, 55, 300), 300),
 "C17_front": ("C17a_pe_bonds_front", "C17 PE bonds, front: inlet, outlet, charger and lid earths meet at one splice ring on the front-plate stud",
         "Green", "#39E05A", ("w_a3_", "w_a1_pe", "w_pe_bf", "w_pe_brl_BF", "w_pe_brl_F2", "w_pe_barrel", "pe_ring_F", "pe_ring_BF"),
         [("pe_ring_F1", "PE splice ring, front-plate M4 stud"), ("w_a3_pe_lid", "Lead to the lid M3 stud"), ("panel_inlet", "Inlet PE lug (6100-3)"),
          ("panel_outlet", "Outlet ground (739W)"), ("pe_ring_BF", "Body B front wall nut (M3 ring)"), ("w_a1_pe", "Charger PE, from the C15 bundle")],
         SHELL + FRONTP + WALLA + ("ledboard",), (1.0, -0.25, 0.75), (158, 20, 310), 330),
 "C17_rear": ("C17b_pe_bonds_rear", "C17 PE bonds, rear: each body half's rear wall bonds to the rear plate (same cable sheet as the front leads)",
         "Green", "#39E05A", ("w_pe_la", "w_pe_lb", "w_pe_brl_AR", "w_pe_brl_BR", "w_pe_brl_RA2", "w_pe_brl_RB", "pe_ring_AR", "pe_ring_BR",
                              "pe_ring_RA2", "pe_ring_RB"),
         [("pe_ring_AR", "Body A rear wall nut (M3 ring)"), ("pe_ring_RA2", "Rear plate -y nut (M3 ring)"),
          ("pe_ring_BR", "Body B rear wall nut (M3 ring)"), ("pe_ring_RB", "Rear plate +y nut (M3 ring)")],
         SHELL, (0.9, 0.0, 1.0), (-140, 0, 300), 420),
}
NOT_C17 = ("pe_ring_RA1", "w_pe_brl_RA1")          # first ring on the rear -y nut is C03's

def run(cid):
    fname, title, cname, col, parts, labels, hide, view, focal, dist = CABLES[cid]
    def mine(n):
        return n.startswith(parts) and not (cid == "C17" and n.startswith(NOT_C17))
    def mat(n):
        if mine(n):
            return (col, 0.4, 1)
        return ("#5E6166", 0.15, 1) if n.startswith(("cell_", "body_half", "plate_", "g10", "deck", "module_end", "mylar")) else ("#8A8D92", 0.2, 1)
    R.mat = mat
    R.LABELS = labels
    sub = f"{cname}: cable {cid.split('_')[0]} as quoted (pcb rev W). Grey: rest of the pack."
    png = fname + ".png"
    others = {n: m for n, m in M.items() if mine(n) or not n.startswith(("w_", "tie_w", "pe_ring", "ring_", "fuseholder"))}
    R.shot(png, title, others, hide=hide, view=view, focal=focal, dist=dist, edges=False,
           labels=tuple(k for k, _ in labels), badges=True, sub=sub)
    im = Image.open(os.path.join(R.IMG, png)).convert("RGB")
    im.resize((2400, round(2400 * im.size[1] / im.size[0])), Image.LANCZOS).save(os.path.join(OUTD, png), optimize=True)
    print("wrote", os.path.join(OUTD, png))

if __name__ == "__main__":
    M = R.load()
    for c in (sys.argv[1:] or list(CABLES)):
        run(c)
