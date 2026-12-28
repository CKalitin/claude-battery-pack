"""Web 3D export of the v17 pack for the project-site viewer (projects agent builds the viewer; this writes the data only).
Reads the built STLs (cad/out_tower17/stl, from run_tower17.py) and the routed wire paths (cad/harness17_paths.json); does NOT
import or rebuild tower17 / harness17. Cable data (pins, wire, cut lengths) come from pcb's cable sheets
(~/agents/pcb/lanes/pcb/cables/make_sheets.py, the single source, read the same way as docs/harness-pinouts/src/build.py).

Writes to versions/v17-option-d/web3d/:
  pack.glb     one mesh node per part (node name = STL stem), mm, +z up, no materials; normals split at 30 deg creases;
               big parts decimated (fast_simplification) only when the result stays closed, same topology, and within tolerance;
               wires (w_* with a routed path) rebuilt as closed tubes at the real wire / bundle OD
  pack3d.json  manifest: functions (colour), groups (default display), parts (label, note, anchor), harnesses (C01-C17, H7)
Run:  ~/.venvs/cad/bin/python cad/export_web17.py [--stl DIR] [--paths JSON] [--out DIR] [--check-image PNG]
      (the check image needs a display: xvfb-run -a ...)"""
import argparse, glob, hashlib, json, math, os, re, struct, subprocess, sys, datetime
import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
MS = os.path.expanduser("~/agents/pcb/lanes/pcb/cables/make_sheets.py")

# ------------------------------------------------------------------ functions: colour = what the part does (house scheme,
# pack-space calc/palette.py; enclosure red = the Gloss Red powder coat of the renders, cad/render_tower17_plain.py)
FUNCTIONS = {
    "cell":      {"name": "Cell (EVE LF105 LiFePO4)", "color": "#cfdbe8"},
    "current":   {"name": "Carries current (busbar, stud, terminal, lug, ring, fuse)", "color": "#e07b24"},
    "structure": {"name": "Structural metal (end plates, rods, brackets, standoffs)", "color": "#4a4a4a"},
    "enclosure": {"name": "Enclosure sheet metal (body, lid, front and rear plates; PE-bonded)", "color": "#b0121c"},
    "pcb":       {"name": "PCB and its parts (BMS, LED board, shunt module, cell flex)", "color": "#2f855a"},
    "device":    {"name": "Bought electrical unit (charger, inverter, contactor, relay, fan, antenna)", "color": "#a89f91"},
    "plastic":   {"name": "Plastic (connector housings, fuse-block bodies, nylon posts, diffuser, cable ties)", "color": "#f6c445"},
    "foam":      {"name": "Rubber or foam (feet, bumpers)", "color": "#f4a6c6"},
    "insulator": {"name": "Insulator (G10 decks and plates, Mylar, film)", "color": "#111111"},
    "fastener":  {"name": "Fastener (screws, bolts, nuts, washers, PEM hardware)", "color": "#9aa0a6"},
    "wire":      {"name": "Wire (each harness also has its own colour)", "color": "#d9d9d9"},
}

GROUPS = [  # id, name, description, default
    ("module", "Cell module", "8 EVE LF105 cells (4S2P) clamped between two 6061 end plates by 4 M6 rods, on T-nuts", "solid"),
    ("busbars", "Cell busbars and pack risers", "Copper series bars on the cell tops and the two bent risers up to the power bay", "solid"),
    ("power_bay", "Power bay", "Strip along -y: Tesla shunt, SB175 output, Blue Sea 2151 and 5191 fuse blocks, GV141BAX contactor, rails, Z-strap", "solid"),
    ("charger", "Charger and charger relay", "MEAN WELL NPB-360-12TB on deck 1, its brackets and bumpers, and the TE relay that cuts it from the pack", "solid"),
    ("inverter", "Inverter and fan", "MEAN WELL NTS-400P-112 on deck 2 and the 80 mm fan on the rear plate it powers", "solid"),
    ("bms", "BMS board, cell flex and antenna", "BMS board on four 45 mm posts over the inverter, the cell sense flex, the Wi-Fi antenna on the lid", "solid"),
    ("decks", "Decks and posts", "G10 deck 1 over the cells and deck 2 over the charger, with their standoffs and posts", "solid"),
    ("insulators", "Insulators", "G10 floor and bay plate, Mylar cell insulators and cap, film strip", "solid"),
    ("body", "Enclosure body", "Two 5052 body halves (Gloss Red), feet and side bumpers", "transparent"),
    ("end_plates", "Front and rear plates", "5052 .125 vented plates (Matte Black) closing the body ends", "transparent"),
    ("lid", "Lid", "5052 .063 lid (Gloss Red) and its PE stud", "transparent"),
    ("lid_parts", "Lid mains parts and wake button", "IEC C14 inlet, NEMA 5-15R outlet (solder lugs), the PE splice ring and the wake button, all hung from the lid", "solid"),
    ("front_panel", "Front LED panel", "LED board, diffuser and their spacers and standoffs at the front", "solid"),
    ("harnesses", "Wiring harnesses", "Every wire, plug, lug, ring and cable tie (C01-C17 and the antenna coax)", "solid"),
    ("fasteners", "Fasteners", "Screws, bolts, nuts, studs, washers and PEM hardware", "solid"),
]

# ------------------------------------------------------------------ parts: name -> (group, function, label, note)
# exact names first, then prefixes (longest match). Labels and MPNs only from the code and docs (docs/bom.md, harnesses.md,
# hardware notes in tower17.py / bay17.py); ⚠️ where the docs flag the value.
P = {}
def part(names, group, func, label, note=None):
    for n in (names if isinstance(names, (list, tuple)) else [names]):
        P[n] = (group, func, label, note)

for i in range(1, 9):
    part(f"cell_{i}", "module", "cell", f"Cell {i} of 8, EVE LF105 LiFePO4 (4S2P)",
         "One of 8 EVE LF105 cells; pairs in parallel, 4 in series, clamped between the end plates by 4 M6 rods." if i == 1 else None)
part("module_endplates", "module", "structure", "Module end plates (6061 .313, x2)", "Clamp the 8-cell stack with the 4 M6 rods (EVE preload 3000-7000 N); hold the module down.")
part("rods", "module", "structure", "Tie rods, M6 316 A4-70 (x4)", "Hold the cell stack together against end-of-life swelling (D36).")
part("tnuts", "module", "fastener", "T-nuts in the end plates")
part("g10_floor", "insulators", "insulator", "G10 floor (.125)", "Flat G10 floor the cell module stands on (D53).")
part("g10_spacers", "insulators", "insulator", "Mylar cell insulators (.010, x9)", "Mylar sheets between and outside the cells.")
part("mylar_cap", "insulators", "insulator", "Cell-top Mylar sheet (.010)", "One flat Mylar sheet over the cell tops (D53).")
part("flex_strip", "insulators", "insulator", "Kapton strip on the rear plate", "Film behind the flex riser on the rear plate (MB-16).")
part("g10_key", "insulators", "insulator", "G10 key beside the main fuse block (.125)", "Keeps the 5191 fuse block from turning and stands between it and the fused copper.")
part("g10_bay", "insulators", "insulator", "G10 bay plate (.125)", "Carries the power-bay copper on 5 nylon standoffs; hex pockets hold the bolt heads.")

part(["bus_A", "bus_B", "bus_C"], "busbars", "current", "Series busbar (Cu .125)", None)
P["bus_A"] = ("busbars", "current", "Series busbar A (Cu .125)", "Series bars on the cell studs; B and C are the same part turned over.")
P["bus_B"] = ("busbars", "current", "Series busbar B (Cu .125)", None)
P["bus_C"] = ("busbars", "current", "Series busbar C (Cu .125)", None)
part("bus_pack_pos", "busbars", "current", "Pack + riser (Cu .125, bent Z)", "Carries pack + from the cell stack up to the power bay (5191 side).")
part("bus_pack_neg", "busbars", "current", "Pack - riser (Cu .125, bent Z)", "Carries pack - from the cell stack up to shunt node A.")

part("bus_mod_pos", "power_bay", "current", "Power-bay + rail (Cu .125)", None)
part("bus_mod_neg", "power_bay", "current", "Power-bay - rail (Cu .125)", None)
part("bus_mod_in", "power_bay", "current", "Power-bay in-bar (Cu .125)", None)
part("strap_main", "power_bay", "current", "Z-strap (Cu .125, bent Z)", "Removable link: take it out (lid off) and the pack is out of service.")
part("contactor_gv141bax", "power_bay", "device", "Main contactor, Gigavac GV141BAX", "400 A contactor, mounted upside down with its M8 studs through the copper; the BMS drives its coil through C04.")
part(["hw_ct_stud_0", "hw_ct_stud_1"], "power_bay", "current", "Contactor M8 terminal stud")
part(["hw_ct_disc_0", "hw_ct_disc_1"], "fasteners", "fastener", "DIN 6796 M8 disc spring (contactor stud)")
part(["nut_ct_0", "nut_ct_1"], "fasteners", "fastener", "M8 flanged nut (contactor stud)")
part("bs5191_body", "power_bay", "plastic", "Blue Sea 5191 MRBF terminal fuse block", "Holds the 250 A main MRBF fuse on the pack + path.")
part("bs5191_fuse_0_body", "power_bay", "current", "MRBF fuse 250 A (main)", None)
part(["bs5191_fuse_0_top", "bs5191_fuse_0_bot"], "power_bay", "current", "MRBF 250 A fuse terminal", None)
part("bs5191_strap", "power_bay", "current", "Blue Sea 5191 strap", None)
part("bs5191_stud_0", "power_bay", "current", "Blue Sea 5191 M8 stud", None)
part("bs2151_body", "power_bay", "plastic", "Blue Sea 2151 dual MRBF fuse block", "Feeds the charger (30 A MRBF) and the inverter (50 A MRBF).")
part("bs2151_fuse_0_body", "power_bay", "current", "MRBF fuse 50 A (inverter)", None)
part(["bs2151_fuse_0_top", "bs2151_fuse_0_bot"], "power_bay", "current", "MRBF 50 A fuse terminal", None)
part("bs2151_fuse_1_body", "power_bay", "current", "MRBF fuse 30 A (charger)", None)
part(["bs2151_fuse_1_top", "bs2151_fuse_1_bot"], "power_bay", "current", "MRBF 30 A fuse terminal", None)
part("bs2151_strap", "power_bay", "current", "Blue Sea 2151 strap", None)
part("bs2151_stud_0", "power_bay", "current", "Blue Sea 2151 inverter stud (M8)", None)
part("bs2151_stud_1", "power_bay", "current", "Blue Sea 2151 charger stud (M8)", None)
part("shunt_bar", "power_bay", "current", "Tesla shunt bar (module 1016792-00-C)", "Measures pack current: node A on the cell side, node B on the load side (docs/tesla-shunt.md, dims ⚠️).")
part("shunt_pcb", "power_bay", "pcb", "Tesla shunt module PCB", "The shunt's measuring board; the BMS reads it over SPI through C01.")
part("sb175_housing", "power_bay", "plastic", "DC output, Anderson SB175 housing (940)", "175 A DC output; its mating face stands just above the lid.")
part(["sb175_contact_pos", "sb175_contact_neg"], "power_bay", "current", "SB175 busbar contact", None)
part(["hw_sb_stud_pos", "hw_sb_stud_neg"], "power_bay", "current", "SB175 stud (180BBS)", None)
part(["hw_sb_nut_pos", "hw_sb_nut_neg"], "fasteners", "fastener", "1/4 in SAE washer and lock nut (SB175 stud)")
part("spacers_inv", "inverter", "plastic", "Inverter spacers, 3.0 mm insulating (x4)", None)
part("bay_standoffs", "power_bay", "plastic", "Bay plate standoffs, nylon 25 mm (x5)")

part("charger_npb360", "charger", "device", "Charger, MEAN WELL NPB-360-12TB", "20 A charger flat on deck 1; the BMS switches it through the charger relay.")
part("term_chg_tb", "charger", "current", "Charger DC screw terminals V+ / V- (Dinkle DT-66, M4)", None)
part("term_chg_c14", "charger", "plastic", "Charger AC inlet (C14)", None)
part("term_chg_switch", "charger", "plastic", "Charger mains switch (on, taped)", None)
part("chg_brackets", "charger", "structure", "Charger L brackets (5052 .063, x2)", None)
part("chg_pads", "charger", "foam", "Charger-top dome bumpers, McMaster 95495K65 (x2)", None)
part("relay_body", "charger", "device", "Charger relay, TE V23134-B1052-C642", "The BMS closes it to connect the charger to the pack (C05 coil, C10 / C11 power).")
part("relay_bracket", "charger", "structure", "Charger relay bracket", None)
part(["relay_tab_30", "relay_tab_85", "relay_tab_86", "relay_tab_87"], "charger", "current", "Relay 6.3 mm tab", None)
for k in ("30", "85", "86", "87"):
    P[f"relay_tab_{k}"] = ("charger", "current", f"Relay tab {k} (6.3 mm)", None)
part("screws_relay", "fasteners", "fastener", "Nylon M4 through the relay ear and deck 2 into the (-132, -6) post")

part("inverter_nts400p", "inverter", "device", "Inverter, MEAN WELL NTS-400P-112", "400 W, 120 V AC inverter flat on deck 2; DC in on the Anderson PP45 pair, AC out to the lid outlet.")
part("fan_8015", "inverter", "device", "80 mm fan, SameSky CFM-8015CF-130-301", "12 V intake fan centred on the rear plate, run from the inverter's CN100 header (C09).")

part("bms_pcb", "bms", "pcb", "BMS board (rev C, 213 x 65)", "Cell monitor, contactor and relay drive, current and insulation sensing, Wi-Fi; it is the bridge over the inverter.")
part("bms_esp32", "bms", "pcb", "ESP32-S3-WROOM-1U (on the BMS)", "Wi-Fi and control; its U.FL feeds the antenna on the lid through the H7 coax.")
part("bms_hdr_j1", "bms", "plastic", "BMS J1, Hirose FH12-12S-0.5SH(55) FPC (cell flex)", None)
for j, t in (("2", "J2 shunt, Mini-Fit Jr 2x4"), ("3", "J3 power taps, Mini-Fit Jr 2x3"), ("4", "J4 GV14 coil, Mini-Fit Jr 2x1"), ("5", "J5 LED link, Mini-Fit Jr 2x2"),
             ("6", "J6 charger relay, Mini-Fit Jr 2x3"), ("7", "J7 inverter remote, Mini-Fit Jr 2x1"), ("8", "J8 lid button, Mini-Fit Jr 2x1")):
    part(f"bms_hdr_j{j}", "bms", "plastic", f"BMS header {t}", None)
part("bms_usbc", "bms", "plastic", "BMS J10 USB-C, GCT USB4105-GF-A (bench only)")
part("bms_ac05", "bms", "pcb", "BMS precharge resistor R911")
part("bms_k1101", "bms", "pcb", "BMS latching relay K1101, KEMET EE2")
part("bms_l301", "bms", "pcb", "BMS buck inductor L301")
part("bms_f201", "bms", "pcb", "BMS fuse F201, 5 A, Schurter SPT 5x20 in Keystone 3517 clips (B+ tap)")
part("bms_f202", "bms", "pcb", "BMS fuse F202, 2 A, Schurter SPT 5x20 in Keystone 3517 clips (LOAD+ tap)")
part("bms_r2512", "bms", "pcb", "BMS hand-fitted 2512 resistor (RTV-staked)")
part("bms_posts", "bms", "plastic", "BMS posts, nylon 45 mm (x4)")
part("flex_ccs", "bms", "pcb", "Cell sense flex (orange flex PCB; envelope)", "Taps the 5 cell nodes and 5 temperature sensors into BMS J1.")
part("ant_whip", "bms", "device", "Wi-Fi antenna, Abracon PRO-EX-348", "External 2.4 GHz stub antenna, 28 mm long, on top of the lid.")
part("ant_bulkhead", "bms", "current", "RP-SMA bulkhead jack (TE Linx CSI-RGFB-300-UFFR pigtail)", None)
part(["ant_insul_in", "ant_insul_out"], "bms", "plastic", "Nylon shoulder washer, Keystone 7687", None)
part("ant_nut", "fasteners", "fastener", "RP-SMA bulkhead nut")

part("deck1", "decks", "insulator", "Deck 1 (G10 .250)", "Shelf over the cells on 20 mm standoffs: carries the charger and the power bay.")
part("deck2", "decks", "insulator", "Deck 2 (G10 .125)", "Shelf on 4 nylon posts over the charger: carries the inverter and the BMS posts.")
part("so_deck1", "decks", "structure", "Deck 1 standoffs, M4 hex 15 mm")
part("posts_d2", "decks", "plastic", "Deck 2 posts, nylon M4 F-F hex (x4)")

part("body_half_A", "body", "enclosure", "Body half A (5052 .063, Gloss Red)", "Half of the shell (-y side); PE-bonded to the rear plate.")
part("body_half_B", "body", "enclosure", "Body half B (5052 .063, Gloss Red)", "Half of the shell (+y side); PE-bonded front and rear.")
part("feet", "body", "foam", "Feet, McMaster 8507K43 neoprene U trim (x4)", None)
part("side_pads", "body", "foam", "Side bumpers, McMaster 95495K24 (x4)", "Rubber stops inside the walls at deck-1 height: locate the module sideways (D52).")
part("lid", "lid", "enclosure", "Lid (5052 .063, Gloss Red)", "Carries the AC inlet, the AC outlet and the wake button; the SB175 face pokes through it.")
part("pem_lid_panel", "lid", "fastener", "Lid earth stud, PEM FH-M4-12")
part("plate_front", "end_plates", "enclosure", "Front plate (5052 .125, Matte Black, hole grid)", "Vented front end of the shell; the chassis earth lead from the lid lands on its PE stud.")
part("plate_rear", "end_plates", "enclosure", "Rear plate (5052 .125, Matte Black, full hole grid)", "Vented rear end; carries the fan and two PE bond nuts.")
part("plate_front_pem", "fasteners", "fastener", "Front-plate PE stud, PEM FH-M4-12")
part("panel_inlet_iec_c14", "lid_parts", "plastic", "AC inlet, Schurter 6100-3 (3-144-633) IEC C14", "Mains in to the charger (C15); its PE lug goes to its own ring on the lid's earth stud (C17).")
part("panel_outlet_nema515", "lid_parts", "plastic", "AC outlet, Qualtek 738W-X2/35 NEMA 5-15R", "120 V out from the inverter (C16): L, N and FG soldered straight onto its lugs.")
part("panel_pushbutton", "lid_parts", "plastic", "Wake button, E-Switch PV1F240SS", "The only user control: wakes the BMS (C07).")
part(["panel_outlet_lug_l", "panel_outlet_lug_n", "panel_outlet_lug_g"], "lid_parts", "current", "Outlet solder lug, Qualtek 738W-X2/35", None)
part("w_a1_ac_rib", "harnesses", "wire", "C15 ribbon part of the mains-in lead", "The two mains wires side by side where they pass the wall lip.")
part(["panel_outlet_hs_l", "panel_outlet_hs_n"], "lid_parts", "plastic", "Heat-shrink over an outlet solder lug, Qualtek Q2-F3X-1/4", None)
for n, t in (("out", "outlet earth lead (C17)"), ("in", "inlet earth lead (C17)"), ("chg", "charger earth lead (C15)"), ("ch", "chassis lead to the front stud (C17)")):
    part(f"lid_pe_ring_{n}", "harnesses", "current", f"M4 ring, Panduit PN18-8R-C, on the lid's earth stud: {t}")
    part(f"lid_pe_barrel_{n}", "harnesses", "plastic", f"Insulated ring barrel (lid earth stud, {t})")
part("ledboard_f", "front_panel", "pcb", "Front LED board", "LEDs only, lit through the diffuser; fed from BMS J5 (C08).")
part("ledboard_hdr", "front_panel", "plastic", "LED board J1, Mini-Fit Jr 2x2 header")
part("diffuser_f", "front_panel", "plastic", "Front diffuser (white acrylic .118)")
part("panel_spacers", "front_panel", "plastic", "LED board spacers, 3 mm (x4)")
part("panel_standoffs", "front_panel", "structure", "Front panel standoffs (x4)")

# fasteners
for n, t in (("screws_term", "Cell terminal studs and nuts (welded M6, x16)"), ("screws_tap", "Flex tap screws, ISO 7380 M3 x 5"),
             ("screws_hold", "Module hold-down screws, M4 x 20"), ("screws_deck1", "Deck 1 screws, M4"), ("screws_d2_bot", "Deck 2 post screws, bottom"),
             ("screws_d2_top", "Deck 2 post screws, top"), ("screws_bay_top", "Bay plate screws, top"), ("screws_bay_bot", "Bay plate screws, bottom"),
             ("screws_bms", "BMS screws, nylon M3 (H202-H204)"), ("screws_h201", "BMS H201 screw, ISO 7380 M3 x 8 (chassis reference)"),
             ("screws_bms_bot", "BMS post screws, bottom"), ("screws_chg", "Charger screws"), ("screws_inv", "Inverter screws"), ("screw_nodeC", "M4 x 6 button head, second inverter - ring to the - rail"), ("washer_nodeC", "DIN 6796 M4 spring washer (second inverter - ring)"),
             ("screws_fan", "Fan screws, thread-forming M5 x 10 (McMaster 99461A977)"), ("screws_front", "Front plate screws"), ("screws_rear", "Rear plate screws"),
             ("screws_lid", "Lid screws"), ("screws_panel", "Inlet flange screws, ISO 7380 M3 x 10 with nuts"), ("lid_pe_nut", "Lid earth stud: DIN 6796 M4 washer and ISO 4035 M4 thin nut"), ("screws_panelmount", "Front panel screws"),
             ("pem_body_lid", "PEM nuts for the lid screws (body)"), ("pem_bond_clinch", "PE bond clinch nuts, SCS S-M3-0"),
             ("rodnuts", "Tie-rod nuts, DIN 985 M6 nyloc"), ("bolt_5191", "M10 serrated-flange bolt, DIN 6921 (5191 / pack +)"),
             ("bolt_2151", "M10 x 25 hex bolt (2151)"), ("bolt_nodeA", "M8 serrated-flange bolt, DIN 6921 (shunt node A)"), ("bolt_nodeB", "M8 x 25 hex bolt (shunt node B)"),
             ("bolt_foot", "M6 x 20 hex bolt (foot)"), ("hw_foot_disc", "DIN 6796 M6 disc spring (foot)"), ("nut_foot", "M6 hex nut (foot)"),
             ("nut_5191_m10", "M10 nut (5191)"), ("nut_2151_m10", "Thin M10 nut, DIN 439 (2151)"), ("nut_nodeA", "Nut stack, shunt node A"),
             ("nut_nodeB", "Nut stack, shunt node B (two straight Panduit PN10-56R-D rings)"), ("nut_strap_top", "Nut stack, Z-strap top (5191 stud)"),
             ("nut_2151_chg", "Nut stack, 2151 charger stud"), ("nut_2151_inv", "Nut stack, 2151 inverter stud")):
    part(n, "fasteners", "fastener", t)
for k in ("AR", "BF", "BR", "F", "RA", "RB"):
    part(f"pe_nut_{k}", "fasteners", "fastener", f"PE bond screw or nut stack ({k})")

# harness hardware
PLUGS = {"plug_j2": "J2 cable plug, Molex 39-01-2080 (C01)", "plug_j3": "J3 cable plug, Molex 39-01-2060 (C02)", "plug_j4": "J4 cable plug, Molex 39-01-2020 (C04)",
         "plug_j5": "J5 cable plug, Molex 39-01-2040 (C08)", "plug_j6": "J6 cable plug, Molex 39-01-2060 (C05)", "plug_j7": "J7 cable plug, Molex 39-01-2020 (C06)",
         "plug_j8": "J8 cable plug, Molex 39-01-2020 (C07)", "plug_led": "LED board plug, Molex 39-01-2040 (C08)",
         "plug_cn100": "Inverter CN100 plug, JST XHP-3 (C09), plugs in from above", "plug_cn301": "Inverter CN301 plug, JST XHP-2 (C06), plugs in from the side",
         "plug_cn500": "Inverter CN500 plug, JST VHR-6N (C16), plugs in from above", "plug_c13": "Right-angle C13, L-com ACPWRC-C13LR (C15)",
         "plug_pp45_pos": "Inverter DC +, Anderson PP45 1327 red (C13)", "plug_pp45_neg": "Inverter DC -, Anderson PP45 1327G6 black (C14)",
         "plug_relay_30": "Relay pin 30 receptacle, 6.3 mm (C10, C05 piggyback)", "plug_relay_85": "Relay pin 85 receptacle, 6.3 mm (C05)",
         "plug_relay_86": "Relay pin 86 receptacle, 6.3 mm (C05)", "plug_relay_87": "Relay pin 87 receptacle, 6.3 mm (C11)"}
for n, t in PLUGS.items():
    part(n, "harnesses", "plastic", t)
LUGS = {"lug_pos_chg": "M8 ring, Panduit PN10-56R-D, on the 2151 charger stud (C11)", "lug_pos_inv": "M8 ring, Panduit PN10-56R-D, on the 2151 inverter stud (C13)",
        "lug_neg_chg": "Panduit PN10-56R-D straight M8 ring on shunt node B (C12)", "lug_neg_inv": "Panduit PN10-56R-D straight M8 ring on shunt node B (C14, stacked on C12's)",
        "lug_pos_inv_b": "M8 ring, Panduit PN10-56R-D, second wire on the 2151 inverter stud (C13)", "lug_neg_inv_b": "M4 ring, Panduit PN10-8R-L, second wire on the - rail (C14)",
        "ring_pos_bplus": "M8 ring, TE 34114, bare, B+ on the Z-strap top stud (C02)", "ring_pos_load": "M8 ring, Panduit PN18-56R-C, LOAD+ on the 2151 inverter stud (C02)",
        "ring_neg_gnd": "M8 ring, Panduit PN18-56R-C, GND on shunt node A (C02)", "ring_chassis_bms": "M3 ring on BMS hole H201 (C03)",
        "pe_ring_F1": "M4 ring, Panduit PN18-8R-C (front stud, chassis lead from the lid; C17)", "pe_ring_F2": "M4 ring, Panduit PN18-8R-C (front stud, body B bond; C17)",
        "pe_ring_RA1": "M3 ring, rear plate -y nut, first (C03; TE drawing unread ⚠️)", "pe_ring_RA2": "M3 ring, rear plate -y nut, second (C17; TE drawing unread ⚠️)",
        "pe_ring_RB": "M3 ring, rear plate +y nut (C17; TE drawing unread ⚠️)", "pe_ring_BF": "M3 ring, body B front wall nut (C17; TE drawing unread ⚠️)",
        "pe_ring_BR": "M3 ring, body B rear wall nut (C17; TE drawing unread ⚠️)", "pe_ring_AR": "M3 ring, body A rear wall nut (C17; TE drawing unread ⚠️)"}
for n, t in LUGS.items():
    part(n, "harnesses", "current", t)
for n in ("w_ring_load", "w_ring_gnd", "w_ring_chassis_bms"):
    part(n, "harnesses", "plastic", f"Insulated ring barrel ({n[7:]})")
for k in ("AR", "BF", "BR", "RA1", "RA2", "RB"):
    part(f"w_pe_brl_{k}", "harnesses", "plastic", f"Insulated ring barrel (PE {k})")
part("w_ring_bplus", "harnesses", "insulator", "Kapton round the bare B+ ring barrel")
part("w_pe_brl_F2", "harnesses", "plastic", "Insulated ring barrel (PE F2)")
part("w_pe_brl_F1", "harnesses", "plastic", "Insulated ring barrel (PE F1, chassis lead)")
part("tie_post_bplus", "harnesses", "plastic", "Cable tie to BMS post (B+ lead)")
part("tie_shelf", "harnesses", "plastic", "Cable ties through deck 2")
for n in ("tie_w_a1_ac_in", "tie_w_h1_shunt", "tie_w_h3_cn301", "tie_w_h3_coil", "tie_w_h3_relay_86", "tie_w_h4_btn", "tie_w_h4_led"):
    part(n, "harnesses", "plastic", f"Cable ties, 2.5 mm ({n[6:]})")

# ------------------------------------------------------------------ stand-ins: every part whose modelled shape is not the real one
# (envelope, unconfirmed dimension ⚠️, or drawn from a datasheet with no maker CAD). Audited against the comments and ⚠️ flags in
# tower17.py, bay17.py, concepts/contactor/lib.py (Blue Sea, MRBF), harness17.py and ties17.py, 2026-12-19. Only the Klauke 41R8 rings
# come from a maker STEP; the SCS sheet, copper, G10, Mylar and acrylic parts are the designed parts themselves (no entry).
NOMAKER = "no maker CAD: "
FASTENER = "Simplified fastener: plain cylinders, no thread, round heads where the real part is hex, socket or flanged"
SA = {
    "cell": NOMAKER + "block of the EVE LF105 outline (130.3 x 36.7 x 200.5) with round poles; no vent, welded Docan M6 studs drawn with the terminal screws (stud length from the face assumed ⚠️)",
    "charger_npb360": NOMAKER + "box envelope of the NPB-360 outline; DC terminal block and C14 recess positions ⚠️, side-hole height scaled from MEAN WELL's photo ⚠️",
    "inverter_nts400p": NOMAKER + "box envelope of the NTS-400P outline with recesses at the DC and AC connector ends",
    "fan_8015": NOMAKER + "frame, hub and 7 flat blades from SameSky's dimensions (holes from the CFM-80CF datasheet); not watertight",
    "contactor_gv141bax": NOMAKER + "cylinder, ears and barrier from the Sensata GV14 drawing p. 3; coil leads not modelled (see wire w_h3_coil)",
    "hw_ct_stud": "Plain M8 cylinder; stud length scaled off the GV14 drawing ⚠️",
    "bs5191_body": NOMAKER + "outline scaled off Blue Sea's dimensioned drawing (+-0.5 mm), internals inferred UNCONFIRMED",
    "bs2151_body": NOMAKER + "outline scaled off Blue Sea's dimensioned drawing (+-0.5 mm), internals inferred UNCONFIRMED",
    "bs5191_strap": "Inferred internal strap of the 5191 (width UNCONFIRMED)",
    "bs2151_strap": "Inferred internal strap of the 2151 (width UNCONFIRMED)",
    "bs5191_stud": "Plain M8 cylinder from Blue Sea's drawing (scaled)",
    "bs2151_stud": "Plain M8 cylinder from Blue Sea's drawing (scaled)",
    "bs5191_fuse": "MRBF fuse as a box and two contact discs; 27.8 x 23.0 x 16.3 from reseller pages, not Blue Sea or Eaton ⚠️",
    "bs2151_fuse": "MRBF fuse as a box and two contact discs; 27.8 x 23.0 x 16.3 from reseller pages, not Blue Sea or Eaton ⚠️",
    "shunt_bar": "Plain bar 83.5 x 35 x 3.2 (docs/tesla-shunt.md, UNCONFIRMED ⚠️)",
    "shunt_pcb": "Box envelope of the shunt module board (25 x 43 x 7)",
    "sb175_housing": NOMAKER + "box with two contact pockets; contact pitch 26.8 UNCONFIRMED",
    "sb175_contact": "Box envelope of the busbar contact",
    "hw_sb_stud": "Knurl D-shape and stud from the Anderson SB175 sheet; D-flat side to confirm on a real part ⚠️",
    "relay_body": NOMAKER + "box envelope from TE F4 drawing p. 3 (not a full model)",
    "relay_bracket": "Bracket ear and web as boxes from TE p. 3 (envelope)",
    "relay_tab": "Flat 6.3 x 0.8 tab, 8 mm (TE minimum); the side of pins 86 / 85 is not fixed by the drawing ⚠️",
    "spacer_relay": "Plain nylon tube OD 8 x 7 (MPN not chosen ⚠️)",
    "nut_relay": "Envelope of a nylon M4 wing nut (hub 9 x 10, wings 20) ⚠️",
    "screws_relay": "Plain cylinders (nylon M4 pan head)",
    "term_chg_tb": "The charger's output block, scaled from MEAN WELL's drawing (±1 mm)",
    "term_chg_c14": "Box marking the charger's C14 inlet, scaled from MEAN WELL's drawing (±1 mm)",
    "chg_pads": "Dome bumpers drawn as flat cylinders (McMaster 95495K65, 7.9 x 1.98)",
    "side_pads": "Tapered square bumpers drawn as plain blocks (McMaster 95495K24, 12.7 x 12.7 x 5.95)",
    "feet": "U-trim profile from McMaster 8507K43 page dimensions; no maker CAD",
    "bms_pcb": "Board outline and mounting holes only (rev C); parts under 2.4 mm tall not modelled",
    "bms_hdr": "Box envelope of the connector courtyard (Mini-Fit Jr 5569 right-angle; J1 Hirose FH12)",
    "bms_usbc": "Box envelope (GCT USB4105-GF-A)",
    "bms_ac05": "Box envelope of the precharge resistor (pcb layout A)",
    "bms_k1101": "Box envelope (KEMET EE2)",
    "bms_esp32": "Box envelope (ESP32-S3-WROOM-1U)",
    "bms_f201": "Box envelope of the 5 x 20 fuse in its clips",
    "bms_f202": "Box envelope of the 5 x 20 fuse in its clips",
    "bms_l301": "Box envelope of the buck inductor",
    "bms_r2512": "Box envelope of the 2512 resistor",
    "bms_posts": "Plain hex posts, no thread",
    "flex_ccs": "Planar part from pcb's flex outline; the tail up to J1 is an envelope (8 wide, 0.3 thick), not designed yet",
    "flex_strip": "Kapton tape, 12.7 mm wide, 0.06 thick",
    "ledboard_f": "Bare board outline with holes; LEDs and parts not modelled",
    "ledboard_hdr": "Box envelope of a Mini-Fit Jr 2x2 header (depth from the BMS figure, not re-read from Molex)",
    "panel_standoffs": "Plain hex standoffs; female thread depth not read ⚠️",
    "panel_spacers": "Plain round spacers",
    "spacers_inv": "Plain round spacers, OD 6 modelled",
    "so_deck1": "Plain hex standoffs; 25.5 mm is not a stock length (25 + washer or 25.4) ⚠️",
    "posts_d2": "Plain hex posts; 51.5 mm = 50 mm catalog + 1.5 washer ⚠️",
    "bay_standoffs": "Plain hex standoffs, no thread",
    "rods": "Plain cylinders, no thread",
    "panel_inlet_iec_c14": NOMAKER + "box body, flange and joint block envelope (Schurter 6100-3)",
    "panel_outlet_nema515": NOMAKER + "box body, 28 x 28 cover and three solder lugs scaled from the drawing ⚠️ (Qualtek 738W-X2/35)",
    "panel_pushbutton": NOMAKER + "cylinder envelope 19 x 30 (E-Switch PV1F240SS)",
    "panel_outlet_hs": "Heat-shrink as a plain tube",
    "ant_whip": NOMAKER + "simplified antenna shape; not watertight",
    "ant_bulkhead": "From TE Linx drawing rev D; hex AF and tail length (~15 mm by scale) not on the drawing ⚠️",
    "ant_nut": "Hex AF and thickness not on the drawing ⚠️ (modelled 8.0 AF, 2.4)",
    "ant_insul": "Shoulder washer from Keystone 7687 dimensions",
    "plug_j": "Box envelope of the Mini-Fit Jr 5557 receptacle and latch ⚠️",
    "plug_led": "Box envelope of the Mini-Fit Jr 5557 receptacle",
    "plug_cn": "Box envelope of the JST housing; position on the inverter ⚠️",
    "plug_pp45": "Box envelope of the Anderson 1327 housing (7.9 x 7.9 x 24.6)",
    "plug_c13": "Box envelope of the L-com ACPWRC-C13LR (depth 35.6-37.9)",
    "plug_relay": "Box envelope of a 6.3 mm FASTON receptacle",
    "lug_pos": "Straight ring lug envelope (outline UNCONFIRMED); the chosen Panduit PN10-56R-D fits inside it",
    "ring_pos": "Simple ring: flat ring, tongue and round barrel (outline not from Panduit's drawing)",
    "ring_neg": "Simple ring: flat ring, tongue and round barrel (outline not from Panduit's drawing)",
    "ring_chassis": "Simple ring: flat ring, tongue and round barrel ⚠️",
    "pe_ring": "Panduit PN18 ring, drawing A41543 rev 15A",
    "lid_pe_ring": "Panduit PN18-8R-C modelled like pe_ring_F2 (drawing A41543 rev 15A)",
    "pe_ring_F1": "Panduit PN18-8R-C modelled like pe_ring_F2 (drawing A41543 rev 15A)",
    "pe_ring_F2": "Panduit PN18-8R-C modelled at M max 19.3, housing scaled (drawing A41543 rev 15A)",
    "w_ring": "Insulated barrel drawn as a plain cylinder",
    "w_pe_brl": "Sleeve length from Panduit drawing A41543 rev 15A at its longest; its diameter is scaled from the drawing ⚠️",
    "lid_pe_barrel": "Sleeve length from Panduit drawing A41543 rev 15A at its longest; its diameter is scaled from the drawing ⚠️",
    "tie_": "Cable tie band around the bundle outline with a block head (2.5 x 1.0)",
    "pem_lid_panel": "PEM FH-M4-12 as a plain stud",
    "pem_": "PEM hardware as plain cylinders",
    "plate_front_pem": "PEM FH-M4-12 as the shank only",
    "tnuts": FASTENER,
}
BUNDLE_NOTE = "One tube of the modelled bundle envelope (r = 0.6 d sqrt(n) + 0.3) along the routed path; the conductors are not drawn separately"
SA_WIRE = {"w_h1_shunt": BUNDLE_NOTE, "w_h3_cn301": BUNDLE_NOTE, "w_h4_btn": BUNDLE_NOTE, "w_h4_led": BUNDLE_NOTE, "w_h6_fan": BUNDLE_NOTE,
           "w_a1_ac_in": BUNDLE_NOTE + " (mains bundle r 3.3)", "w_a2_ac_out": BUNDLE_NOTE + " (mains bundle r 3.3)",
           "w_h3_coil": BUNDLE_NOTE + "; the GV14 lead gauge and OD are not stated by Sensata ⚠️",
           "w_p1a": "Tube at UL3321 10 AWG OD; the wire part is not chosen (OD <= 4.45 assumed)", "w_p1b": "Tube at UL3321 10 AWG OD; the wire part is not chosen (OD <= 4.45 assumed)",
           "w_p2": "Tube at the CNC Tech 1332-10 OD from DigiKey's parameters (datasheet not read ⚠️)", "w_p3": "Tube at the CNC Tech 1332-10 OD from DigiKey's parameters (datasheet not read ⚠️)",
           "w_p4": "Tube at the CNC Tech 1332-10 OD from DigiKey's parameters (datasheet not read ⚠️)"}

def standin(n, group, func):
    if n in SA_WIRE:
        return SA_WIRE[n]
    if n.startswith("lug_neg"):
        return None                                                    # PN10-56R-D modelled from the Panduit drawing envelope (harness17.lugS)
    if n.startswith("cell_"):
        return SA["cell"]
    k = max((k for k in SA if n == k or n.startswith(k)), key=len, default=None)
    if k:
        return SA[k]
    if func == "fastener":
        return FASTENER
    return None

# ------------------------------------------------------------------ real colours ("real"): what each part looks like, for the viewer's
# "actual colour" switch. prefix -> (hex, source, assumed). assumed = no colour in our docs or BOM: the maker's standard finish, and
# "(colour assumed)" is added to the part's standin (or "real_note" when the shape is real). Wires: insulation colour from pcb's cable sheets.
GLOSS_RED, MATTE_BLACK, AL, SS, ZINC, TIN, CU_BARE = "#b0121c", "#1e1e20", "#c4c8cc", "#b5b8bb", "#bcc3c9", "#c9c9c2", "#c8693a"
NYLON, G10_NAT, MYLAR, BLACK, BLACKMASK = "#ede8dc", "#c9c78a", "#e6eaea", "#1c1c1e", "#141516"
HW = "docs/hardware-bom.md"
REAL = {
    "body_half": (GLOSS_RED, "docs/enclosure.md: SCS Gloss Red powder coat (hex from the renders; SCS RAL not checked ⚠️)", False),
    "lid": (GLOSS_RED, "docs/enclosure.md: SCS Gloss Red powder coat (hex from the renders; SCS RAL not checked ⚠️)", False),
    "plate_front": (MATTE_BLACK, "docs/enclosure.md: SCS Matte Black powder coat (MB-22)", False),
    "plate_rear": (MATTE_BLACK, "docs/enclosure.md: SCS Matte Black powder coat (MB-22)", False),
    "plate_front_pem": (SS, "docs/enclosure.md: PEM FH stud, bare stainless thread (an A2 nut can gall on it)", False),
    "module_endplates": (AL, "versions/v17-option-d/bom.md: 6061 .313, deburr, no coat: bare aluminium", False),
    "chg_brackets": (AL, "versions/v17-option-d/bom.md: chg_bracket 5052 .063, no coat: bare aluminium", False),
    "bus_": (CU_BARE, "docs/enclosure.md: copper bare (SCS Cu .125)", False),
    "strap_main": (CU_BARE, "docs/enclosure.md: copper bare (SCS Cu .125)", False),
    "deck": (G10_NAT, "docs/enclosure.md: G10 natural (hex approximate)", False),
    "g10_floor": (G10_NAT, "docs/enclosure.md: G10 natural (hex approximate)", False),
    "g10_key": (G10_NAT, "docs/enclosure.md: G10 natural (hex approximate)", False),
    "g10_bay": (G10_NAT, "docs/enclosure.md: G10 natural (hex approximate)", False),
    "g10_spacers": (MYLAR, "Mylar .010 (SCS), clear film", True),
    "mylar_cap": (MYLAR, "Mylar .010 (SCS), clear film", True),
    "diffuser_f": ("#f4f2ec", "versions/v17-option-d/bom.md: white acrylic .118", False),
    "flex_strip": ("#151515", "tower17.py: black film tape (MB-16)", False),
    "cell_": ("#2d6fb7", "EVE LF105: aluminium can in blue PET wrap (maker's standard finish)", True),
    "rods": (SS, "docs/bom.md P19: M6 316 threaded rod", False),
    "rodnuts": (SS, HW + " M2: DIN 985 A2", False),
    "tnuts": (SS, HW + " M4: DIN 439 A2", False),
    "screws_term": (SS, "Docan welded M6 studs and nuts with DIN 127 A2 washers (" + HW + " M1); stud finish assumed", True),
    "screws_tap": (SS, HW + " D10: ISO 7380 A2", False),
    "screws_hold": (SS, HW + " M3: ISO 7380 A2", False),
    "screws_deck1": (SS, HW + " M7: ISO 7380 A2", False),
    "screws_d2_bot": (NYLON, HW + " D2: nylon 6/6 pan head", False),
    "screws_d2_top": (NYLON, HW + " D3: nylon 6/6 pan head", False),
    "screws_bay_bot": (NYLON, HW + " D2: nylon 6/6 pan head", False),
    "screws_bay_top": (NYLON, HW + " D3: nylon 6/6 pan head", False),
    "screws_bms_bot": (NYLON, HW + " D7: nylon pan head (Würth 97790803111)", False),
    "screws_bms": (NYLON, HW + " D7: nylon pan head (Würth 97790803111)", False),
    "screws_h201": (SS, HW + " D9: ISO 7380 A2", False),
    "screws_chg": (SS, HW + " D10, D11, D12: ISO 7380 A2, DIN 985 A2", False),
    "screws_inv": (SS, HW + " D10: ISO 7380 A2", False),
    "screws_fan": (SS, HW + " S9: 18-8 thread-forming", False),
    "screws_front": (SS, HW + " S1: ISO 7380 A2", False),
    "screws_rear": (SS, HW + " S1: ISO 7380 A2", False),
    "screws_lid": (SS, HW + " S4, S5: ISO 7380 A2", False),
    "screws_panelmount": (SS, HW + " S6: ISO 7380 A2", False),
    "screws_panel": (SS, HW + " S10-S12: ISO 7380 A2", False),
    "lid_pe_nut": (TIN, HW + " S19, S2: DIN 6796 18-8, ISO 4035 zinc steel", False),
    "screws_relay": (SS, "tower17.py: stainless A2 M4 x 12 pan head (deck-2 post screw, clamps the relay ear)", False),
    "nut_relay": (NYLON, "tower17.py: nylon M4 wing nut", False),
    "spacer_relay": (NYLON, "tower17.py: nylon spacer", False),
    "bolt_nodeA": (ZINC, HW + " J1: DIN 6921 class 8.8 zinc", False),
    "bolt_5191": (ZINC, HW + " J2: DIN 6921 class 8.8 zinc", False),
    "screw_nodeC": (SS, HW + " S1: stainless button head", False),
    "washer_nodeC": (SS, HW + " S19: DIN 6796 18-8", False),
    "spacers_inv": (NYLON, "docs/hardware-bom.md: insulating inverter spacers", False),
    "bolt_nodeB": (SS, HW + " J3: A2", False),
    "bolt_foot": (SS, HW + " J4: A2", False),
    "bolt_2151": (SS, HW + " J5: Bumax 88 stainless", False),
    "nut_": (SS, HW + " J6-J11: A2 nuts and washers", False),
    "nut_ct": (SS, HW + " J12: Sensata's stainless M8 flanged nut", False),
    "hw_ct_disc": (SS, HW + " J14: DIN 6796 M8 disc spring", True),
    "hw_foot_disc": (SS, HW + " J13: DIN 6796 M6 disc spring", True),
    "hw_sb_nut": (SS, HW + " J15, J16: 18-8", False),
    "pe_nut_F": (ZINC, HW + " S2: zinc-plated steel thin nut over an 18-8 S19 spring washer", False),
    "pe_nut": (SS, HW + " S14, S15, S16: ISO 7380 A2 and DIN 6796 18-8", False),
    "pem_lid_panel": (SS, "PEM FH-M4-12 stud: maker's standard stainless", True),
    "pem_": (SS, "PEM clinch hardware: maker's standard finish", True),
    "so_deck1": (SS, HW + " M5: RAF M2159-4007-S-28, 24 mm, with three 0.5 mm shims", False),
    "posts_d2": (NYLON, HW + " D4: Davies SH1003-J nylon", False),
    "bay_standoffs": (NYLON, HW + " D1: Keystone 25535 nylon 6/6", False),
    "bms_posts": (NYLON, HW + " D6: Essentra CBTS150A nylon", False),
    "panel_standoffs": ("#c9cbcb", HW + " S7: Würth 971100324 nickel-plated brass", False),
    "panel_spacers": (NYLON, HW + " S8: Bivar 9908-3MM nylon", False),
    "feet": (BLACK, "docs/bom.md P22: McMaster 8507K43 neoprene trim", True),
    "side_pads": (BLACK, "docs/bom.md P20: McMaster 95495K24 PU bumper", True),
    "chg_pads": (BLACK, "docs/bom.md P21: McMaster 95495K65 PU dome bumper", True),
    "charger_npb360": ("#c3c6ca", "MEAN WELL NPB-360-12TB: maker's standard silver metal case", True),
    "inverter_nts400p": ("#c3c6ca", "MEAN WELL NTS-400P-112: maker's standard silver aluminium case", True),
    "term_chg": (BLACK, "MEAN WELL charger terminal block / inlet: maker's standard black", True),
    "fan_8015": (BLACK, "SameSky CFM-8015CF-130-301: black plastic frame", True),
    "relay_body": (BLACK, "TE V23134-B1052-C642: maker's standard black cover", True),
    "relay_bracket": (ZINC, "TE V23134 bracket: maker's standard plated steel", True),
    "relay_tab": (TIN, "TE V23134 tabs: maker's standard tin-plated", True),
    "contactor_gv141bax": (BLACK, "Gigavac GV141BAX: maker's standard black housing", True),
    "hw_ct_stud": (TIN, "Gigavac GV141BAX M8 studs: maker's standard tin-plated copper", True),
    "bs5191_body": (BLACK, "Blue Sea 5191: maker's standard black base", True),
    "bs2151_body": (BLACK, "Blue Sea 2151: maker's standard black base", True),
    "bs5191_strap": (TIN, "Blue Sea 5191 strap: maker's standard tin-plated copper", True),
    "bs2151_strap": (TIN, "Blue Sea 2151 strap: maker's standard tin-plated copper", True),
    "bs5191_stud": (SS, "Blue Sea 5191 stud: maker's standard stainless", True),
    "bs2151_stud": (SS, "Blue Sea 2151 studs: maker's standard stainless", True),
    "bs5191_fuse_0_body": ("#ece7da", "MRBF fuse: maker's standard ivory body", True),
    "bs2151_fuse_0_body": ("#ece7da", "MRBF fuse: maker's standard ivory body", True),
    "bs2151_fuse_1_body": ("#ece7da", "MRBF fuse: maker's standard ivory body", True),
    "bs5191_fuse": (TIN, "MRBF fuse contacts: maker's standard tin-plated copper", True),
    "bs2151_fuse": (TIN, "MRBF fuse contacts: maker's standard tin-plated copper", True),
    "shunt_bar": (CU_BARE, "Tesla shunt 1016792-00-C: bare copper bar", True),
    "shunt_pcb": ("#1e5631", "Tesla shunt module board: green solder mask (Tesla's board, not ours)", True),
    "sb175_housing": ("#8a8d93", "docs/bom.md P11: Anderson SB175 housing 940, grey", False),
    "sb175_contact": (TIN, "Anderson SB175 contacts: maker's standard plated copper", True),
    "hw_sb_stud": (SS, "Anderson 180BBS stud: maker's standard plated steel", True),
    "bms_pcb": (BLACKMASK, "Chris 2026-12-01: all PCBs black (docs/bom.md B1)", False),
    "ledboard_f": (BLACKMASK, "Chris 2026-12-01: all PCBs black (docs/bom.md B2)", False),
    "flex_ccs": ("#d98c1a", "Chris 2026-12-01: flex keeps its orange coverlay (docs/bom.md B3)", False),
    "bms_hdr_j1": ("#d8cfb8", "Hirose FH12: maker's standard beige housing", True),
    "bms_hdr": (NYLON, "Molex Mini-Fit Jr 5569: maker's standard natural nylon", True),
    "ledboard_hdr": (NYLON, "Molex Mini-Fit Jr header: maker's standard natural nylon", True),
    "bms_usbc": ("#c0c2c4", "GCT USB4105: maker's standard metal shell", True),
    "bms_esp32": ("#c0c2c4", "ESP32-S3-WROOM-1U: maker's standard metal shield", True),
    "bms_f20": ("#c9c9c2", "Schurter SPT 5x20 glass fuse in Keystone 3517 clips: tin-plated clips", True),
    "bms_": (BLACK, "board parts: maker's standard black body", True),
    "ant_whip": (BLACK, "Abracon PRO-EX-348: black", True),
    "ant_bulkhead": ("#c9a94a", "TE Linx CSI-RGFB-300-UFFR RP-SMA jack: maker's standard gold-plated brass", True),
    "ant_nut": ("#c9a94a", "RP-SMA nut: maker's standard plated brass", True),
    "ant_insul": (NYLON, "docs/bom.md P16: Keystone 7687 nylon shoulder washer", False),
    "panel_inlet": (BLACK, "Schurter 6100-3: maker's standard black", True),
    "panel_outlet_hs": (BLACK, "Qualtek Q2-F3X-1/4 heat-shrink, black", False),
    "panel_outlet": (BLACK, "Qualtek 738W-X2/35: colour not read", True),
    "panel_pushbutton": (SS, "E-Switch PV1F240SS: stainless anti-vandal body (the SS in the MPN)", True),
    "plug_pp45_pos": ("#c0282e", "docs/bom.md P12: Anderson 1327, red", False),
    "plug_pp45_neg": (BLACK, "docs/bom.md P12: Anderson 1327G6, black", False),
    "plug_j": (NYLON, "Molex 39-01-20x0: maker's natural nylon (the black version is 39-01-3105, docs/tesla-shunt.md)", True),
    "plug_led": (NYLON, "Molex 39-01-2040: maker's natural nylon", True),
    "plug_cn": (NYLON, "JST XHP / VHR: maker's standard natural nylon", True),
    "plug_c13": (BLACK, "L-com ACPWRC-C13LR: maker's standard black", True),
    "plug_relay": (TIN, "6.3 mm FASTON receptacles: tin-plated (boot colour not chosen)", True),
    "lug_pos": (TIN, "Panduit PN10-56R-D: Pan-Term tin-plated copper ring", True),
    "lug_neg": (TIN, "Panduit PN10-56R-D: tin-plated copper", True),
    "ring_": (TIN, "Panduit PN18-56R-C / M3 ring: tin-plated copper", True),
    "pe_ring_F": (TIN, HW + " S18: Panduit PN18-8R-C, tin-plated copper", False),
    "lid_pe_ring": (TIN, HW + " S18: Panduit PN18-8R-C, tin-plated copper", False),
    "pe_ring": (TIN, "ring terminals: tin-plated copper", True),
    "w_a2_l": (BLACK, "cable sheet C16: L black", False), "w_a2_n": ("#f2f2f2", "cable sheet C16: N white", False), "w_a2_fg": ("#2e8b57", "cable sheet C16: FG green/yellow, drawn plain green", False),
    "w_a1_ac_rib": (BLACK, "cable sheet C15: L black and N white side by side, drawn as one", False),
    "w_ring": (BLACK, "docs/harnesses.md: adhesive heat shrink over the DC ring barrels; colour not chosen", True),
    "lid_pe_barrel": ("#c8102e", "Panduit PN18 insulated ring, red for 22-18 AWG", True),
    "w_pe_brl": ("#c8102e", "Panduit PN18 insulated ring, red for 22-18 AWG", True),
    "tie_": (NYLON, HW + " C5: Panduit PLT1M-C natural nylon 6/6", False),
}
COLOR_NAMES = {"red": "#c8102e", "black": "#1a1a1a", "white": "#f2f2f2", "orange": "#f28c28", "yellow": "#f2c80f", "blue": "#1f5fbf",
               "green": "#2e8b57", "violet": "#7b3fa0", "grey": "#8c8c8c", "gray": "#8c8c8c", "brown": "#6b4423", "green/yellow": "#8db600"}
def colour_hex(name):
    n = re.sub(r"\s*\(.*\)", "", name or "").strip().lower()
    if n in COLOR_NAMES:
        return COLOR_NAMES[n]
    base = n.split(" /")[0].split("/")[0].strip()                  # "yellow / black stripe" -> yellow
    return COLOR_NAMES.get(n.replace(" ", ""), COLOR_NAMES.get(base))

def real_colour(n):
    k = max((k for k in REAL if n == k or n.startswith(k)), key=len, default=None)
    return REAL[k] if k else None

# ------------------------------------------------------------------ harnesses: wire node -> (cable, sheet pins, from text, from part, to text, to part, conductors)
# cable ids and ends: docs/harness-pinouts/harness-pinouts.md, docs/harnesses.md, cad/render_harness17.py; render colours: render_tower17_plain.MAT
CABLE_INFO = {  # id: (what it does, colour, other parts of the cable (prefixes))
    "C01": ("Shunt cable: the BMS reads the Tesla shunt over 5 V SPI and its overcurrent flag", "#2FA84F", ("plug_j2", "tie_w_h1_shunt")),
    "C02": ("Power taps: B+, LOAD+ and pack negative to the BMS (fused on the board, F201 5 A, F202 2 A)", "#E04848", ("plug_j3", "ring_pos_bplus", "ring_pos_load", "ring_neg_gnd", "w_ring_bplus", "w_ring_load", "w_ring_gnd", "tie_post_bplus")),
    "C03": ("IMD chassis reference: the insulation monitor's earth point", "#7AC943", ("ring_chassis_bms", "w_ring_chassis_bms", "pe_ring_RA1", "w_pe_brl_RA1")),
    "C04": ("Contactor coil drive: BMS J4 to the GV141BAX coil leads", "#E8C22E", ("plug_j4", "tie_w_h3_coil")),
    "C05": ("Charger relay coil and AC sense", "#E8C22E", ("plug_j6", "plug_relay_85", "plug_relay_86", "tie_w_h3_relay_86")),
    "C06": ("Inverter remote: a dry contact on the BMS holds the inverter off", "#E8C22E", ("plug_j7", "plug_cn301", "tie_w_h3_cn301")),
    "C07": ("Lid wake button", "#2A6FD0", ("plug_j8", "tie_w_h4_btn")),
    "C08": ("LED link: 5 V, data and ground to the front LED board", "#2A6FD0", ("plug_j5", "plug_led", "tie_w_h4_led")),
    "C09": ("Inverter fan power from the inverter's CN100", "#9B59B6", ("plug_cn100",)),
    "C10": ("Charger + to relay pin 30", "#D0222A", ("plug_relay_30",)),
    "C11": ("Charger + after the relay to the 2151 charger stud (30 A MRBF)", "#D0222A", ("plug_relay_87", "lug_pos_chg", "tie_shelf")),
    "C12": ("Charger - to shunt node B", "#151517", ("lug_neg_chg",)),
    "C13": ("Inverter + from the 2151 inverter stud (50 A MRBF)", "#D0222A", ("plug_pp45_pos", "lug_pos_inv")),
    "C14": ("Inverter - to shunt node B", "#151517", ("plug_pp45_neg", "lug_neg_inv")),
    "C15": ("Mains in: lid IEC C14 inlet to the charger's AC inlet", "#EDEDED", ("plug_c13", "tie_w_a1_ac_in", "w_a1_ac_rib")),
    "C16": ("Mains out: inverter CN500 soldered onto the lid NEMA 5-15R outlet's lugs", "#EDEDED", ("plug_cn500", "panel_outlet_hs_l", "panel_outlet_hs_n", "tie_w_a2_lugs", "w_a2_l", "w_a2_n", "w_a2_fg")),
    "C17": ("PE (earth) bonds: inlet, outlet and charger to the lid's earth stud, one chassis lead from there to the front stud, shell jumpers", "#3AA655", ("lid_pe_ring_out", "lid_pe_ring_in", "lid_pe_ring_chg", "lid_pe_ring_ch", "lid_pe_barrel_out", "lid_pe_barrel_in", "lid_pe_barrel_chg", "lid_pe_barrel_ch", "tie_w_a3_pe_ch", "pe_ring_F1", "pe_ring_F2", "pe_ring_RA2", "pe_ring_RB", "pe_ring_BF", "pe_ring_BR", "pe_ring_AR", "w_pe_brl_F1", "w_pe_brl_F2", "w_pe_brl_RA2", "w_pe_brl_RB", "w_pe_brl_BF", "w_pe_brl_BR", "w_pe_brl_AR")),
    "H7": ("Wi-Fi antenna coax: ESP32 U.FL to the RP-SMA jack in the lid (bought pigtail, not a cable sheet)", "#00B8D4", ()),
}
J = "BMS {j} ({h} header; cable plug Molex {p})"
RUNS = {  # node: (cable, sheet pins (ap), from text, from part, to text, to part)
    "w_h1_shunt": ("C01", None, J.format(j="J2", h="Mini-Fit Jr 2x4", p="39-01-2080"), "plug_j2", "Tesla shunt module PCB, wires soldered to the board (stripped and tinned ends)", "shunt_pcb"),
    "w_h2_bplus_a": ("C02", ["2"], "BMS J3 pin 2 (Mini-Fit Jr 2x3; plug Molex 39-01-2060)", "plug_j3", "B+: M8 ring (TE 34114, bare, barrel wrapped in Kapton) on the 5191 strap-top stud, under the Z-strap top nut", "ring_pos_bplus"),
    "w_h2_load_a": ("C02", ["4"], "BMS J3 pin 4 (Mini-Fit Jr 2x3; plug Molex 39-01-2060)", "plug_j3", "LOAD+: M8 ring (Panduit PN18-56R-C) on the Blue Sea 2151 inverter stud", "ring_pos_load"),
    "w_h2_gnd": ("C02", ["6"], "BMS J3 pin 6 (Mini-Fit Jr 2x3; plug Molex 39-01-2060)", "plug_j3", "GND: M8 ring (Panduit PN18-56R-C) on the shunt node-A nut (pack negative)", "ring_neg_gnd"),
    "w_h2b_chassis": ("C03", None, "BMS plated hole H201 (chassis), M3 ring", "ring_chassis_bms", "Rear plate -y S-M3-0 bond nut, first M3 ring", "pe_ring_RA1"),
    "w_h3_coil": ("C04", None, "BMS J4 (Mini-Fit Jr 2x1; plug Molex 39-01-2020)", "plug_j4", "Gigavac GV141BAX coil X1 / X2: its own 38 cm flying leads, joined to C04's free ends with TE CWT-9002 solder sleeves", "contactor_gv141bax"),
    "w_h3_relay_86": ("C05", ["1"], "BMS J6 pin 1 (Mini-Fit Jr 2x3; plug Molex 39-01-2060)", "plug_j6", "Charger relay pin 86, coil + (6.3 mm FASTON receptacle)", "plug_relay_86"),
    "w_h3_relay_85": ("C05", ["3"], "BMS J6 pin 3 (Mini-Fit Jr 2x3; plug Molex 39-01-2060)", "plug_j6", "Charger relay pin 85, coil - drive (6.3 mm FASTON receptacle)", "plug_relay_85"),
    "w_h5_acsense_a": ("C05", ["5"], "BMS J6 pin 5, AC sense (Mini-Fit Jr 2x3; plug Molex 39-01-2060)", "plug_j6", "Charger relay pin 30, piggyback FASTON on C10's tab", "plug_relay_30"),
    "w_h3_cn301": ("C06", None, "BMS J7 (Mini-Fit Jr 2x1; plug Molex 39-01-2020)", "plug_j7", "Inverter NTS-400P CN301 remote input (JST XHP-2)", "plug_cn301"),
    "w_h4_btn": ("C07", None, "BMS J8 (Mini-Fit Jr 2x1; plug Molex 39-01-2020)", "plug_j8", "Lid wake button E-Switch PV1F240SS, leads soldered and booted (150 mm service loop)", "panel_pushbutton"),
    "w_h4_led": ("C08", None, "BMS J5 (Mini-Fit Jr 2x2; plug Molex 39-01-2040)", "plug_j5", "LED board J1 (Mini-Fit Jr 2x2; plug Molex 39-01-2040)", "plug_led"),
    "w_h6_fan": ("C09", None, "80 mm fan SameSky CFM-8015CF-130-301, its own 26 AWG leads", "fan_8015", "Inverter CN100 fan header (JST XHP-3)", "plug_cn100"),
    "w_p1a": ("C10", None, "Charger NPB-360-12TB V+ screw terminal, bare strands 12-13 mm, 1.5 N·m", "term_chg_tb", "Charger relay pin 30 (6.3 mm piggyback FASTON)", "plug_relay_30"),
    "w_p1b": ("C11", None, "Charger relay pin 87 (6.3 mm FASTON)", "plug_relay_87", "Blue Sea 2151 charger stud, M8 ring Panduit PN10-56R-D", "lug_pos_chg"),
    "w_p2": ("C12", None, "Charger NPB-360-12TB V- screw terminal, bare strands 12-13 mm, 1.5 N·m", "term_chg_tb", "Shunt node B, Panduit PN10-56R-D straight M8 ring, pointing to the front corner", "lug_neg_chg"),
    "w_p3b": ("C13", None, "Inverter NTS-400P DC +, upper socket (Anderson PP45 1327 red)", "plug_pp45_pos", "Blue Sea 2151 inverter stud, second M8 ring Panduit PN10-56R-D", "lug_pos_inv_b"),
    "w_p4b": ("C14", None, "Inverter NTS-400P DC -, upper socket (Anderson PP45 1327G6 black)", "plug_pp45_neg", "M4 screw in the - rail, load side of the shunt, ring Panduit PN10-8R-L", "lug_neg_inv_b"),
    "w_p3": ("C13", None, "Inverter NTS-400P DC + (Anderson PP45 1327 red)", "plug_pp45_pos", "Blue Sea 2151 inverter stud, M8 ring Panduit PN10-56R-D", "lug_pos_inv"),
    "w_p4": ("C14", None, "Inverter NTS-400P DC - (Anderson PP45 1327G6 black)", "plug_pp45_neg", "Shunt node B, Panduit PN10-56R-D straight M8 ring (stacked on C12's), lead up through the deck-2 notch", "lug_neg_inv"),
    "w_a1_ac_in": ("C15", None, "Lid IEC C14 inlet Schurter 6100-3 (3-144-633), L and N soldered and booted (150 mm service loop)", "panel_inlet_iec_c14", "Right-angle C13 L-com ACPWRC-C13LR plugged into the charger's AC inlet", "plug_c13"),
    "w_a2_ac_out": ("C16", None, "Inverter NTS-400P CN500 AC output (JST VHR-6N)", "plug_cn500", "Lid NEMA 5-15R outlet (Qualtek 738W-X2/35): L, N and FG soldered straight onto its lugs, L and N under heat-shrink", "panel_outlet_nema515"),
    "w_a3_pe_in": ("C17", ["splice:PE inlet"], "Panduit PN18-8R-C ring on the lid FH-M4-12 stud", "lid_pe_ring_in", "Lid inlet PE lug (Schurter 6100-3), soldered and booted", "panel_inlet_iec_c14"),
    "w_a3_pe_out": ("C17", ["splice:PE outlet"], "Panduit PN18-8R-C ring on the lid FH-M4-12 stud", "lid_pe_ring_out", "Outlet G lug, soldered together with C16 FG", "panel_outlet_nema515"),
    "w_a3_pe_ch": ("C17", ["splice:PE chassis"], "Panduit PN18-8R-C ring on the lid FH-M4-12 stud", "lid_pe_ring_ch", "Front-plate FH-M4-12 PE stud, first ring F1 (Panduit PN18-8R-C), tied along A1", "pe_ring_F1"),
    "w_a1_pe": ("C15", ["splice:PE charger"], "Panduit PN18-8R-C ring on the lid FH-M4-12 stud", "lid_pe_ring_chg", "Charger C13 PE screw; the model shows the tail from where A1's own PE conductor leaves the A1 bundle by the inlet (the rest runs inside A1)", "plug_c13"),
    "w_pe_bf": ("C17", ["BF ring"], "Body B front wall S-M3-0 nut, M3 ring", "pe_ring_BF", "Front-plate FH-M4-12 PE stud, second ring (Panduit PN18-8R-C)", "pe_ring_F2"),
    "w_pe_la": ("C17", ["AR ring"], "Body A rear wall S-M3-0 nut, M3 ring", "pe_ring_AR", "Rear plate -y S-M3-0 nut, second M3 ring", "pe_ring_RA2"),
    "w_pe_lb": ("C17", ["BR ring"], "Body B rear wall S-M3-0 nut, M3 ring", "pe_ring_BR", "Rear plate +y S-M3-0 nut, M3 ring", "pe_ring_RB"),
    "w_h7_coax": ("H7", None, "ESP32-S3-WROOM-1U U.FL on the BMS board", "bms_esp32", "RP-SMA bulkhead jack in the lid (to the Abracon PRO-EX-348 antenna)", "ant_bulkhead"),
}
# per run: short title (<= 32), and per end a short label (<= 28) and a stable id shared by every run ending at the same physical point
# (same terminal; a second ring stacked on the same stud is its own point). node: (name, (from short, from id), (to short, to id))
RUN_META = {
    "w_h1_shunt": ("Shunt cable (8 wires)", ("BMS J2", "bms_j2"), ("Shunt module board", "shunt_board")),
    "w_h2_bplus_a": ("B+ tap", ("BMS J3", "bms_j3"), ("B+ stud (Z-strap top)", "bplus_ring")),
    "w_h2_load_a": ("LOAD+ tap", ("BMS J3", "bms_j3"), ("LOAD+ (2151 inverter stud)", "load_ring")),
    "w_h2_gnd": ("Ground tap", ("BMS J3", "bms_j3"), ("Shunt node A", "node_a_ring")),
    "w_h2b_chassis": ("IMD chassis reference", ("BMS hole H201", "bms_h201"), ("Rear plate -y nut, ring 1", "rear_a_ring1")),
    "w_h3_coil": ("Contactor coil leads", ("BMS J4", "bms_j4"), ("GV14 contactor coil", "contactor_coil")),
    "w_h3_relay_86": ("Relay coil +", ("BMS J6", "bms_j6"), ("Relay pin 86", "relay_86")),
    "w_h3_relay_85": ("Relay coil drive", ("BMS J6", "bms_j6"), ("Relay pin 85", "relay_85")),
    "w_h5_acsense_a": ("AC sense", ("BMS J6", "bms_j6"), ("Relay pin 30", "relay_30")),
    "w_h3_cn301": ("Inverter remote", ("BMS J7", "bms_j7"), ("Inverter CN301", "inv_cn301")),
    "w_h4_btn": ("Wake button leads", ("BMS J8", "bms_j8"), ("Lid wake button", "wake_button")),
    "w_h4_led": ("LED link", ("BMS J5", "bms_j5"), ("LED board J1", "led_j1")),
    "w_h6_fan": ("Fan leads", ("80 mm fan", "fan"), ("Inverter CN100", "inv_cn100")),
    "w_p1a": ("Charger + to relay", ("Charger V+", "charger_vpos"), ("Relay pin 30", "relay_30")),
    "w_p1b": ("Charger + to fuse", ("Relay pin 87", "relay_87"), ("2151 charger stud", "chg_stud_ring")),
    "w_p2": ("Charger -", ("Charger V-", "charger_vneg"), ("Shunt node B, ring 1", "node_b_ring1")),
    "w_p3b": ("Inverter + (2nd wire)", ("Inverter DC +, upper", "inv_dc_pos2"), ("2151 inverter stud", "inv_stud_ring2")),
    "w_p4b": ("Inverter - (2nd wire)", ("Inverter DC -, upper", "inv_dc_neg2"), ("- rail, M4 screw", "neg_rail_ring")),
    "w_p3": ("Inverter +", ("Inverter DC +", "inv_dc_pos"), ("2151 inverter stud", "inv_stud_ring")),
    "w_p4": ("Inverter -", ("Inverter DC -", "inv_dc_neg"), ("Shunt node B, ring 2", "node_b_ring2")),
    "w_a1_ac_in": ("Mains in (L, N)", ("Lid inlet L / N", "inlet_ln"), ("Charger C13 plug", "c13_plug")),
    "w_a2_ac_out": ("Mains out (L, N, earth)", ("Inverter CN500", "inv_cn500"), ("Lid outlet lugs", "outlet_lugs")),
    "w_a3_pe_in": ("Inlet earth lead", ("Earth point (lid stud)", "earth_point_in"), ("Inlet PE lug", "inlet_pe")),
    "w_a3_pe_out": ("Outlet earth lead", ("Earth point (lid stud)", "earth_point_out"), ("Outlet G lug", "outlet_earth")),
    "w_a3_pe_ch": ("Chassis earth lead", ("Earth point (lid stud)", "earth_point_ch"), ("Front stud, ring 1", "front_stud_ring1")),
    "w_a1_pe": ("Charger earth (in A1)", ("Earth point (lid stud)", "earth_point_chg"), ("Charger C13 earth", "c13_pe")),
    "w_pe_bf": ("Jumper: front plate to body B", ("Body B front wall", "body_b_front"), ("Front stud, ring 2", "front_stud_ring2")),
    "w_pe_la": ("Jumper: rear plate to body A", ("Body A rear wall", "body_a_rear"), ("Rear plate -y nut, ring 2", "rear_a_ring2")),
    "w_pe_lb": ("Jumper: body B to rear plate", ("Body B rear wall", "body_b_rear"), ("Rear plate +y nut", "rear_b_ring")),
    "w_h7_coax": ("Antenna coax", ("ESP32 U.FL", "esp32_ufl"), ("Lid RP-SMA jack", "antenna_jack")),
}

# real OD [mm] where the tube is one conductor (cable sheet wire type, mid of its OD range); bundles keep the modelled bundle radius
SINGLE_WT = {"w_p1a": "P10", "w_p1b": "P10", "w_p2": "F10", "w_p3": "F10", "w_p4": "F10", "w_p3b": "F10", "w_p4b": "F10", "w_h2_bplus_a": "A18", "w_h2_load_a": "A18", "w_h2_gnd": "A18",
             "w_h2b_chassis": "A22", "w_h3_relay_86": "S20", "w_h3_relay_85": "S20", "w_h5_acsense_a": "P18", "w_a3_pe_in": "A18", "w_a3_pe_out": "A18",
             "w_a3_pe_ch": "A18", "w_a1_pe": "A18", "w_pe_bf": "A18", "w_pe_la": "A18", "w_pe_lb": "A18"}
COAX_OD = 1.13          # TE Linx CSI-RGFB-300-UFFR, 1.13 mm coax (docs/harnesses.md H7)

def load_sheets(path):
    """pcb's cable sheets: {cable id: cable dict}, WIRES, REV. Read like docs/harness-pinouts/src/build.py (exec up to __main__)."""
    try:
        src = open(path).read()
        g = {"__name__": "ms", "__file__": path}
        cwd = os.getcwd(); os.chdir(os.path.dirname(path))
        try:
            exec(compile(src[:src.index('if __name__ == "__main__":')], path, "exec"), g)
        finally:
            os.chdir(cwd)
        return {c["id"]: c for c in g["CABLES"]}, g["WIRES"], g["REV"]
    except Exception as e:
        print(f"WARNING cable sheets not read ({path}): {e}; harness pin data left out")
        return {}, {}, None

# ------------------------------------------------------------------ geometry
def tube(pts, r, sides):
    """Closed tube along a polyline: rings from parallel-transport frames, flat end caps. Returns trimesh."""
    p = np.asarray(pts, float)
    keep = [0] + [i for i in range(1, len(p)) if np.linalg.norm(p[i] - p[[0] + list(range(i))][-1]) > 1e-6]
    p = p[keep]
    d = np.diff(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
    t = np.vstack([d[0], d[:-1] + d[1:], d[-1]]) if len(d) > 1 else np.vstack([d[0], d[0]])
    t /= np.linalg.norm(t, axis=1)[:, None]
    a = np.array([0, 0, 1.0]) if abs(t[0][2]) < 0.9 else np.array([1.0, 0, 0])
    u = np.cross(t[0], a); u /= np.linalg.norm(u)
    U = [u]
    for i in range(1, len(p)):
        u = U[-1] - t[i] * (U[-1] @ t[i]); u /= np.linalg.norm(u); U.append(u)
    U = np.array(U); V = np.cross(t, U)
    ang = np.linspace(0, 2 * math.pi, sides, endpoint=False)
    ring = p[:, None, :] + r * (np.cos(ang)[None, :, None] * U[:, None, :] + np.sin(ang)[None, :, None] * V[:, None, :])
    verts = ring.reshape(-1, 3)
    n = len(p); f = []
    for i in range(n - 1):
        for k in range(sides):
            a0, a1 = i * sides + k, i * sides + (k + 1) % sides
            b0, b1 = a0 + sides, a1 + sides
            f += [(a0, b0, b1), (a0, b1, a1)]
    c0, c1 = len(verts), len(verts) + 1
    verts = np.vstack([verts, p[0], p[-1]])
    for k in range(sides):
        f.append((c0, (k + 1) % sides, k))
        f.append((c1, (n - 1) * sides + k, (n - 1) * sides + (k + 1) % sides))
    m = trimesh.Trimesh(verts, np.array(f), process=True)
    if m.volume < 0:
        m.invert()
    return m

def decimate(m, reduction, tol, n_samples=20000):
    """fast_simplification with acceptance: closed stays closed, Euler number unchanged, sampled deviation <= tol [mm]."""
    import fast_simplification as fs
    for red in (reduction, reduction * 0.75, reduction * 0.5):
        v, f = fs.simplify(m.vertices.astype(np.float32), m.faces.astype(np.int32), target_reduction=red)
        d = trimesh.Trimesh(v.astype(float), f, process=True)
        if m.is_watertight and not d.is_watertight:
            continue
        if d.euler_number != m.euler_number:
            continue
        s, _ = trimesh.sample.sample_surface(m, n_samples, seed=1)
        _, dist, _ = trimesh.proximity.closest_point(d, s)
        if dist.max() <= tol:
            return d, red, float(dist.max())
    return m, 0.0, 0.0

def decim_rule(name, group, nf):
    """(reduction, tolerance mm) or None: fasteners coarse, the hole-grid plates and other big parts moderate."""
    if name.startswith("w_") or nf < 3000:
        return None
    if group == "fasteners":
        return (0.8, 0.4)
    if name.startswith("plate_"):
        return (0.8, 0.3)
    if nf > 8000:
        return (0.6, 0.15)
    return None

def anchor_on(m, offset=None):
    """Surface point near the top centre of the bbox (closest mesh point to a point just above it)."""
    lo, hi = m.bounds
    q = np.array([[(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[2] + 1.0]]) if offset is None else np.array([offset])
    cp, d, _ = trimesh.proximity.closest_point(m, q)
    return cp[0]

def shaded(m):
    """vertices split at 30 deg creases; returns (positions float32, normals float32, faces)."""
    s = trimesh.graph.smooth_shade(m, angle=math.radians(30), facet_minarea=None)
    return s.vertices.astype(np.float32), s.vertex_normals.astype(np.float32), s.faces.astype(np.int64)

# ------------------------------------------------------------------ GLB writer (no materials; optional int8 normals with KHR_mesh_quantization)
def write_glb(path, meshes, nodes, normals="float"):
    """meshes: list of (name, pos f32 Nx3, nrm f32 Nx3, faces); nodes: list of (name, mesh index, translation or None)."""
    blob = bytearray(); views, accs, gmeshes = [], [], []
    def add(data, target, stride=None):
        while len(blob) % 4:
            blob.append(0)
        off = len(blob); blob.extend(data)
        v = {"buffer": 0, "byteOffset": off, "byteLength": len(data)}
        if target:
            v["target"] = target
        if stride:
            v["byteStride"] = stride
        views.append(v); return len(views) - 1
    for name, pos, nrm, fc in meshes:
        bv = add(pos.astype("<f4").tobytes(), 34962)
        accs.append({"bufferView": bv, "componentType": 5126, "count": len(pos), "type": "VEC3",
                     "min": [float(x) for x in pos.min(0)], "max": [float(x) for x in pos.max(0)]})
        attrs = {"POSITION": len(accs) - 1}
        if normals == "float":
            bv = add(nrm.astype("<f4").tobytes(), 34962)
            accs.append({"bufferView": bv, "componentType": 5126, "count": len(nrm), "type": "VEC3"}); attrs["NORMAL"] = len(accs) - 1
        elif normals == "int8":
            q = np.zeros((len(nrm), 4), np.int8); q[:, :3] = np.clip(np.round(nrm * 127), -127, 127)
            bv = add(q.tobytes(), 34962, stride=4)
            accs.append({"bufferView": bv, "componentType": 5120, "normalized": True, "count": len(nrm), "type": "VEC3"}); attrs["NORMAL"] = len(accs) - 1
        idx = fc.reshape(-1)
        small = len(pos) < 65536
        bv = add(idx.astype("<u2" if small else "<u4").tobytes(), 34963)
        accs.append({"bufferView": bv, "componentType": 5123 if small else 5125, "count": len(idx), "type": "SCALAR"})
        gmeshes.append({"name": name, "primitives": [{"attributes": attrs, "indices": len(accs) - 1, "mode": 4}]})
    gnodes = []
    for name, mi, tr in nodes:
        nd = {"name": name, "mesh": mi}
        if tr is not None:
            nd["translation"] = [float(x) for x in tr]
        gnodes.append(nd)
    while len(blob) % 4:
        blob.append(0)
    js = {"asset": {"version": "2.0", "generator": "main-battery cad/export_web17.py"}, "scene": 0,
          "scenes": [{"name": "Claude battery pack v17", "nodes": list(range(len(gnodes)))}], "nodes": gnodes, "meshes": gmeshes,
          "accessors": accs, "bufferViews": views, "buffers": [{"byteLength": len(blob)}]}
    if normals == "int8":
        js["extensionsUsed"] = ["KHR_mesh_quantization"]; js["extensionsRequired"] = ["KHR_mesh_quantization"]
    jb = json.dumps(js, separators=(",", ":")).encode()
    jb += b" " * ((4 - len(jb) % 4) % 4)
    total = 12 + 8 + len(jb) + 8 + len(blob)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total))
        f.write(struct.pack("<II", len(jb), 0x4E4F534A)); f.write(jb)
        f.write(struct.pack("<II", len(blob), 0x004E4942)); f.write(bytes(blob))
    return total

# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stl", default=os.path.join(HERE, "out_tower17", "stl"))
    ap.add_argument("--paths", default=os.path.join(HERE, "harness17_paths.json"))
    ap.add_argument("--out", default=os.path.join(REPO, "versions", "v17-option-d", "web3d"))
    ap.add_argument("--sheets", default=MS)
    ap.add_argument("--normals", choices=("auto", "float", "int8", "none"), default="auto")
    ap.add_argument("--step", default=os.path.join(REPO, "versions", "v17-option-d", "claude_battery_pack_v17_assembly.step"),
                    help="the STEP of the same build as the STLs (written into the manifest as 'step')")
    ap.add_argument("--check-image", default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    stls = sorted(glob.glob(os.path.join(a.stl, "*.stl")))
    assert stls, f"no STLs in {a.stl}"
    PATHS = json.load(open(a.paths))
    CAB, WIRES, REV = load_sheets(a.sheets)

    names = [os.path.basename(s)[:-4] for s in stls]
    for leg, what in (("l", "live (L), under heat-shrink"), ("n", "neutral (N), under heat-shrink"), ("fg", "earth (FG)")):   # MB-47: C16's three ends at the outlet
        P.setdefault(f"w_a2_{leg}", ("harnesses", "wire", f"C16 {what} lead soldered onto the outlet lug", "C16 leg from the tie to the Qualtek 738W-X2/35 lug."))
    unknown = [n for n in names if n not in P and n not in RUNS]
    for n in unknown:                                  # new part in a later model: keep it, flag it
        print(f"WARNING no label for {n}: put in group 'harnesses' if w_*, else 'fasteners'")
        P[n] = ("harnesses" if n.startswith(("w_", "tie_", "plug_")) else "fasteners", "wire" if n.startswith("w_") else "fastener", n.replace("_", " "), None)

    # wire OD per node
    def wire_od(n):
        if n in SINGLE_WT and SINGLE_WT[n] in WIRES and WIRES[SINGLE_WT[n]].get("od"):
            lo, hi = WIRES[SINGLE_WT[n]]["od"]; return round((lo + hi) / 2, 2), f"cable sheet wire {SINGLE_WT[n]} ({WIRES[SINGLE_WT[n]]['txt']})"
        if n == "w_h7_coax":
            return COAX_OD, "1.13 mm coax (TE Linx CSI-RGFB-300-UFFR)"
        return round(2 * PATHS[n]["r"], 2), "modelled bundle envelope (harness17 rb(): 0.6 d sqrt(n) + 0.3)"

    # ---- load, dedupe (identical up to translation), decimate
    raw, key_of, uniq = {}, {}, {}
    for s, n in zip(stls, names):
        if n in PATHS and n in RUNS:
            od, _ = wire_od(n)
            m = tube(PATHS[n]["pts"], od / 2, 16 if od >= 2.5 else 12)
            raw[n] = (m, np.zeros(3)); key_of[n] = "tube:" + n; uniq["tube:" + n] = [n]
            continue
        m = trimesh.load(s, force="mesh"); m.merge_vertices()
        o = m.vertices.min(0)
        k = hashlib.sha1(m.faces.astype(np.int64).tobytes() + np.round(m.vertices - o, 3).tobytes()).hexdigest()
        raw[n] = (m, o); key_of[n] = k; uniq.setdefault(k, []).append(n)
    meshes, mesh_index, info = [], {}, {}
    total_in = total_out = 0
    for k, members in uniq.items():
        n0 = members[0]; m, o = raw[n0]
        local = trimesh.Trimesh(m.vertices - o, m.faces, process=False)
        nf = len(local.faces); total_in += nf * len(members)
        rule = decim_rule(n0, P.get(n0, ("", ""))[0], nf)
        red = dev = 0.0
        if rule:
            local, red, dev = decimate(local, *rule)
        pos, nrm, fc = shaded(local)
        total_out += len(local.faces) * len(members)
        mesh_index[k] = len(meshes)
        meshes.append((n0 if len(members) == 1 else n0 + "_mesh", pos, nrm, fc))
        for n in members:
            info[n] = dict(mesh=local, origin=raw[n][1], red=red, dev=dev, watertight=bool(local.is_watertight), shared=len(members))
    nodes = [(n, mesh_index[key_of[n]], info[n]["origin"] if np.any(info[n]["origin"]) else None) for n in names]

    glb = os.path.join(a.out, "pack.glb")
    mode = a.normals
    if mode == "auto":
        size = write_glb(glb, meshes, nodes, "float")
        if size > 14e6:
            size = write_glb(glb, meshes, nodes, "int8"); mode = "int8"
        else:
            mode = "float"
    else:
        size = write_glb(glb, meshes, nodes, mode)
    print(f"pack.glb {size / 1e6:.2f} MB, {len(nodes)} nodes, {len(meshes)} meshes, triangles {total_in} -> {total_out}, normals {mode}")

    # ---- manifest
    def r1(v):
        return [round(float(x), 1) for x in v]
    parts = []
    for n in names:
        m, o = info[n]["mesh"], info[n]["origin"]
        if n in RUNS:
            cid = RUNS[n][0]
            pts = np.array(PATHS[n]["pts"]); mid = pts[len(pts) // 2]
            od, _ = wire_od(n)
            anc = anchor_on(m, offset=mid + np.array([0, 0, od]))
            e = dict(node=n, group="harnesses", function="wire", label=f"{cid} wire: {CABLE_INFO[cid][0].split(':')[0]}",
                     color=CABLE_INFO[cid][1], harness=cid)
        else:
            g, fn, lab, note = P[n]
            anc = anchor_on(m) + o
            e = dict(node=n, group=g, function=fn, label=lab)
            if note:
                e["note"] = note
        e["anchor"] = r1(anc)
        lo, hi = m.bounds + o
        e["bbox"] = [r1(lo), r1(hi)]
        sa = standin(n, e["group"], e["function"])
        if sa:
            e["standin"] = sa
        if n not in RUNS:
            rc = real_colour(n)
            if rc is None:
                print(f"WARNING no real colour for {n}"); rc = ("#9aa0a6", "no source", True)
            e["real"], e["real_source"] = rc[0], rc[1]
            if rc[2]:
                if "standin" in e:
                    e["standin"] += " (colour assumed)"
                else:
                    e["real_note"] = "colour assumed"
        if not info[n]["watertight"]:
            e["open"] = True
        if info[n]["red"]:
            e["decimated"] = round(info[n]["red"], 3)
        parts.append(e)
    for e in parts:                                     # wire notes: the two ends
        if e["function"] == "wire" and e["node"] in RUNS:
            e["note"] = f"From {RUNS[e['node']][2]}; to {RUNS[e['node']][4]}."

    # ---- harnesses
    near = {}
    def dist(part, q):
        if part not in info:
            return np.array([1e9, 1e9])
        _, d, _ = trimesh.proximity.closest_point(info[part]["mesh"], np.array(q) - info[part]["origin"])
        return d
    def orient(n, pts):
        """path start at the from-part, end at the to-part: pick the direction with the smaller summed end distance."""
        fp, tp = RUNS[n][3], RUNS[n][5]
        df, dt = dist(fp, [pts[0], pts[-1]]), dist(tp, [pts[0], pts[-1]])
        keep = df[0] + dt[1] <= df[1] + dt[0]
        near[n] = (round(float(df[0] if keep else df[1]), 1), round(float(dt[1] if keep else dt[0]), 1))
        return (pts, False) if keep else (pts[::-1], True)
    def conductors(c, aps):
        out = []
        for w in (c or {}).get("wires", []):
            if w["net"] == "EMPTY":
                continue
            if aps is not None:
                ok = any((x.split(":", 1)[0] == w["ap"] and (":" not in x or x.split(":", 1)[1] == w["net"])) for x in aps)
                if not ok:
                    continue
            wt = WIRES.get(w["wire"], {})
            out.append(dict(pin=w["ap"], signal=w["net"], lands_on=w["bp"], awg=wt.get("awg"), wire=wt.get("txt"), colour=w["col"],
                            cut_length_mm=w["L"], tolerance=w["tol"], amps=w["amps"]))
        return out
    H, wire_real = {}, {}
    for n, (cid, aps, ft, fp, tt, tp) in RUNS.items():
        if n not in PATHS or n not in info:
            print(f"WARNING harness run {n} has no path or no STL"); continue
        pts, flipped = orient(n, [list(map(float, q)) for q in PATHS[n]["pts"]])
        c = CAB.get(cid)
        cond = conductors(c, aps)
        od, od_src = wire_od(n)
        nm_, (fs_, fid), (ts_, tid) = RUN_META[n]
        run = dict(node=n, name=nm_, **{"from": dict(text=ft, short=fs_, id=fid, part=fp, pt=r1(pts[0]))},
                   to=dict(text=tt, short=ts_, id=tid, part=tp, pt=r1(pts[-1])),
                   length_mm=round(PATHS[n]["length"], 1), od_mm=od, od_source=od_src)
        cuts = sorted({x["cut_length_mm"] for x in cond if x["cut_length_mm"]})
        if cuts:
            run["cut_length_mm"] = cuts[0] if len(cuts) == 1 else cuts
        awgs = sorted({x["awg"] for x in cond if x["awg"]}, reverse=True)
        run["gauge"] = " / ".join(f"{g} AWG" for g in awgs) if awgs else ("1.13 mm coax" if n == "w_h7_coax" else "")
        run["colours"] = [x["colour"] for x in cond]
        run["conductors"] = cond
        run["path"] = [r1(q) for q in pts]
        if n == "w_h3_coil":
            run["note"] = ("The routed tube is the GV14's own 380 mm coil leads from the coil to J4 (their gauge is not stated by Sensata ⚠️); "
                           "C04 is the 130 mm 22 AWG adapter from J4, joined to them by TE CWT-9002 solder sleeves.")
        if n == "w_h6_fan":
            run["note"] = "The fan's own leads, cut to 110 mm and crimped into the XHP-3 by the vendor."
        if n == "w_h7_coax":
            run["cut_length_mm"] = 300; run["note"] = "Bought pigtail, 300 +/- 4.5 mm U.FL plug to bulkhead hex; not cut (route 285 + 15 rigid tail)."
        if n == "w_a1_ac_in":
            run["note"] = "L and N; the charger PE (w_a1_pe, C17) breaks out of this bundle."
        for x in cond:
            x["colour_hex"] = colour_hex(x["colour"])
        cols = [x["colour"] for x in cond if colour_hex(x["colour"])]
        if n == "w_h3_coil":
            wreal = (COLOR_NAMES["black"], "Sensata GV14 rev 28-Apr-2022 p. 5 (docs/harnesses.md): own leads red X1+ / black X2-, shown black", False)
        elif n == "w_h7_coax":
            wreal = ("#3a3a3a", "TE Linx CSI-RGFB-300-UFFR 1.13 mm coax: maker's standard dark jacket", True)
        elif len(set(cols)) == 1:
            wreal = (colour_hex(cols[0]), f"pcb cable sheets rev {REV}: {re.sub(r'[ ]*[(].*[)]', '', cols[0])}", False)
        elif cols:
            cnt = {c: cols.count(c) for c in cols}; top = max(cnt.values())
            pick = [c for c in cols if cnt[c] == top]
            pick = next((c for c in pick if colour_hex(c) == COLOR_NAMES["black"]), pick[0])
            names = ", ".join(dict.fromkeys(re.sub(r"[ ]*[(].*[)]", "", c) for c in cols))
            wreal = (colour_hex(pick), f"pcb cable sheets rev {REV}: bundle of {len(cols)} ({names}), no jacket; dominant colour shown", False)
        else:
            wreal = ("#9aa0a6", "no cable sheet colour", True)
        wire_real[n] = wreal
        h = H.setdefault(cid, dict(id=cid, name=CABLE_INFO[cid][0], color=CABLE_INFO[cid][1], nodes=[], parts=list(CABLE_INFO[cid][2]), runs=[]))
        if c:
            h.update(sheet_name=c["name"], status=c["status"], end_a=c["a"], end_b=c["b"], sheet_rev=REV)
        h["nodes"].append(n); h["runs"].append(run)
    for cid, h in H.items():
        r0 = h["runs"][0]
        h["from"] = {k: r0["from"][k] for k in ("text", "short", "id", "pt")}
        h["to"] = {k: r0["to"][k] for k in ("text", "short", "id", "pt")}
        if len(h["runs"]) > 1:
            h["to"]["text"] = "; ".join(r["to"]["text"] for r in h["runs"])
        h["length_mm"] = round(sum(r["length_mm"] for r in h["runs"]), 1) if len(h["runs"]) > 1 else r0["length_mm"]
        for k in ("cut_length_mm", "gauge", "od_mm"):
            if k in r0 and len(h["runs"]) == 1:
                h[k] = r0[k]
        h["colours"] = [c for r in h["runs"] for c in r["colours"]]
        if len(h["runs"]) == 1 and r0.get("note"):
            h["note"] = r0["note"]
    for e in parts:                                   # wires: insulation colour from the cable sheets
        if e["node"] in wire_real:
            hx, src, assumed = wire_real[e["node"]]
            e["real"], e["real_source"] = hx, src
            if assumed:
                if "standin" in e:
                    e["standin"] += " (colour assumed)"
                else:
                    e["real_note"] = "colour assumed"
    harness_order = sorted(H, key=lambda c: (c[0] != "C", int(c[1:])))

    try:
        ver = subprocess.run(["git", "-C", REPO, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
        dirty = bool(subprocess.run(["git", "-C", REPO, "status", "--porcelain", "cad"], capture_output=True, text=True).stdout.strip())
    except Exception:
        ver, dirty = "unknown", True
    stl_time = datetime.datetime.fromtimestamp(max(os.path.getmtime(s) for s in stls)).strftime("%Y-%m-%d %H:%M")
    man = dict(title="Claude battery pack v17 option D", version=ver, uncommitted_cad_changes=dirty, date=datetime.date.today().isoformat(),
               model_built=stl_time, units="mm", up="+z", model="pack.glb",
               axes="x = length (front +x), y = width, z = up; module centred at x = 0, body bottom at z = 0",
               step=os.path.abspath(a.step), step_exists=os.path.exists(a.step), normals=mode, cable_sheets_rev=REV,
               standin_note="parts with 'standin' are not the real shape (envelope, unconfirmed dimension or no maker CAD); the text says what",
               functions=FUNCTIONS,
               groups=[dict(id=g, name=nm, description=d, default=df, count=sum(1 for e in parts if e["group"] == g)) for g, nm, d, df in GROUPS],
               parts=parts, harnesses=[H[c] for c in harness_order])
    used = {e["function"] for e in parts}
    man["functions"] = {k: v for k, v in FUNCTIONS.items() if k in used}
    jp = os.path.join(a.out, "pack3d.json")
    json.dump(man, open(jp, "w"), indent=1, ensure_ascii=False)
    print(f"pack3d.json {os.path.getsize(jp) / 1e6:.2f} MB, {len(parts)} parts, {len(H)} harnesses")
    for n, d in near.items():                         # ends land on barrels / leads next to the named part: report, do not fail
        if max(d) > 12.0:
            print(f"NOTE {n}: path end to its named part: from {RUNS[n][3]} {d[0]} mm, to {RUNS[n][5]} {d[1]} mm")
    check(a.out, stls, a.check_image)

# ------------------------------------------------------------------ checks
def check(out, stls, image=None):
    glb = os.path.join(out, "pack.glb"); man = json.load(open(os.path.join(out, "pack3d.json")))
    sc = trimesh.load(glb, force="scene")
    gnames = set(sc.graph.nodes_geometry)
    stems = {os.path.basename(s)[:-4] for s in stls}
    mn = {e["node"] for e in man["parts"]}
    print(f"CHECK GLB mesh nodes {len(gnames)} vs STLs {len(stems)}: {'PASS' if gnames == stems else 'FAIL'}")
    print(f"CHECK manifest parts == GLB nodes: {'PASS' if mn == gnames else 'FAIL'} (missing in GLB {sorted(mn - gnames)}, missing in manifest {sorted(gnames - mn)})")
    import re
    bad = [n for n in gnames if not re.fullmatch(r"[A-Za-z0-9_-]+", n)]
    print(f"CHECK node names [A-Za-z0-9_-]: {'PASS' if not bad else 'FAIL ' + str(bad)}")
    wires = {e["node"] for e in man["parts"] if e["function"] == "wire"}
    hn = {n for h in man["harnesses"] for n in h["nodes"]} | {n for h in man["harnesses"] for n in h["parts"] if n in wires}     # legs of C15 / C16 are listed under parts, beside ring barrels that aren't wires
    print(f"CHECK harness nodes are wire parts: {'PASS' if hn == wires and hn <= gnames else 'FAIL'} ({len(hn)} wire nodes in {len(man['harnesses'])} harnesses)")
    noreal = [e["node"] for e in man["parts"] if not re.fullmatch(r"#[0-9a-fA-F]{6}", e.get("real", ""))]
    print(f"CHECK every part has a real colour: {'PASS' if not noreal else 'FAIL ' + str(noreal)}")
    gids = {g["id"] for g in man["groups"]}
    print(f"CHECK every part has a known group and function: {'PASS' if all(e['group'] in gids and e['function'] in man['functions'] for e in man['parts']) else 'FAIL'}")
    worst, far = 0.0, []
    meshes = {}
    for n in gnames:
        T, g = sc.graph[n]
        m = sc.geometry[g].copy(); m.apply_transform(T); meshes[n] = m
    for e in man["parts"]:
        m = meshes[e["node"]]
        _, d, _ = trimesh.proximity.closest_point(m, np.array([e["anchor"]]))
        worst = max(worst, float(d[0]))
        if d[0] > 1.0:
            far.append((e["node"], round(float(d[0]), 2)))
    print(f"CHECK anchors within 1 mm of their own mesh: {'PASS' if not far else 'FAIL ' + str(far)} (worst {worst:.3f} mm)")
    ends = []
    for h in man["harnesses"]:
        for r in h["runs"]:
            m = meshes[r["node"]]
            _, d, _ = trimesh.proximity.closest_point(m, np.array([r["from"]["pt"], r["to"]["pt"]]))
            ends.append(float(d.max()))
    print(f"CHECK harness end points on their tube: worst {max(ends):.2f} mm")
    E = [(r["node"], k, r[k]) for h in man["harnesses"] for r in h["runs"] for k in ("from", "to")]
    long_ = [r["node"] for h in man["harnesses"] for r in h["runs"] if len(r.get("name", "")) > 32 or not r.get("name")]
    long_ += [f"{n}.{k}" for n, k, e in E if not e.get("short") or len(e["short"]) > 28 or not e.get("id")]
    print(f"CHECK run names <= 32, end shorts <= 28, every end has an id: {'PASS' if not long_ else 'FAIL ' + str(long_)}")
    bad = []
    for i, (n1, k1, e1) in enumerate(E):
        for n2, k2, e2 in E[i + 1:]:
            d = float(np.linalg.norm(np.subtract(e1["pt"], e2["pt"])))
            if e1["id"] == e2["id"] and (d > 15.0 or e1["short"] != e2["short"]):
                bad.append(f"{e1['id']}: {n1}.{k1} / {n2}.{k2} {d:.1f} mm apart or shorts differ")
            if e1["id"] != e2["id"] and d <= 2.0:
                bad.append(f"{n1}.{k1} ({e1['id']}) and {n2}.{k2} ({e2['id']}) within {d:.1f} mm but different ids")
    print(f"CHECK end ids (same id = same point within 15 mm and same short; different ids > 2 mm apart): {'PASS' if not bad else 'FAIL ' + '; '.join(bad)}")
    openp = [e["node"] for e in man["parts"] if e.get("open")]
    nwt = []
    for n, m in meshes.items():                       # normals split the vertices at creases: merge them back before testing closure
        mm = m.copy(); mm.merge_vertices(merge_norm=True, merge_tex=True)
        if not mm.is_watertight:
            nwt.append(n)
    print(f"CHECK open parts flagged == non-watertight meshes: {'PASS' if set(openp) == set(nwt) else 'FAIL'} ({openp})")
    sz = os.path.getsize(glb) / 1e6
    print(f"CHECK pack.glb size {sz:.2f} MB (target < 15): {'PASS' if sz < 15 else 'FAIL'}")
    if image:
        render_check(meshes, man, image)

def render_check(meshes, man, image):
    import pyvista as pv
    pal = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22", "#17becf",
           "#aec7e8", "#ffbb78", "#98df8a", "#ff9896", "#c5b0d5"]
    gcol = {g["id"]: pal[i % len(pal)] for i, g in enumerate(man["groups"])}
    gdef = {g["id"]: g["default"] for g in man["groups"]}
    pl = pv.Plotter(off_screen=True, window_size=(1600, 1200)); pl.set_background("white")
    for e in man["parts"]:
        if gdef[e["group"]] == "hidden":
            continue
        m = meshes[e["node"]]
        col = e.get("color") if e["function"] == "wire" else gcol[e["group"]]
        pl.add_mesh(pv.wrap(m), color=col, opacity=0.15 if gdef[e["group"]] == "transparent" else 1.0, smooth_shading=False)
    pl.add_legend([[g["name"], gcol[g["id"]]] for g in man["groups"]], bcolor="white", face="rectangle", size=(0.22, 0.36), loc="lower left")
    pl.camera_position = [(560, -900, 620), (-40, 40, 200), (0, 0, 1)]
    pl.screenshot(image)
    print("wrote", image)

if __name__ == "__main__":
    main()

