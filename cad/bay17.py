"""v17 power-bay strip (-y, open to the lid), on one flat copper plane on a G10 bay plate (C1 convention, contactor-mounting.md):
GV141BAX inverted and SB175 busbar contacts face down onto 1/8 in copper; heads of carriage bolts under the plate/flange.
Rear -> front: Tesla shunt (node A on the pack- riser flange, node B on the - rail), SB175 (- rail -> + rail, contacts
along x), Blue Sea 2151 (50 A inverter, 30 A charger) on the + rail, GV141BAX at the front (turned 45 deg: A1 = line at +x +y, A2 = load
at -x -y), Z-strap (service disconnect) from the 250 A MRBF on the 5191 down to the in-bar.
+ path: pack+ riser flange -> 5191 tab -> MRBF 250 A -> strap_main -> bus_mod_in -> GV14 A1 -> A2 -> bus_mod_pos (rail)
-> 2151 / SB175+.  - path: cells -> pack- riser flange -> shunt A -> shunt B -> bus_mod_neg -> SB175-.
Deviations from converter_packing.py opt_D(): SB175 long axis along x (the packing box 55.6 x 44), centre y -47;
shunt bar x -149..-65.5 (7.5 mm to the rear plate); 2151 at y -47; GV14 at (125.7, -47.4)."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "concepts", "contactor"))
import lib
from lib import cyl_x, zbend_x, bs_block, stud_stack
from build123d import Polygon, RegularPolygon, extrude, Pos, Rot, Plane, Compound
import tower17 as t
from tower17 import box, cyl_z, hexz, Z_P0, Z_P1, Z_COP, Z_BB, CU, G125, Z_D1, Z_DECK1, SB_C

lib.BS["5191"]["L"] = 61.9                       # Eaton Bussmann CF bar drawing (docs/v16-decisions.md); lib default 60.9

Z_PL = Z_P0 - G125                                # bay plate underside (= 25.0 mm standoff top)

def zbend_y(y0, y1, x_edge, s, z_low_top, z_high_bot, x_end):
    """zbend_x mirrored in the plane x = y: bend lines along y, riser in a y-z plane, flange offset along x."""
    return zbend_x(y0, y1, x_edge, s, z_low_top, z_high_bot, x_end).mirror(Plane(origin=(0, 0, 0), z_dir=(1, -1, 0)))

# ---------------- positions ----------------
SH = (-149.0, -65.5, -76.5, -41.5)               # Tesla shunt bar x0 x1 y0 y1 (tesla-shunt.md: 83.5 x 35 x 3.2, UNCONFIRMED)
NODE_A, NODE_B = (-134.0, -59.0), (-80.5, -59.0)
NODE_A_SL = 0.6                                                   # 24 Dec: node-A hole in the pack - bar is a slot 8.6 x 9.8 along y: +-1.05 -> +-1.65 mm of play sideways (need +-0.9, docs/structure.md); 10.0 let the shunt within 2.89 mm of the wall, floor 3.0 (worst_gaps17.py); the wired unit lands on this bolt
NODE_C = (-45.5, -66.5)                           # 24 Dec: M4 thread in an ear of the - rail in front of the SB175, for the inverter's second negative wire (no bend fits at node B). No bolt, nut or pocket: screw S1 and washer S19
Z_SHT = Z_P1 + CU                                 # shunt bar top
SBN, SBP = (SB_C[0] - 13.4, SB_C[1]), (SB_C[0] + 13.4, SB_C[1])      # SB175 busbar contacts, pitch 26.8 (UNCONFIRMED)
X2151, Y2151 = 11.0, -47.0                        # 2151 M10 hole; fuses at x 45.2 (inverter, inner) and 71.4 (charger, outer): swapped 24 Dec
ST_INV, ST_CHG = (X2151 + 34.2, Y2151), (X2151 + 60.4, Y2151)      # 24 Dec: 50 A inverter fuse inside, 30 A charger fuse outside, so neither of the inverter's two + lugs lies over the other fuse's lift-out
CT = (125.3, -47.4)
A45 = 13.35 / math.sqrt(2)
T1, T2 = (CT[0] + A45, CT[1] + A45), (CT[0] - A45, CT[1] - A45)      # A1 (+, line) and A2 (-, load): flange ears share the A1-A2 axis (Sensata p.3), so the whole part turns 45 deg
X5191, Y5191 = 123.0, -2.0                        # 5191 M10 hole on the pack+ flange, block along +y
ST_MAIN = (X5191, Y5191 + 34.4)
ZF = Z_P1 + 11.0 + 16.3                           # MRBF top face (strap / lugs sit here)
FOOT = (146.5, -9.0)                             # strap foot M6 on the in-bar
BAY_SO = t.BAY_SO_XY

PL_STOP = 135.0                                    # rear edge of the bay plate's front strip: 1.1 in front of the pack+ bar's M10 head, stops the bar from sliding into the in-bar (24 Dec)
# 24 Dec (ops 1758): the 5191 sits on one M10 bolt, so its nut's torque can turn it toward the fused copper. A G10 key stands between them: it stops the turn at about 4 deg and is a rigid
# barrier, not tape. Its tab drops through a closed slot of the bay plate; the fuse's housing (1.9 over its top edge) keeps it from lifting out, so no glue.
# Top 1.5 lower since the cut-file review of 24 Dec (MAJOR 1): at 264.3 it stood above the fuse's lower contact face, 0.4 under the housing, and tolerances could put it into the 175 A clamp. No existing part reaches the
# block at this height: the plate's top face is 3.2 mm under the block's foot, so the plate's own edge can't be the stop.
KEY_X = (135.6, 135.6 + 3.175)
KEY_Y0, KEY_Y1, KEY_STEP = -14.0, 37.5, 10.5          # low in front of the M10 nut (its socket, O23.5, stands on the block's foot), high beside the block's body
KEY_Z = (236.9, 255.0, 262.8)                         # tab end, low top, high top: 25.9 tall, over SendCutSend's 1 x 2 in least G10 part
KEY_TAB = (11.5, 20.5); KEY_FIT = 0.35                # slot play per side (waterjet +-0.23 on each part)
def g10_key():
    x0, x1 = KEY_X
    return box(x0, x1, KEY_Y0, KEY_Y1, Z_P0, KEY_Z[1]) + box(x0, x1, KEY_STEP, KEY_Y1, Z_P0, KEY_Z[2]) + box(x0, x1, *KEY_TAB, KEY_Z[0], KEY_Z[2])
IB_X0, IB_X1 = 140.0, 155.5                                   # in-bar beside the pack+ flange (x)
PP_X0, PP_X1, PP_YE = 108.0, 132.0, -21.0                   # bend at the strip edge: stud and tap holes 11 / 10.6 mm from it (pass 11 M2)                    # pack+ step (MB-17): x span, bend edge y
PP_FX0, PP_FX1 = 108.0, 132.0
PP_REL = 3.2                                                  # bend relief slot width (= t)
PP_RD = 4.5                                                   # relief depth below the strip edge: bend line + t + R + 0.5 is clear (pass 11 M1)                                   # flange under the 5191 (bolt flange 22 mm)
PB_SLOT = 2.5                                                 # cell holes slotted along x: the bay is fixed, the studs move with cell thickness (fab review 24 Dec B1)
PB_END = 11.2                                                 # pack- strip end past the first stud: follows the cell, so the gap to the rear end plate holds
def pack_straps():
    zt = Z_COP
    pos = box(t.cell_x[6] - t.BB_W / 2, 140.5, -46.0, -21.0, Z_BB, zt)
    for xa, xb in ((PP_X0 - PP_REL, PP_X0), (PP_X1, PP_X1 + PP_REL)):
        pos -= box(xa, xb, PP_YE - PP_RD, -20.0, Z_BB - 1, zt + 1)               # bend reliefs each side of the step (Chris MB-17; pass 11 M1)
    pos += zbend_x(PP_X0, PP_X1, PP_YE, +1, zt, Z_P0, -12.0)                       # step turned 90 deg (Chris, MB-17): rises straight off the cell strip, faces +y
    pos += box(PP_FX0, PP_FX1, PP_YE + 2 * 1.27 + CU, 8.0, Z_P0, Z_P1)               # flange = 5191 seat, wider than the step
    for k in (6, 7):
        pos -= t.slot_z(t.cell_x[k] - PB_SLOT, t.cell_x[k] + PB_SLOT, t.cell_pos_y(6), Z_BB - 1, zt + 1, 3.3)
    pos -= cyl_z(*t.tap_pts()[4], Z_BB - 1, zt + 1, 1.30)
    pos -= cyl_z(X5191, Y5191, Z_P0 - 1, Z_P1 + 1, 5.25)
    neg = box(t.cell_x[0] - PB_END, t.cell_x[1] + t.BB_W / 2, -46.0, -21.0, Z_BB, zt)
    neg += box(-115.0, -88.0, -71.0, -46.0, Z_BB, zt)                                # arm over the cell edge to the riser
    neg -= box(-115.1, -110.4, -48.5, -45.9, Z_BB - 1, zt + 1)                      # arm corner cut: the bend runs edge to edge (pass 11 M1)
    neg += zbend_y(-71.0, -48.5, -115.0, -1, zt, Z_P0, t.NEG_FX)                       # riser x -119.4..-116.3, flange = shunt node A seat
    for k in (0, 1):
        neg -= t.slot_z(t.cell_x[k] - PB_SLOT, t.cell_x[k] + PB_SLOT, -t.cell_pos_y(0), Z_BB - 1, zt + 1, 3.3)
    neg -= cyl_z(*t.tap_pts()[0], Z_BB - 1, zt + 1, 1.30)
    for s_ in (-NODE_A_SL, NODE_A_SL):
        neg -= cyl_z(NODE_A[0], NODE_A[1] + s_, Z_P0 - 1, Z_P1 + 1, 4.3)
    neg -= box(NODE_A[0] - 4.3, NODE_A[0] + 4.3, NODE_A[1] - NODE_A_SL, NODE_A[1] + NODE_A_SL, Z_P0 - 1, Z_P1 + 1)
    return pos, neg

# Anderson SB175 sheet p. 59 bus bar layout (180BBS): D-hole Ø9.53, flat 3.43 from centre (= 8.20 overall on the PP180 sheet), pitch 26.8; E 88.9, F 10.2, stud B 25.4, knurl F 4.6, body C 12.7
SB_D, SB_FLAT, SB_E, SB_F = 9.53, 3.43, 88.9, 10.2
def dhole(x, y, z0, z1):
    """D-hole (flat toward +y on both, as Anderson draws them) ⚠️ flat side and drawing B02043S1 to confirm on a real part before cutting."""
    return cyl_z(x, y, z0, z1, SB_D / 2) & box(x - 6, x + 6, y - 6, y + SB_FLAT, z0 - 1, z1 + 1)

def bay_copper():
    p = {}
    nr = box(-92.0, -70.0, -73.0, -45.0, Z_P0, Z_P1) + box(-92.0, -38.4, -58.0, -39.0, Z_P0, Z_P1)       # 19 mm: 2.9 A/mm2 at 175 A
    nr += Pos(0, 0, Z_P0) * extrude(Polygon((-51.7, -57.0), (-51.7, -68.0), (-48.4, -73.0), (-39.5, -73.0), (-39.5, -57.0), align=None), CU)      # ear for NODE_C, corner cut for the nylon plate screw at (-55, -72)
    nr -= cyl_z(*NODE_C, Z_P0 - 1, Z_P1 + 1, 1.65)                                    # tapped M4 by SendCutSend
    nr -= cyl_z(*NODE_B, Z_P0 - 1, Z_P1 + 1, 4.3) + dhole(*SBN, Z_P0 - 1, Z_P1 + 1)
    p["bus_mod_neg"] = nr
    u = lambda c: CT[0] + CT[1] + c * math.sqrt(2)                 # x + y on the line at distance c from the barrier centre line
    k = u(-5.0)                                                     # rail ends 5 mm short of the contactor barrier's centre line
    pts = [(-26.5, -57.0), (100.0, -57.0), (108.0, -66.5), (124.5, -66.5), (124.5, k - 124.5), (k + 37.0, -37.0), (-26.5, -37.0)]
    pr = Pos(0, 0, Z_P0) * extrude(Polygon(*pts, align=None), CU) + box(-4.0, 26.0, -57.0, -29.0, Z_P0, Z_P1)      # widened at the 2151 M10 hole
    for (x, y), r in (((X2151, Y2151), 5.25), (T2, 4.3)):
        pr -= cyl_z(x, y, Z_P0 - 1, Z_P1 + 1, r)
    pr -= dhole(*SBP, Z_P0 - 1, Z_P1 + 1)
    p["bus_mod_pos"] = pr
    k = u(5.0)
    # 24 Dec (worst-gap audit): everything after the 250 A fuse stands far enough from everything before it that they can't touch with all play used up, no tape
    # counted: at least 2.0 mm, checked by worst_gaps17.py. 1.3 mm nominal at first, then 3.5: both could close. The ear (y -50) hits the contactor's barrier if flipped.
    ib = Pos(0, 0, Z_P0) * extrude(Polygon((IB_X0, 6.0), (IB_X0, -26.0), (126.0, -30.0), (126.0, k - 126.0), (k + 46.0, -46.0), (138.0, -46.0), (138.0, -50.0), (IB_X1, -50.0), (IB_X1, 6.0), align=None), CU)
    for (x, y), r in ((T1, 4.3), (FOOT, 3.3)):
        ib -= cyl_z(x, y, Z_P0 - 1, Z_P1 + 1, r)
    p["bus_mod_in"] = ib
    z1 = ZF + CU
    st = box(114.0, 155.0, 24.0, 41.0, ZF, z1) + box(140.0, 155.0, 2.7, 41.0, ZF, z1)   # 15 wide: 18.5 hit the GV14 on the service lift-out (audit copper M5 open: bench temperature test at 175 A)
    st += box(140.0, 155.0, 2.7, 2.7 + CU, Z_P1, z1) + box(140.0, 155.0, -16.8, 2.7 + CU, Z_P1, Z_P1 + CU)
    st -= cyl_z(*ST_MAIN, ZF - 1, z1 + 1, 4.3) + cyl_z(*FOOT, Z_P1 - 1, Z_P1 + CU + 1, 3.2)
    p["strap_main"] = st
    return p

def bay_plate():
    pl = box(-150.0, 152.0, -t.FY, -20.0, Z_PL, Z_P0) + box(PL_STOP, 155.5, -20.0, 7.0, Z_PL, Z_P0)
    pl += box(PL_STOP, 147.0, 6.0, 25.0, Z_PL, Z_P0) + box(130.5, 147.0, 9.5, 25.0, Z_PL, Z_P0)      # carries the key's slot, clear of the M10 head and the pack+ flange
    pl -= box(KEY_X[0] - KEY_FIT, KEY_X[1] + KEY_FIT, KEY_TAB[0] - KEY_FIT, KEY_TAB[1] + KEY_FIT, Z_PL - 1, Z_P0 + 1)
    pl -= box(147.8, 153.0, -80.0, -66.5, Z_PL - 1, Z_P0 + 1)                      # LED board header (x 149.1, y -77.9..-68.2): the plate is lowered past it
    pl -= box(-151.0, -111.0, -80.0, -46.0, Z_PL - 1, Z_P0 + 1)                      # pack- riser / flange / node A head; out to the edge since 24 Dec (final-mech M1): the 6 mm strip left there held nothing and had 0.02 mm to the body-A wall ring's sleeve
    pl -= box(PP_X0 - 2.0, PP_X1 + 2.0, PP_YE - 1.5, -19.0, Z_PL - 1, Z_P0 + 1)        # notch for the rotated pack+ step (MB-17)
    pl -= cyl_z(*t.D2_POST_XY[0], Z_PL - 1, Z_P0 + 1, 5.3) + cyl_z(*t.D2_POST_XY[2], Z_PL - 1, Z_P0 + 1, 5.7)                               # passage for the deck-2 post
    holes = [(T1, 9.5), (T2, 9.5)]                                 # Ø19 relief: the GV14 nut + DIN 6796 disc bear on the copper, no G10 in the clamp (hwbom review J14, 2026-12-03)
    for (x, y) in (SBN, SBP):
        pl -= cyl_z(x, y, Z_PL - 1, Z_P0 + 1, 5.25)                 # plain Ø10.5: the G10 only has to clear the knurl (waterjet ±0.23); the D is in the copper
    for (x, y), sz in ((NODE_B, "M8"), ((X2151, Y2151), "M10"), (FOOT, "M6")):
        pl -= hexr(x, y, Z_PL - 1, Z_P0 + 1, HEX[sz][1] + 0.5, POCKET_ROT[sz])
    for (x, y), r in holes:
        pl -= cyl_z(x, y, Z_PL - 1, Z_P0 + 1, r)
    pl -= cyl_z(*NODE_C, Z_PL - 1, Z_P0 + 1, 2.5)                                      # the M4 x 6 tip stands 0.8 below the ear
    for (x, y) in BAY_SO:
        pl -= cyl_z(x, y, Z_PL - 1, Z_P0 + 1, 2.2)
    pl -= Pos(CT[0], CT[1], Z_PL - 1) * (Rot(0, 0, -45) * box(-17.0, 17.0, -4.0, 4.0, 0, G125 + 2))      # slot for the barrier between the studs
    return pl

def standoffs():
    so = Compound([hexz(x, y, Z_D1, Z_PL, 7.0) - cyl_z(x, y, Z_D1 - 1, Z_PL + 1, 1.95) for (x, y) in BAY_SO])
    top = Compound([cyl_z(x, y, Z_P0, Z_P0 + 2.2, 3.8) + cyl_z(x, y, Z_P0 - 10.0, Z_P0, 1.95) for (x, y) in BAY_SO])
    bot = Compound([cyl_z(x, y, Z_DECK1 - 2.4, Z_DECK1, 3.8) + cyl_z(x, y, Z_DECK1, Z_D1 + 8.0, 1.95) for (x, y) in BAY_SO])
    return so, top, bot

# hex heads (ISO 4017: AF, head height) sit in hex pockets cut in the bay plate, bearing on the copper: held against rotation, no G10 in the clamp.
# serrated-flange bolts (DIN 6921: flange dia, AF, height) under the two pack-strap flanges, where no plate is below.  nominal sizes from the standards (est.) ⚠️
HEX = {"M6": (3.0, 10.0, 4.0), "M8": (4.0, 13.0, 5.3), "M10": (4.985, 16.0, 6.4)}           # thread r, AF, head height
FLG = {"M8": (4.0, 17.9, 13.0, 9.4), "M10": (4.985, 21.8, 15.0, 11.4)}                       # thread r, flange dia, AF, total head height
CLR = {"M6": 3.3, "M8": 4.3, "M10": 5.25}                                                    # clearance-hole radius in copper
def hexr(x, y, z0, z1, af, rot=0):
    return Pos(x, y, z0) * extrude(RegularPolygon(af / math.sqrt(3), 6, rotation=rot), z1 - z0)
POCKET_ROT = {"M6": 30, "M8": 0, "M10": 0}                                                  # foot: flats toward the plate edges (web 1.85)
def hexbolt(x, y, size, z_under, z_top):
    """Hex head bolt: head underside of the copper at z_under (pocket in the G10), shank up to z_top."""
    r, af, k = HEX[size]
    return hexr(x, y, z_under - k, z_under, af, POCKET_ROT[size]) + cyl_z(x, y, z_under - 0.05, z_top, r)
def flangebolt(x, y, size, z_under, z_top):
    r, d, af, k = FLG[size]
    return cyl_z(x, y, z_under - 3.0, z_under - 0.01, d / 2) + hexz(x, y, z_under - k, z_under - 3.0, af) + cyl_z(x, y, z_under - 0.05, z_top, r)

def shunt():
    x0, x1, y0, y1 = SH
    bar = box(x0, x1, y0, y1, Z_P1, Z_SHT)
    for (x, y) in (NODE_A, NODE_B):
        bar -= cyl_z(x, y, Z_P1 - 1, Z_SHT + 1, 4.3)
    xm = (x0 + x1) / 2
    pcb = box(xm - 12.5, xm + 12.5, y0, y1 + 8.0, Z_SHT, Z_SHT + 7.0)               # 25 along the bar, 8 overhang +y, 7 tall
    return {"shunt_bar": bar, "shunt_pcb": pcb}

def sb175():
    p = {}
    cx, cy = SB_C
    zb, zt = Z_P1 + SB_F, Z_P1 + SB_E
    h = box(cx - 27.8, cx + 27.8, cy - 12.7, cy + 12.7, zb, zt)
    for s in (-1, 1):
        h -= box(cx + s * 13.4 - 10.0, cx + s * 13.4 + 10.0, cy - 9.0, cy + 9.0, zt - 20.0, zt + 1)
    p["sb175_housing"] = h
    for n, (x, y) in (("neg", SBN), ("pos", SBP)):
        p[f"sb175_contact_{n}"] = box(x - 6.35, x + 6.35, y - 6.35, y + 6.35, Z_P1, zb)
        p[f"hw_sb_stud_{n}"] = (cyl_z(x, y, Z_P1 - 4.57, Z_P1, SB_D / 2 - 0.05) & box(x - 6, x + 6, y - 6, y + SB_FLAT - 0.05, Z_P1 - 5, Z_P1 + 1)) + cyl_z(x, y, Z_P1 - 25.4, Z_P1, 3.175)      # 180BBS: knurl Ø9.53 D-shape x 4.57 and 25.4 stud (Anderson SB175 sheet)
        p[f"hw_sb_nut_{n}"] = (cyl_z(x, y, Z_PL - 1.6, Z_PL, 7.95) + cyl_z(x, y, Z_PL - 7.6, Z_PL - 1.6, 6.4)) - cyl_z(x, y, Z_PL - 30, Z_PL + 1, 3.175)      # ¼ in SAE washer Ø15.9 (Ø18 left only 8.8 between + and -) + lock nut
    return p

# Sensata GV14 datasheet p. 3, upright mount (verified 2026-11-30)
GV14 = dict(od=59.9, seat=55.7, over=72.5, flange=80.5, holes=68.3, hole_d=5.8, ear_t=12.7, pitch=26.7, stud=15.7)      # stud length scaled off the drawing
def contactor():
    """GV141BAX (upright version) inverted, turned 45 deg: ears on the A1-A2 axis, barrier between the studs goes down through the plate."""
    cx, cy = CT
    zs = Z_P1 + GV14["seat"]                                          # mounting face of the flange, up
    b = cyl_z(cx, cy, Z_P1 + 2.0, zs, GV14["od"] / 2)
    r2 = GV14["holes"] / 2
    ears = Pos(0, 0, zs - GV14["ear_t"]) * extrude(Polygon((-28.0, -11.0), (-r2, -5.95), (-r2, 5.95), (-28.0, 11.0), (28.0, 11.0), (r2, 5.95), (r2, -5.95), (28.0, -11.0), align=None), GV14["ear_t"])
    for s in (-1, 1):
        ears += cyl_z(s * r2, 0, zs - GV14["ear_t"], zs, GV14["flange"] / 2 - r2)
    b += Pos(cx, cy, 0) * (Rot(0, 0, 45) * ears)
    for s in (-1, 1):
        b -= cyl_z(cx + s * r2 * math.cos(math.pi / 4), cy + s * r2 * math.sin(math.pi / 4), zs - 20, zs + 1, GV14["hole_d"] / 2)
    for (x, y) in (T1, T2):
        b += cyl_z(x, y, Z_P1, Z_P1 + 2.0, 8.0)
        b -= cyl_z(x, y, Z_P1 - 1, Z_P1 + 12.0, 4.0)
    b += Pos(cx, cy, 0) * (Rot(0, 0, -45) * (box(-16.0, 16.0, -3.4, 3.4, Z_P1 - 7.5, Z_P1 + 2.0) + box(-16.0, 16.0, -1.0, 1.0, Z_P1 - (GV14["over"] - GV14["seat"]), Z_P1)))      # barrier, 16.8 past the seat
    p = {"contactor_gv141bax": b}
    for i, (x, y) in enumerate((T1, T2)):
        p[f"hw_ct_stud_{i}"] = cyl_z(x, y, Z_P1 - GV14["stud"], Z_P1 + 12.0, 4.0)        # M8 stud
        p[f"hw_ct_disc_{i}"] = cyl_z(x, y, Z_P0 - 2.0, Z_P0, 9.0) - cyl_z(x, y, Z_P0 - 3, Z_P0 + 1, 4.2)      # DIN 6796 M8 disc spring (18 OD, flat 2.0)
        p[f"nut_ct_{i}"] = cyl_z(x, y, Z_P0 - 10.0, Z_P0 - 2.0, 8.5) - cyl_z(x, y, Z_P0 - 11, Z_P0 - 1, 4.0)      # M8 flanged nut, up in the G10 relief on the copper
    return p

def fuse_blocks():
    p = {}
    parts, _, zf = bs_block("5191", X5191, Y5191, Z_P1, d=(0, 1), prefix="bs5191")
    assert abs(zf - ZF) < 1e-6
    p.update({k: v for k, (v, r) in parts.items()})
    parts, studs, _ = bs_block("2151", X2151, Y2151, Z_P1, d=(1, 0), prefix="bs2151")
    assert abs(studs[0][0] - ST_INV[0]) < 1e-6 and abs(studs[1][0] - ST_CHG[0]) < 1e-6
    p.update({k: v for k, (v, r) in parts.items()})
    # M10 studs of the two blocks: bolts from under the copper
    p["bolt_5191"] = flangebolt(X5191, Y5191, "M10", Z_P0, Z_P1 + 15.0)
    p["nut_5191_m10"] = cyl_z(X5191, Y5191, Z_P1 + 2.5, Z_P1 + 10.5, 9.25) - cyl_z(X5191, Y5191, Z_P1, Z_P1 + 12, 5.0)
    p["bolt_2151"] = hexbolt(X2151, Y2151, "M10", Z_P0, Z_P0 + 25.0)        # J5: M10 x 25, 16 AF, ISO 4017 dims (McMaster 93810A523, Bumax 88; no 16 AF M10 x 20 sold), 2026-12-04
    p["nut_2151_m10"] = cyl_z(X2151, Y2151, Z_P1 + 2.5, Z_P1 + 7.5, 9.25) - cyl_z(X2151, Y2151, Z_P1, Z_P1 + 12, 5.0)   # thin M10 (DIN 439)
    return p

def joints():
    """Bolted copper joints made in the pack (nuts from above). Rings and lugs of the harness sit under these nuts."""
    p = {}
    zb = Z_SHT
    p["bolt_nodeA"] = flangebolt(*NODE_A, "M8", Z_P0, zb + 0.8 + 1.6 + 6.5 + 3.0)
    p["nut_nodeA"] = stud_stack(*NODE_A, zb + 0.8) - cyl_z(*NODE_A, zb, zb + 14, 4.0)
    p["bolt_nodeB"] = hexbolt(*NODE_B, "M8", Z_P0, Z_P0 + 25.0)        # the bought M8 x 25 (hardware-bom J3); was modelled 21.05 long until the 16 Dec final review
    p["nut_nodeB"] = stud_stack(*NODE_B, zb + 2.04) - cyl_z(*NODE_B, zb, zb + 16, 4.0)      # two straight Panduit PN10-56R-D (1.3 each ⚠️ assumed); Klauke 41R8 designed out 19 Dec
    zc = Z_P1 + 1.02                                                            # on the PN10-8R tongue
    p["washer_nodeC"] = cyl_z(*NODE_C, zc, zc + 1.0, 4.5) - cyl_z(*NODE_C, zc - 1, zc + 2, 2.15)          # S19, DIN 6796 M4
    p["screw_nodeC"] = cyl_z(*NODE_C, zc + 1.0, zc + 3.2, 3.8) + cyl_z(*NODE_C, zc - 5.0, zc + 1.0, 1.65)     # S1, M4 x 6 button head; shank at the tap-drill size
    zf = Z_P1 + CU
    p["bolt_foot"] = hexbolt(*FOOT, "M6", Z_P0, Z_P0 + 20.0)            # the bought M6 x 20 (hardware-bom J4); was 15.15 long and without the disc spring until the 16 Dec final review
    p["hw_foot_disc"] = cyl_z(*FOOT, zf, zf + 2.0, 7.0) - cyl_z(*FOOT, zf - 1, zf + 3, 3.2)       # DIN 6796 M6 disc spring, 14 OD, h 2.0 (hardware-bom J13)
    p["nut_foot"] = cyl_z(*FOOT, zf + 2.0, zf + 7.2, 5.75) - cyl_z(*FOOT, zf, zf + 16, 3.0)        # DIN 934 M6 straight on the disc; the flat washer between them (J11) deleted 24 Dec
    z1 = ZF + CU
    p["nut_strap_top"] = stud_stack(*ST_MAIN, z1 + 0.8) - cyl_z(*ST_MAIN, z1 - 1, z1 + 11, 4.0)
    p["nut_2151_chg"] = stud_stack(*ST_CHG, ZF + 1.02) - cyl_z(*ST_CHG, ZF, ZF + 14, 4.0)
    p["nut_2151_inv"] = stud_stack(*ST_INV, ZF + 2.84) - cyl_z(*ST_INV, ZF, ZF + 14, 4.0)
    return p

def build():
    p = {}
    pos, neg = pack_straps()
    p["bus_pack_pos"], p["bus_pack_neg"] = pos, neg
    p.update(bay_copper())
    p["g10_bay"] = bay_plate(); p["g10_key"] = g10_key()
    p["bay_standoffs"], p["screws_bay_top"], p["screws_bay_bot"] = standoffs()
    p.update(shunt())
    p.update(sb175())
    p.update(contactor())
    p.update(fuse_blocks())
    p.update(joints())
    return p
