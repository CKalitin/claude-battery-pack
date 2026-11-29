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

BOARD = dict(w=130.0, h=65.0, corner_r=1.0)
ORIGIN = (100.0, 100.0)          # KiCad position of the board's top-left corner
PACK_OFFSET = (-105.0, -20.0)

# width mm, clearance mm, via dia, via drill
NETCLASSES = {
    "COIL":    (2.0, 0.6, 0.8, 0.4),    # GV14 low side: 5.2 A pick-up pulse; X2 kicks to B+ + 55 V
    "RLY_HV":  (0.4, 0.6, 0.6, 0.3),    # charger-relay coil node: <= ~150 V with both clamps (IPC-2221 B2 31-150 V: 0.6 mm)
    "PWR_2A":  (1.0, 0.2, 0.8, 0.4),    # +5V (buck 3 A max), LED rail, buck SW node
    "PRE":     (0.8, 0.2, 0.8, 0.4),    # precharge path B+ -> FETs -> AC05 -> LOAD+ (1.46 A, 0.5 s)
    "PWR_05A": (0.5, 0.2, 0.6, 0.3),    # +BATT taps (the In2 plane carries the current), +3V3, VBUS, LDO in
}
NETCLASS_PATTERNS = [
    ("/GV14_X2", "COIL"), ("/8. CONTACTOR/GV14_MID", "COIL"),
    ("/CHG_RLY_X", "RLY_HV"), ("/10. CHARGER RELAY/CHG_MID", "RLY_HV"),
    ("+5V", "PWR_2A"), ("/LED_5V_SW", "PWR_2A"), ("Net-(U301-SW)", "PWR_2A"),
    ("/LOAD_P", "PRE"), ("/9. PRECHARGE/PRE_MID", "PRE"), ("Net-(Q902-D)", "PRE"),
    ("+BATT", "PWR_05A"), ("+3V3", "PWR_05A"), ("VBUS", "PWR_05A"), ("/3. POWER/V_LDO", "PWR_05A"),
    ("Net-(U302-MODE)", "PWR_05A"), ("Net-(C308-Pad1)", "PWR_05A"),
]

HOLES = {"H201": (5.0, 5.0), "H202": (125.0, 5.0), "H203": (5.0, 60.0), "H204": (125.0, 60.0)}

# --- hand anchors ----------------------------------------------------------------------------
ANCHORS = {
    # connectors (rot: Mini-Fit rot 0 mates toward +y; FH12 rot 270 opens toward -x; USB rot 180 up)
    "J201": ("edge", "left", 44.5, 270),     # sense flex: pack y 24.5 (main-battery: flex at y 17.5-31.5)
    "J202": ("edge", "left", 19.5, 90),      # shunt 2x4
    "J203": ("edge", "bottom", 32.0, 180),   # power taps: pack x -73 (< -62 rule)
    "J204": ("edge", "right", 45.0, 270),    # GV14 coil
    "J205": ("edge", "right", 22.0, 270),    # LED board
    "J206": ("edge", "top", 31.0, 0),        # charger relay
    "J207": ("edge", "top", 42.0, 0),        # inverter CN301
    "J208": ("edge", "top", 51.0, 0),        # lid button
    "J209": ("edge", "top", 60.0, 0),        # box NTC
    "J601": ("edge", "top", 75.0, 180),      # USB-C (pack x -30)
    # big parts
    "U401": (17.0, 47.0, 0),                 # BQ7695204 next to the flex
    "U501": (84.0, 40.0, 270),               # ESP32 module, U.FL toward +x (front)
    "R911": (74.0, 6.5, 0),                  # AC05 precharge resistor along the bottom edge
    "U301": (49.0, 14.0, 0),                 # buck
    "L301": (56.0, 8.0, 0),
    "U302": (61.0, 22.0, 0),                 # 3V3 mux
    "U303": (70.0, 22.0, 0),                 # LDO
    "D301": (41.0, 4.0, 90),                 # B+ TVS at J3
    "U701": (29.0, 30.0, 0),                 # shunt translator near J2
    "Q801": (103.0, 47.0, 0),                # GV14 FETs next to J4
    "Q802": (103.0, 41.0, 0),
    "U1201": (101.0, 22.0, 0),               # LED eFuse next to J5
    "K1101": (46.0, 33.0, 0),                # inverter latching relay below J207
}

# placer priority: parts whose refs match these prefixes go first (decoupling at pins)
PRIORITY = ("C", "R", "D", "Q", "U", "TP", "SG", "TH", "K", "L")
