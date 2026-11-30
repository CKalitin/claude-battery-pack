"""BMS placement: board outline, net classes, anchors (placed by hand), and a greedy cluster
placer for the supporting parts.

Board coordinates: mm, origin at the board's lower-left corner, +x to the pack's +x (front),
+y to the pack's +y. Pack coordinates = board + (-105, -20) (spec/interface.md §4; envelope from
main-battery 2026-11-29: x -105...+80, y -20...+45, board top z 317.1 on 1 mm standoffs).

Anchor spec:
  ("edge", side, along, rot)  connector whose courtyard sits flush on edge `side`
                              (left/right/top/bottom), centred at `along`, rotated `rot`
  (x, y, rot)                 courtyard centre at (x, y)
The placer then puts every other part as close as it can to the pads it connects to,
in priority order (decoupling first), with no courtyard overlaps.
"""
from __future__ import annotations

import math

BOARD = dict(w=160.0, h=65.0, corner_r=3.0)      # B26; placement itself is floor.py now
ORIGIN = (100.0, 100.0)          # KiCad position of the board's top-left corner
PACK_OFFSET = (-105.0, -20.0)

# width mm, clearance mm, via dia, via drill
NETCLASSES = {
    # HV clearance 0.5 mm: IPC-2221B B4 (solder-mask coated) 101-150 V needs 0.4 mm; exposed SOT-23
    # pins sit 0.53 mm apart by the maker's land pattern, so 0.6 (B2, uncoated) can't be met at the pads.
    # GV14 low side: 5.2 A for 75 ms -> ~2 C rise in 2.0 mm 1 oz (Onderdonk, adiabatic); 2.0 mm also covers
    # a stuck GV14 economizer (5.2 A continuous, layout review m2). X2 kicks to ~70-80 V.
    "COIL":    (2.0, 0.5, 0.8, 0.4),
    # charger-relay coil node X: up to ~150 V with both clamps (charger-relay-driver.md 5c asks >= 1.25 mm)
    "RLY_X":   (0.4, 1.25, 0.6, 0.3),
    "RLY_HV":  (0.4, 0.6, 0.6, 0.3),    # charger-relay mid node M: audit asks >= 0.6 mm
    # chassis lead to the IMD divider + spark gap: 0.5 mm from logic; 1.0 mm from B+/LOAD+ in the DRU
    "CHASSIS": (0.3, 0.5, 0.6, 0.3),
    "PWR_2A":  (0.8, 0.2, 0.8, 0.4),    # +5V, LED rail, buck SW node: 2 A in 0.8 mm 1 oz outer ~10 C rise (IPC-2152)
    "PRE":     (0.6, 0.2, 0.6, 0.3),    # precharge path B+ -> FETs -> AC05 -> LOAD+ (1.46 A for <= 0.5 s)
    "PWR_05A": (0.4, 0.2, 0.6, 0.3),    # +BATT taps (the In2 plane carries the current), +3V3 (<= 0.37 A), VBUS, LDO in, BOOT
}
NETCLASS_PATTERNS = [
    ("/GV14_X2", "COIL"), ("/8. CONTACTOR/GV14_MID", "COIL"),
    ("/CHG_RLY_X", "RLY_X"), ("/10. CHARGER RELAY/CHG_MID", "RLY_HV"),
    ("/CHASSIS", "CHASSIS"),
    ("+5V", "PWR_2A"), ("/LED_5V_SW", "PWR_2A"), ("Net-(U301-SW)", "PWR_2A"),
    ("/LOAD_P", "PRE"), ("/9. PRECHARGE/PRE_MID", "PRE"), ("Net-(Q902-D)", "PRE"),
    ("+BATT", "PWR_05A"), ("+3V3", "PWR_05A"), ("VBUS", "PWR_05A"), ("/3. POWER/V_LDO", "PWR_05A"),
    ("Net-(U302-MODE)", "PWR_05A"), ("Net-(C308-Pad1)", "PWR_05A"), ("Net-(U301-BOOT)", "PWR_05A"),
]
HV_CLASSES = ("COIL", "RLY_X", "RLY_HV", "CHASSIS")

HOLES = {"H201": (5.0, 5.0), "H202": (155.0, 5.0), "H203": (5.0, 60.0), "H204": (155.0, 60.0)}

# --- hand anchors ----------------------------------------------------------------------------
ANCHORS = {
    # connectors (rot: Mini-Fit rot 0 mates toward +y; FH12 rot 270 opens toward -x; USB rot 180 up)
    "J201": ("edge", "left", 44.5, 270),     # sense flex: pack y 24.5 (main-battery: flex at y 17.5-31.5)
    "J202": ("edge", "left", 19.5, 90),      # shunt 2x4
    "J203": ("edge", "bottom", 32.0, 180),   # power taps: pack x -73 (< -62 rule)
    "J204": ("edge", "right", 45.0, 270),    # GV14 coil
    "J205": ("edge", "right", 22.0, 270),    # LED board
    "J206": ("edge", "top", 39.0, 0),        # charger relay, 2x3 (keyed against the J203 2x2)
    "J207": ("edge", "top", 51.0, 0),        # inverter CN301
    "J208": ("edge", "top", 60.0, 0),        # lid button
    "J209": ("edge", "top", 69.0, 0),        # box NTC
    "J601": ("edge", "top", 84.0, 180),      # USB-C (pack x -30)
    # big parts
    "U401": (19.0, 46.0, 0),                 # BQ7695204 next to the flex
    "U501": (91.0, 38.0, 270),               # ESP32 module, U.FL toward +x (front)
    "R911": (80.0, 6.5, 0),                  # AC05 precharge resistor along the bottom edge
    "U301": (49.0, 14.0, 0),                 # buck
    "U302": (59.0, 17.0, 0),                 # 3V3 mux
    "U303": (71.0, 26.5, 0),                 # LDO, toward the ESP32
    "D301": (41.0, 4.0, 90),                 # B+ TVS at J3
    "U701": (28.0, 30.0, 0),                 # shunt translator near J2 (clear of the J203 spark gap)
    # GV14 FETs next to J4, both rot 0: Q801's source pads face Q802's drain tab, so GV14_MID is
    # a short F.Cu link with no vias (layout review m1)
    "Q801": (112.0, 48.0, 0),
    "Q802": (112.0, 42.0, 0),
    # fiducials (board-only footprints, pcb_build.py), clear of the M3 keep-outs
    "FID1": (12.0, 2.5, 0),
    "FID2": (128.0, 62.5, 0),
    "FID3": (12.0, 62.5, 0),
    "U1201": (110.0, 20.0, 0),               # LED eFuse next to J5
    "K1101": (52.0, 33.0, 0),                # inverter latching relay below J207
}

# Functional regions (board coords x0, y0, x1, y1): each sheet's parts are placed inside its
# region(s) first, the whole board only as a fallback. Signal flow: cells/shunt on the left
# (-x, the flex and shunt side), power entry and precharge along the bottom (-y, J3), MCU in
# the middle-right, coil drivers at their connectors.
REGIONS = {
    2: [(0, 0, 140, 65)],
    3: [(37, 0, 66, 22), (62, 20, 78, 32)],        # B+ TVS, buck, 3V3 mux; LDO toward the ESP32
    4: [(0, 29.5, 36, 65)],                        # BQ7695204 beside the flex (J201)
    5: [(70, 20, 112, 56), (70, 48, 100, 65)],     # ESP32 support
    6: [(72, 44, 100, 65)],                        # USB-C under J601
    7: [(22, 22, 46, 34)],                         # shunt translator beside J202
    8: [(100, 28, 140, 65)],                       # GV14 drivers at J204
    9: [(62, 0, 104, 22)],                         # precharge along the bottom
    10: [(26, 21, 60, 43)],                        # charger-relay drivers under J206
    11: [(44, 21, 62, 43)],                        # inverter latching relay under J207
    12: [(96, 0, 140, 30)],                        # LED eFuse at J205
    13: [(50, 21, 78, 43), (37, 18, 62, 26)],      # NTC bias, IMD
}

# Hand-placed hot loops, relative to their IC's origin (KiCad mm, y down, IC at rot 0).
# 5 V buck per TI SNAS875E 8.4: C301 (100 nF) straight across VIN (pad 1, top-left) and the
# PGND strip; bulk 4.7 uF beside it; boot cap under BOOT/SW; inductor below SW; output caps at
# the inductor's output end; RT and EN resistors at their pins.
REL = {
    "C301": ("U301", -2.2, -0.45, 270),
    "C302": ("U301", -4.3, -0.95, 270),
    "C303": ("U301", -6.9, -0.95, 270),
    "C304": ("U301", -0.4, 2.4, 180),
    "L301": ("U301", -2.6, 6.6, 270),
    "C305": ("U301", 2.2, 8.0, 90),
    "C306": ("U301", 4.8, 8.0, 90),
    "R302": ("U301", 2.6, -1.6, 0),
    "R301": ("U301", -0.1, -2.9, 90),
}

# Parts placed at a given pad of another part: footprint centre = that pad's position + (dx, dy)
# (KiCad mm, y down), at rot; a small spiral if the spot is taken (layout review M3, m1, m3).
NEAR = {
    # chassis spark gap and IMD divider at J203.4 (ad-dividers.md 2: gap at the connector)
    "SG1301": ("J203", "4", 0.0, -4.4, 90),
    "R1310": ("J203", "4", -2.6, -4.4, 90),
    "R1309": ("J203", "4", -5.4, -4.4, 90),
    "R1311": ("J203", "4", 2.6, -4.4, 90),
    # BQ76952 regulator caps at their pins (SLUSE13B 7.5, 18.1)
    "C409": ("U401", "35", 2.45, 0.0, 0),
    "C408": ("U401", "24", 0.0, 2.6, 270),
    # GV14 upper-gate clamp against Q801's gate pin
    "D801": ("Q801", "1", -2.8, 0.6, 90),
    # charger-relay X sense resistor: its X pad (1) faces Q1001's drain (RLY_X 1.25 mm route, ripup.py)
    "R1005": ("Q1001", "3", 3.39, 4.29, 270),
    # decoupling at its pin (layout review 3 M1, decision B21; offsets from the routed board)
    "C701": ("U701", "1", -0.8, -1.4, 90),
    "C702": ("U701", "14", 0.6, -1.0, 0),
    "C311": ("U303", "2", 8.7, 1.0, 270),
    "C310": ("U303", "3", -1.0, 2.6, 180),
    "C1002": ("U1002", "5", -1.4, -0.4, 90),
    "C415": ("U402", "5", 0.0, 1.4, 0),
    "C1205": ("U1202", "5", -0.4, 1.6, 270),
    "C802": ("U801", "5", 1.6, -1.4, 0),
    "C1001": ("U1001", "5", -0.8, 1.4, 180),
    "C801": ("U802", "5", 2.2, 0.0, 0),
    "C312": ("U302", "7", 1.66, -0.61, 270),
    "C309": ("U302", "5", 1.16, 1.15, 270),
    "C603": ("U601", "5", 3.2, 0.8, 0),
}

# placer priority: parts whose refs match these prefixes go first (decoupling at pins)
PRIORITY = ("C", "R", "D", "Q", "U", "TP", "SG", "TH", "K", "L")
