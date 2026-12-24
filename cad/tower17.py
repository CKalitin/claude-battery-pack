"""Claude battery pack v17, option D (D39): 4S2P EVE LF105, everything above the cells inside the module footprint
(x ±156, y ±79 incl. end plates). MEAN WELL NPB-360-12TB flat on deck 1, NTS-400P-112 flat on deck 2, 40 mm fan at the
rear wall, TE F4 charger relay in the rear +y corner, power-bay strip along -y open to the lid (cad/bay17.py), BMS board
215 x 65 BMS board on 4 x 45 mm posts over the inverter (no bridge), lid C14 inlet + NEMA 5-15R over the front corner. Harnesses: cad/harness17.py.
Source of truth for the layout: cad/analysis/converter_packing.py opt_D(); deviations are listed in
versions/v17-option-d/README.md.
Units mm. x = length (front +x), y = width, z = up. Module centred at x = 0. Body bottom at z = 0.

SendCutSend rules this file is built to (sendcutsend.com bending guidelines + calculator, Nov 2026):
  5052 .063: K .42, Ri .035", die .472", min formed flange .303", min flat between bends die/2 + 0.6
  copper .125: die .63", min flange .471", joggle .506"-3.75" (docs/contactor-mounting.md)
  G10 .125 designed; SCS stock out of .125 in Nov 2026 (docs/v16-bom.md) ⚠️
"""
import math, os
from build123d import *

IN = 25.4
C = (Align.CENTER, Align.CENTER, Align.MIN)

def box(x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=C)

def cyl_z(x, y, z0, z1, r):
    z0, z1 = sorted((z0, z1))
    return Pos(x, y, z0) * Cylinder(r, z1 - z0, align=C)

def cyl_x(x0, x1, y, z, r):
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Cylinder(r, abs(x1 - x0))

def cyl_y(x, y0, y1, z, r):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(r, abs(y1 - y0))

def hexz(x, y, z0, z1, af):
    return Pos(x, y, z0) * extrude(RegularPolygon(af / math.sqrt(3), 6), z1 - z0)

# ======================= materials =======================
T = 0.063 * IN            # 1.600  5052 sheet: body halves, lid
PT = 0.125 * IN           # 3.175  5052 front/rear plates (MB-22 decost 2026-12-03; was 6061: same stiffness, margins >= 15x)
EP_T = 0.313 * IN         # 7.950  6061 module end plates
G10_FLOOR = 0.187 * IN    # 4.750
G10_FRAME = 0.187 * IN    # 4.750
G10_TOP = 0.010 * IN      # 0.254  Mylar cell-top sheet
G10_SPACER = 0.010 * IN   # 0.254  Mylar cell insulators
G125 = 0.125 * IN         # 3.175  deck 1, deck 2, bay plate ⚠️ .125 out of stock at SCS Nov 2026
CU = 0.125 * IN           # 3.175  every copper part
ACR_DIFF = 0.118 * IN

K = 0.42
RI = 0.035 * IN
DIE = 0.472 * IN
MIN_FLAT_FLANGE = 0.255 * IN

# ======================= cell: EVE LF105 =======================
N = 8
CELL_T, CELL_W, CELL_BODY, CELL_TOT = 36.35, 130.3, 195.5, 200.5     # T: EVE PBRI-LF105-D06-01 rev E table: 36.35 +-0.50 (was 36.7, spec F). ⚠️ set from Chris's clamped-stack measurement (MB-52)
CELL_T_ENV = 36.7                                                  # the enclosure stays sized for this; only the stack moves
TERM_OFF = 67.0 / 2
TERM_D = 18.0
PITCH_C = CELL_T + G10_SPACER
STACK_L = N * CELL_T + (N + 1) * G10_SPACER + 2 * EP_T          # 309.0
STACK_ENV = N * CELL_T_ENV + (N + 1) * G10_SPACER + 2 * EP_T    # 311.8: fixes the enclosure, LED stack and floor
XSF = STACK_ENV / 2                                                # front end plate outer face: the datum (D47), does not move with cell thickness
XSR = XSF - STACK_L                                                # rear end plate outer face
cell_x = [XSR + EP_T + G10_SPACER + CELL_T / 2 + k * PITCH_C for k in range(N)]
ep_x = [XSR + EP_T / 2, XSF - EP_T / 2]
spacer_x = [cell_x[0] - PITCH_C / 2 + k * PITCH_C for k in range(N + 1)]
EP_W = 158.0
TRAY_T = 0.090 * IN                                                # 2.286  only for the end plates' rail slots now (hedge: the rails can come back, D53)
FLOOR_T = G125                                                     # D53 (Chris, MB-11 2026-12-01: v16-lite): flat G10 floor
G250 = 0.250 * IN                                                  # deck 1: 6.35 (.187 out of stock at SCS 2026-12-01)
LINER = 0.010 * IN                                                 # 0.254  Mylar liner / cap (D47)
# exact constraint (D47): front end plate = datum, -y side = datum; rear and +y float
KEY = (53.0, 63.0)                                                 # end-plate feet, |y| range; they drop through tray + body floor
KEY_H = FLOOR_T - 0.1                                               # foot depth: through the G10 floor only, 0.1 short of the shell; no shell slots (review pass 11 M3: they were 2.6-3.1 mm from the floor bend)
KEY_GAP = 0.35                                                     # front slot, per face in x; -y slots per face in y
GROW = 4.0                                                         # rear: free travel rearward (thicker cells, swelling)
FWD = 3.0                                                          # rear: free travel forward (thinner cells); fab review 24 Dec B1
D1_FWD = 0.4                                                       # deck 1 rear slot, forward: all that fits beside NEG_CUT (web 1.9). ⚠️ re-set with the measured stack
DOG_R = 0.9                                                        # G10 slot corner relief: SCS waterjet inside radius 0.81 (fab review M3)
CAP_R = 12.0                                                       # Mylar cap pole window radius: covers pole pitch 67 +-1 and x +-2 over the ~21 mm insulator ring (photo, ⚠️ +-1)
TWI = CELL_W / 2 + LINER + 0.4                                     # tray / rail web inner face (cells +-65.15)
WEB_TRAY, WEB_RAIL = 30.0, 35.0
RAIL_IN = 53.5                                                     # rail flange inner edge (series bars end at 46)
EAR_IN = 42.5
TRAY_X = STACK_ENV / 2 + 5.5
RAIL_NOTCH = (-127.0, -80.0)                                       # -y rail: 7 mm around the pack- arm; the +y rail is the same part turned 180 deg
MID_SO = []                            # tapped holes in the rails: deck-1 mid supports
EP_FOOT = 65.0                                                   # D: end-plate foot half-width between the corner notches
FX, FY = 156.0, 79.0                                             # footprint rule (owner-req §3)
ROD_Y, ROD_D = 72.0, 6.0

# ======================= vertical stack =======================
# Facet variant (D40 follow-up, Chris 2026-11-28 "V16 look matters"): env V17_FACET = "A" (F 8) | "B" | "D" (default)
#   B: F 15, shell bottom 8 mm lower (ZS = -8), G10 floor 8 mm thicker; everything above the floor unchanged, box 8 mm taller
#   D: F 15, module end-plate bottom corners notched 14 x 6, G10 frame narrowed to ±73, G10 floor to ±65.9
FACET = os.environ.get("V17_FACET", "D")                         # D is the default (Chris 2026-11-30); "A" = old F 8, "B" = 8 mm deeper
VARIANT = "" if FACET == "D" else FACET                          # output-folder suffix: only D writes the committed files
SO_H = 25.5                                                        # deck-1 standoffs, M4 F-F hex (catalog ⚠️ 25.5 not a stock length: 25 + washer, or 25.4 = 1 in); 25.5 for Docan 20 mm studs (MB-5, Chris "Yes grow."). 30 tried 22 Dec (run q): BMS headers 3.5 mm into the lid, flex tail 1.9 short, 5 power leads re-route
CAP_GAP = 0.5                                                      # cell top (with cap) -> rail flange, nominal
Z_DECK1 = 221.6252 - G250                                                      # deck 1 underside: the fixed frame everything above hangs on
EP_TOP = Z_DECK1 - SO_H                                   # end-plate top = rail flange underside
Z_CBODY = EP_TOP - CAP_GAP - LINER                                 # cell shoulder
Z_CELL = Z_CBODY - CELL_BODY                                       # cell bottom
Z_TRAY = Z_CELL                                            # tray floor top = end-plate bottom
RAISE = -(Z_TRAY - FLOOR_T - T)                                     # shell bottom follows the module (negative = shorter pack)
ZS = -RAISE                                                      # shell outer bottom
Z_FLOOR = ZS + T
Z_TERM = Z_CELL + CELL_TOT
Z_G10TOP = Z_CBODY
Z_BB = Z_TERM                                                    # 206.85
Z_COP = Z_BB + CU                                                # 210.0 collector / series bar top
ROD_Z = [51.3, 142.3]                                            # absolute since the 5.5 mm drop for Docan studs (MB-5): LED-board rod keep-outs unchanged; was ±45.5 about the cell centre
Z_D1 = Z_DECK1 + G250                                            # deck 1 top 221.62
CHG = (182.7, 96.0, 49.0)                                        # MEAN WELL NPB-360-12TB (NPB-360-SPEC 2026-07-06)
INV = (186.0, 100.5, 34.0)                                       # MEAN WELL NTS-400P-112 (SPEC 2026-03-26)
Z_D2 = Z_D1 + 51.5 + G125                                        # 50 mm posts + 1.5 washer: the inverter's screw heads (2.0) sit over the charger (50.0 tried 2026-11-30: heads foul it)                                # deck 2 top 276.3
Z_DECK2 = Z_D2 - G125
INV_SP = 3.0                                                       # insulating spacers under the inverter: open frame, solder leads up to 2.5 mm below its PCB (MEAN WELL SPEC p. 6; build review 24 Dec B1)
Z_INVB = Z_D2 + INV_SP                                             # inverter PCB underside
Z_INVT = Z_INVB + INV[2]                                           # 313.3
Z_BMS = Z_D2 + 45.0                                              # board underside on 45 mm M3 posts (THT tails cut to 0.7 mm: 7.3 mm above the inverter cover, rule 7): the board is the bridge
Z_BMST = Z_BMS + 1.6
# C16 WAGO pair deleted 19 Dec (MB-47, Chris: "Delete the fucking part"): C16 L / N / FG are soldered straight onto the Qualtek 738W-X2/35 lugs.
LID_IN = 337.7                                                   # lid inside face (spec/interface.md §3)
H = LID_IN + T                                                   # lid outer top 334.6
# copper plane of the power bay (bay17): G10 bay plate on 25.0 mm nylon standoffs
Z_P0 = Z_D1 + 25.0 + G125                                        # copper plane bottom 249.8
Z_P1 = Z_P0 + CU                                                 # copper top 252.97 -> SB175 mating face Z_P1 + 89.8

# ======================= shell =======================
W = 174.0                                                        # body outer width (inside 170.8); D40
W_IN = W - 2 * T
# The rod ends stand 6 mm past each end plate (x ±161.9) and the rear wall tabs are 1.6 thick, so the plates cannot sit
# on the footprint (v17 finding): rear inner face = -156 - 7.95 (rod ends + nuts), front = LED zone. The fan screws flat onto it (D41a).
FAN_SP = 9.75                                                    # rear plate inner face behind the footprint: stack 155.9 + all-metal lock nut 6.0 + 1.0 thread + 2.85 float
XR = -(FX + FAN_SP)                                              # rear plate inner face -165.75
LED_SO = 10.0                                                    # Würth 971100324 M3 x 10 M-F (hardware-bom S7; male 6 mm into the end-plate taps); was 7: the rod front ends (7.0 past the plate) sat on the LED board (review pass 7)
XL0 = XSF + LED_SO                                       # LED board back face 165.9
PANEL_GAP = 2.0                                                  # diffuser to front plate (heads of the panel screws are 1.65 high)
LED_GAP = 3.0                                                    # LED board front -> diffuser (spec/interface.md §5, tentative)
XD0 = XL0 + 1.6 + LED_GAP
XD1 = XD0 + ACR_DIFF
XF = XD1 + PANEL_GAP                                             # front plate inner face 175.49
L_IN = XF - XR
XM = (XF + XR) / 2
F = 15.0 if FACET in ("B", "D") else 8.0                     # facet length (v16: 15; D40: floor facets must clear the 158 end plates)
CNR = F * (math.cos(math.radians(30)) + math.cos(math.radians(60)))
A_FLAT = W / 2 - CNR
SEAM_Y = 24.0
LID_H = 42.0
SEAM_Z = H - LID_H
LID_GAP = 0.8                                                     # per side; was 0.2: powder coat 0.05-0.13 per face + SCS bend tolerance (audit 2026-12-03 F2)
WL = W + 2 * (T + LID_GAP)
_D = T + LID_GAP
LIP_L = 7.7                                                      # SCS min formed flange .303"
LIP_CUT, LIP_REL = 12.0, 3.3                                     # lip stops 12 mm short of each end, wall cut 3.0 below the lip bend there: the top-tab relief notch is > 6 mm (half die) from the lip bend (audit F1)
LID_SCREW_X = [XM - 140.0, XM, XM + 140.0]
c30, s30 = math.cos(math.radians(30)), math.sin(math.radians(30))
WALL_TOP = H - CNR - _D * s30 + _D * (1 - c30) * c30 / s30 - 0.4     # -0.4: lip tip clears the short (8 mm) lid facet
LID_SCREW_Z = (SEAM_Z + WALL_TOP) / 2

# end plates (front/rear shell plates)
PW = W + 16.0
FOOT, HANDLE = 18.0, 52.0
PZ0, PZ1 = ZS - FOOT, H + HANDLE
PR, LEG, ARCH_H, ARCH_R = 26.7, 40.0, 15.0, 13.3
SLOT_L, SLOT_H, SLOT_TOP = 83.3, 28.3, 15.0

# grids
PITCH = 124.5 / 16                                               # 7.78125
COLS = 21
GRID_Y0 = -(COLS - 1) / 2 * PITCH                                # -77.8
ZB = 40.0
ROWS_F = 34
ROWS_R = 36
HOLE_D = 4.8
FAN_GRID_D = 6.1                                                 # rear holes in front of the fan: 0 parts; web 1.68 vs 1.59 (half of .125) ⚠️ SCS rule to confirm on upload
SCREW_CLR = 5.5                                                  # plate holes for M4 + washer: float for bent-tab tolerance (audit 2026-12-03 F5; was 4.5)
def node(k, j):
    return GRID_Y0 + j * PITCH, ZB + k * PITCH
MID_K = 19                                                       # z 187.8 (was k 15, z 156.7): the tab blocked the upper rear rods when the cells swell (review 2026-11-30)
TOP_SCREW_K = 35                                                 # z 312.35: above the LED board and the charge slot
SCREW_KJ = [(0, 0), (0, COLS - 1), (0, (COLS - 1) // 2), (MID_K, 0), (MID_K, COLS - 1), (TOP_SCREW_K, 0), (TOP_SCREW_K, COLS - 1)]
TOP_DZ = -2.0                                                    # top screw row 2.0 mm below its grid node: top body tab relief 1.5 mm from the 30 deg lip bend (SCS 0.76; pass 11 M4); -3.6 hit the old light pipe (deleted 2026-12-04, MB-34 option C)
def _sn(k, j):
    y, z = node(k, j)
    return (y, z + (TOP_DZ if k == TOP_SCREW_K else 0.0))
SCREW_YZ = [_sn(k, j) for (k, j) in SCREW_KJ]
PE_YZ = _sn(TOP_SCREW_K, COLS - 1)                              # front plate, +y top screw (was the PE lug until 2026-12-04: now BOND_PLATE["F"], a bare stud)
FAN40 = (80.0, 15.0)                                             # 80 x 15 in line with charger and inverter (Chris, MB-15, 2026-12-01)
FAN_Y, FAN_Z = 0.0, 270.0                                          # centred on the back plate (Chris, MB-15 2026-12-01); z faces both charger and inverter
FAN_SCREW_YZ = [(FAN_Y + sy * 35.75, FAN_Z + sz * 35.75) for sy in (-1, 1) for sz in (-1, 1)]   # 71.5 mm hole square
FAN_R = 38.0                                                     # fan opening radius: grid holes inside it feed the fan
ANT_XY = (56.0, -47.0)                                           # antenna jack in the lid (ant_parts; MB-53), in the button / SB175 row
ANT_HOLE = 8.3                                                   # Keystone 7687 shoulder Ø7.87 + coat + float
ANT_THREAD, ANT_TAIL = 11.4, 15.0                                # CSI-RGFB drawing rev D: thread from the hex face; ferrule + heat shrink ⚠️ by scale
ANT_TAIL_Z = LID_IN - (1.63 - 0.81) - 2.6 - ANT_TAIL                  # where the free coax starts, pointing down
# Charge bar (MB-34 option C, 2026-12-04): a 3.2 mm slot in the front plate centred on the TOP PIXEL ROW (k 33). Its 10 lit pixels (k + j even:
# j 1, 3 .. 19 on pcb's LED board) shine through the white diffuser into the slot: a 10-segment charge bar. The old clear-acrylic light pipe
# (pipe_f, slot at z 303.4) had no light source since tower17 (review-frontstack BLOCKER 1) and is deleted; no other part sits in the slot.
CHG_K = ROWS_F - 1                                               # 33: top pixel row
CHG_Z, CHG_SLOT = ZB + CHG_K * PITCH, 3.2                        # z 296.78, slot 295.18-298.38 (3.8 mm web to the row-32 holes)
LED_TOP = ZB + (ROWS_F - 1) * PITCH + 6.6 - 0.118 * IN / 2 - 1.0  # 300.88: LED board / diffuser top edge, unchanged from pcb's released board (was tied to the pipe)
TAB_H = 8.0                                                         # was 10: top tab 3.3 mm from the 30 deg lip bend (pass 11 M4); M4 tap edge 2.35 mm
TAB_TAP = 3.41                                                    # SCS M4 tap drawn size
TAB_END = abs(GRID_Y0) - 5.0

FONT = {"W": ["10001", "10001", "10101", "10101", "01010"], "E": ["111", "100", "111", "100", "111"],
        "I": ["111", "010", "010", "010", "111"], "L": ["100", "100", "100", "100", "111"],
        "N": ["1001", "1101", "1011", "1001", "1001"]}
TEXT = ["WE", "WILL", "WIN"]

def text_mask():
    def bitmap(s):
        rows = [""] * 5
        for i, ch in enumerate(s):
            for r in range(5):
                rows[r] += ("0" if i else "") + FONT[ch][r]
        return rows
    lines = [bitmap(t) for t in TEXT]
    th = 5 * len(lines) + len(lines) - 1
    top = (ROWS_F - th) // 2 + th - 1
    m = set()
    for li, bm in enumerate(lines):
        w = len(bm[0]); c0 = (COLS - w) // 2
        for ri in range(5):
            for cj in range(w):
                if bm[ri][cj] == "1":
                    m.add((top - (li * 6 + ri), c0 + cj))
    return m

def near_screw(y, z, d):
    return any(math.hypot(y - sy, z - sz) < SCREW_CLR / 2 + d / 2 + 1.6 for (sy, sz) in SCREW_YZ)

def pixel_kj():
    """Grid nodes with an LED behind them on pcb's LED board: the (k + j) even checkerboard, less the text and the screw tabs (309; KiCad
    led.kicad_pcb = cad/led_pixels17.json, 0 mismatches, checked by features17.py)."""
    skip = text_mask()
    return [(k, j) for k in range(ROWS_F) for j in range(COLS) if (k + j) % 2 == 0 and (k, j) not in skip and not near_screw(*node(k, j), HOLE_D)]

def front_holes():
    """C2 (MB-34, Chris 2026-12-04: "I want all 600 LEDs"): every grid hole of master kept, an LED behind each (pcb re-spin). Row CHG_K is the
    charge slot instead of holes (its 21 nodes are slot LEDs); node (32, 1) dropped: the LED board's J1 header pin is behind it.
    = spec/c2_front_nodes.json "matrix" (596), checked by features17.py."""
    skip = text_mask()
    return [node(k, j) for k in range(ROWS_F) for j in range(COLS)
            if k != CHG_K and (k, j) != (32, 1) and (k, j) not in skip and not near_screw(*node(k, j), HOLE_D)]

PANEL_Y = 81.8                                                   # LED board / diffuser half-width (drops in past the lips)
def air_holes():
    """None since 2026-12-01 (Chris, MB-13: "I want to delete perforated PCB"; the front path carried 8 % of the fan's air). Old grid kept below for the record."""
    return []
    skip = set(SCREW_KJ) | text_mask()
    h = [node(k, j) for k in range(ROWS_F) for j in range(COLS) if (k, j) not in skip and (k + j) % 2 == 1]
    h = [(y, z) for (y, z) in h if abs(y) + 4.0 <= PANEL_Y]
    def near_notch(y, z, r=3.0, web=1.6):                                # no hole may break (or thin) a screw-tab notch (pcb's LED board review 2026-11-30)
        for (sy, sz) in SCREW_YZ:
            if abs(sy) < 1e-6:
                x0, x1, z0, z1 = -5.4, 5.4, ZB - 5.0, sz + TAB_H / 2 + 0.4
            else:
                a, b_ = sorted((math.copysign(TAB_END - 0.4, sy), math.copysign(PANEL_Y + 1, sy))); x0, x1, z0, z1 = a, b_, sz - TAB_H / 2 - 0.4, sz + TAB_H / 2 + 0.4
            dx, dz = max(x0 - y, 0, y - x1), max(z0 - z, 0, z - z1)
            if math.hypot(dx, dz) < r + web: return True
        return False
    return [(y, z) for (y, z) in h if not near_notch(y, z)]

def panel_screw_yz():
    """4 unlit text pixels, symmetric: clear of the rail slots, T-slots and rods in the end plate (SCS hole-to-edge 2.39 mm, 2026-11-30)."""
    y = node(0, COLS // 2 + 6)[0]
    return [(sy * y, node(k, 0)[1]) for k in (8, 16) for sy in (-1, 1)]

def rear_holes():
    """Full rear grid (owner: looks better); holes under a fan screw are dropped."""
    out = []
    for k in range(ROWS_R):
        for j in range(COLS):
            y, z = node(k, j)
            if near_screw(y, z, HOLE_D):
                continue
            if any(math.hypot(y - fy, z - fz) < 2.75 + FAN_GRID_D / 2 + 1.7 for fy, fz in FAN_SCREW_YZ):
                continue
            out.append((y, z))
    return out

def fan_holes():
    return [(y, z) for (y, z) in rear_holes() if math.hypot(y - FAN_Y, z - FAN_Z) <= FAN_R]

# ======================= sheet tools =======================
def offset_polyline(pts, d):
    n = []
    for (a, b) in zip(pts[:-1], pts[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        n.append((-dy / L, dx / L))
    out = [(pts[0][0] + d * n[0][0], pts[0][1] + d * n[0][1])]
    for j in range(1, len(pts) - 1):
        n0, n1 = n[j - 1], n[j]
        s = 1 + n0[0] * n1[0] + n0[1] * n1[1]
        out.append((pts[j][0] + d * (n0[0] + n1[0]) / s, pts[j][1] + d * (n0[1] + n1[1]) / s))
    out.append((pts[-1][0] + d * n[-1][0], pts[-1][1] + d * n[-1][1]))
    return out

def sheet_extrude(oml, x0, x1, inside_left=True):
    inner = offset_polyline(oml, T if inside_left else -T)
    face = Plane.YZ * Polygon(*(oml + inner[::-1]), align=None)
    return Pos(x0, 0, 0) * extrude(face, amount=x1 - x0, dir=(1, 0, 0))

def half_oml(side):
    s = side
    pts = [(SEAM_Y + (0.25 if s > 0 else -0.25), ZS), (s * A_FLAT, ZS), (s * (A_FLAT + F * c30), ZS + F * s30), (s * W / 2, ZS + CNR), (s * W / 2, WALL_TOP),
           (s * (W / 2 - LIP_L * s30), WALL_TOP + LIP_L * c30)]
    return pts, (s < 0)

def lid_oml():
    a = WL / 2 - CNR
    return [(-WL / 2, SEAM_Z), (-WL / 2, H - CNR), (-WL / 2 + F * s30, H - CNR + F * c30), (-a, H), (a, H),
            (WL / 2 - F * s30, H - CNR + F * c30), (WL / 2, H - CNR), (WL / 2, SEAM_Z)]

# ======================= body halves, lid =======================
def body_half(side):
    pts, _ = half_oml(side)
    b = sheet_extrude(pts, XR, XF, inside_left=(side > 0))
    ya, yb = sorted((side * (W / 2 - 20.0), side * (W / 2 + 2.0)))
    for xa_, xb_ in ((XR - 1, XR + LIP_CUT), (XF - LIP_CUT, XF + 1)):
        b -= box(xa_, xb_, ya, yb, WALL_TOP - LIP_REL, WALL_TOP + 20.0)      # lip stops short of the ends (F1)
    for x_end in (XF, XR):
        sgn = 1 if x_end > 0 else -1
        xa, xb = sorted((x_end, x_end - sgn * T))
        for (y, z) in SCREW_YZ:
            if abs(y) < 1e-6:                                    # floor tab: half A only
                if side < 0:
                    t = box(xa, xb, -5.0, 5.0, Z_FLOOR, z + TAB_H / 2)
                    t -= cyl_x(xa - 1, xb + 1, y, z, TAB_TAP / 2)
                    b += t
                continue
            if (y > 0) != (side > 0):
                continue
            yw = W / 2 - T
            y0, y1 = sorted((math.copysign(yw, y), math.copysign(TAB_END, y)))
            t = box(xa, xb, y0, y1, z - TAB_H / 2, z + TAB_H / 2)
            t -= cyl_x(xa - 1, xb + 1, y, z, TAB_TAP / 2)
            b += t
    for (x0, x1, y) in hold_slots():
        if (y > SEAM_Y) == (side > 0):
            b -= slot_z(x0, x1, y, ZS - 1, Z_FLOOR + 1, 2.25)
    for x in LID_SCREW_X:
        b -= cyl_y(x, side * (W / 2 + 1), side * (W / 2 - T - 1), LID_SCREW_Z, 4.30 / 2)
    for (s_, x, z) in BOND_BODY.values():                                    # PE bond clinch nuts (S-M3-0)
        if s_ == side:
            b -= cyl_y(x, side * (W / 2 + 1), side * (W / 2 - T - 1), z, S_M3_H / 2)
    return b

SB_C = (-32.0, -47.0)                                            # SB175 centre (long axis along x)
SB_HOUS = (55.6, 25.4)
# lid connectors: name: (x, y, sx, sy, depth below the lid inside face, clinch-nut axis)
CONN_HOLE = 7.5
CONNS = {
    "inlet_iec_c14": (146.7, 9.0, 21.0, 28.5, 23.0, "r"),     # Schurter 6100-3 3-144-633: screw flange, solder terminals, mounted from INSIDE (vendor-built C15); cut-out 28.5 x 21, 2 x M3 at 40 mm pitch along y     # Schurter 1061 6162.0005, solder terminals (~20.7 behind the panel + hooked joints): all three leads leave +y     # (143, 6): L flag >= 6 mm from the GV14 top, body clear of the 5191 fuse lift-out (lid review 3 B1)       # Schurter 1061 6162.0010 snap-in, panel 1.6-2.0 (coated lid 1.70-1.85), cutout 29.6 x 19.4, E 28.9 + flag FASTONs; tab row along y, flags exit outward: N +y into the A1 bundle, L -y on its own lead round the +x side (lid re-review B1')
    "outlet_nema515": (147.5, 50.0, 24.5, 24.5, 16.2, "s"),   # Qualtek 738W-X2/35 (MB-47, 19 Dec): snap-in, panel 0.8-2.0 (coated lid 1.70-1.97: 0.03 margin), cut-out 24.5 x 24.5 +0.2, 15 A 125 VAC, UL/cUL, tamper-resistant; body 24.0 from the cover top, cover 6.2 above the panel (drawing 738W-X2/35, R. Nuti 11-03-16) -> 24.0 - 6.2 - 1.6 = 16.2 below the lid inside face; solder lugs below (OUTLET_LUGS). y 50: cut-out >= 6 mm from the lid facet bend; x 147.5: >= 6 mm from the 5191 output stud tip and the strap-top nut (lid review B1). Was the 739W-X2/45 IDC with 14 AWG tails and WAGOs (17 Dec), the /04 before that (panel 0.8-1.8 and 0.4 tabs: out)
    "pushbutton": (-120.0, -47.0, 19.0, 19.0, 30.0, "n"),       # E-Switch PV1F240SS, leads soldered (no receptacles: keeps 30 mm)
}

def conn_holes(c):
    x, y, sx, sy, d, ax = c
    if ax in ("n", "s"):                                          # round snap/nut-mount, or snap-in rectangle: no screws (lid parts chosen 2026-12-03)
        return []
    if ax == "r":                                                 # rear-mount flange: 2 screws along y, 40 mm pitch
        return [(x, y + s * 20.0) for s in (-1, 1)]
    return [(x + s * (sx / 2 + CONN_HOLE), y) for s in (-1, 1)]

LID_BOND = (167.5, 60.0)                                                # PEM FH-M4-12 flush stud in the lid (SCS hardware, pressed before coat): the PE splice point (MB-47, 19 Dec; was an FH-M3-10 bond stud).
# 1.6 lid >= PEM FH-M4 min sheet 1.0 (Bulletin FH p. FH-5); C/L to the lid front edge 7.49 >= K .283 in (7.19, SCS) and PEM 7.2; ~8.65 to the facet bend line;
# 7.75 to the outlet cut-out (x 159.75 + 0.15 cut allowance).
# Qualtek 738W-X2/35 solder lugs (brass t 0.6, tin-plated; drawing 738W-X2/35 p. 1), modelled below the body: name -> (x, y, thickness axis, lug top z offset
# from the body bottom = 0, length). name -> (x, y, thin axis, length below the body). Rear view: L / N lugs 10.0 apart (front-view dim), 5.4 off the
# centre (scaled ⚠️), broad faces normal to the L-N line; G lug on the centre line 7.4 off the centre on the other side (scaled ⚠️), broad face across.
# Lengths below the body 8.5 (L/N) and 7.6 (G) scaled from the 24.0 body ⚠️. Turned so L / N face +y, where C16 arrives from CN500 (y 54-75), and G faces
# -y, toward the PE splice ring's mouth (y 35). Which lug is L and which N is not dimensioned ⚠️ (BK = L, W = N by marking).
OUTLET_LUG_W, OUTLET_LUG_T = 4.8, 0.6
OUTLET_LUGS = {"l": (142.5, 55.4, "x", 8.5), "n": (152.5, 55.4, "x", 8.5), "g": (147.5, 42.6, "y", 7.6)}

# ---- protective earth through powder coat (mech-design hard rule 15, LESSONS 50): every coated part is earthed through an
# SCS-pressed PEM flush stud (installed before coat, capped during coat: bare threads) with a ring + internal-tooth washer + nyloc.
# SCS hardware catalog popups, read 2026-12-04 (sendcutsend.com/guidelines/hardware/catalog/): FH-M3-10 H .121, FH-M4-10 / -12 H .159 in,
# K (C/L to cut edge) = N (C/L to bend-allowance edge) .250 / .283 in, M (same SKU C/L-C/L) .312 / .364 in; aluminium .040-.250 in;
# "Hardware is installed before powder coating, hardware will be capped/plugged before coating"; studs "may be raised .015".
FH_M3_H, FH_M4_H = 0.121 * IN, 0.159 * IN                              # 3.07 / 4.04 hole in sheet
FH_M3_K, FH_M4_K = 0.250 * IN, 0.283 * IN                              # 6.35 / 7.19
S_M3_H, S_M3_K, S_M3_M, S_M3_T = 4.30, 0.250 * IN, 0.336 * IN, 0.059 * IN  # SCS S-M3-0 clinch nut: H .168 +.003 (4.27-4.34), K = N .250, M .336, head .059 above sheet (catalog 2026-12-04)
F_M4_H, F_M4_K, F_M4_M = 0.290 * IN, 0.283 * IN, 0.428 * IN           # SCS F-M4-2 flush nut (not used since review-pebond M2, 2026-12-04: PEM A max 2.3 mm, flush only in a 2.32 sheet)
BOND_PLATE = {"F": (75.0, 324.0), "RA": (-49.0, 324.0), "RB": (49.0, 324.0)}   # (y, z) F = PE lug, FH-M4-12 stud (front plate goes on at step 4, along -x);
                                                                    # RA = IMD ring + A link, RB = B link: S-M3-0 clinch nuts, head INWARD (install face = inside), M3 button head.
                                                                    # The head stands 1.5 proud while the module goes in: the G10 floor reaches x -161.9 (3.85 from the plate,
                                                                    # 2.35 past the head) at |y| <= 65.9, rods / nuts |y| 66-78. Was F-M4-2 flush nuts until review-pebond M2.
BOND_BODY = {"BF": (+1, 132.0, 304.0), "BR": (+1, -124.0, 304.0), "AR": (-1, -120.0, 304.0)}   # (side, x, z) S-M3-0 clinch nut + M3 button head in the .063 walls, under the lid skirt.
                                                                    # A stud can't go in the walls: every lowered part reaches |y| 79 and the wall is at 85.4; this stack ends at 81.05.
                                                                    # x: clear of the side pads (|x| 146.9-156.9, reach the wall) and >= M from the lid clinch nuts (x 144.87, -135.13)
BOND_RINGS = {"F": 2, "RA": 2, "RB": 1, "BF": 1, "BR": 1, "AR": 1}     # rings stacked on each stud / screw
BOND_SKU = {"F": "FH-M4-12", "RA": "S-M3-0", "RB": "S-M3-0", "BF": "S-M3-0", "BR": "S-M3-0", "AR": "S-M3-0"}
# PEM's own thread data, independent of the sheet constants (review-pebond M2 / MINOR 4). S-M3-0: S/CLS datasheet metric table, T 1.5 (head) + A max 0.77 (shank)
# = 2.27 mm of thread, flush on the install face's far side only in a 0.8 sheet (in thicker sheet the screw runs on into the clear Ø4.27-4.34 hole).
PEM_THREAD = {"S-M3-0": 2.27, "F-M4-2": 2.30}                          # F-M4-2: F/F4 datasheet p. F-2, A max 2.3 (positive control only)
RING_T, TW_T, BNUT_H, BNUT_AF = 0.8, 1.3, 2.2, 7.0                       # ring tongue ⚠️; front stud: DIN 6796 M4 + ISO 4035 M4 thin nut (review-pebond5 M1)
# Front PE stud stack (review-pebond5 MAJOR 1): F1 + F2 rings, then a DIN 6796 M4 conical spring washer, 18-8 (McMaster 91477A141: ID 4.3, OD 9.0, thk 1.0,
# overall ht 1.3 = DIN 6796 h max; read 2026-12-04), concave side to the ring, then an ISO 4035 / DIN 439 B M4 thin hex nut, zinc-plated steel class 04
# (McMaster 90695A035: 7 AF, 2.2 high; read 2026-12-04; steel, not A2, on the stainless stud). The washer is the lock: ≈ 0.3 mm of spring travel against
# ≈ 10 µm of embedding + coat creep (review-pebond5), where the all-metal DIN 980V nut it replaces held position but kept only 2-5 µm of elastic reserve.
# Thread past at the worst case 2.38 mm (stud_past). History: DIN 985 nyloc until review-pebond3 M3; ISO 4032 + DIN 6797 J until review-pebond4 M1;
# DIN 980V all-metal lock nut (McMaster 93795A205, 4.2) until review-pebond5 M1 (DIN 6796 under it leaves 0.38 mm: fails).
FRONT_LOCK = ("spring", "DIN 6796 M4 conical spring washer (McMaster 91477A141) under an ISO 4035 M4 thin nut (McMaster 90695A035)", "DIN 6796 M4")
# Lid PE stud stack (review-pebond5 MAJOR 1 / MINOR 5, 6): ring on the coated lid, DIN 6796 M3 (S15) concave to the ring, DIN 985 M3 nyloc (D12, h 4.0).
# MB-47 (19 Dec): the lid stud is the PE splice point, PEM FH-M4-12 (as the front stud): TE 35605 splice ring (4 x 18 AWG), DIN 6796 M4 concave to the
# ring, ISO 4035 M4 thin nut (the front stud's lock), 1.6 N·m on the bench. Was FH-M3-10 + DIN 6796 M3 + DIN 985 M3 nyloc.
LID_LOCK = ("spring", "DIN 6796 M4 conical spring washer (McMaster 91477A141) under an ISO 4035 M4 thin nut (McMaster 90695A035)", "DIN 6796 M4")
LID_RING_TMAX, LID_NUT_H, LID_STUD_L = 1.07, 2.2, 12.0      # TE 35605 tongue 1.02 ± 0.05 (TE C-35605 rev F); ISO 4035 M4 m max 2.2; PEM FH-M4-12 L 12
BOND_COAT = {"F": True, "lid": True}   # stacks whose clamp path includes powder coat (ring on a coated face; flush studs). Every bond stack clamps copper tongues.
BNUT_H_BUY = 2.2                  # McMaster 90695A035 height 2.2 (= ISO 4035 m max)
PEM_L_TOL = 0.4                   # PEM FH-M4-12 product page: L ± 0.4 mm (review-pebond4 MINOR 3: stud_past used the nominal 12.0)
# Worst-case stud projection (review-pebond3 M3): L - (t + sheet tol) - SCS flush-stud raise - coat under the first ring.
SCS_STUD_RAISE = 0.015 * IN       # 0.38: SCS hardware guidelines "flush standoffs and studs ... may be raised .015" (copy read 2026-12-04, l. 247-254)
COAT_MAX = 0.13                   # powder coat on the inner face under the first ring (enclosure.md: 0.05-0.13)
SHEET_TOL = 0.11                  # ASTM B209 .125 5052 thickness tolerance ⚠️ (from memory, review-pebond3)
THREAD_PAST_MIN = 1.4             # in-house: 2 pitches of M4 past the nut at the worst case
RING_TMAX = {"pe_ring_F1": 0.85, "pe_ring_F2": 0.85}   # F1 (MB-47: the chassis lead only, was the TE 35605 splice) and F2 Panduit PN18-8R-C .03 in (0.8) stamping (Panduit drawing A41543 rev 15A) + 0.05 ⚠️ tolerance not on the drawing
def stud_past(L, t_, rings_max, washer, nut_h):
    """thread past the nut on a flush stud at the worst case; pass L already reduced by PEM_L_TOL. Positive controls (fasteners17 stud_thread), at
    L 11.6: the review-pebond3 stack (DIN 985 5.0 + washer 0.5, F1 1.07 + F2 0.86) gives 0.37 -> FAIL; DIN 6796 M4 (1.3) under an ISO 4032 (3.2) 1.37 -> FAIL;
    DIN 6796 M4 under the DIN 980V (4.2) 0.38 -> FAIL."""
    return L - (t_ + SHEET_TOL) - SCS_STUD_RAISE - COAT_MAX - (sum(rings_max) + washer + nut_h)
TW3_T, TW3_R, BH3_K, BH3_R = 0.9, 3.5, 1.65, 2.85                        # DIN 6796 M3 conical spring washer, 18-8 (McMaster 91477A121: ID 3.2, OD 7.0,
# thk 0.6, overall ht 0.9, read 2026-12-04), modelled at its free height; was a DIN 6797 J M3 tooth washer (6.0 x 0.4) until review-pebond4 M1 (lock check).
# ISO 7380 M3 button head (dk 5.7, k 1.65). With the washer flattened (0.6) the tip goes 0.3 deeper: engagement only grows; tip still >= 0.2 inside.
BOND_LOCK = "spring"            # every S-M3-0 bond screw: DIN 6796 M3 under the head (holds clamp through ring creep)
BS3_L = {1: 4.0, 2: 5.0}                                                 # ISO 7380 M3 length by ring count: 1 ring M3 x 4, 2 rings M3 x 5 (one pair of bond screws)
# Ring tongue thickness by ring, where it differs from RING_T (review-pebond2 MINOR 5): the PE splice ring crimps 4 x 18 AWG (3.3 mm2) and is a
# 12-10 AWG #8 (M4) ring, TE 35605 (pcb rev S): tongue 1.02 ± 0.05 (TE C-35605 rev F; max 1.07). Worst case past the nut: stud_past().
RING_TS = {"pe_ring_F1": 0.80, "pe_ring_F2": 0.80}            # MB-47: F1 is a Panduit PN18-8R-C (as F2); the TE 35605 splice ring moved to the lid stud
def ring_t(name):
    return RING_TS.get(name, RING_T)
def ring_stack(key):
    """total ring-tongue thickness on bond stud / screw `key` (rings named in harness17.BOND_R order: F1, F2 on F; RA1, RA2 on RA; one elsewhere)."""
    names = {"F": ["pe_ring_F1", "pe_ring_F2"], "RA": ["pe_ring_RA1", "pe_ring_RA2"]}.get(key, [f"pe_ring_{key}"] * BOND_RINGS[key])
    assert len(names) == BOND_RINGS[key]
    return sum(ring_t(n) for n in names)

def bond_axes():
    """name -> (point on the sheet's inner face, inward unit normal, sheet thickness, stud length L or None for a clinch nut, ring base offset).
    Front plate: FH-M4-12 stud, projection used = L - t (conservative). Bodies and rear plate: S-M3-0 nut head (1.5 inward), rings on the head."""
    out = {}
    for k, (y, z) in BOND_PLATE.items():
        f = k == "F"
        out[k] = ((XF if f else XR, y, z), (-1.0 if f else 1.0, 0.0, 0.0), PT, 12.0 if f else None, 0.0 if f else S_M3_T)
    for k, (s_, x, z) in BOND_BODY.items():
        out[k] = ((x, s_ * (W / 2 - T), z), (0.0, -float(s_), 0.0), T, None, S_M3_T)
    return out

def bond_screw_ok(sku, entry, depth, tip, t_, min_full=True):
    """Thread engagement of a bond screw in a PEM nut, from PEM's thread length (PEM_THREAD), not the sheet thickness (review-pebond M2: the old
    assert used the plate constant and passed 2.9 mm in a 2.3 mm F-M4-2). entry = thread start below the ring-stack base (0 for a head-inward S nut;
    for a flush nut pressed from the far side, sheet - A), depth = screw length past the stack base, tip = tip position (from the inner face, <0 into
    the sheet), t_ = sheet. Needs: the whole PEM thread engaged, and the tip >= 0.2 inside the outer face. Returns (ok, engaged mm).
    Positive control (fasteners17 pem_engagement): the old rear joint, F-M4-2 pressed from outside in 3.175 (entry 0.875) with M4 x 4 over 1 ring
    (depth 2.7): engaged 1.83 < 2.3 -> FAIL."""
    th = PEM_THREAD[sku]
    eng = max(0.0, min(depth, entry + th) - entry)
    return (eng >= th - 1e-6 and tip >= -t_ + 0.2), eng

def _ax(c, n, z0, z1, r):
    """cylinder on the axis through c along n, from z0 to z1 (mm along n)."""
    return Plane(origin=c, z_dir=n).location * Pos(0, 0, z0) * Cylinder(r, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))

def bond_studs(keys):
    """PEM FH-M4 flush studs (head flush on the outside face; modelled as the M4 shank through the sheet)."""
    return Compound([_ax(c, n, -t_, L - t_, 2.0) for k, (c, n, t_, L, b) in bond_axes().items() if k in keys])

def bond_clinch():
    """SCS S-M3-0 clinch nuts, head inward (1.5 mm, E 6.35 -> r 2.9 modelled), shank A 0.77 into the sheet: body walls and rear plate."""
    out = []
    for k, (c, n, t_, L, b) in bond_axes().items():
        if L is None:
            out.append(_ax(c, n, 0.0, b, 2.9) + _ax(c, n, -0.77, 0.0, 2.08) - _ax(c, n, -1.77, b + 1, 1.45))   # head E 6.35 (r 2.9 modelled), shank C 4.2
    return Compound(out)

def bond_nuts():
    """front plate: DIN 6796 M4 conical spring washer + ISO 4035 M4 thin nut on its rings. Walls and rear plate: DIN 6796 M3 conical spring washer + M3 button head into the clinch nut."""
    out = {}
    for k, (c, n, t_, L, b) in bond_axes().items():
        a = b + ring_stack(k)
        if L is None:
            sl = BS3_L[BOND_RINGS[k]]
            tip = a + TW3_T - sl
            ok, eng = bond_screw_ok(BOND_SKU[k], 0.0, b - tip, tip, t_)
            assert ok, f"bond screw {k}: tip {tip:.2f} (outer face {-t_:.2f}), engaged {eng:.2f} of PEM {BOND_SKU[k]} {PEM_THREAD[BOND_SKU[k]]}"
            out[f"pe_nut_{k}"] = (_ax(c, n, a, a + TW3_T, TW3_R) - _ax(c, n, a - 1, a + TW3_T + 1, 1.6)) + _ax(c, n, a + TW3_T, a + TW3_T + BH3_K, BH3_R) + _ax(c, n, tip, a + TW3_T, 1.4)
            continue
        nm_ = {"F": ["pe_ring_F1", "pe_ring_F2"]}.get(k, [f"pe_ring_{k}"] * BOND_RINGS[k])
        past = stud_past(L - PEM_L_TOL, t_, [RING_TMAX.get(x, ring_t(x)) for x in nm_], TW_T, BNUT_H)
        assert past >= THREAD_PAST_MIN - 1e-6, f"bond stud {k}: worst-case thread past the nut {past:.2f} < {THREAD_PAST_MIN}"
        nut = Plane(origin=c, z_dir=n).location * Pos(0, 0, a + TW_T) * extrude(RegularPolygon(BNUT_AF / math.sqrt(3), 6), BNUT_H)
        nut = nut + _ax(c, n, a, a + TW_T, 4.5)                                          # DIN 6796 M4, OD 9, at its free height 1.3
        out[f"pe_nut_{k}"] = nut - _ax(c, n, a - 1, a + TW_T + BNUT_H + 1, 2.05)
    return out

def lid():
    L = sheet_extrude(lid_oml(), XR + 0.5, XF - 0.5, inside_left=False)
    for cc in CONNS.values():
        x, y, sx, sy = cc[:4]
        if cc[5] == "n":
            L -= cyl_z(x, y, H - 8, H + 1, sx / 2 + 0.2)
            continue
        g = 0.15 if cc[5] in ("s", "r") else 0.5                    # snap-in: maker's cutout +0.2/-0 is the window; cut +0.3 so 0.10-0.25 of coat leaves >= nominal (lid review M1)
        L -= box(x - sx / 2 - g, x + sx / 2 + g, y - sy / 2 - g, y + sy / 2 + g, H - 8, H + 1)
    L -= cyl_z(*ANT_XY, H - 8, H + 1, ANT_HOLE / 2)                                             # antenna jack in 2 nylon shoulder washers (MB-53)
    L -= cyl_z(*LID_BOND, H - 8, H + 1, FH_M4_H / 2)                                          # FH-M4 stud hole H .159 in (SCS catalog 2026-12-04)
    L -= box(SB_C[0] - SB_HOUS[0] / 2 - 1.0, SB_C[0] + SB_HOUS[0] / 2 + 1.0, SB_C[1] - SB_HOUS[1] / 2 - 1.0, SB_C[1] + SB_HOUS[1] / 2 + 1.0, H - 8, H + 1)
    for cc in CONNS.values():
        for (xx, yy) in conn_holes(cc):
            L -= cyl_z(xx, yy, H - 8, H + 1, (4.0 if cc[5] == "r" else 4.30) / 2)
    for x in LID_SCREW_X:
        for s in (-1, 1):
            L -= cyl_y(x, s * (WL / 2 + 1), s * (WL / 2 - T - 1), LID_SCREW_Z, 4.5 / 2)      # M3 + washer, float (audit F5)
    return L

def lid_screws():
    out = []
    for x in LID_SCREW_X:
        for s in (-1, 1):
            yh = s * WL / 2
            out.append(cyl_y(x, yh, yh + s * 1.65, LID_SCREW_Z, 2.75) + cyl_y(x, yh, s * (W / 2 - T - 2.0), LID_SCREW_Z, 1.45))
    return Compound(out)

def pem_body_lid():
    out = []
    for x in LID_SCREW_X:
        for s in (-1, 1):
            yi = s * (W / 2 - T)
            out.append(cyl_y(x, yi, yi - s * 1.5, LID_SCREW_Z, 2.9) - cyl_y(x, yi + s, yi - s * 2.5, LID_SCREW_Z, 1.45))
    return Compound(out)

def lid_connectors():
    out = {}
    for n, cc in CONNS.items():
        x, y, sx, sy, d, ax = cc
        if ax == "n":
            out[n] = cyl_z(x, y, LID_IN - d, H, sx / 2) + cyl_z(x, y, H, H + 3.0, sx / 2 + 2.5)
            continue
        if ax in ("r", "s"):
            if ax == "r":                                        # rear mount: face 0.7 proud of the lid, flange inside under the lid
                out[n] = box(x - sx / 2, x + sx / 2, y - sy / 2, y + sy / 2, LID_IN - d, H + 0.7) + box(x - 11.5, x + 11.5, y - 24.0, y + 24.0, LID_IN - 2.5, LID_IN) - cyl_z(x, y - 20.0, LID_IN - 4, LID_IN + 1, 1.75) - cyl_z(x, y + 20.0, LID_IN - 4, LID_IN + 1, 1.75)   # flange 48 x 23 x 2.5 (Schurter 6100-3 datasheet 2025-10-01)
            else:
                out[n] = box(x - sx / 2, x + sx / 2, y - sy / 2, y + sy / 2, LID_IN - d, H) + box(x - sx / 2 - 3, x + sx / 2 + 3, y - sy / 2 - 3, y + sy / 2 + 3, H, H + 3.0)   # body + front flange ⚠️ 3 mm
            if n.startswith("outlet"):                           # 738W-X2/35: body 24 x 24 (modelled at the 24.5 cut-out), cover 28 x 28 x 6.2 above the panel, solder lugs below
                zb = LID_IN - d
                out[n] = box(x - sx / 2, x + sx / 2, y - sy / 2, y + sy / 2, zb, H) + box(x - 14.0, x + 14.0, y - 14.0, y + 14.0, H, H + 6.2)
                for k_, (lx, ly, ax_, ln) in OUTLET_LUGS.items():         # own parts: L / N lugs are live metal, the G lug is PE metal (clearance_v17)
                    hw, ht = OUTLET_LUG_W / 2, OUTLET_LUG_T / 2
                    out[f"outlet_lug_{k_}"] = box(lx - hw, lx + hw, ly - ht, ly + ht, zb - ln, zb) if ax_ == "y" else box(lx - ht, lx + ht, ly - hw, ly + hw, zb - ln, zb)
            if n.startswith("inlet"):
                out[n] = out[n] + box(x - 6.0, x + 8.0, y - 9.8, y + 9.8, LID_IN - 35.0, LID_IN - 18.0)      # 6100-3 L/N/PE joints + boots (PE lug ~4 mm off the row, lugs ~2.3 deeper than the 1061; pcb rev Q): counted as mains-live (conservative)     # L / N axial sleeved solder joints + their bend, down to z ~305 (lid review 4 M1)
            continue
        body = box(x - sx / 2, x + sx / 2, y - sy / 2, y + sy / 2, LID_IN - d, H + 6)
        ex = CONN_HOLE + 3
        flange = box(x - sx / 2 - ex, x + sx / 2 + ex, y - sy / 2 - 3, y + sy / 2 + 3, H, H + 2)
        for (xx, yy) in conn_holes(cc):
            flange -= cyl_z(xx, yy, H - 1, H + 3, 1.6)
        out[n] = body + flange
    return out

def pem_lid_panel():
    """Lid PE splice stud: PEM FH-M4-12 flush stud (SCS hardware), head flush in the lid top, 12 mm long from the outside face (MB-47; was FH-M3-10)."""
    x, y = LID_BOND
    return cyl_z(x, y, H - LID_STUD_L, H, 2.0)

def panel_screws():
    """Lid PE splice stack on the FH-M4-12 stud, inside, below the TE 35605 splice ring (harness17 lid_pe_ring): DIN 6796 M4 conical spring washer (free
    height 1.3, OD 9.0), ISO 4035 M4 thin nut (7 AF, 2.2), 1.6 N·m (MB-47; was ring + DIN 6796 M3 + DIN 985 M3 nyloc on an FH-M3-10)."""
    x, y = LID_BOND
    a = LID_IN - 1.02                                                    # under the TE 35605 tongue (1.02 nominal)
    lid_stack = (cyl_z(x, y, a - TW_T, a, 4.5) + Pos(x, y, a - TW_T - LID_NUT_H) * extrude(RegularPolygon(BNUT_AF / math.sqrt(3), 6), LID_NUT_H)) - cyl_z(x, y, a - 8, a + 1, 2.05)
    st = None
    for (xx, yy) in conn_holes(CONNS["inlet_iec_c14"]):                  # rear-mount inlet: ISO 7380 M3 x 10 button from outside, spring washer + nut under the flange (Schurter hardware), 0.4 N·m
        st = (cyl_z(xx, yy, H, H + 1.65, 2.85) if st is None else st + cyl_z(xx, yy, H, H + 1.65, 2.85)) + cyl_z(xx, yy, H - 10.0, H, 1.45) + (Pos(xx, yy, LID_IN - 2.5 - 3.2) * extrude(RegularPolygon(5.5 / math.sqrt(3), 6), 2.4) - cyl_z(xx, yy, LID_IN - 8, LID_IN, 1.6))
    return lid_stack, st

# ======================= front / rear plates =======================
def plate(front):
    zc = (PZ0 + PZ1) / 2
    with BuildSketch(Plane.YZ) as sk:
        with Locations((0, zc)):
            RectangleRounded(PW, PZ1 - PZ0, PR)
        with Locations((0, PZ0)):
            RectangleRounded(PW - 2 * LEG, 2 * ARCH_H, ARCH_R, mode=Mode.SUBTRACT)
        with Locations((0, PZ1 - SLOT_TOP - SLOT_H / 2)):
            SlotCenterToCenter(SLOT_L - SLOT_H, SLOT_H, mode=Mode.SUBTRACT)
        if front:
            with Locations(*front_holes()):
                Circle(HOLE_D / 2, mode=Mode.SUBTRACT)
        else:
            fh = set(fan_holes())
            with Locations(*[p for p in rear_holes() if p not in fh]):
                Circle(HOLE_D / 2, mode=Mode.SUBTRACT)
            with Locations(*fan_holes()):
                Circle(FAN_GRID_D / 2, mode=Mode.SUBTRACT)
        with Locations(*SCREW_YZ):
            Circle(SCREW_CLR / 2, mode=Mode.SUBTRACT)
        with Locations(*[yz for k, yz in BOND_PLATE.items() if (k == "F") == front]):
            Circle((FH_M4_H if front else S_M3_H) / 2, mode=Mode.SUBTRACT)     # PE bond: front FH-M4-12 stud, rear S-M3-0 clinch nuts (head inward)
        if not front:
            with Locations(*FAN_SCREW_YZ):
                Circle(3.0, mode=Mode.SUBTRACT)                                 # fan screws from outside: M5 x 10 thread-former (McMaster 99461A977, S9) through a coated hole: Ø6.0 (was Ø5.5, carts review 2026-12-04)
        if front:
            with Locations((0, CHG_Z)):
                SlotCenterToCenter(2 * abs(GRID_Y0) - CHG_SLOT, CHG_SLOT, mode=Mode.SUBTRACT)      # charge bar over the top pixel row
    p = extrude(sk.sketch, amount=PT)
    return p.moved(Location((XF, 0, 0))) if front else p.mirror(Plane.YZ).moved(Location((XR, 0, 0)))

def button_screw(y, z, front, shank):
    """ISO 7380 M4 button head."""
    xo = XF + PT if front else XR - PT
    s = 1 if front else -1
    head = cyl_x(xo, xo + s * 2.2, y, z, 3.8)
    head -= Pos(xo + s * 1.4, y, z) * Rot(0, 90, 0) * extrude(RegularPolygon(1.44, 6), 1.0, both=True)
    return head + cyl_x(xo, xo - s * shank, y, z, 1.65 if shank > 10 else TAB_TAP / 2)

def plate_screws(front):
    return Compound([button_screw(y, z, front, PT + T + 0.5) for (y, z) in SCREW_YZ])      # all seven: the PE lug and IMD ring moved to bare studs (BOND_PLATE)

IMD_YZ = _sn(TOP_SCREW_K, 0)                                    # rear plate, -y top screw (was the IMD ring until 2026-12-04: now BOND_PLATE["RA"])

FOOT_YC, FOOT_LEN = 61.6, 12.0                                   # on the leg's flat sole (|y| 55..68.3); the corner beyond is rounded (review passes 5-7: no fangs)
def feet():
    """4 x McMaster 8507K43 neoprene U trim (inside 3.18 x 6.35, outside 6.35 x 7.94, wall 1.59; page read 2026-12-15): a straight 12 mm length on each leg's flat sole, 1.59 mm under the plate."""
    out = []
    for x in (XF + PT / 2, XR - PT / 2):
        for s in (-1, 1):
            y0, y1 = s * FOOT_YC - FOOT_LEN / 2, s * FOOT_YC + FOOT_LEN / 2
            b_ = box(x - PT / 2 - 1.59, x + PT / 2 + 1.59, y0, y1, PZ0 - 1.59, PZ0 + 6.35)
            b_ = fillet(b_.edges().filter_by(Axis.X), 1.2) - box(x - PT / 2, x + PT / 2, y0 - 3, y1 + 3, PZ0, PZ0 + 9.0)
            out += list(b_.solids())
    return Compound(out)

# ======================= front zone: LED board only =======================
LED_HDR_Y = -72.96                                              # pcb LED board 2026-11-30: no pixels lost, one air hole dropped
LEDB_Y = 80.0                                                    # LED board half-width (pcb, spec §5); only the diffuser is PANEL_Y wide
def _front_panel(x0, x1, hw=PANEL_Y):
    p = box(x0, x1, -hw, hw, ZB - 4.0, LED_TOP)
    for (y, z) in SCREW_YZ:
        if abs(y) < 1e-6:
            p -= box(x0 - 1, x1 + 1, -5.4, 5.4, ZB - 5, z + TAB_H / 2 + 0.4)
        else:
            p -= box(x0 - 1, x1 + 1, math.copysign(TAB_END - 0.4, y), math.copysign(PANEL_Y + 1, y), z - TAB_H / 2 - 0.4, z + TAB_H / 2 + 0.4)
    for (y, z) in air_holes():
        if abs(y) + 4.0 <= hw:
            p -= cyl_x(x0 - 1, x1 + 1, y, z, 2.5 if abs(y) + 4.5 > hw or z - (ZB - 4.0) < 4.5 or LED_TOP - z < 4.5 else 3.0)      # edge column Ø5: web 1.5 to the edge
    for (y, z) in panel_screw_yz():
        p -= cyl_x(x0 - 1, x1 + 1, y, z, 1.7)
    return p

LED_FUSE_WIN = (-79.95, -74.95, 275.9, 283.5)                      # window over the LED board's SMD fuse (pcb 2772da75, reviewed 2026-12-01; centre y -77.45, z 279.70)
def diffuser():
    """Plain: no fuse window since the 617-pixel LED REV C (pcb puts F1 on the board's back; MB-34, 2026-12-04). LED_FUSE_WIN kept for the record."""
    return _front_panel(XD0, XD1)

def led_board():
    return _front_panel(XL0, XL0 + 1.6, LEDB_Y)

def led_spacers():
    """4 x 3 mm spacers on the panel screws, LED board -> diffuser (spec/interface.md §5)."""
    return Compound([cyl_x(XL0 + 1.6, XD0, y, z, 2.75) - cyl_x(XL0, XD0 + 1, y, z, 1.5) for (y, z) in panel_screw_yz()])

def led_header():
    """LED link header on the board's back, top edge, mating from above (Mini-Fit Jr 2x2 envelope)."""
    return box(XL0 - 13.8, XL0, -77.85, -68.15, 290.95, 303.85)          # Mini-Fit Jr 2x2 0039300040, back face, mates +z (off-board depth 13.8 from the BMS figure, not re-read from Molex)

def panel_mount():
    xe = ep_x[1] + EP_T / 2
    so, sc = [], []
    for (y, z) in panel_screw_yz():
        s = Pos(0, y, z) * Pos((xe + XL0) / 2, 0, 0) * Rot(0, 90, 0) * extrude(RegularPolygon(5.5 / math.sqrt(3), 6), (XL0 - xe) / 2, both=True)
        so.append(s - cyl_x(xe - 1, XL0 + 1, y, z, 1.45) + cyl_x(xe - 6.0, xe, y, z, 1.25))          # S7 male stud 6 mm into the end-plate tap (drawn at the Ø2.5 tap drill)
        sc.append(cyl_x(XD1, XD1 + 1.65, y, z, 2.85) + cyl_x(XD1 - 12.0, XD1, y, z, 1.45))          # S6 ISO 7380 M3 x 12: diffuser 3.0 + spacer 3.0 + board 1.6 = 7.6, 4.4 into the S7 female (1.5 d) ⚠️ Würth female depth not read
    return Compound(so), Compound(sc)

def ant_parts():
    """External Wi-Fi antenna on top of the lid (Chris 24 Dec 2026, MB-53: "put it in a convenient location on the top"; was on the rear plate, MB-34).
    The shell is all aluminium, so the antenna must be outside it.
    - Antenna: Abracon PRO-EX-348 stub (Chris 2026-12-19, PCB-36: "Okay, let's do the stub"), 2.4 GHz, RP-SMA plug. Datasheet rev 06-03-25 p. 4:
      one body 28 +/- 0.5 long, D 12 +/- 0.3, tip R5, no separate coupling nut; 1/4-36 thread about 5.8 deep by scale (unconfirmed). It stands straight up.
    - Bulkhead pigtail: TE Linx CSI-RGFB-300-UFFR (drawing CSI-RGFB-ccc-UFFR-p rev D, 27-Oct-17): U.FL plug to RP-SMA jack, 1.13 mm coax,
      300 +/- 4.5 mm; body hex 2.6 thick, 1/4-36 UNS thread 11.4 long from the hex face, nut 8.0 AF. Linx's D hole is NOT used, see below; nut torque
      7-10 in-lb. Hex AF and nut thickness are not on the drawing (modelled 8.0 AF, nut 2.4, unconfirmed).
    - Insulated mount: the coax shield is pack- (node A), the chassis floats from the pack under the IMD. A jack clamped straight into the lid would
      bond pack- to the chassis. So it sits in 2 x Keystone 7687 nylon shoulder washers (1/4", ID 6.43, shoulder D 7.87 x 0.81, flange D 11.13,
      1.63 overall), one from each side, in a round D 8.3 hole (7.87 + 0.26 coat + 0.17 float). The two shoulders total 1.62: keep the coat round the
      hole (coated lid 1.70 to 1.97; a bare one, 1.60, would leave them touching). No D-flat: the nut clamps on nylon, bench check.
    - Position: ANT_XY, in the row of the wake button (-120) and the SB175 (-32), same 88 mm spacing.
    Returns {name: solid}; insulators are ant_insul_in / ant_insul_out (nylon), everything else brass/plastic."""
    x, y = ANT_XY; out = {}
    fl, sh = 1.63 - 0.81, min(0.81, T / 2 - 0.02)                  # shoulders drawn 0.04 short of touching: the modelled lid is the bare 1.60
    out["ant_insul_in"] = (cyl_z(x, y, LID_IN - fl, LID_IN, 11.13 / 2) + cyl_z(x, y, LID_IN, LID_IN + sh, 7.87 / 2)) - cyl_z(x, y, LID_IN - 5, LID_IN + 5, 6.43 / 2)      # from inside
    out["ant_insul_out"] = (cyl_z(x, y, H, H + fl, 11.13 / 2) + cyl_z(x, y, H - sh, H, 7.87 / 2)) - cyl_z(x, y, H - 5, H + 5, 6.43 / 2)                                      # from outside
    zh = LID_IN - fl                                               # hex face against the inner nylon flange
    out["ant_bulkhead"] = Pos(x, y, zh - 1.3) * extrude(RegularPolygon(8.0 / math.sqrt(3), 6), 1.3, both=True) + cyl_z(x, y, zh, zh + ANT_THREAD, 6.35 / 2) + cyl_z(x, y, ANT_TAIL_Z, zh - 2.6, 1.5)      # hex, thread, crimp ferrule + heat shrink (~15 mm by scale)
    zn = H + fl
    out["ant_nut"] = Pos(x, y, zn + 1.2) * extrude(RegularPolygon(8.0 / math.sqrt(3), 6), 1.2, both=True) - cyl_z(x, y, zn - 1, zn + 3, 6.4 / 2)
    zc = zn + 2.4 + 0.4                                            # stub face 0.4 above the nut
    out["ant_whip"] = cyl_z(x, y, zc, zc + 7.0, 6.0) + Pos(x, y, zc + 15.0) * Cone(6.0, 5.0, 16.0) + Pos(x, y, zc + 23.0) * Sphere(5.0) - cyl_z(x, y, zc - 1, zc + 5.8, 6.4 / 2)
    return out

# ======================= module =======================
NUT_W, NUT_H = 7.0, 2.2                                            # DIN 439 M4 thin nut + threadlocker (audit B1: ISO 10511 nyloc is 5.0 mm, not 2.9)
POCKET_H = 2.9                                                     # pocket height kept (3.1 with the 0.2 gap): end plates unchanged
HOLD_Y = 46.0
def so_ys(x):
    """Deck-1 standoffs: front (-48, +55), rear the same end plate turned 180 deg (-55, +48). +55 at the front: the LED panel hole at y +46.7
    broke into the T-slot at +48; +48 at the rear clears the relay (D46)."""
    return (-SO_Y, 55.0) if x > 0 else (-55.0, SO_Y)
SO_Y = 48.0                    # v16: 55. Moved so the deck-1 screw at the rear +y end clears the relay (y >= 53)

def tslot(x, y, z_edge, inward, depth=7.0):
    """T-slot for a captive ISO 10511 M4 thin nyloc (AF 7, 2.9 high): positive locking."""
    z0, z1 = sorted((z_edge - inward * 1, z_edge + inward * 16))
    cut = box(x - 5, x + 5, y - 2.25, y + 2.25, z0, z1)
    n0, n1 = sorted((z_edge + inward * depth, z_edge + inward * (depth + POCKET_H + 0.2)))
    cut += box(x - 5, x + 5, y - NUT_W / 2 - 0.15, y + NUT_W / 2 + 0.15, n0, n1)
    nut = Pos(x, y, n0 + 0.1) * extrude(RegularPolygon(NUT_W / math.sqrt(3), 6), NUT_H) - cyl_z(x, y, n0 - 1, n1 + 1, 2.0)
    return cut, nut

CB_SO_YZ = panel_screw_yz()

def module_endplates():
    eps, nuts = [], []
    for x in ep_x:
        p = box(x - EP_T / 2, x + EP_T / 2, -EP_W / 2, EP_W / 2, Z_TRAY, EP_TOP)
        for y in (-ROD_Y, ROD_Y):
            for z in ROD_Z:
                p -= cyl_x(x - 5, x + 5, y, z, ROD_D / 2 + 0.25)
        for y in (-HOLD_Y, HOLD_Y):
            c, n = tslot(x, y, Z_TRAY, +1); p -= c; nuts.append(n)
        for y in so_ys(x):
            c, n = tslot(x, y, EP_TOP, -1, 2.5); p -= c; nuts.append(n)
        for (yy, zz) in CB_SO_YZ:                                # M3 taps for the LED standoffs (S7). Used only on the FRONT end plate; the rear one
            p -= cyl_x(x - EP_T / 2 - 1, x + EP_T / 2 + 1, yy if x > 0 else -yy, zz, 1.25)       # carries the same 4 taps unused: one part number for both (review-frontstack MINOR 2; SCS charges 4 taps x 2)
        for sy in (-1, 1):                                       # corner notches (profile cut): clear the 15 mm floor facets
            a, b = sorted((sy * EP_FOOT, sy * (EP_W / 2 + 1)))
            p -= box(x - EP_T, x + EP_T, a, b, Z_TRAY - 1, Z_TRAY + 8.5)
            a, b = sorted((sy * KEY[0], sy * KEY[1]))
            p += box(x - EP_T / 2, x + EP_T / 2, a, b, Z_TRAY - KEY_H, Z_TRAY)      # foot: through the tray into the body floor
            a, b = sorted((sy * (TWI - 1.5), sy * (TWI + TRAY_T + 0.15)))           # rail web slot, open at the top (1.5 wider inside: bend radius)
            p -= box(x - EP_T, x + EP_T, a, b, EP_TOP - WEB_RAIL + TRAY_T - 0.5, EP_TOP + 1)
        eps.append(p)
    return Compound(eps), Compound(nuts)

def key_slots():
    """Foot slots shared by tray and body floor: (x0, x1, y0, y1)."""
    out = []
    for x in ep_x:
        for sy in (-1, 1):
            gy = KEY_GAP if sy < 0 else 0.6                      # -y feet locate the module sideways, +y feet float
            y0, y1 = sorted((sy * (KEY[0] - gy), sy * (KEY[1] + gy)))
            x0, x1 = x - EP_T / 2 - KEY_GAP, x + EP_T / 2 + KEY_GAP
            if x < 0:
                x0 -= GROW; x1 += FWD                            # rear floats both ways
            out.append((x0, x1, y0, y1))
    return out

def hold_slots():
    """M4 hold-down holes: round at the front, slotted at the rear: (x0, x1, y)."""
    return [(x - (GROW if x < 0 else 0.0), x + (FWD if x < 0 else 0.0), y) for x in ep_x for y in (-HOLD_Y, HOLD_Y)]

def slot_z(x0, x1, y, z0, z1, r):
    c = cyl_z(x0, y, z0, z1, r)
    if x1 > x0:
        c += cyl_z(x1, y, z0, z1, r) + box(x0, x1, y - r, y + r, z0, z1)
    return c

def bent(profile, x0, x1):
    """Constant-section part: closed (y, z) outline extruded along x."""
    return Pos(x0, 0, 0) * extrude(Plane.YZ * Polygon(*profile, align=None), amount=x1 - x0, dir=(1, 0, 0))

TRAY_RI = 0.032 * IN                                               # SCS 5052 .090: effective bend radius, K 0.37, BD90 .142 in, min flange .326 in
TRAY_XE = STACK_L / 2 - EP_T - 2.0                                 # webs stop 2 mm short of the end plates
def _arc(cy, cz, r, a0, a1, n=6):
    return [(cy + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def cell_tray():
    """One bent 5052 .090 part: floor, two 30 mm webs. Replaces the G10 floor and frame."""
    z0, z1, yo, ri, ro = Z_TRAY - TRAY_T, Z_TRAY, TWI + TRAY_T, TRAY_RI, TRAY_RI + TRAY_T
    zt = Z_TRAY + WEB_TRAY
    right = _arc(yo - ro, z0 + ro, ro, -90, 0) + [(yo, zt), (TWI, zt)] + _arc(TWI - ri, z1 + ri, ri, 0, -90)
    left = [(-y, z) for (y, z) in right]
    n = len(right) // 2
    prof = right + left[::-1]
    t = bent(prof, -TRAY_XE, TRAY_XE)
    t += box(-TRAY_X - 0.5, TRAY_X, -63.8, 63.8, z0, z1)
    t -= box(-TRAY_X - 1, -TRAY_X + 0.3, -5.6, 5.6, z0 - 1, z1 + 1)     # rear floor tab
    for (x0, x1, y0, y1) in key_slots():
        t -= box(x0, x1, y0, min(y1, 70), z0 - 1, z1 + 1)
    for (x0, x1, y) in hold_slots():
        t -= slot_z(x0, x1, y, z0 - 1, z1 + 1, 2.25)
    return t

def g10_floor():
    """Flat G10 .125 floor: cells and end plates stand on it, feet and hold-down screws go through (D53). Covers the shell seam."""
    t = box(-TRAY_X - 0.5, TRAY_X, -65.9, 65.9, Z_TRAY - FLOOR_T, Z_TRAY)
    t -= box(-TRAY_X - 1, -TRAY_X + 0.3, -5.6, 5.6, Z_TRAY - FLOOR_T - 1, Z_TRAY + 1)     # rear floor tab
    for (x0, x1, y0, y1) in key_slots():
        t -= box(x0, x1, y0, min(y1, 70), Z_TRAY - FLOOR_T - 1, Z_TRAY + 1)
        for cx in (x0, x1):
            for cy in (y0, y1):
                t -= cyl_z(cx, cy + (DOG_R if cy == y0 else -DOG_R), Z_TRAY - FLOOR_T - 1, Z_TRAY + 1, DOG_R)      # relief opens along x only: keeps the web to the floor's side edge
    for (x0, x1, y) in hold_slots():
        t -= slot_z(x0, x1, y, Z_TRAY - FLOOR_T - 1, Z_TRAY + 1, 2.25)
    return t

def top_rails():
    """Two identical 5052 .090 angles (the +y one is the -y one turned 180 deg): cells up + sideways, deck-1 mid support."""
    z0, z1, yo, ri, ro = EP_TOP, EP_TOP + TRAY_T, TWI + TRAY_T, TRAY_RI, TRAY_RI + TRAY_T
    zb = z1 - WEB_RAIL
    prof = [(RAIL_IN, z0)] + _arc(TWI - ri, z0 - ri, ri, 90, 0) + [(TWI, zb), (yo, zb)] + _arc(yo - ro, z1 - ro, ro, 0, 90) + [(RAIL_IN, z1)]
    web = [( -y, z) for (y, z) in prof]
    r = bent(web, -STACK_L / 2, STACK_L / 2)                    # the web drops into the end-plate slots: it can't twist
    for sx in (-1, 1):
        a, b = sorted((sx * 148.4, sx * STACK_L / 2))
        r += box(a, b, -63.0, -EAR_IN, z0, z1)
    r -= box(RAIL_NOTCH[0], RAIL_NOTCH[1], -75.0, -40.0, z1 - 6.0, z1 + 1)
    for x in ep_x:
        y = so_ys(x)[0]
        r -= slot_z(x - (10.0 if x < 0 else 0.0), x, y, z0 - 1, z1 + 1, 2.25)      # rear: open fork (the stud moves outward as the cells swell)
    for (mx, my) in MID_SO:
        if my < 0:
            r -= cyl_z(mx, my, z0 - 1, z1 + 1, 1.65)                   # M4 tap (set screw, no PEM: edge distance)
    other = Rot(0, 0, 180) * Pos(0, 0, 0) * r
    return r, other

def mid_studs():
    """M4 x 8 set screws in the rails' tapped holes, flush underneath, up into the mid standoffs."""
    return Compound([cyl_z(x, y, EP_TOP, EP_TOP + 8.0, 1.65) for (x, y) in MID_SO])

def rods():
    L = STACK_L + 14.5                                            # tails: front 7.5 (1.5 mm past the nyloc collar, 2.5 mm to the LED board), rear 7.0 (1 pitch past the ISO 7042 prevailing-torque nut; the 2.8 mm swelling float to the rear plate wins); cut 326.3 (audit M10)
    r, n = [], []
    for y in (-ROD_Y, ROD_Y):
        for z in ROD_Z:
            r.append(cyl_x(XSR - 7.0, XSF + 7.5, y, z, ROD_D / 2))
            for s in (-1, 1):
                x0 = XSF if s > 0 else XSR
                hn = 5.0 if s > 0 else 6.0                                  # front: nyloc (collar below); rear: ISO 7042 M6 all-metal prevailing-torque, full strength
                hx = Pos(x0 + (0 if s > 0 else -hn), y, z) * Rot(0, 90, 0) * extrude(RegularPolygon(10.0 / math.sqrt(3), 6, rotation=30), hn)   # flats up/down: clear of the wall tabs in swelling
                if s > 0:
                    hx += cyl_x(x0 + 5.0, x0 + 6.0, y, z, 4.4)                # front: nyloc collar
                n.append(hx - cyl_x(x0 - 1, x0 + 1, y, z, ROD_D / 2) - cyl_x(x0 - s * 1, x0 + s * 8, y, z, ROD_D / 2))
    return Compound(r), Compound(n)

def cell_pos_y(k):
    return TERM_OFF if (k // 2) % 2 == 0 else -TERM_OFF

def cells():
    out = []
    for k, x in enumerate(cell_x):
        b = box(x - CELL_T / 2, x + CELL_T / 2, -CELL_W / 2, CELL_W / 2, Z_CELL, Z_CBODY)
        for y in (-TERM_OFF, TERM_OFF):
            b += cyl_z(x, y, Z_CBODY, Z_TERM, TERM_D / 2)
        out.append(b)
    return out

def spacers():
    return Compound([box(x - G10_SPACER / 2, x + G10_SPACER / 2, -CELL_W / 2, CELL_W / 2, Z_CELL, Z_CBODY) for x in spacer_x])

def mylar_cap():
    """Cell-top Mylar, one flat sheet (D53: no rails, no folds)."""
    z0 = Z_CBODY
    yi = CELL_W / 2 + 0.05
    t = box(XSR, XSF, -yi, yi, z0, z0 + LINER)
    for x in cell_x:
        for y in (-TERM_OFF, TERM_OFF):
            t -= cyl_z(x, y, z0 - 1, z0 + LINER + 1, CAP_R)
        t -= box(x - 11, x + 11, -12, 12, z0 - 1, z0 + LINER + 1)          # window over the LF105 safety vent, a round Ø18.2 between the poles (EVE rev E fig. 7, scaled; Chris's photo 21 Dec agrees): was x ±6 until 24 Dec, which covered 22 % of it
    for x in ep_x:
        t -= box(x - EP_T / 2 - 0.2, x + EP_T / 2 + 2, -80, 80, z0 - 1, z0 + LINER + 1)
    return t

def mylar_liner():
    """Mylar under the cells, folded up inside the tray webs (follows the tray's bend radius; cell can edges are rounded)."""
    yo = CELL_W / 2 + 0.05 + LINER
    r = TRAY_RI
    zt = Z_TRAY + WEB_TRAY + 4.0
    right = _arc(yo - r, Z_TRAY + r, r, -90, 0) + [(yo, zt), (yo - LINER, zt)] + _arc(yo - r, Z_TRAY + r, r - LINER, 0, -90)
    left = [(-y, z) for (y, z) in right]
    return bent(right + left[::-1], -TRAY_XE, TRAY_XE)

def standoffs():
    """Deck-1 standoffs, M4 hex 15 mm: 4 M-F (8 mm male through the rail into the end-plate T-nut: they clamp the rails) and
    3 F-F on set screws in the rails' M4 taps."""
    so, z0 = [], EP_TOP
    ends = [(x, y) for x in ep_x for y in so_ys(x)]
    for (x, y) in ends + MID_SO:
        h = hexz(x, y, z0, Z_DECK1, 7.0) - cyl_z(x, y, z0 - 1 if (x, y) in MID_SO else Z_DECK1 - 9.0, Z_DECK1 + 1, 1.95)
        so.append(h + cyl_z(x, y, z0 - 8.0, z0, 1.95) if (x, y) in ends else h)
    return Compound(so)

def holddown_screws():
    out = []
    for x in ep_x:
        for y in (-HOLD_Y, HOLD_Y):
            out.append(cyl_z(x, y, ZS - 2.2, ZS, 3.8) + cyl_z(x, y, ZS, Z_TRAY + 13.5, 1.95))
    return Compound(out)

BB_W = 25.0
BUS_A_CUT = 4.0
TAP_Y = TERM_OFF - 7.5
TAP_X15, TAP_X24 = 110.34, 73.56                                  # flex taps, mm from the centre tap T3
def tap_pts():
    x3 = (cell_x[3] + cell_x[4]) / 2                                  # taps halfway between the cell boundaries (109.81, 73.21) and the flex holes (110.86, 73.91), lanes/pcb/flex/tap_move.py, 24 Dec: room for thin cells and for swelling
    o = lambda i, d: x3 + math.copysign(d, (cell_x[i] + cell_x[i + 1]) / 2 - x3)
    return [(o(0, TAP_X15), -TAP_Y), (o(1, TAP_X24), TAP_Y), (x3, -TAP_Y),
            (o(5, TAP_X24), TAP_Y), (o(6, TAP_X15), -TAP_Y - 5.0)]      # T5 moved -5 for the rotated pack+ step (MB-17)

def busbars():
    out = {}
    taps = tap_pts()
    for p, name in enumerate("ABC"):
        a, b = 2 * p, 2 * p + 3
        y = cell_pos_y(2 * p)
        bar = box(cell_x[a] - BB_W / 2, cell_x[b] + BB_W / 2, y - BB_W / 2, y + BB_W / 2, Z_BB, Z_COP)
        if name in "AC":                                              # 24 Dec (final-mech M2): one corner cut, 7.5 mm to the rear deck-1 standoff (was 6.2, rule 7); it also tells bus_A from bus_B. C is A turned over end for end
            xe, sg = (cell_x[a] - BB_W / 2, 1) if name == "A" else (cell_x[b] + BB_W / 2, -1)
            bar -= Pos(0, 0, Z_BB - 1) * extrude(Polygon((xe - sg, y + BB_W / 2 + 1), (xe + sg * (BUS_A_CUT + 1), y + BB_W / 2 + 1), (xe - sg, y + BB_W / 2 - BUS_A_CUT - 1), align=None), Z_COP - Z_BB + 2, dir=(0, 0, 1))
        for k in range(a, b + 1):
            if k == a:
                bar -= cyl_z(cell_x[k], y, Z_BB - 1, Z_COP + 1, 3.3)
            else:                                                    # 6.6 x 9.6 obround along x: stud-pitch tolerance and swelling (audit copper M2)
                bar -= slot_z(cell_x[k] - 1.5, cell_x[k] + 1.5, y, Z_BB - 1, Z_COP + 1, 3.3)
        tx, ty = taps[p + 1]
        bar -= cyl_z(tx, ty, Z_BB - 1, Z_COP + 1, 1.30)                # M3 tap drawn Ø2.60 per SCS tapping table (audit copper M1)
        out[name] = bar
    return out

DOCAN_STUD = 20.0                                                  # the longest stud Chris measured, 23 Dec (19 to 20); drawn at 15.2 until 24 Dec, from: measured 21 Dec (Chris photos, MB-49): caliper on the can top 18.6 to the tip, boss 3.4 -> 15.2 above the terminal face ⚠️ ±1
def terminal_screws():
    out = []
    for x in cell_x:
        for y in (-TERM_OFF, TERM_OFF):
            out.append(cyl_z(x, y, Z_COP, Z_COP + 5.2, 5.5) + cyl_z(x, y, Z_BB, Z_BB + DOCAN_STUD, 3.0))   # Docan welded M6 stud + nut (MB-5)
    return Compound(out)

def tap_screws():
    out = []
    for (x, y) in tap_pts():
        zt = Z_COP + FLEX_STF + 0.3                                      # M3 x 5 on ring stiffener + flex: tip 1.3 below the bar
        out.append(cyl_z(x, y, zt, zt + 1.65, 2.85) + cyl_z(x, y, zt - 5.0, zt, 1.25))   # ISO 7380-1 M3 head dk 5.7 x k 1.65 (review-flextap m4)
    return Compound(out)

FLEX_STF = 0.2
FLEX_Y = 17.0                                                    # +y side: one 19 mm jog instead of 51 (pcb, 2026-11-30); taps T1/T3/T5 on -y get long tabs that cross y 0 at cell boundaries
FLEX_W, FLEX_T, FLEX_R = 8.0, 0.3, 7.0                          # tail width, envelope thickness, bend radius (rule >= 3)
FLEX_X = -158.85                                                 # tail rises outside the rear edge of both decks (x -156), 7 mm off the rear plate: no slot in any G10 (Chris 2026-11-30)
FLEX_YV = 36.0                                                   # +y of the fan (y 27.8)
BMS = (-105.0, 108.4, -20.0, 45.0)                                # rev B 213.4 x 65: +x edge 0.7 inside the 5191 fuse lift-out (x 109.1); rev A was 160 x 65 on a bridge
J1_Y = 24.5

def sense_flex():
    """Flex CCS (PCB fab, pcb lane): spine at y -17 along the cell tops, ring tabs on the 5 taps, tail up beside the
    charger's -y face into J1 (FPC) on the BMS board's -x edge. Envelope only: outline not designed yet."""
    z = Z_COP + FLEX_STF                                                # ring stiffener 0.2 FR4 (pcb 2026-12-01; was 1.3 assumed)
    # planar part: pcb's real outline (lanes/pcb/flex/flex-outline.dxf -> flex_outline17.json, pack coords), clipped at x -136; U-loop tabs to y ±43.5
    import json as _js
    _d = _js.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "flex_outline17.json")))
    xt = tap_pts()[2][0]                                              # the flat part sits on T3 (centre tap); the tail's slack takes the shift (pcb: +0 / -2.6 mm)
    f = Pos(xt, 0, z) * extrude(Polygon(*[tuple(p) for p in _d["outline"]], align=None), FLEX_T, dir=(0, 0, 1))
    f &= box(-136.0, 121.0 + xt, -60.0, 60.0, z - 1, z + 1)
    for (x, y, r) in _d["holes"]:
        f -= cyl_z(x + xt, y, z - 1, z + 1, r)
    for (x, y) in tap_pts():
        f += cyl_z(x, y, Z_COP, Z_COP + FLEX_STF + 0.1, 3.8) - cyl_z(x, y, Z_COP - 1, Z_COP + 2, 1.7)                     # ring stiffener + pad
    for (x, y) in tap_pts():
        f -= cyl_z(x, y, z + 0.3, z + 1, 2.8)                # screw head seat (above the flex)
    # tail: pcb's flat outline (flex_tail17.json: U from the spine end at x -135, V = y), unrolled over two bends about y (R 7); sideways moves are cut in the flat
    _t = _js.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "flex_tail17.json")))
    from shapely.geometry import Polygon as SP, box as sbox
    P_ = SP(_t["outline"]).buffer(0); b1a, b1b, b2a, b2b = (_t["bends"][k] for k in ("bend 1 start", "bend 1 end", "bend 2 start", "bend 2 end")); zt = Z_BMST + 1.0
    def piece(u0, u1):
        g = P_.intersection(sbox(u0, -100, u1, 100)); return g if g.geom_type == "Polygon" else max(g.geoms, key=lambda q: q.area)
    def arc_solid(cx, cz, a0, a1, y0, y1):
        n = 10
        pts = [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for r, rng in ((FLEX_R, range(n + 1)), (FLEX_R + FLEX_T, range(n, -1, -1))) for k in rng]
        return extrude(Plane(origin=(0, y0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * make_face(Polyline(*pts, close=True)), -(y1 - y0))
    xc = FLEX_X + FLEX_R; zv0, zv1 = z + FLEX_T + FLEX_R, zt - FLEX_R
    short = (zv1 - zv0) - (b2a - b1b)                                # riser needed minus riser in pcb's flat outline: the model must not stretch the flex
    print(f"flex tail: riser needs {zv1 - zv0:.1f} mm, outline has {b2a - b1b:.1f} mm, short by {short:.1f}" + (" FAIL" if not -3.5 <= short <= 0.2 else " OK (negative = slack)"))
    flat = [(-135.0 - u, v) for u, v in piece(-5.0, b1a).exterior.coords[:-1]]
    f += Pos(0, 0, z) * extrude(Polygon(*flat, align=None), FLEX_T, dir=(0, 0, 1))
    y0_, y1_ = piece(b1a, b1b).bounds[1::2]; f += arc_solid(xc, zv0, 270, 180, y0_, y1_)                           # bend 1: rearward -> up
    y0_, y1_ = piece(b1b, b2a).bounds[1::2]; f += box(FLEX_X - FLEX_T, FLEX_X, y0_, y1_, zv0, zv1)                   # straight riser beside the fan
    y0_, y1_ = piece(b2a, b2b).bounds[1::2]; f += arc_solid(xc, zv1, 180, 90, y0_, y1_)                              # bend 2: up -> forward
    shelf = [(xc + (u - b2b), v) for u, v in piece(b2b, 400.0).exterior.coords[:-1]]
    f += Pos(0, 0, zt) * extrude(Polygon(*shelf, align=None), FLEX_T, dir=(0, 0, 1))
    return f

# ======================= decks =======================
NEG_FX = -144.0                                                  # pack- flange rear edge (was -147.5): leaves a web in deck 1 for the rear standoff screw at y -55
NEG_CUT = (NEG_FX - 0.6, -114.0, -73.0, -47.0)                         # deck-1 passage for the pack- riser + flange
POS_CUT = (105.0, 135.5, -26.5, 10.0)                            # deck-1 passage: pack+ riser, flange, 5191 bolt head
CHG_X0, CHG_X1 = -122.0, -122.0 + CHG[0]                          # MB-45 B (Chris 2026-12-18): slid 4 mm forward (was -126) so the real relay fits beside the charger's DC terminal
CHG_Y0, CHG_Y1 = FY - CHG[1], FY
CHG_BRX = (CHG_X0 + 44.65, CHG_X0 + 44.65 + 106.4)                  # NPB-360-SPEC 2026-07-06 p.6: 4 x M3 (L 5) in the SIDES only, none in the base; from the TB end
CHG_BRZ = 13.5                                                     # side-hole height above the base ⚠️ scaled from MEAN WELL's photo
CHG_FOOT = 11.0                                                    # foot screw, out from the charger's -y side
CHG_FOOT_DX = (0.0, 3.0)                                               # 24 Dec (final-mech M2): the front foot screw sits 3 mm forward in the bracket's cross slot: 7.7 mm to a 20 mm cell stud (was 5.0; rule 7)
CHG_FSLOT = 3.0                                                        # half length of that slot; centred, so the bracket stays symmetric and has no hand
CHG_SCREW_XY = [(x + dx, CHG_Y0 - CHG_FOOT) for x, dx in zip(CHG_BRX, CHG_FOOT_DX)]             # M3 up through deck 1 and the bracket foot, nyloc on top
INV_X0, INV_X1 = -86.0, 100.0
INV_Y0, INV_Y1 = FY - INV[1], FY
INV_YC = (INV_Y0 + INV_Y1) / 2
INV_SCREW_XY = [(x, y) for x in ((INV_X0 + INV_X1) / 2 - 87.3, (INV_X0 + INV_X1) / 2 + 87.3) for y in (INV_YC - 44.3, INV_YC + 44.3)]
# charger relay TE V23134-B1052-C642 standing upright, tabs up, bracket ear on a 7 mm nylon spacer on the +y wall (MB-45 B, 2026-12-19).
# Relay frame (TE Power Relay F4, Rev 0217 p.3): a = across, negative toward the bracket ear; b = across; c = tab axis (0 at the tab face).
# Cover code 1 of B1052 = "Bracket at terminal 30 ISO" (p.5 ordering key): the ear is on pin 30's side. The ear is metal and pin 30 sits ~4.4 mm from it,
# Placement (Chris, 19 Dec, MB-45/MB-48: "Can't you just put it down on the bottom surface?"): the relay LIES ON ITS SIDE on deck 2 (G10), ear flat on the
# deck, tabs toward +y over the open area above deck 1 (deck 2 ends at y 44 there). The ear hole sits over the deck-2 post at RELAY_POST, so that post's
# nylon M4 (1 mm longer) clamps the ear: no wall hole, spacer, wing nut or extra screw. The ear touches only G10 and nylon, so it needs no isolation.
# Frame: a = +z (ear at the bottom), b = +x, c = +y. Pin 30 is the low pin (z ~284.8), 87 the high one.
RELAY_POST = (-132.0, -6.0)        # back at -6 (22 Dec): with the real 10 AWG (bend R 13.4) both relay leads turn before the +y wall; -17.5 put the body in front of the PP45 plugs
RELAY_T = (RELAY_POST[0], RELAY_POST[1] + 40.9, Z_D2 + 16.95)      # ear hole (a -16.45, b 0, c -40.9) over the post; ear underside on deck 2
RELAY_ENV = {"body": ((-12.95, 12.95), (-12.95, 12.95), (-24.9, 0.0)), "ear": ((-16.95, -15.95), (-7.5, 7.5), (-46.9, -12.9)),
             "web": ((-15.95, -12.95), (-7.5, 7.5), (-24.9, -12.9))}            # ⚠️ envelope from p.3, not a full model
def relay_w(a, b, c):
    """relay frame -> world: a = +z, b = +x, c = +y"""
    return (RELAY_T[0] + b, RELAY_T[1] + c, RELAY_T[2] + a)
RELAY_SCREW = relay_w(-16.45, 0.0, -40.9)                       # ear hole (p.3: 6 from the ear end) over RELAY_POST
RELAY = (RELAY_T[0] - 12.95, RELAY_T[0] + 12.95, RELAY_T[1] - 24.9, RELAY_T[1])
BAY_SO_XY = [(-135.0, -27.0), (-55.0, -72.0), (40.0, -72.0), (90.0, -73.0), (86.0, -25.0)]
D2_X0 = -148.5                                                   # deck 2 rear edge (was -156): clear of the 80 mm fan
D2_POST_XY = [RELAY_POST, (-143.0, 28.0), (-37.0, -28.0), (115.0, 74.0)]            # third post outside the BMS board (y < -20): deck 2 + inverter + BMS go in as one module, screwed from above; 19 Dec (Chris, MB-48): the +x post moved from (95.9, -26) (2.3 mm from the GV14, on a tab sticking out of deck 2) to the shelf at (-37, -28), midway between two cell-stud rows: no tab, no contactor nearby; (-132, -6) also clamps the charger-relay ear (screws_relay); (-143, 28) sits under the relay body, driven before the relay goes on
BRIDGE_POST_XY = BMS_HOLE_XY = [(-100.0, -16.5), (105.0, 7.0), (-100.0, 40.0), (105.0, 40.0)]      # board on posts straight from deck 2
TIE_SLOTS_D1 = []

SIDE_PAD = (151.92, 6.35, 5.95, 188.0)                               # D52 (Chris, MB-11 2026-12-01: end plates): 4 McMaster 95495K24 bumpers (tapered square 12.7 x 12.7 x 5.95, PU 65A, -18..82 °C; McMaster page read 2026-12-15) on the walls beside the end-plate edges (±79): 0.45 gap; modelled as the full 12.7 square (taper ignored, conservative)
D1Y = FY                                                         # ±79; ±81.9 side stop tried 2026-11-30 and reverted: FE shows the floor alone is enough (fe_side*.py)
D1_EDGE = [(-157.0, -119.0, -1), (-157.0, -123.0, 1), (131.0, 157.0, 1)]     # 24 Dec (final-mech M1): 2 mm off three corners: the insulated sleeves of the wall earth rings reach in to y ±79.02 and deck 1 is lowered past them
D1_CUT = 2.0
def deck1(edge=True):
    t = box(-FX, FX, -D1Y, D1Y, Z_DECK1, Z_D1)
    for (x0, x1, sy) in D1_EDGE if edge else ():
        t -= box(x0, x1, *sorted((sy * (D1Y - D1_CUT), sy * (D1Y + 1))), Z_DECK1 - 1, Z_D1 + 1)
    for (x0, x1, y0, y1) in (NEG_CUT, POS_CUT):
        t -= box(x0, x1, y0, y1, Z_DECK1 - 1, Z_D1 + 1)
    for x in ep_x:
        for y in so_ys(x):
            t -= slot_z(x - (10.0 if x < 0 else 0.0), x + (D1_FWD if x < 0 else 0.0), y, Z_DECK1 - 1, Z_D1 + 1, 2.2 if x < 0 else 2.15)     # front round holes Ø4.3 (M4 close fit): 1.93 mm web to the edge (SCS ≥ 1.9 on .250 G10)
    for (x, y) in MID_SO:
        t -= cyl_z(x, y, Z_DECK1 - 1, Z_D1 + 1, 2.2)
    # 16 stud holes deleted 22 Dec (MB-49, Chris: "short risk"; studs measured ~20 mm): deck 1 is solid, kept at its height: 1.26 mm nominal over a 20.0 mm stud tip (MB-49)
    for (x, y) in CHG_SCREW_XY:
        t -= cyl_z(x, y, Z_DECK1 - 1, Z_D1 + 1, 1.7)
    for (x, y) in BAY_SO_XY + D2_POST_XY:
        t -= cyl_z(x, y, Z_DECK1 - 1, Z_D1 + 1, 2.2)
    return t

TIE_X = (-47.0, -10.0)                                              # P1b / P3 / GND trunk on the wire shelf (cable ties, nibs up); -80 deleted 20 Dec: P1b and P3 no longer pass there
SHELF = (-104.0, 10.0, -34.0)                                      # deck 2 reaches under the DC leads: tied every 50 mm, no bracket
def side_pads():
    """4 rubber bumpers stuck inside the walls at deck-1 height: side stops for the module (D52)."""
    x, r, h, z = SIDE_PAD
    return Compound([box((ep_x[1] if sx > 0 else ep_x[0]) - r, (ep_x[1] if sx > 0 else ep_x[0]) + r, *sorted((sy * (W / 2 - T), sy * (W / 2 - T - h))), z - r, z + r) for sx in (-1, 1) for sy in (-1, 1)])

def tie_holes():
    """Pairs of Ø3.2 holes each side of the shelf wires."""
    return [(x, y) for x in TIE_X for y in (-23.0, -30.2)]                  # Ø3.8: the 2.5 mm strap clears the hole wall at its corners (2026-12-02)

def deck2_outline():
    return [(D2_X0, -21.5), (SHELF[0], -21.5), (SHELF[0], SHELF[2]), (SHELF[1], SHELF[2]), (SHELF[1], -21.5), (106.9, -21.5), (108.4, -20.1), (108.4, 68.0), (121.0, 68.0), (121.0, FY), (CHG_X0 + 1.5, FY),
            (CHG_X0 + 1.5, 44.0), (D2_X0, 44.0)]             # y 44 (was 53): room for the charger lead to rise to the relay in one clean bend

def deck2():
    face = Polygon(*deck2_outline(), align=None)
    t = Pos(0, 0, Z_DECK2) * extrude(face, G125)
    for (x, y) in D2_POST_XY:
        t -= cyl_z(x, y, Z_DECK2 - 1, Z_D2 + 1, 2.2)
    for (x, y) in tie_holes():
        t -= cyl_z(x, y, Z_DECK2 - 1, Z_D2 + 1, 1.9)
    for (x, y) in INV_SCREW_XY:
        t -= cyl_z(x, y, Z_DECK2 - 1, Z_D2 + 1, 1.25)                 # Ø2.5, hand-tapped M3
    for (x, y) in BRIDGE_POST_XY:
        t -= cyl_z(x, y, Z_DECK2 - 1, Z_D2 + 1, 1.7)
    return t

def d2_posts():
    """Nylon M4 F-F hex standoffs, deck 1 -> deck 2 (51.5 mm: 50 mm catalog + 1.5 washer ⚠️)."""
    return Compound([hexz(x, y, Z_D1, Z_DECK2, 8.0) - cyl_z(x, y, Z_D1 - 1, Z_DECK2 + 1, 1.95) for (x, y) in D2_POST_XY])

def d2_screws_bottom():
    """Nylon M4 from under deck 1 into the deck-2 posts (bench)."""
    return Compound([cyl_z(x, y, Z_DECK1 - 2.4, Z_DECK1, 3.8) + cyl_z(x, y, Z_DECK1, Z_D1 + 8.0, 1.95) for (x, y) in D2_POST_XY])

def d2_screws_top():
    return Compound([cyl_z(x, y, Z_D2, Z_D2 + 2.4, 3.8) + cyl_z(x, y, Z_D2 - 10.0, Z_D2, 1.95) for (x, y) in D2_POST_XY if (x, y) != RELAY_POST])

def deck1_screws():
    return Compound([cyl_z(x, y, Z_D1, Z_D1 + 2.2, 3.8) + cyl_z(x, y, Z_DECK1 - 8, Z_D1, 1.95) for (x, y) in [(x, y) for x in ep_x for y in so_ys(x)] + MID_SO])

def charger():
    b = box(CHG_X0, CHG_X1, CHG_Y0, CHG_Y1, Z_D1, Z_D1 + CHG[2])
    # NPB-360-SPEC 2026-07-06 p. 5, scaled at 7.125 px/mm (drawing ±1 mm), 24 Dec
    b -= box(CHG_X0 - 1, CHG_X0 + 4, CHG_TB_Y - 13.0, CHG_TB_Y + 13.0, 229.5, 253.3)       # DC terminal block opening (rear)
    b -= box(CHG_X1 - 4, CHG_X1 + 1, CHG_C14[0] - 14.0, CHG_C14[0] + 14.0, CHG_C14[1] - 12.0, CHG_C14[1] + 12.0)     # C14 inlet recess (front, +y half), earth pin up
    for x in CHG_BRX:
        b -= cyl_y(x, CHG_Y0 - 1, CHG_Y0 + 5.0, Z_D1 + CHG_BRZ, 1.5)
    return b

def chg_brackets():
    """2 x L, 5052 .063, on the charger's two -y side holes (the +y side sits at the footprint edge: no foot there)."""
    out = []
    for x in CHG_BRX:
        b = box(x - 7, x + 7, CHG_Y0 - 1.6, CHG_Y0, Z_D1, Z_D1 + CHG_BRZ + 6.0) + box(x - 7, x + 7, CHG_Y0 - 22.0, CHG_Y0, Z_D1, Z_D1 + 1.6)
        z_ = Z_D1 + CHG_BRZ                                                # upright slot 3.4 x 7.4: the charger's hole height is only scaled from a photo, ±2 mm of play (24 Dec)
        b -= cyl_y(x, CHG_Y0 - 3, CHG_Y0 + 1, z_ - 2, 1.7) + cyl_y(x, CHG_Y0 - 3, CHG_Y0 + 1, z_ + 2, 1.7) + box(x - 1.7, x + 1.7, CHG_Y0 - 3, CHG_Y0 + 1, z_ - 2, z_ + 2) + slot_z(x - CHG_FSLOT, x + CHG_FSLOT, CHG_Y0 - CHG_FOOT, Z_D1 - 1, Z_D1 + 3, 1.7)
        out.append(b)
    return Compound(out)

def chg_pads():
    """2 McMaster 95495K65 dome bumpers (Ø7.9 x 1.98, PU 65A, -18..82 °C ⚠️ bench: charger top < 75 °C at full charge, else 5781T113 silicone 93 °C) on the charger's +y top; 0.32 under deck 2 (2.3 space)."""
    return Compound([cyl_z(x, CHG_Y1 - 8.0, Z_D1 + CHG[2], Z_D1 + CHG[2] + 1.98, 3.95) for x in (CHG_X0 + 62.0, CHG_X0 + 130.0)])            # clear of the inverter screw heads (x -80, 94)

# Output block Dinkle DT-66-B11W-02 (11 mm pitch, 24.6 wide, 21 deep, 9.2 between barriers, wires in from above or below, strip 12-13, M4, 1.2-1.7 N·m): the
# clamp seat is level with the case end, the barriers stand 12.6 mm out of it. SPEC p. 5: V+ nearer the +y side, screws at y 50.8 / 39.8, z 242.
CHG_TB_Y = 45.3; CHG_C14 = (50.0, 240.7)                         # block centre y; mains inlet centre y, z
CHG_VPOS = (CHG_X0 - 2.5, CHG_TB_Y + 5.5, 242.0)                 # wire centre line (OD 4.45) under the clamp screw, lying on the seat
CHG_VNEG = (CHG_X0 - 2.5, CHG_TB_Y - 5.5, 242.0)

def charger_tb():
    tb = box(CHG_X0 + 0.1, CHG_X0 + 3.9, CHG_TB_Y - 12.3, CHG_TB_Y + 12.3, 231.0, 252.0)
    for y0, y1 in ((-12.3, -10.1), (-0.9, 0.9), (10.1, 12.3)):   # the three barriers
        tb += box(CHG_X0 - 12.6, CHG_X0 + 0.1, CHG_TB_Y + y0, CHG_TB_Y + y1, 230.4, 252.6)
    return {"term_chg_tb": tb,
            "term_chg_c14": box(CHG_X1 - 4.0, CHG_X1 - 2.0, CHG_C14[0] - 13.0, CHG_C14[0] + 13.0, CHG_C14[1] - 10.0, CHG_C14[1] + 10.0),
            "term_chg_switch": box(CHG_X1, CHG_X1 + 1.7, -4.6, 10.4, 244.4, 266.2)}        # mains rocker I / O: on (I) and taped before it is buried

def charger_screws():
    foot = [cyl_z(x, y, Z_DECK1 - 2.0, Z_DECK1, 2.8) + cyl_z(x, y, Z_DECK1, Z_DECK1 + 14.0, 1.45) + (cyl_z(x, y, Z_D1 + 1.6, Z_D1 + 5.6, 3.1) - cyl_z(x, y, Z_D1 + 1, Z_D1 + 6, 1.45)) for (x, y) in CHG_SCREW_XY]
    side = [cyl_y(x, CHG_Y0 - 3.6, CHG_Y0 - 1.6, Z_D1 + CHG_BRZ, 2.8) + cyl_y(x, CHG_Y0 - 1.6, CHG_Y0 + 3.0, Z_D1 + CHG_BRZ, 1.45) for x in CHG_BRX]
    return Compound(foot + side)

def inverter():
    b = box(INV_X0, INV_X1, INV_Y0, INV_Y1, Z_INVB, Z_INVT)
    b -= box(INV_X0 - 1, INV_X0 + 7, -14.0, 53.0, Z_INVB + 1.6, Z_INVT - 1.5)     # DC end, open over the PCB to the cover (photo IMG_2200): TB1, CN100, CN301
    b -= box(INV_X1 - 12, INV_X1 + 1, 44.0, 69.0, Z_INVB + 1.6, Z_INVT - 1.5)     # AC end, open over the PCB to the cover (photo IMG_2199): CN500
    for (x, y) in INV_SCREW_XY:
        b -= cyl_z(x, y, Z_INVB - 1, Z_INVT + 1, 3.6)                # corner hole and driver path from above: the cover is notched at all 4 corners (SPEC p. 6 top view)
    return b

def inverter_spacers():
    """4 insulating spacers, OD 6, M3 clearance, 3.0 long."""
    return Compound([cyl_z(x, y, Z_D2, Z_INVB, 3.0) - cyl_z(x, y, Z_D2 - 1, Z_INVB + 1, 1.6) for (x, y) in INV_SCREW_XY])

def inverter_screws():
    """M3 x 8 from above: PCB 1.6, spacer 3.0, deck 2 tapped M3 (3.175): tip 0.2 below deck 2, charger 2.3 below it."""
    zp = Z_INVB + 1.6
    return Compound([cyl_z(x, y, zp, zp + 2.0, 2.8) + cyl_z(x, y, zp - 8.0, zp, 1.25) for (x, y) in INV_SCREW_XY])

FAN_X0 = XR                                                      # fan inlet face flat on the rear plate (Chris 2026-11-28, D41a): 7.95 past the footprint

def fan():
    x0, (S_, dep) = FAN_X0, FAN40; h = S_ / 2
    f = box(x0, x0 + dep, FAN_Y - h, FAN_Y + h, FAN_Z - h, FAN_Z + h)
    f -= cyl_x(x0 - 1, x0 + dep + 1, FAN_Y, FAN_Z, FAN_R)
    f = fillet(f.edges().filter_by(Axis.X).filter_by(lambda e: e.geom_type == GeomType.LINE), 4.0)
    f += cyl_x(x0 + 1.0, x0 + dep - 1.0, FAN_Y, FAN_Z, 17.0)
    for k in range(7):                                               # blades
        f += Pos(x0 + dep / 2, FAN_Y, FAN_Z) * Rot(k * 360 / 7, 0, 0) * Pos(0, 0, 26.0) * Rot(0, 0, 38) * box(-5.0, 5.0, -0.5, 0.5, -9.0, 9.0)
    f += box(x0 + dep - 2.0, x0 + dep - 1.0, FAN_Y - h + 0.5, FAN_Y + h - 0.5, FAN_Z - 1.2, FAN_Z + 1.2) + box(x0 + dep - 2.0, x0 + dep - 1.0, FAN_Y - 1.2, FAN_Y + 1.2, FAN_Z - h + 0.5, FAN_Z + h - 0.5)
    for (y, z) in FAN_SCREW_YZ:
        f -= cyl_x(x0 - 1, x0 + dep + 1, y, z, 2.25)                 # fan's own Ø4.5 holes (SameSky CFM-80CF rev 1.04 p.5)
    return f

def fan_screws():
    """4 thread-forming fan screws (McMaster 99461A977, M5 x 10 pan head for plastic; head Ø8.8 x 3.32, modelled Ø9.0 x 2.5) from OUTSIDE through Ø6.0 plate holes into the fan's own Ø4.5 holes:
    no taps, no nuts; from inside the charger is 24 mm away, so a driver cannot reach. Shank modelled at Ø4.2 (the thread forms into the fan's plastic)."""
    xo = XR - PT
    return Compound([cyl_x(xo - 2.5, xo, y, z, 4.5) + cyl_x(xo, XR + 7.0, y, z, 2.1) for (y, z) in FAN_SCREW_YZ])


# ---- charger stop relay: TE V23134-B1052-C642 (Mini ISO, bracket) ----
# pins, TE p.3 bottom view (QC): 30 4.5 from the bracket-side edge, 87 17.9 from 30 (both on the a axis); 86/85 16.9 apart along b, 8.0 / 8.4 from the edges.
# Tab wide axis: 30 and 86 along a, 87 and 85 along b. ⚠️ the b sign (86 toward +x) is not fixed by the drawing (bottom view may be mirrored).
RELAY_PIN_AB = {"30": (-8.45, 0.0), "87": (9.45, 0.0), "86": (4.95, 8.45), "85": (-4.55, -8.45)}
RELAY_TAB_ALONG_A = ("30", "86")
RELAY_PINS = {n: relay_w(a, b, 0.0) for n, (a, b) in RELAY_PIN_AB.items()}      # (x, tab root y, z); tabs point +y
RELAY_TAB_L = 8.0                                                 # 6.3 QC tab: 8 MIN (p.3)
def relay():
    p = {}
    def bx(r):
        c = [relay_w(a, b, cc) for a in r[0] for b in r[1] for cc in r[2]]
        lo = [min(v[k] for v in c) for k in range(3)]; hi = [max(v[k] for v in c) for k in range(3)]
        return box(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])
    body = bx(RELAY_ENV["body"])
    brk = bx(RELAY_ENV["ear"]) + bx(RELAY_ENV["web"])
    sx, sy, sz = RELAY_SCREW
    brk -= cyl_z(sx, sy, sz - 5, sz + 5, 2.2)
    p["relay_bracket"] = brk
    p["relay_body"] = body
    for n, (x, y, z) in RELAY_PINS.items():
        p[f"relay_tab_{n}"] = (box(x - 0.4, x + 0.4, y, y + RELAY_TAB_L, z - 3.15, z + 3.15) if n in RELAY_TAB_ALONG_A
                               else box(x - 3.15, x + 3.15, y, y + RELAY_TAB_L, z - 0.4, z + 0.4))
    ze = Z_D2 + 1.0                                                # ear top
    p["screws_relay"] = cyl_z(sx, sy, ze, ze + 2.4, 3.8) + cyl_z(sx, sy, Z_D2 - 10.0, ze, 1.95)   # the deck-2 post's screw, 1 mm longer, clamps ear and deck 2: stainless A2 M4 x 12 pan head (review 19 Dec: a nylon screw held the relay against yaw by friction alone)
    return p

# ---- BMS bridge + board envelope (pcb lane; connectors J1-J9, spec/interface.md §4) ----
# Molex Mini-Fit Jr 5569 right-angle headers (tin), courtyards from pcb's placement (spec/requests/pcb-bms-minifit.md, 2026-11-29)
# J6 is a 2x3 (0039300060) so the relay harness can't mate with J3 or J5 (keying, pcb 2026-11-29)
BMS_J = {   # name: (edge, courtyard along the edge (lo, hi), depth); agreed with pcb 2026-11-30 (rev B in progress)
    "j2": ("-y", (-85.1, -66.0), 22.34), "j5": ("-y", (97.6, 108.3), 22.34), "j4": ("-y", (14.8, 21.3), 22.34),
    "j3": ("-y", (82.5, 97.4), 22.34), "j6": ("+y", (-70.45, -55.55), 22.34), "j7": ("+y", (-48.25, -41.75), 22.34),
    "j8": ("-x", (4.25, 10.75), 22.34),
}
MF_H = 13.8                                                      # mated height above the board (Molex 55690002-SD)
MF_PLUG = 14.0                                                   # 5557 receptacle + latch past the board edge ⚠️ envelope
def jgeom(name):
    """-> (header box on the board, plug box outside the edge, wire exit point, outward unit vector)."""
    edge, (lo, hi), d = BMS_J[name]
    c = (lo + hi) / 2
    x0, x1, y0, y1 = BMS
    zh, zp, ze = (Z_BMST, Z_BMST + MF_H), (Z_BMST + 1.5, Z_BMST + MF_H - 1.0), Z_BMST + 7.0
    L = MF_PLUG
    if edge == "-x":
        return box(x0, x0 + d, lo, hi, *zh), box(x0 - L, x0, lo + 0.5, hi - 0.5, *zp), (x0 - L, c, ze), (-1, 0)
    if edge == "+x":
        return box(x1 - d, x1, lo, hi, *zh), box(x1, x1 + L, lo + 0.5, hi - 0.5, *zp), (x1 + L, c, ze), (1, 0)
    if edge == "-y":
        return box(lo, hi, y0, y0 + d, *zh), box(lo + 0.5, hi - 0.5, y0 - L, y0, *zp), (c, y0 - L, ze), (0, -1)
    return box(lo, hi, y1 - d, y1, *zh), box(lo + 0.5, hi - 0.5, y1, y1 + L, *zp), (c, y1 + L, ze), (0, 1)

ESP_UFL = (19.6, 11.3, Z_BMST + 3.2)                            # U.FL on the WROOM-1U (board md5 24a82849, layout review L6)

def bms():
    p = {}
    p["bms_posts"] = Compound([hexz(x, y, Z_D2, Z_BMS, 5.0) - cyl_z(x, y, Z_D2 - 1, Z_BMS + 1, 1.45) for (x, y) in BMS_HOLE_XY])
    p["screws_bms_bot"] = Compound([cyl_z(x, y, Z_DECK2 - 2.0, Z_DECK2, 2.8) + cyl_z(x, y, Z_DECK2, Z_D2 + 6.0, 1.45) for (x, y) in BMS_HOLE_XY])
    lift = [0.8, 0.0, 0.0, 0.0]                                    # M3 chassis ring under the head at H201
    _sc = [cyl_z(x, y, Z_BMST + l, Z_BMST + 2.0 + l, 2.8) + cyl_z(x, y, Z_BMS - 6.0, Z_BMST + l, 1.45) for (x, y), l in zip(BMS_HOLE_XY, lift)]
    p["screws_bms"] = Compound(_sc[1:])                            # H202-H204 nylon, fitted on the bench with deck 2
    p["screws_h201"] = _sc[0]                                       # H201 metal ISO 7380 M3 x 8 + the H2b chassis ring: fitted in the pack at step 9b (review-pebond2 M1)
    x0, x1, y0, y1 = BMS
    pcb = box(x0, x1, y0, y1, Z_BMS, Z_BMST)
    pcb = fillet(pcb.edges().filter_by(Axis.Z), 1.5)
    for (x, y) in BMS_HOLE_XY:
        pcb -= cyl_z(x, y, Z_BMS - 1, Z_BMST + 1, 1.6)
    p["bms_pcb"] = pcb
    p["bms_r2512"] = box(49.8 - 3.2, 49.8 + 3.2, -15.2 - 1.6, -15.2 + 1.6, Z_BMST, Z_BMST + 1.5)     # hand-fitted 2512 across TP901/TP304, RTV-staked (pcb, 3 Dec): keep leads off it
    for n in BMS_J:
        p[f"bms_hdr_{n}"] = jgeom(n)[0]
    p["bms_hdr_j1"] = box(x0, -97.0, 18.4, 30.6, Z_BMST, Z_BMST + 2.0)     # Hirose FH12-12S-0.5SH(55)
    p["bms_usbc"] = box(-0.4, 10.4, 36.0, 45.0, Z_BMST, Z_BMST + 3.3)     # GCT USB4105-GF-A (J601, bench only)
    p["bms_ac05"] = box(33.1, 58.9, 32.2, 41.8, Z_BMST, Z_BMST + 9.5)   # R911 precharge resistor, horizontal (pcb layout A, final box 2026-12-01)
    p["bms_k1101"] = box(-49.4, -40.6, 4.2, 19.8, Z_BMST, Z_BMST + 10.0)    # KEMET EE2 latching relay (charger relay coil drive)
    p["bms_esp32"] = box(2.5, 22.5, 7.2, 27.4, Z_BMST, Z_BMST + 3.2)      # ESP32-S3-WROOM-1U, antenna end +x
    for n, yf in (("201", 17.5), ("202", 29.0)):                                    # 5 A B+ / 2 A LOAD+: Schurter SPT 5x20 in Keystone 3517 clips (pcb 2026-12-01)
        p["bms_f" + n] = box(94.3 - 13.2, 94.3 + 13.2, yf - 3.5, yf + 3.5, Z_BMST, Z_BMST + 8.7)
    p["bms_l301"] = box(28.5, 35.5, -13.6, -6.6, Z_BMST, Z_BMST + 3.0)    # buck inductor
    # every other top-side part <= 2.4 mm (pcb placement 2026-11-29)
    return p

# ======================= detail: sockets, hex nuts (cosmetic, no envelope change) =======================
SOCKETS = {"screws_term": (1, 3.0, 1.8), "screws_tap": (1, 2.0, 1.2), "screws_deck1": (1, 2.5, 1.3), "screws_d2_top": (1, 2.5, 1.3), "screws_bay_top": (1, 2.5, 1.3),
           "screws_bms": (1, 2.0, 1.2), "screws_h201": (1, 2.0, 1.2), "screws_hold": (-1, 2.5, 1.3), "screws_panel": (1, 1.5, 0.9), "screws_d2_bot": (-1, 2.5, 1.3), "screws_bay_bot": (-1, 2.5, 1.3)}
def socketize(comp, side, af, depth):
    """Hex socket + rounded rim on every vertical screw of a group."""
    out = []
    for q in comp.solids():
        b = q.bounding_box(); x, y = (b.min.X + b.max.X) / 2, (b.min.Y + b.max.Y) / 2
        zt = b.max.Z if side > 0 else b.min.Z
        try:
            rim = [e for e in q.edges() if e.geom_type == GeomType.CIRCLE and abs(e.center().Z - zt) < 1e-3]
            q2 = fillet(rim, 0.5).solids()[0] if rim else q
        except Exception:
            q2 = q
        h = Pos(x, y, zt - (depth if side > 0 else 0)) * extrude(RegularPolygon(af / math.sqrt(3), 6), depth)
        out.append((q2 - h).solids()[0])
    return Compound(out)

# ======================= assemble =======================
def build(harness=True):
    import bay17
    p = {}
    p["body_half_A"] = body_half(-1)
    p["body_half_B"] = body_half(+1)
    p["lid"] = lid()
    p["plate_front"] = plate(True)
    p["plate_rear"] = plate(False)
    p["screws_front"] = plate_screws(True)
    p["screws_rear"] = plate_screws(False)
    p["plate_front_pem"] = bond_studs(("F",)); p["pem_bond_clinch"] = bond_clinch()
    p.update(bond_nuts())
    p["screws_lid"] = lid_screws()
    p["pem_body_lid"] = pem_body_lid()
    p["feet"] = feet()
    p["diffuser_f"] = diffuser()
    p["ledboard_f"] = led_board()
    p["panel_spacers"] = led_spacers()
    p["ledboard_hdr"] = led_header()
    p["panel_standoffs"], p["screws_panelmount"] = panel_mount()
    p.update(ant_parts())
    for i, c in enumerate(cells()):
        p[f"cell_{i+1}"] = c
    p["g10_spacers"] = spacers()
    p["module_endplates"], p["tnuts"] = module_endplates()
    p["rods"], p["rodnuts"] = rods()
    p["g10_floor"] = g10_floor()
    p["mylar_cap"] = mylar_cap()
    p["so_deck1"] = standoffs()
    p["screws_hold"] = holddown_screws()
    for k, v in busbars().items():
        p[f"bus_{k}"] = v
    p["screws_term"] = terminal_screws()
    p["screws_tap"] = tap_screws()
    p["flex_ccs"] = sense_flex()
    p["deck1"] = deck1()
    p["screws_deck1"] = deck1_screws()
    p["charger_npb360"] = charger()
    p.update(charger_tb())
    p["side_pads"] = side_pads(); p["screws_chg"] = charger_screws(); p["chg_brackets"] = chg_brackets(); p["chg_pads"] = chg_pads()
    p.update(relay())
    p["posts_d2"] = d2_posts()
    p["screws_d2_bot"] = d2_screws_bottom()
    p["deck2"] = deck2()
    p["screws_d2_top"] = d2_screws_top()
    p["inverter_nts400p"] = inverter()
    p["screws_inv"] = inverter_screws()
    p["spacers_inv"] = inverter_spacers()
    p["fan_8015"] = fan()
    p["flex_strip"] = box(XR, XR + 0.06, 56.5, 68.5, 200.0, 325.0)      # black film tape on the rear plate behind the flex riser (MB-16, Chris "Film strip"); 0.06 thick: Chris's Kapton, 12.7 wide (24 Dec)
    p["screws_fan"] = fan_screws()
    p.update(bms())
    for k, v in lid_connectors().items():
        p[f"panel_{k}"] = v
    p["pem_lid_panel"] = pem_lid_panel()
    # C16 L / N joints (WAGO 221-412 pair, 16-19 Dec) deleted (MB-47): C16 is soldered onto the 738W-X2/35 lugs. Heat-shrink over the L and N lugs
    # and the first 10 mm of their leads: Qualtek Q2-F3X-1/4 (3:1, expanded ID >= 6.4, recovered <= 2.0, wall >= 0.65, 600 V, 135 °C; Qualtek Q2-F3X
    # sheet p. 1, undated ⚠️), 18 mm long, modelled recovered on the lug (4.8 x 0.6) and the lead alongside it: an envelope r 3.3 ⚠️.
    zb = LID_IN - CONNS["outlet_nema515"][4]
    for k in ("l", "n"):
        lx, ly, _, ln = OUTLET_LUGS[k]
        p[f"panel_outlet_hs_{k}"] = cyl_z(lx + (1.75 if k == "l" else -1.75) / 2, ly, zb - ln - 9.5, zb - 0.5, 3.3) - box(lx - 0.35, lx + 0.35, ly - 2.5, ly + 2.5, zb - ln - 0.1, zb)   # lead on the lug's inner face
    p["lid_pe_nut"], p["screws_panel"] = panel_screws()                  # lid PE splice stack (MB-47) / inlet flange screws
    p.update(bay17.build())
    for n, (side, af, dp) in SOCKETS.items():
        if n in p:
            p[n] = socketize(p[n], side, af, dp)
    if harness:
        import harness17
        p.update(harness17.build()[0])
    return p

def led_count():
    return len(front_holes())

if __name__ == "__main__":
    print(f"STACK_L {STACK_L:.2f}  inside L {L_IN:.1f} x W {W_IN:.1f} x lid {LID_IN:.1f}  H {H:.2f}  W {W}  PW {PW}  CNR {CNR:.2f}  "
          f"WALL_TOP {WALL_TOP:.2f}  SEAM_Z {SEAM_Z:.2f}")
    print(f"outer: {XF + PT - (XR - PT):.1f} long x {PW:.1f} wide x {PZ1 - PZ0 + 2:.1f} tall incl. feet")
    print(f"front holes {len(front_holes())}, LED/diffuser air holes {len(air_holes())}, rear holes {len(rear_holes())}, in fan circle {len(fan_holes())}")
