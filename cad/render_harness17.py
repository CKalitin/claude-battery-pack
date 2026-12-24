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
 "C16": ("C16_mains_out", "C16 mains out: inverter CN500 L, N and FG soldered straight onto the lid outlet's lugs (L and N under heat-shrink)",
         "Cyan", "#22D8FF", ("w_a2_", "panel_outlet_hs", "plug_cn500", "tie_w_a2_lugs"),
         [("plug_cn500", "NTS-400P CN500 (JST VHR-6N)"), ("panel_outlet_hs_l", "L lug, heat-shrink"), ("panel_outlet_hs_n", "N lug, heat-shrink"),
          ("w_a2_fg", "FG onto the G lug"), ("panel_outlet", "Lid NEMA 5-15R outlet (738W)")],
         SHELL + WALLB + FRONTP + ("ledboard",), (0.55, 1.0, 0.6), (125, 55, 300), 300),
 "C17_front": ("C17a_pe_bonds_front", "C17 PE bonds, front: inlet, outlet and charger earths meet at one splice ring on the lid stud; one chassis lead runs to the front-plate stud",
         "Green", "#39E05A", ("w_a3_", "w_a1_pe", "w_pe_bf", "w_pe_brl_BF", "w_pe_brl_F", "lid_pe_", "pe_ring_F", "pe_ring_BF", "tie_w_a3_pe_ch"),
         [("lid_pe_ring", "PE splice ring, lid M4 stud"), ("w_a3_pe_ch", "Chassis lead, tied to A1"), ("panel_inlet", "Inlet PE lug (6100-3)"),
          ("panel_outlet", "Outlet G lug (738W)"), ("pe_ring_F1", "Front-plate M4 stud"), ("pe_ring_BF", "Body B front wall nut (M3 ring)"), ("w_a1_pe", "Charger PE, out of the A1 bundle")],
         SHELL + FRONTP + WALLA + ("ledboard",), (1.0, -0.25, 0.75), (158, 20, 310), 330),
 "C17_rear": ("C17b_pe_bonds_rear", "C17 PE bonds, rear: each body half's rear wall bonds to the rear plate (same cable sheet as the front leads)",
         "Green", "#39E05A", ("w_pe_la", "w_pe_lb", "w_pe_brl_AR", "w_pe_brl_BR", "w_pe_brl_RA2", "w_pe_brl_RB", "pe_ring_AR", "pe_ring_BR",
                              "pe_ring_RA2", "pe_ring_RB"),
         [("pe_ring_AR", "Body A rear wall nut (M3 ring)"), ("pe_ring_RA2", "Rear plate -y nut (M3 ring)"),
          ("pe_ring_BR", "Body B rear wall nut (M3 ring)"), ("pe_ring_RB", "Rear plate +y nut (M3 ring)")],
         SHELL, (0.9, 0.0, 1.0), (-140, 0, 300), 420),
 "C01": ("C01_shunt", "C01 shunt cable: eight 22 AWG wires from BMS J2 to the Tesla shunt's connector (you already have it)",
         "Magenta", "#FF3DD8", ("w_h1_shunt", "tie_w_h1_shunt", "plug_j2"),
         [("plug_j2", "BMS J2 (Mini-Fit 2x4)"), ("shunt_pcb", "Tesla shunt connector")],
         SHELL + WALLA + REARP, (0.35, -0.9, 0.8), (-90, -45, 295), 320),
 "C05": ("C05_relay_coil", "C05 charger relay: coil leads from BMS J6 to relay pins 86 and 85, and the AC-sense wire to pin 30",
         "Cyan", "#22D8FF", ("w_h3_relay", "w_h5_acsense", "plug_j6", "tie_w_h3_relay", "plug_relay_85", "plug_relay_86"),
         [("plug_j6", "BMS J6 (Mini-Fit 2x3)"), ("plug_relay_86", "Relay pin 86 (coil +)"), ("plug_relay_85", "Relay pin 85 (coil -)"),
          ("plug_relay_30", "Relay pin 30 (AC sense, on C10's tab)")],
         SHELL + REARP + ("fan_8015", "ant_") + WALLB, (-0.7, 0.9, 0.75), (-110, 60, 290), 340),
 "C10": ("C10_charger_pos_relay", "C10 charger +: 10 AWG from the charger's V+ terminal to relay pin 30",
         "Orange", "#FF7A1A", ("w_p1a", "plug_relay_30"),
         [("term_chg_tb", "NPB-360 V+ terminal (ferrule)"), ("plug_relay_30", "Relay pin 30 (piggyback FASTON)")],
         SHELL + REARP + ("fan_8015", "ant_") + WALLB + ("relay_bracket",), (-0.9, 0.6, 0.45), (-125, 45, 262), 300),
 "C11_relay": ("C11a_relay_end", "C11 charger + after the relay, relay end: 10 AWG leaves relay pin 87 and climbs over the inverter deck",
         "Orange", "#FF7A1A", ("w_p1b", "plug_relay_87", "lug_pos_chg"),
         [("plug_relay_87", "Relay pin 87 (FASTON)")],
         SHELL + REARP + ("fan_8015", "ant_") + WALLB + ("bms_", "plug_j", "screws_bms", "ring_chassis_bms"), (-0.75, 0.55, 0.75), (-55, 5, 280), 520),
 "C11_stud": ("C11b_stud_end", "C11 charger + after the relay, stud end: the lead crosses the pack to the 2151 charger stud",
         "Orange", "#FF7A1A", ("w_p1b", "plug_relay_87", "lug_pos_chg"),
         [("lug_pos_chg", "2151 charger stud (M8 flag ring)")],
         SHELL + REARP + ("fan_8015", "ant_") + WALLB + ("bms_", "plug_j", "screws_bms", "ring_chassis_bms"), (-0.15, -0.1, 1.0), (-55, 10, 285), 480),
 "C12": ("C12_charger_neg", "C12 charger -: 10 AWG from the charger's V- terminal to shunt node B",
         "Cyan", "#22D8FF", ("w_p2", "lug_neg_chg"),
         [("term_chg_tb", "NPB-360 V- terminal (ferrule)"), ("lug_neg_chg", "Shunt node B (M8 flag ring)")],
         SHELL + REARP + ("fan_8015", "ant_") + WALLA, (-1.0, -0.7, 0.55), (-115, -15, 265), 380),
 "C13": ("C13_inverter_pos", "C13 inverter +: 2 x 10 AWG from the inverter's Anderson PP45 to the 2151 inverter stud",
         "Orange", "#FF7A1A", ("w_p3", "plug_pp45_pos", "lug_pos_inv"),
         [("plug_pp45_pos", "Inverter + (Anderson PP45, red)"), ("lug_pos_inv", "2151 inverter stud (M8 flag ring)")],
         SHELL + REARP + ("fan_8015", "ant_") + WALLA + ("bms_", "plug_j", "screws_bms", "ring_chassis_bms"), (-0.35, -0.8, 1.0), (-40, -40, 285), 460),
 "C14": ("C14_inverter_neg", "C14 inverter -: 2 x 10 AWG from the inverter's Anderson PP45s to shunt node B and the - rail",
         "Cyan", "#22D8FF", ("w_p4", "plug_pp45_neg", "lug_neg_inv"),
         [("plug_pp45_neg", "Inverter - (Anderson PP45, black)"), ("lug_neg_inv", "Shunt node B (M8 ring)"), ("lug_neg_inv_b", "- rail (M4 ring)")],
         SHELL + REARP + ("fan_8015", "ant_") + WALLA + ("bms_", "plug_j", "screws_bms", "ring_chassis_bms"), (-0.6, -0.8, 1.0), (-100, -30, 285), 360),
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
    q = "as quoted (pcb rev W)" if cid.split("_")[0] not in ("C01", "C05", "C10", "C11", "C12", "C13", "C14") else "(pcb rev W, not in the quote)"
    sub = f"{cname}: cable {cid.split('_')[0]} {q}. Grey: rest of the pack."
    png = fname + ".png"
    others = {n: m for n, m in M.items() if mine(n) or not n.startswith(("w_", "tie_w", "pe_ring", "ring_", "fuseholder"))}
    R.shot(png, title, others, hide=hide, view=view, focal=focal, dist=dist, edges=False,
           labels=tuple(k for k, _ in labels), sub=sub)
    im = Image.open(os.path.join(R.IMG, png)).convert("RGB")
    im.resize((2400, round(2400 * im.size[1] / im.size[0])), Image.LANCZOS).save(os.path.join(OUTD, png), optimize=True)
    print("wrote", os.path.join(OUTD, png))

if __name__ == "__main__":
    M = R.load()
    for c in (sys.argv[1:] or list(CABLES)):
        run(c)
