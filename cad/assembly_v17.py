"""v17 top-down assembly proof (written order in versions/v17-option-d/README.md). Each step's rigid parts are swept out
along their insertion path through everything installed before them (screws, bolts, studs and flexible leads are not
swept); every screw head and nut fitted in a step gets a straight tool path (driver or socket); then the service check:
lid off, each MRBF fuse lifts out after only its own nut, lug and leads move, and the Z-strap comes out with every
other lead in place. Run: ~/.venvs/cad/bin/python cad/assembly_v17.py  (writes versions/v17-option-d/assembly-check.txt)"""
import math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build123d import Vector, extrude, Pos, Cylinder, Rot, Solid, Plane, Box
import tower17 as t

TOL_V = 1.0
UP = Vector(0, 0, 1)

def sweep(shape, d, H):
    """Swept volume of shape moved by d*H: S union prism(f, d*H) for every face facing along d (assembly_v16 method)."""
    out = [shape]
    for f in shape.faces():
        try:
            dots = [f.normal_at(f.center()).dot(d)]
            for u, v in ((0.2, 0.2), (0.8, 0.8), (0.2, 0.8), (0.8, 0.2)):
                dots.append(f.normal_at(u, v).dot(d))
        except Exception:
            continue
        if max(dots) > 1e-6:                     # faces facing the direction of travel generate the swept prism
            try:
                out.append(extrude(f, amount=H, dir=d))
            except Exception:
                pass
    return out

def hits_sampled(moving, placed, d, H, allow=(), step=0.5, tol=0.05):
    res = []
    for mn, ms in moving.items():
        bb = ms.bounding_box()
        lo = Vector(min(bb.min.X, bb.min.X + d.X * H), min(bb.min.Y, bb.min.Y + d.Y * H), min(bb.min.Z, bb.min.Z + d.Z * H))
        hi = Vector(max(bb.max.X, bb.max.X + d.X * H), max(bb.max.Y, bb.max.Y + d.Y * H), max(bb.max.Z, bb.max.Z + d.Z * H))
        for pn, ps in placed.items():
            if any(((mn.startswith(a) and pn.startswith(b)) or (b and mn.startswith(b) and pn.startswith(a))) and a != "w_" for a, b in allow):
                continue
            sols = [s for s in ps.solids() if not (s.bounding_box().min.X >= hi.X or s.bounding_box().max.X <= lo.X or s.bounding_box().min.Y >= hi.Y or
                    s.bounding_box().max.Y <= lo.Y or s.bounding_box().min.Z >= hi.Z or s.bounding_box().max.Z <= lo.Z)]
            if not sols:
                continue
            v = 0.0
            for k in range(int(H / step) + 1):
                m = ms.moved(Pos(d.X * step * k, d.Y * step * k, d.Z * step * k)); mb = m.bounding_box()
                for q in sols:
                    if overlap_bb(mb, q.bounding_box()):
                        try:
                            v = max(v, inter_v(m, q))
                        except Exception as e:
                            SWEEP_ERR.append(f"{mn} sampled through {pn}: {type(e).__name__} {str(e)[:60]}")
            if v > tol:
                res.append((mn, pn, round(v, 2)))
    return res

def inter_v(a, b):
    x = a & b
    return x.volume if x is not None else 0.0

def overlap_bb(a, b):
    return not (a.min.X >= b.max.X or b.min.X >= a.max.X or a.min.Y >= b.max.Y or b.min.Y >= a.max.Y or a.min.Z >= b.max.Z or b.min.Z >= a.max.Z)

SWEEP_ERR = []                                                            # booleans that raised: until 24 Dec 2026 they were skipped in silence and read as clear
def hits(moving, placed, d, H, allow=()):
    """hits_one over (mover, share of the placed parts) in forked processes: every pair is independent."""
    from par17 import JOBS, pmap
    k = max(1, math.ceil(JOBS / max(1, len(moving)))); names = list(placed)
    tasks = [(m, names[i::k]) for m in moving for i in range(k)]
    def one(q):
        n0 = len(SWEEP_ERR); return hits_one({q[0]: moving[q[0]]}, {n: placed[n] for n in q[1]}, d, H, allow), SWEEP_ERR[n0:]
    n0 = len(SWEEP_ERR); got = pmap(one, tasks); del SWEEP_ERR[n0:]
    for _, e in got: SWEEP_ERR.extend(e)
    return [x for h, _ in got for x in h]

def hits_one(moving, placed, d, H, allow=()):
    """Swept-prism test; rigid ring barrels (SWEEP_RIGID, small round sleeves the prism method under-reads) are instead sampled every 0.5 mm, tol 0.05 mm3."""
    rig = {k: v for k, v in moving.items() if k.startswith(SWEEP_RIGID)}
    res = hits_sampled(rig, placed, d, H, allow) if rig else []
    moving = {k: v for k, v in moving.items() if k not in rig}
    psol = {k: [(s, s.bounding_box()) for s in v.solids()] for k, v in placed.items()}
    for mn, ms in moving.items():
        for m in ms.solids():
            bb = m.bounding_box()
            lo = Vector(min(bb.min.X, bb.min.X + d.X * H), min(bb.min.Y, bb.min.Y + d.Y * H), min(bb.min.Z, bb.min.Z + d.Z * H))
            hi = Vector(max(bb.max.X, bb.max.X + d.X * H), max(bb.max.Y, bb.max.Y + d.Y * H), max(bb.max.Z, bb.max.Z + d.Z * H))
            pieces = None
            for pn, sols in psol.items():
                if any(((mn.startswith(a) and pn.startswith(b)) or (b and mn.startswith(b) and pn.startswith(a))) and not (a == "w_" and mn.startswith(SWEEP_RIGID)) for a, b in allow):   # a wildcard ("w_", "") only exempts the FLEXIBLE part moving; a rigid part swept onto a placed wire/tie/flex is a hit (audit 2026-12-03 M12)
                    continue
                v = 0.0
                for ps, b in sols:
                    if b.min.X >= hi.X or b.max.X <= lo.X or b.min.Y >= hi.Y or b.max.Y <= lo.Y or b.min.Z >= hi.Z or b.max.Z <= lo.Z:
                        continue
                    if pieces is None:
                        pieces = [(pc, pc.bounding_box()) for pc in sweep(m, d, H) if pc.volume > 1e-3]
                    for pc, pb in pieces:
                        if not overlap_bb(pb, b):
                            continue
                        try:
                            xv = inter_v(pc, ps)
                            if xv > min(pc.volume, ps.volume) + 1.0:          # bad boolean: sample positions instead
                                xv = max(inter_v(m.moved(Pos(d.X * H * k / 40, d.Y * H * k / 40, d.Z * H * k / 40)), ps) for k in range(1, 41))
                            v = max(v, xv)
                        except Exception as e:
                            SWEEP_ERR.append(f"{mn} through {pn}: {type(e).__name__} {str(e)[:60]}")
                if v > TOL_V:
                    res.append((mn, pn, round(v, 1)))
    return res

# parts that are not swept: threaded in after the part arrives, or flexible
# connectors that mate sideways: name prefix -> (direction they pull out, mating travel mm). Swept out that far, then up.
MATE = {"plug_pp45": (Vector(-1, 0, 0), 15.0), "plug_cn100": (Vector(0, 0, 1), 8.0),
        "plug_cn301": (Vector(-1, 0, 0), 8.0), "plug_cn500": (Vector(0, 0, 1), 8.0), "plug_j2": (Vector(0, -1, 0), 8.0),
        "plug_j3": (Vector(0, -1, 0), 8.0), "plug_j4": (Vector(0, -1, 0), 8.0), "plug_j5": (Vector(0, -1, 0), 8.0),
        "plug_j6": (Vector(0, 1, 0), 8.0), "plug_j7": (Vector(0, 1, 0), 8.0), "plug_j8": (Vector(-1, 0, 0), 8.0), "plug_j9": (Vector(0, 1, 0), 8.0)}
# PE bond rings slide onto horizontal studs: off along the stud axis past its tip (projection 8.8 / 8.4 mm + 1.5), then up
for _k, _rs in __import__("harness17").BOND_R.items():
    _ax_ = t.bond_axes()[_k]
    for _r in _rs:
        MATE[_r[0]] = MATE[_r[1]] = (Vector(*_ax_[1]), 10.5 if _ax_[3] else 6.0)       # screwed bonds: ring comes in on its M3 x 4 / x 5 screw (+ 1); its barrel with it
BENCH_MATED = ("plug_pp45", "plug_cn100", "plug_cn301", "plug_cn500")      # mated on the bench, ride in with their deck
NOSWEEP = ("tie_", "screws_", "bolt_", "hw_ct_stud", "hw_sb_stud", "pem_", "w_", "nut", "flex_ccs", "pe_nut")
# ...except PE ring barrels: rigid crimp sleeves on a clamped ring (review-pebond3 M2: NOSWEEP's "w_" hid w_pe_brl_F2 hitting the body-B tab). The ("w_", "")
# ALLOW wildcard does not exempt them either.
SWEEP_RIGID = ("w_pe_brl_",)
# Bond hardware that rides on its plate (fitted and torqued on the loose plate): swept straight with the plate at 1b / 4, not with the ring's MATE stroke.
RIDERS = ("pe_nut_R", "pe_nut_F", "pe_ring_R", "pe_ring_F", "w_pe_brl_R", "w_pe_brl_F")

# step numbers = the version README's (review-pebond M3)
# (step, part prefixes, direction the parts LEAVE along (reverse of insertion), travel mm, note)
STEPS = [
    ("0 shell: body halves on the build stand (two 38 mm blocks under the floor), joined by the PARKED plates (each on 2 Keystone 435 spacers + M4 washers, 32.55 mm out)", ("body_half", "side_pads", "pem_body_lid", "pem_bond_clinch"), None, 0, "reference: open body"),
    ("0b PE bonds on the bench (review-pebond2 M1): wall clinch nuts BF, BR (body B) and AR (body A) fitted and torqued on each LOOSE body half before the "
        "halves are joined; rear-plate nuts RA (H2b ring + body-A jumper) and RB (body-B jumper) on the LOOSE rear plate; front stud on the LOOSE front plate; "
        "torque driver T1. Each plate is then screwed 32.55 mm out on spacers + M4 washers (PARK_DX): it ties the halves and its stack stays clear of steps 1-3; H2b BMS end parked",
        ("pe_nut_BF", "pe_nut_BR", "pe_nut_AR", "pe_ring_BF", "pe_ring_BR", "pe_ring_AR", "w_pe_brl_BF", "w_pe_brl_BR", "w_pe_brl_AR", "w_pe_la", "w_pe_lb", "w_pe_bf", "w_h2b"), UP, 80.0, ""),
    ("1 pack module (bench) lowered into the body", ("cell_", "g10_spacers", "module_endplates", "tnuts", "rods", "rodnuts", "g10_floor", "mylar_liner", "mylar_cap", "rail_neg", "rail_pos",
        "so_deck1", "so_rail_studs", "screws_hold", "bus_A", "bus_B", "bus_C", "screws_term", "screws_tap", "flex_ccs",
        "bus_pack_pos", "bus_pack_neg", "bolt_nodeA", "bolt_5191", "panel_standoffs"), UP, 360.0,
        "serrated-flange bolts (DIN 6921, M8 node A, M10 5191) up through the two strap flanges before the straps go on; epoxy bead in the hex pockets on the bench; the two flange bolts: Kapton until the nuts are on"),
    ("1b rear plate (film strip on its inner face, MB-16; RA / RB stacks and the rear jumper ends already torqued on it at 0b) slides on along +x; screws from outside. "
        "The stacks stand 5.2 mm off the plate: the G10 floor, which passes 2.35 mm from the plate, is already down",
        ("plate_rear", "flex_strip", "screws_rear", "pe_nut_RA", "pe_nut_RB", "pe_ring_RA", "pe_ring_RB", "w_pe_brl_RA", "w_pe_brl_RB"), Vector(-1, 0, 0), 40.0, ""),
    ("2 deck 1 (bench: charger, bay standoffs, deck-2 posts screwed from below; charger leads P1a/P2 in the TB, P1a's relay end parked) "
        "lowered; 7 screws into the module standoffs",
        ("deck1", "charger_npb360", "term_chg", "screws_chg", "chg_brackets", "chg_pads", "bay_standoffs", "screws_bay_bot", "posts_d2", "screws_d2_bot",
         "screws_deck1", "w_p1a", "plug_c13", "w_a1_ac_rib"), UP, 360.0, "C13 (24 Dec): pushed into the charger and locked on the bench before the (115, 74) post goes on; it can't come out once the 5191 is in, so it stays, its free lead ends coiled over the front edge until 17; flex tail standing outside the rear edge, taped to the rear plate: nothing to thread; loose lead ends parked to the sides"),
    ("3 LED board, 4 x 3 mm spacers (bonded to the board on the bench, none loose) + diffuser lowered in front of the module; M3 from the front", ("ledboard", "panel_spacers", "diffuser", "screws_panelmount"), UP, 360.0,
        "front plate still off"),
    ("4 front plate (off its parking spacers, slides 32.55 mm along -x); its PE stack (F1 = the PE chassis lead's Panduit PN18-8R-C, tongue -y, its lid end, ring on, coiled and taped to the plate until step 17; w_pe_bf front ring 40 deg (35-45) toward -y, DIN 6796 M4 spring washer + ISO 4035 M4 thin nut) was torqued on the LOOSE plate on the bench at step 0 "
        "(torque driver T3 + 7 mm deep socket, 1.6 N·m): no torque tool fits the stud in place (body-B wall 10.4 mm from the stud axis)",
        ("plate_front", "screws_front", "pe_nut_F", "pe_ring_F", "w_pe_brl_F"), Vector(1, 0, 0), 40.0, ""),
    ("4b rubber edge trim pushed up onto the four legs", ("feet",), Vector(0, 0, -1), 30.0, ""),
    ("5 power bay (bench, built upside down, flipped) lowered onto the standoffs; node-A hole over its bolt; 5 screws from above",
        ("g10_bay", "shunt_", "sb175", "hw_sb", "contactor", "hw_ct", "nut_ct", "bus_mod", "bs2151_strap",
         "bs2151_body", "bs2151_stud", "bolt_2151", "nut_2151_m10", "bolt_nodeB", "bolt_foot", "screws_bay_top"), UP, 360.0,
        "on the bench: contactor and SB175 nuts under the plate; hex bolts (node B M8, 2151 M10, foot M6) dropped head-up into their hex pockets, Kapton over the heads; 2151 M10 thin nut before the SB175"),
    ("6 2151 MRBF fuses (30 A, 50 A) onto their studs", ("bs2151_fuse",), UP, 150.0, ""),
    ("7 node-A nut + GND ring", ("ring_neg_gnd", "w_ring_gnd", "nut_nodeA"), UP, 120.0, ""),
    ("7b G10 key into its slot in the bay plate, high end toward +y", ("g10_key",), UP, 200.0, ""),
    ("8 Blue Sea 5191 + MRBF 250 A on the + flange bolt, M10 nut", ("bs5191_", "nut_5191"), UP, 200.0, ""),
    ("9 deck-2 module (bench: inverter, its four plugs, fan lead, BMS board on its posts, J7 all done) lowered onto its 4 posts; 4 nylon M4 from above, all outside the board",
        ("deck2", "inverter_nts400p", "spacers_inv", "screws_inv", "bms_posts", "screws_bms_bot", "screws_d2_top", "plug_pp45", "plug_cn100",
         "plug_cn301", "plug_cn500", "bms_pcb", "bms_hdr", "bms_usbc", "bms_ac05", "bms_k1101", "bms_esp32", "bms_l301", "bms_f", "bms_r2512", "screws_bms",
         "plug_j7", "w_h3_cn301", "tie_w_h3_cn301", "fan_8015"), UP, 360.0, "fan rides on the deck's rear wing on its lead; loose lead ends parked to the sides"),
    ("9a charger relay (MB-48, 19 Dec): laid on its side on deck 2 (ear flat on the G10, tabs +y), ear hole over the (-132, -6) post; all four receptacles are pushed on "
     "first, with the relay in the hand just above its place (P1a on 30, coil 85 / 86, P1b on 87 with its ring end parked; P1a's push-on carries C05's sense wire), then the post's M4 x 12 through the ear",
     ("relay_", "screws_relay", "plug_relay_30", "plug_relay_85", "plug_relay_86", "plug_relay_87"), UP, 200.0, ""),
    ("9b H2b BMS end (parked since 0b, untaped from the rear plate): ring under the H201 ISO 7380 M3 x 8, 0.5 N·m with the same torque driver, vertical",
        ("screws_h201", "ring_chassis_bms", "w_ring_chassis_bms"), UP, 80.0, ""),
    ("10 80 mm fan held against the rear wall; 4 fan screws from outside", ("screws_fan",), UP, 120.0, ""),
    ("12 first the inverter's second - lead: its ring under the M4 screw in the - rail's ear, while nothing hangs over that screw", ("w_p4b", "lug_neg_inv_b",
        "washer_nodeC", "screw_nodeC"), UP, 120.0, ""),
    ("12a charger leads: P1b (on relay 87 since 9a): its lug on the 2151 charger stud (outer), nut; P2 lug on node B", ("w_p1b", "w_p2", "lug_pos_chg", "lug_neg_chg",
        "nut_2151_chg"), UP, 120.0, ""),
    ("13 inverter leads: both + rings, then the LOAD+ ring, on the 2151 inverter stud (inner); first - ring on node B, nuts", ("w_p3", "w_p4", "lug_pos_inv",
        "lug_neg_inv", "ring_pos_load", "w_ring_load", "nut_2151_inv", "nut_nodeB"), UP, 120.0, ""),
    ("14 signal harness: BMS J2-J8 (Mini-Fit Jr), shunt harness H1, coil, relay coil, LOAD+ run, chassis ring on H201, LED; antenna coax: U.FL pressed onto the ESP32 once, tied beside the board, rest coiled", ("plug_j",
        "plug_led", "w_h1", "w_h2_load", "w_h2_gnd", "w_h3", "w_h5", "fuseholder_acsense", "w_h4_led",
        "w_h6", "tie_shelf", "tie_w_p", "tie_w_h1", "tie_w_h2", "tie_w_h3", "tie_w_h4_led", "tie_w_h5", "tie_acsense"), UP, 80.0, ""),
    ("15 Z-strap (service disconnect) on, B+ ring + lead, two nuts", ("strap_main", "nut_strap_top", "nut_foot", "hw_foot_disc", "ring_pos_bplus", "w_ring_bplus",
        "w_h2_bplus", "tie_post_bplus"), UP, 150.0, ""),
    ("16 bench bond test (every PE joint was fitted at 0 / 0b / 4); any PE part left over lands here", ("pe_", "w_pe_"), UP, 80.0, ""),
    ("17 lid: every cable arrives finished. On the bench C16's plug goes through the outlet hole and the outlet latches; the lid then lies upside down beside the pack on the converter side; "
     "inlet (hanging over the wall since step 2) screwed in; four PN18-8R-C rings on the lid FH-M4-12 stud, from the lid: outlet, inlet, charger, chassis "
     "(DIN 6796 M4 + ISO 4035 M4, 1.6 N·m), tie the chassis lead to A1; antenna jack (MB-53) from inside through the lid between its 2 Keystone 7687 nylon washers, nut outside (8 mm, 7-10 in-lb), "
     "ohmmeter jack to lid OPEN, coax coiled under the jack with one tie; then close", ("lid", "ant_insul", "ant_bulkhead", "ant_nut", "w_h7", "panel_", "pem_lid_panel", "screws_panel",
        "screws_lid", "w_a1_ac_in", "w_a1_pe", "w_a2", "w_a3", "w_h4_btn", "tie_w_a", "tie_w_h4_btn"), UP, 120.0, "the lid comes away by unplugging CN500 (A2) and J8 (button); the mains lead A1 (its C13 stays in the charger) and the chassis lead (front stud F1) keep it tethered, lying beside the pack"),
    ("18 antenna stub (Abracon PRO-EX-348) screwed onto the RP-SMA jack on the lid by hand (7-10 in-lb)", ("ant_whip",), UP, 40.0, ""),
]
# screw groups / nuts that need a vertical tool at their step: name -> tool diameter [mm] (None = head diameter + 1)
TOOL_Z = {"screw_nodeC": None, "screws_inv": None, "screws_deck1": None, "screws_bay_top": None, "screws_d2_top": None, "screws_term": None}
SOCKETS = {"nut_nodeA": 18.0, "nut_5191_m10": 23.5, "nut_2151_chg": 18.0, "nut_2151_inv": 18.0, "nut_nodeB": 18.0, "nut_strap_top": 18.0, "nut_foot": 15.0,
           "nut_2151_m10": 23.5}
# horizontal tools: name -> (direction the tool leaves along, tool OD, straight length); 10 mm OD = 7 mm nut driver / deep socket
HORIZ = {"screws_fan": (Vector(-1, 0, 0), 8.0, 50.0),
         "screws_panelmount": (Vector(1, 0, 0), 6.0, 30.0),   # step 3: 2 mm hex L-key (short leg 15 ⚠️ + head + fingers) in the 32 mm gap to the parked front plate
}
# Torque tools on the PE bond joints (review-pebond2 MAJOR 1: an L-key can't hold 0.4 N·m against a 0.9 N·m torque-out). Envelopes from the makers' listings:
# 24 Dec: Multicomp Pro MP014810 0.1-1.2 N·m and MP014811 1-6 N·m, ±6 %, handles Ø36 x 180 / 195, 1/4" hex. Modelled: the whole 50.8 mm bit as Ø7.4 (its thin tip is not published), 38 exposed; nose Ø26 x 70 ⚠️ (scaled from the photo: about Ø23 x 80); hand Ø55. T3: 7 mm deep socket Ø12 x 50 (McMaster 7195A42), adaptor 25 exposed (real one 69.9 long, so more), same nose.
# (before) WIHA: Wiha TorqueVario-S 0.1-0.6 N·m (order no. 36850, ±6 %), handle Ø23 x 127 mm, 195 mm overall, 4 mm micro-bit drive (Wiha GB catalog table,
#   Hoffmann 36850, read 2026-12-04) + Wiha micro-bit 2.0 mm hex. Modelled: bit Ø4 x 28, holder Ø10 x 40 ⚠️ (195 - 127 = 68 split assumed), handle +
#   gripping hand Ø50 x 127 (handle Ø23, maker's packed width 35). Coaxial with the screw, on its inward normal.
# CDI: CDI 501MRMH 1/4" click torque wrench, 10-50 in-lb (1.13-5.65 N·m; 1.5 N·m = 13.3 in-lb at 27 % of scale), 258 mm long (10.15 in, Penn Tool /
#   Toolsource listings 2026-12-04) + 7 mm 1/4" socket. Modelled: socket Ø12 x 25 ⚠️, ratchet head Ø28 x 20 ⚠️ along the stud axis, handle + hand
#   Ø30 x 258 perpendicular, tried straight up and leaning ±20° about the axis (ratchet head: any one position that clears is enough).
WIHA_DRV = {"pe_nut_RA": "plate_rear", "pe_nut_RB": "plate_rear", "pe_nut_BF": "body_half_B", "pe_nut_BR": "body_half_B", "pe_nut_AR": "body_half_A", "screws_h201": None}  # None: against
# everything placed; a part name: torqued on that LOOSE part on the bench (the tool is 230 mm; wall to wall is 170.8; the rear stacks would be hit by the G10 floor)
WIHA5 = {"pe_nut_F": "plate_front"}      # Wiha TorqueVario-S 0.8-5.0 N·m (26463: handle Ø36 x 138, Wiha listing) + Wiha 27526 1/4" bit holder, 162 x Ø11 (wiha.com)
# + Wera 870/1 adaptor (25) + Wera 8790 HMA Deep 7 mm socket (L 50, d1 10.8, d2 11.8; wera.de 2026-12-04), on the LOOSE front plate on the bench
# (obstacles: the plate only). Modelled: socket Ø12 x 50, adaptor + holder Ø11 x 177 (adaptor 15 exposed), handle + hand Ø55 x 138.
# Leads parked (taped out of the way, flexible) from 0b until the step named: hits on them before that step are reported as deflections with the reason,
# and they are not tool obstacles while parked. After that step they count like any other part.
# Leads parked (flexible) from 0b until the step named. A hit on a parked lead's FINAL route before that step is only excused for the passing parts
# listed with it (review-pebond3 MINOR 7: every hit used to be excused): the lead is then elsewhere, at a position named in the reason, and where that
# position is inside the pack it is modelled as a TAPED slab (below) that every later part is swept against. Parked leads are not tool obstacles.
MODULE = ("bus_pack_neg", "cell_", "g10_floor", "module_endplates", "mylar_cap", "rodnuts")
PARK = {"w_h2b": ("9b", MODULE + ("tnuts", "so_deck1", "deck1", "g10_bay", "shunt_", "deck2", "g10_spacers", "charger_npb360", "bay_standoffs", "relay_", "ring_neg_gnd"),      # the last three pass only its FINAL route (dressed 2026-12-04, z 324-326 over the -y rear corner), which it takes at 9b
                  "H2b lead (22 AWG, BMS end free; ring on the rear plate from 0b): out over the open rear on the parked rear plate until 1b, then taped upright to the rear plate's inner face at y -60..-54 (slab tape_h2b) until 9b"),
        "w_pe_la": ("10 ", MODULE + ("deck1", "g10_bay", "shunt_"),
                    "rear PE jumper -y (18 AWG, 120 mm): spans the 32.55 mm gap to the parked rear plate (0b-1b, out over the open rear), then its loop is folded up and taped to the rear plate's inner face in the -y corner (slab tape_pe_la) until step 10"),
        "w_pe_lb": ("10 ", MODULE + ("deck1", "relay_"),
                    "rear PE jumper +y (18 AWG, 120 mm): as w_pe_la, taped in the +y corner (slab tape_pe_lb) UNDER the flex tail until step 10, then pressed into its route"),
        # steps 1-3: the lead lies flat in the wall band y 82.5-85.4, where the 2336165 route ran and every one of these sweeps cleared it; the module,
        # floor, rod nuts and deck 1 pass only through its FINAL route (the wall loop / under-outlet run), which it takes at step 4 (review-pebond5 M2)
        "w_pe_bf": ("4 ", ("diffuser_f", "ledboard_f") + MODULE + ("deck1", "panel_standoffs", "tnuts", "so_deck1"),      # the module and its nuts and posts stay inside y 80; the lead is pressed on the wall at y >= 82.5
                    "w_pe_bf (18 AWG, cut 125 hole to hole): from the body-B wall nut it is pressed flat against the wall (y 82.5-85.4, OD 2.9 vs 3.6 mm between the diffuser and the wall) and leaves over the top tab (z >= 316) to the parked front plate, 32.55 mm in front of the tab, until step 4; then it is dressed into its modelled final route: a wide loop down the wall band (lowest z ~271), under the outlet's footprint (z <= 298, the lid and outlet come later) and up the 4 mm gap between the outlet and the LED board to the barrel (min bend >= 3 x OD, review-pebond5 M2)")}
def parked(name, step, by=None):
    """True while lead `name` is still parked at `step` (its release step comes later in STEPS) and, if `by` is given, `by` is one of its listed passers."""
    for pre, (rel, ok_by, _) in PARK.items():
        if name.startswith(pre):
            labels = [st[0] for st in STEPS]
            i = next(j for j, l in enumerate(labels) if l.startswith(step.split(" ")[0] + " ") or l == step)
            r = next(j for j, l in enumerate(labels) if l.startswith(rel))
            return i < r and (by is None or by.startswith(ok_by))
    return False

# ---- build stand and parked plates (review-pebond3 M1). The halves are two L-sections with a butt seam: until the module hold-downs are in (step 1)
# nothing else ties them, and the plates (which carry the legs and are tethered by their pre-torqued PE jumpers) can't go home before 1b / 4.
# The front plate can't go on early: the diffuser (|y| <= 81.8) is lowered at step 3 past the front stud stack (y 62-79.5, z 314-328, 7.3 mm inboard).
SPACER_L = 1.25 * 25.4            # Keystone 435 round spacer, #8, aluminium, L 1.250 (Keystone catalog M75 p. 86, K75p86.pdf: #8 I.D. .176 (4.5), O.D. .232 (5.9);
SPACER_R, SPACER_RI = 5.89 / 2, 4.52 / 2   # DigiKey 36-435-ND API 2026-12-04: ID 0.178 (4.52), OD 0.232 (5.89)): M4 passes (4.52 > 4.0). On a Ø5.5 plate hole its land
WASH_T, WASH_R = 0.8, 4.5         # is only (5.89 - 5.5) / 2 = 0.2 mm, so an ISO 7089 M4 washer (d2 9, h 0.8) sits between plate and spacer (review-pebond4 MINOR 5).
PARK_DX = SPACER_L + WASH_T       # 32.55: plate parked this far out
BLOCK_H = 38.0                    # 2x4 offcut laid flat (1.5 in nominal ⚠️): 35.8 mm under the hold-down heads for a 2.5 mm L-key (short leg 18 ⚠️ ISO 2936 unread)
PARK_SCREWS = {k: [t._sn(0, 0), t._sn(0, t.COLS - 1)] for k in ("F", "R")}
# Bottom wall tabs only (z 40, y ±77.8; one per half per end: each half is held at 2 points + its floor on the blocks). Tried and failed in the sweep:
# a screw tip (3.5 mm past the tab) in a front TOP tab stands in the diffuser's path at step 3; in a rear top or mid tab it meets the rod nuts at step 1;
# in the y 0 floor tab it meets the G10 floor. Nothing is lowered past z 40 at |y| 77.8.
PARK_GROUP = {"F": ("plate_front", "pe_nut_F", "pe_ring_F", "w_pe_brl_F"), "R": ("plate_rear", "flex_strip", "pe_nut_R", "pe_ring_R", "w_pe_brl_R")}
PARK_UNTIL = {"F": "4 ", "R": "1b"}
def fixtures(parts):
    """Build-stand and parking solids (not pack parts): blocks under the floor, and for each plate 2 spacers + 2 ISO 7089 M4 washers + 2 ISO 7380
    M4 x 40 screws through the parked plate, washer and spacer into the body tab taps (40 = 3.175 + 0.8 + 31.75 + 1.6 + 2.68 past the tab), plus the
    parked plate group moved by PARK_DX."""
    bb = parts["body_half_A"].bounding_box(); zf = bb.min.Z
    out = {"fix_block": Box(89.0, 250.0, BLOCK_H).moved(Pos(-90.0, 0, zf - BLOCK_H / 2)) + Box(89.0, 250.0, BLOCK_H).moved(Pos(90.0, 0, zf - BLOCK_H / 2))}
    xin = {"F": parts["plate_front"].bounding_box().min.X, "R": parts["plate_rear"].bounding_box().max.X}
    for k, sg in (("F", 1.0), ("R", -1.0)):
        x0 = xin[k]; sp, sc, ws = [], [], []
        for (y, z) in PARK_SCREWS[k]:
            pl = Plane(origin=(x0, y, z), z_dir=(sg, 0, 0)); pw = Plane(origin=(x0 + sg * SPACER_L, y, z), z_dir=(sg, 0, 0))
            sp.append(Solid.make_cylinder(SPACER_R, SPACER_L, pl) - Solid.make_cylinder(SPACER_RI, SPACER_L, pl))
            ws.append(Solid.make_cylinder(WASH_R, WASH_T, pw) - Solid.make_cylinder(2.15, WASH_T, pw))
            sc.append(Solid.make_cylinder(2.0, 40.0, Plane(origin=(x0 - sg * (40.0 - t.PT - PARK_DX), y, z), z_dir=(sg, 0, 0))) +
                      Solid.make_cylinder(3.8, 2.2, Plane(origin=(x0 + sg * (PARK_DX + t.PT), y, z), z_dir=(sg, 0, 0))))
        out[f"fix_washer_{k}"] = __import__("build123d").Compound(ws)
        out[f"fix_spacer_{k}"] = __import__("build123d").Compound(sp); out[f"fix_screw_{k}"] = __import__("build123d").Compound(sc)
        for n, v in parts.items():
            if n.startswith(PARK_GROUP[k]):
                out[f"parked_{n}"] = v.moved(Pos(sg * PARK_DX, 0, 0))
    return out
# Taped positions of the parked rear leads (slabs on the rear plate's inner face, 3.15 thick = 18 AWG OD 2.9 + tape ⚠️), from 1b until release.
XRI = -165.75
TAPED = {"tape_h2b": ((XRI, XRI + 3.15, -60.0, -54.0, 150.0, 318.0), "1b", "9b"),
         "tape_pe_la": ((XRI, XRI + 3.15, -84.0, -52.0, 255.0, 304.0), "1b", "10 "),
         "tape_pe_lb": ((XRI, XRI + 3.15, 52.0, 84.0, 255.0, 304.0), "1b", "10 ")}
# Supports: each loose sub-assembly, while it is loose, must touch every part of one alternative (bounding boxes within 0.6 mm; for a compound, any of its solids).
SUPPORT = {"body_half_A": [("fix_block", "fix_screw_F", "fix_screw_R"), ("fix_block", "screws_hold"), ("feet",)],
           "body_half_B": [("fix_block", "fix_screw_F", "fix_screw_R"), ("fix_block", "screws_hold"), ("feet",)],
           "parked_plate_front": [("fix_washer_F", "fix_screw_F")], "parked_plate_rear": [("fix_washer_R", "fix_screw_R")]}
# support_check is a CONTACT proxy (bounding boxes within 0.6 mm), not a load check. Load on the parking joints, by hand (review-pebond4 MINOR 5):
# a parked plate is 0.52 kg (rear) / 0.54 kg (front) (STL volume x 2.68 g/cm3) -> 2.7 N shear per screw; tipping is resisted only by the clamped
# washer / spacer faces (lever ≈ 4.5 mm with the Ø9 washer); a 20 N push at the plate top (67 mm above the tab) ≈ 1.3 N·m per joint vs ≈ 1.25 kN x 4.5 mm
# ≈ 5.6 N·m to gap the face. Don't lean on a parked plate; steady it by hand while lowering the module (README).
PARK_MASS = {"parked_plate_front": 0.54, "parked_plate_rear": 0.52}
def touches(a, b, g=0.6):
    A = [x.bounding_box() for x in a.solids()]; B = [x.bounding_box() for x in b.solids()]
    return any(not (p.min.X - g > q.max.X or q.min.X - g > p.max.X or p.min.Y - g > q.max.Y or q.min.Y - g > p.max.Y or p.min.Z - g > q.max.Z or q.min.Z - g > p.max.Z) for p in A for q in B)
def support_check(placed):
    bad = []
    for part, alts in SUPPORT.items():
        if part not in placed:
            continue
        if not any(all(n in placed and touches(placed[part], placed[n]) for n in alt) for alt in alts):
            bad.append(part)
    return bad
# Tethers: a parked plate's jumper must reach along its PARKED ROUTE (review-pebond4 MINOR 6: the chord ignored that the lead must stay outside the
# parts lowered past it): <= cut - 2 x 6 mm crimp strip ⚠️ - 5 mm bend allowance. Route = wall ring barrel end -> the wall band (|y| 82.2, outside
# every lowered part, |y| <= 81.8) to the body end -> (front only) over the body-B top tab (z 314.35 at y >= 73; +1.5 wire r + 1) -> parked barrel end.
TETHER = {"w_pe_bf": ("pe_ring_BF", "pe_ring_F2", PARK_DX), "w_pe_la": ("pe_ring_AR", "pe_ring_RA2", -PARK_DX), "w_pe_lb": ("pe_ring_BR", "pe_ring_RB", -PARK_DX)}
TETHER_VIA = {"w_pe_bf": [(165.5, 82.4, 298.0), (171.0, 82.4, 316.9), (t.XF + 2.0, 78.0, 316.9)],
              "w_pe_la": [(-157.0, -82.2, 297.5), (-162.3, -82.2, 300.0)], "w_pe_lb": [(-157.0, 82.2, 297.5), (-162.3, 82.2, 300.0)]}
def cut_len(lead):
    import re as _re
    for l in open(os.path.join(HERE, "..", "docs", "harnesses.md")).read().split("\n"):
        if l.startswith("|") and f"`{lead}`" in l:
            m = _re.search(r"\*\*(\d+)\*\*\s*\|\s*$", l.strip())
            if m:
                return float(m.group(1))
    return None
# Cuts are hole to hole with the rings on (harness sheets, 24 Dec): the wire that shows is the cut minus both rings, hole to sleeve end.
TIP = {"pe_ring_BF": 18.5, "pe_ring_AR": 18.5, "pe_ring_BR": 18.5, "pe_ring_RA2": 18.5, "pe_ring_RB": 18.5, "pe_ring_F2": 19.3}
def tether_check(dx_scale=1.0, cuts=None, chord=False):
    """positive controls (step 0b): plates 300 mm out -> FAIL; w_pe_bf cut 113 (usable 70) FAILS on the route and passes on the chord."""
    import harness17 as h
    _, ends = h.bond_rings(); out, bad = [], 0
    for lead, (r0, r1, dx) in TETHER.items():
        a = Vector(*ends[r0][0]); b = Vector(*ends[r1][0]) + Vector(dx * dx_scale, 0, 0)
        pts = [a, b] if chord else [a] + [Vector(*p) for p in TETHER_VIA[lead]] + [b]
        d = sum((q - p).length for p, q in zip(pts, pts[1:])); c = (cuts or {}).get(lead) or cut_len(lead); ok = c is not None and d <= c - TIP[r0] - TIP[r1] - 5.0
        bad += not ok; out.append((lead, round(d, 1), c, ok))
    return bad, out

def wiha(p0, dv):
    pl = lambda d0: Plane(origin=p0 + dv * d0, z_dir=dv)
    return Solid.make_cylinder(1.1, 1.0, pl(-1.0)) + Solid.make_cylinder(3.7, 38.0, pl(0.0)) + Solid.make_cylinder(13.0, 70.0, pl(38.0)) + Solid.make_cylinder(27.5, 110.0, pl(108.0))
def wiha5(p0, dv):
    pl = lambda d0: Plane(origin=p0 + dv * d0, z_dir=dv)
    return Solid.make_cylinder(6.0, 50.0, pl(0.0)) + Solid.make_cylinder(5.5, 25.0, pl(50.0)) + Solid.make_cylinder(13.0, 70.0, pl(75.0)) + Solid.make_cylinder(27.5, 125.0, pl(145.0))
def cdi(p0, dv, ang):
    pl = lambda d0: Plane(origin=p0 + dv * d0, z_dir=dv)
    side = dv.cross(Vector(0, 0, 1)).normalized()
    a_ = math.radians(ang); up = Vector(0, 0, 1) * math.cos(a_) + side * math.sin(a_)
    hc = p0 + dv * 35.0
    return Solid.make_cylinder(6.0, 25.0, pl(0.0)) + Solid.make_cylinder(14.0, 20.0, pl(25.0)) + Solid.make_cylinder(15.0, 258.0, Plane(origin=hc + up * 14.0, z_dir=up))
def axis_start(sol, dv, back):
    bb = sol.bounding_box()
    c = Vector((bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2, (bb.min.Z + bb.max.Z) / 2)
    half = abs(dv.X) * (bb.max.X - bb.min.X) / 2 + abs(dv.Y) * (bb.max.Y - bb.min.Y) / 2 + abs(dv.Z) * (bb.max.Z - bb.min.Z) / 2
    return c + dv * (half - back)
VHR6N = (23.7, 10.5)          # JST VHR-6N housing, width x thickness across the plug-in direction (JST eVH.pdf p. 2)
LID_OFF = ("lid", "ant_", "w_h7", "panel_", "pem_lid_panel", "screws_panel", "screws_lid", "w_a1_ac_in", "w_a1_pe", "w_a2", "w_a3", "w_h4_btn", "tie_w_a", "tie_w_h4_btn")
SERVICE = (("bs5191_fuse_0", ("strap_main", "nut_strap_top", "nut_foot", "hw_foot_disc", "ring_pos_bplus", "w_ring_bplus", "w_h2_bplus")),
           ("bs2151_fuse_0", ("nut_2151_inv", "lug_pos_inv", "w_p3", "ring_pos_load", "w_ring_load", "w_h2_load")),
           ("bs2151_fuse_1", ("nut_2151_chg", "lug_pos_chg", "w_p1b")))
# mating contacts that a swept part legitimately starts in; the flex is flexible and fed through after (v16 rule)
ALLOW = [("pe_nut_R", "pem_bond_clinch"), ("pe_ring_R", "pem_bond_clinch"), ("w_pe_brl_R", "pem_bond_clinch"),   # the rear plate's own S-M3-0 nuts (in the shared PEM compound) ride with it at 1b
         ("w_", ""), ("tie_", ""), ("flex_ccs", ""), ("bs2151_", "bs2151_"), ("bs5191_", "bs5191_"), ("relay_tab", "plug_relay"),
         ("plug_c13", "term_chg_c14"), ("plug_led", "ledboard_hdr")]

# A rigid part swept past a placed FLEXIBLE part (wire, flex tail) is a hit unless listed here with how the flexible part is moved aside (audit 2026-12-03 M12).
# Each entry was judged by hand from the model; unlisted pairs fail.
FLEX_TAIL = "flex tail (rear, x -158.85) is straightened and taped upright against the rear plate's inner face (reaches z ~384, plate top 391) from step 1b until after deck 2 and the relay coil plugs are on, then laid down and plugged into J1 (adversarial review A2)"
REAR_ON = "flex tail (module step 1) is held up out of the open rear while the rear plate slides on at 1b, then straightened and taped upright against the plate's inner face (FLEX_TAIL)"
DEFLECT = [("w_pe_brl_RA1", "w_h2b_chassis", "the H2b lead is crimped in this barrel (ring torqued on the RA stack at 0b) and rides with it at step 1b (0.07 mm3 at the barrel mouth, 24 Dec)"),
           ("w_pe_brl_F2", "w_pe_bf", "the lead is crimped in this barrel and rides with it while the front plate slides on at step 4 (the routed centre line overlaps the barrel mouth by < 0.1 mm3)"),
           ("w_pe_brl_RA2", "w_pe_la", "the rear jumper is crimped in this barrel (ring torqued on the RA stack at 0b) and rides with it while the rear plate slides on at step 1b (centre line overlaps the barrel mouth by 0.1 mm3, 2026-12-12)"),
           ("w_pe_brl_RB", "w_pe_lb", "as RA2: the +y rear jumper is crimped in this barrel and rides with it at step 1b (0.13 mm3 at the barrel mouth, 2026-12-12)"),("plate_rear", "flex_ccs", REAR_ON), ("flex_strip", "flex_ccs", REAR_ON), ("pe_ring_R", "flex_ccs", REAR_ON), ("w_pe_brl_R", "flex_ccs", REAR_ON),
           ("deck1", "flex_ccs", FLEX_TAIL), ("charger_", "flex_ccs", FLEX_TAIL), ("term_chg_", "flex_ccs", FLEX_TAIL), ("relay_", "flex_ccs", FLEX_TAIL),
           ("posts_d2", "flex_ccs", FLEX_TAIL), ("plug_relay", "flex_ccs", FLEX_TAIL), ("deck2", "flex_ccs", FLEX_TAIL), ("bms_", "flex_ccs", FLEX_TAIL),
           ("deck2", "w_p1a", "P1a is screwed to the charger TB first; its free relay-end FASTON is fed up through the deck-2 relay opening as deck 2 is lowered, then plugged on pin 30"),
           ("plug_relay", "w_p1", "relay leads are pushed aside by hand while the next receptacle is pushed on (loose 10 AWG ends)"),
           ("relay_", "w_p1a", "MB-45 B: P1a's relay end is held aside while the relay goes into the corner, then pushed onto pin 30"),
           ("plug_j2", "w_p4", "P4 lead is pushed aside while J2 is plugged (loose lead)")]

def tool_check(cyl, placed, skip):
    bad = []
    cb = cyl.bounding_box()
    for pn, ps in placed.items():
        if pn == "flex_ccs":                                        # laid over after the screws (flexible, unplugged until then)
            continue
        if pn.startswith(skip):
            continue
        v = 0.0
        for s in ps.solids():
            if overlap_bb(cb, s.bounding_box()):
                v += inter_v(cyl, s)
        if v > TOL_V:
            bad.append((pn, round(v, 1)))
    return bad

SLEEVE_GAP = 0.5      # mm: least room for a part lowered past an earth ring's sleeve (24 Dec, final-mech M1: the overlap test reads 0.02 mm of room as CLEAR). The bumpers let the module sit 0.45 mm to one side.
def sleeve_gaps(movers, placed, d, H, near=6.0):
    """Least distance of each lowered part to the box round every clamped ring sleeve, the box stretched along the way in. Sorted [(part, sleeve, mm)]."""
    out = []
    for n, b in placed.items():
        if not n.startswith(SWEEP_RIGID):
            continue
        q = b.bounding_box(); z0, z1 = (q.min.Z - H, q.max.Z) if d.Z > 0 else (q.min.Z, q.max.Z + H)
        pr = Box(q.max.X - q.min.X, q.max.Y - q.min.Y, z1 - z0).moved(Pos((q.min.X + q.max.X) / 2, (q.min.Y + q.max.Y) / 2, (z0 + z1) / 2)); pb = pr.bounding_box()
        for k, m in movers.items():
            for s in m.solids():
                e = s.bounding_box()
                if max(e.min.X - pb.max.X, pb.min.X - e.max.X, e.min.Y - pb.max.Y, pb.min.Y - e.max.Y, e.min.Z - pb.max.Z, pb.min.Z - e.max.Z) < near:
                    out.append((k, n, s.distance_to(pr)))
    return sorted(out, key=lambda x: x[2])

def main(parts=None):
    t0 = time.time()
    parts = parts or t.build()
    placed, assigned, lines, ok = {}, set(), [], True
    FIX = fixtures(parts)
    taped = {k: Box(b[1] - b[0], b[3] - b[2], b[5] - b[4]).moved(Pos((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2)) for k, (b, _, _) in TAPED.items()}
    sup_done = False
    for step, pre, d, H, note in STEPS:
        mv = {k: v for k, v in parts.items() if k.startswith(pre) and k not in assigned}
        assigned |= set(mv)
        if d is None:
            placed.update(mv); lines.append(f"[{step}] {len(mv)} parts ({note})"); continue
        sid = step.split(" ")[0] + " "
        for k_, rel in PARK_UNTIL.items():                                  # the parked plate comes off its spacers for this step
            if sid.startswith(rel):
                for n in [n for n in placed if n.startswith((f"fix_spacer_{k_}", f"fix_washer_{k_}", f"fix_screw_{k_}", "parked_" + PARK_GROUP[k_][0])) or
                          (n.startswith("parked_") and n[7:].startswith(PARK_GROUP[k_]))]:
                    placed.pop(n)
        for k_, (_, a_, rel) in TAPED.items():
            if sid.startswith(rel):
                placed.pop(k_, None)
        plate_step = any(k.startswith("plate_") for k in mv)
        movers = {k: v for k, v in mv.items() if not k.startswith(NOSWEEP) or k.startswith(SWEEP_RIGID) or (plate_step and k.startswith(RIDERS))}
        straight = {k: v for k, v in movers.items() if not k.startswith(tuple(MATE)) or k.startswith(BENCH_MATED) or (plate_step and k.startswith(RIDERS))}
        h = hits(straight, placed, d, H, ALLOW)
        if abs(d.Z) > 0.9:
            g_ = sleeve_gaps(straight, placed, d, H)
            ok &= not [x for x in g_ if x[2] < SLEEVE_GAP]
            if g_:
                lines.append(f"    least gap past an earth-ring sleeve: {g_[0][2]:.2f} mm ({g_[0][0]} past {g_[0][1]}; at least {SLEEVE_GAP} mm)" + ("" if g_[0][2] >= SLEEVE_GAP else "  FAIL"))
            if "deck1" in straight:                                      # positive control: deck 1 with its full edge (0.02 mm, final-mech 24 Dec)
                gc = sleeve_gaps({"deck1_full_edge": t.deck1(edge=False)}, placed, d, H)
                pc_ok = bool(gc) and gc[0][2] < SLEEVE_GAP; ok &= pc_ok
                lines.append("    positive control: deck 1 with its full edge -> " + (f"rejected ({gc[0][2]:.2f} mm)" if pc_ok else "NOT CAUGHT: FAIL"))
        for k, v in movers.items():
            m = next((MATE[n] for n in MATE if k.startswith(n)), None)
            if m is None or k.startswith(BENCH_MATED) or k in straight:
                continue
            md, ml = m
            h += hits({k: v}, placed, md, ml, ALLOW)                                   # unmate / mate stroke
            h += hits({k: v.moved(Pos(md.X * ml, md.Y * ml, md.Z * ml))}, placed, UP, H, ALLOW)
        # bench-mated connectors: also prove the stroke on the bench sub-assembly (against this step's own parts)
        for k, v in movers.items():
            if k.startswith(BENCH_MATED):
                md, ml = next(MATE[n] for n in MATE if k.startswith(n))
                own = {a: b for a, b in mv.items() if a != k and not a.startswith(NOSWEEP + ("plug_",))}
                h += hits({k: v}, own, md, ml, ALLOW)
        dfl = [x for x in h if any(x[0].startswith(r) and x[1].startswith(f) for r, f, _ in DEFLECT)]
        pk = [x for x in h if x not in dfl and parked(x[1], step, by=x[0])]
        h = [x for x in h if x not in dfl and x not in pk]
        for x in dfl:
            why = next(w for r, f, w in DEFLECT if x[0].startswith(r) and x[1].startswith(f))
            lines.append(f"    deflect (reviewed): {x[0]} passes {x[1]} ({x[2]} mm3): {why}")
        for lead in sorted(set(next(p for p in PARK if x[1].startswith(p)) for x in pk)):
            xs = [x for x in pk if x[1].startswith(lead)]
            lines.append(f"    parked lead {lead} passed by {', '.join(sorted(set(x[0] for x in xs)))} ({sum(x[2] for x in xs):.0f} mm3): {PARK[lead][2]}")
        ok &= not h
        lines.append(f"[{step}] {len(mv)} parts; sweep {H:.0f} mm: " + ("CLEAR" if not h else f"{len(h)} HIT(S)") + (f"  ({note})" if note else ""))
        for x in h:
            lines.append(f"    hit: {x[0]} sweeps through {x[1]} ({x[2]} mm3)")
        placed.update(mv)
        if sid.startswith("0b"):                                            # build stand + parked plates (review-pebond3 M1)
            placed.update(FIX)
        for k_, (_, a_, rel) in TAPED.items():
            if sid.startswith(a_):
                placed[k_] = taped[k_]
        if sid.startswith("4 "):                                            # positive control (review-pebond3 M2): the F2 tongue as it was (15 deg toward +y)
            import harness17 as h_
            _, bar_old, _, _ = h_.hring("F", 1, h_.F2_U_OLD, L=h_.M4_L, r_ring=3.95, hole=2.15)
            pc = hits({"w_pe_brl_F2_old": bar_old}, {a: b for a, b in placed.items() if a.startswith("body_half")}, d, H, ALLOW)
            ok &= bool(pc)
            lines.append("    positive control: w_pe_bf front-ring barrel at the old tongue angle swept with the plate -> " + ("rejected (expected: " + ", ".join(f"{b} {v} mm3" for _, b, v in pc) + ")" if pc else "accepted: CHECK BROKEN, FAIL"))
            # review-pebond4 MINOR 7: the README range (35-45 deg) swept at both ends against the body halves and the F1 barrel
            lo_, hi_ = h_.F2_RANGE
            assert lo_ <= h_.F2_ANG <= hi_
            obs = {a: b for a, b in placed.items() if a.startswith("body_half")}
            for ang in (lo_, hi_):
                _, bar_a, _, _ = h_.hring("F", 1, h_.f2_u(ang), L=h_.M4_L, r_ring=3.95, hole=2.15)
                pa = hits({f"w_pe_brl_F2_{ang:.0f}": bar_a}, obs, d, H, ALLOW)          # swept against the body halves; the F1 barrel moves with
                v1 = inter_v(bar_a, parts["w_pe_brl_F1"])                                          # the plate, so it is checked at home
                if v1 > 0.05:
                    pa.append((f"w_pe_brl_F2_{ang:.0f}", "w_pe_brl_F1 (F1, at home)", round(v1, 2)))
                ok &= not pa
                lines.append(f"    w_pe_bf F2 barrel at {ang:.0f} deg (README range end) swept with the plate: " + ("clear" if not pa else "HIT " + ", ".join(f"{b} {v} mm3" for _, b, v in pa)))
        if not sup_done:                                                    # every loose sub-assembly has a named support (review-pebond3 M1)
            bad = support_check(placed)
            ok &= not bad
            lines.append("    supports: " + ("every loose half / parked plate held (blocks, parking spacers + screws, hold-downs or feet)" if not bad else "UNSUPPORTED: " + ", ".join(bad)))
            if sid.startswith("0b"):
                pc = support_check({k: v for k, v in placed.items() if not k.startswith(("fix_", "parked_"))})
                ok &= bool(pc)
                lines.append("    positive control: step 0b without the stand and parked plates (review-pebond3 order) -> " + ("rejected (expected: " + ", ".join(pc) + " unsupported)" if pc else "accepted: CHECK BROKEN, FAIL"))
                tb, tl = tether_check(); tbp, _ = tether_check(300.0 / PARK_DX)
                tr, _ = tether_check(cuts={"w_pe_bf": 113.0}); tc, _ = tether_check(cuts={"w_pe_bf": 113.0}, chord=True)
                ok &= not tb and bool(tbp) and bool(tr) and not tc
                for lead, dd, c, okk in tl:
                    lines.append(f"    tether {lead}: parked route {dd} mm (wall band{', over the tab' if lead == 'w_pe_bf' else ''}, to the parked barrel) with the plate {PARK_DX:.2f} mm out; cut {c} - both rings - 5 -> {'OK' if okk else 'FAIL'}")
                lines.append("    positive control: plates 'waiting on the bench' (300 mm out) -> " + ("rejected (expected)" if tbp else "accepted: CHECK BROKEN, FAIL"))
                lines.append("    positive control: w_pe_bf cut 113 (usable 70): route -> " + ("rejected" if tr else "accepted") + ", chord -> " + ("accepted" if not tc else "rejected") + (" (expected)" if tr and not tc else ": CHECK BROKEN, FAIL"))
                for pk, m in PARK_MASS.items():
                    lines.append(f"    load (contact check is a proxy): {pk} {m} kg -> {m * 9.81 / 2:.1f} N shear per parking screw; tipping: steady by hand, don't lean on it")
            if sid.startswith("4b"):
                sup_done = True
        if sid.startswith("1 "):                                            # hold-down screws from below: 2.5 mm L-key, short leg 18 ⚠️ + 3 mm, vertical, on the blocks
            res = []
            for s_ in mv["screws_hold"].solids():
                bb = s_.bounding_box(); key = Pos((bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2, bb.min.Z - 10.5) * Cylinder(3.0, 21.0)
                res += tool_check(key, {a: b for a, b in placed.items() if a.startswith("fix_")}, ())
                if bb.min.Z - 21.0 < FIX["fix_block"].bounding_box().min.Z:
                    res.append(("bench", 0))
            pcb_ = any(b_.bounding_box().min.Z - 21.0 < FIX["fix_block"].bounding_box().max.Z - 18.0 for b_ in mv["screws_hold"].solids())
            ok &= not res and pcb_
            lines.append("    positive control: shell on its plate legs only (18 mm, no blocks) -> " + ("rejected (expected: the key does not fit)" if pcb_ else "accepted: CHECK BROKEN, FAIL"))
            lines.append(f"    2.5 mm L-key from below on screws_hold (21 mm under each head; bench {BLOCK_H:.0f} mm below the floor): " + ("clear" if not res else "BLOCKED by " + ", ".join(f"{a}" for a, _ in res)))
        # tools (parked leads are taped out of the way: not tool obstacles until their release step)
        tplaced = {a: b for a, b in placed.items() if not parked(a, step)}
        for k in mv:
            if k in TOOL_Z:
                res = []
                for s in mv[k].solids():
                    bb = s.bounding_box()
                    cx, cy = (bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2
                    dia = (bb.max.X - bb.min.X) + 1.0
                    cyl = Pos(cx, cy, bb.max.Z + 0.05 + 75.0) * Cylinder(dia / 2, 150.0)
                    res += tool_check(cyl, tplaced, (k,) + (("bms_",) if k == "screws_inv" else ("w_p4b",) if k == "screw_nodeC" else ()))      # bench: the inverter is screwed down before the BMS board goes on its posts; the - rail screw is tightened before its own lead is bent back over it and plugged in
                ok &= not res
                lines.append(f"    driver on {k} ({len(mv[k].solids())} screws): " + ("clear" if not res else "BLOCKED by " + ", ".join(f"{a} ({v} mm3)" for a, v in res)))
            if k in SOCKETS:
                od = SOCKETS[k]; bb = mv[k].bounding_box()
                cx, cy = (bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2
                z0 = max(bb.min.Z + 0.5, bb.max.Z - 5.0)
                sock = Pos(cx, cy, z0 + 60.0) * Cylinder(od / 2, 120.0) - Pos(cx, cy, z0 + 60.0) * Cylinder(od / 2 - 2.0, 120.0)
                skip = (k, "bolt_", "bs5191_stud", "bs2151_stud")
                if k == "nut_2151_m10":
                    skip += ("sb175", "bs2151_fuse")          # bench: fitted before them
                res = tool_check(sock, tplaced, skip)
                ok &= not res
                lines.append(f"    socket {od:.1f} mm on {k}: " + ("clear" if not res else "BLOCKED by " + ", ".join(f"{a} ({v} mm3)" for a, v in res)))
            if k in WIHA_DRV or k in WIHA5:
                key = k.split("_")[-1]
                dv = Vector(*t.bond_axes()[key][1]) if k.startswith("pe_nut") else Vector(0, 0, 1)
                own = (k, f"pe_ring_{key}", f"w_pe_brl_{key}", "ring_chassis_bms", "w_ring_chassis_bms") if k.startswith("pe_nut") or k == "screws_h201" else (k,)
                if k == "pe_nut_F":
                    own += ("w_pe_brl_F1", "w_pe_brl_F2")
                loose = WIHA_DRV.get(k) or WIHA5.get(k)
                if loose:                                                  # the loose half / plate alone: its sheet and its own PEM parts
                    obst = {loose: placed[loose]}
                    if loose.startswith("body_half"):
                        side = 1 if loose.endswith("B") else -1
                        for pn in ("pem_body_lid", "pem_bond_clinch"):
                            sols = [q for q in placed[pn].solids() if (q.bounding_box().min.Y + q.bounding_box().max.Y) * side > 0]
                            if sols:
                                obst[pn] = __import__("build123d").Compound(sols)
                else:
                    obst = {a: b for a, b in placed.items() if not parked(a, step)}
                if k in WIHA_DRV:
                    p0 = axis_start(mv[k], dv, 1.0)
                    res = tool_check(wiha(p0, dv), obst, own)
                    where = f"on the loose {loose}" if loose else "in place"
                    lines.append(f"    Multicomp MP014810 (2 mm hex bit 50 long, shaft Ø7.4, hand Ø55 x 180) on {k} {where}: " + ("clear" if not res else "BLOCKED by " + ", ".join(sorted(set(f"{a} ({v} mm3)" for a, v in res)))))
                else:
                    p0 = axis_start(mv[k], dv, t.BNUT_H + 0.5)                # deep socket over the ISO 4035 thin nut (2.2) + DIN 6796 M4 (1.3)
                    res = tool_check(wiha5(p0, dv), obst, own + ("plate_front_pem",))
                    lines.append(f"    Multicomp MP014811 + adaptor + 7 mm deep socket (Ø12 x 50, Ø11 x 25, hand Ø55 x 195) on {k} on the loose {loose} (bench, step 0): " + ("clear" if not res else "BLOCKED by " + ", ".join(sorted(set(f"{a} ({v} mm3)" for a, v in res)))))
                    # positive control: why the bench. Any torque wrench in place (CDI 501MRMH click wrench + socket, head Ø28) hits the body-B wall
                    tries = {ang: tool_check(cdi(p0, dv, ang), {a: b for a, b in placed.items()}, own + ("bs5191_stud", "plate_front_pem")) for ang in (0.0, -20.0, 20.0)}
                    blocked = all(tries.values())
                    ok &= blocked
                    lines.append("    positive control: CDI 501MRMH 1/4\" click wrench + 7 mm socket (head Ø28) on pe_nut_F in place, handle 0/±20° -> " + ("rejected (expected: " + ", ".join(sorted(set(x for r in tries.values() for x, _ in r))) + ")" if blocked else "accepted: the in-place torque is possible, CHECK the bench step"))
                ok &= not res
            if k in HORIZ:
                dv, od, L = HORIZ[k]; res = []
                for s in mv[k].solids():
                    bb = s.bounding_box()
                    c = Vector((bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2, (bb.min.Z + bb.max.Z) / 2)
                    half = abs(dv.X) * (bb.max.X - bb.min.X) / 2 + abs(dv.Y) * (bb.max.Y - bb.min.Y) / 2 + abs(dv.Z) * (bb.max.Z - bb.min.Z) / 2
                    p0 = c + dv * (half + 0.05)
                    cyl = Solid.make_cylinder(od / 2, L, Plane(origin=p0, z_dir=dv))
                    res += tool_check(cyl, tplaced, (k, "screws_fan", "plate_front_pem"))      # the M4 tip (4.5 mm past the nyloc) sits inside the deep socket
                ok &= not res
                ax = "+x" if dv.X > 0.5 else "-x" if dv.X < -0.5 else "+y" if dv.Y > 0.5 else "-y"
                lines.append(f"    nut driver {od:.0f} mm x {L:.0f} mm along {ax} on {k}: " + ("clear" if not res else "BLOCKED by " + ", ".join(f"{a} ({v} mm3)" for a, v in res)))
    # positive control for the Wiha sweep (review-pebond2 M1): the same driver on RB in the FINAL state (everything but the lid in) must be BLOCKED
    # (reviewer: flex_ccs at 15 mm, w_p1a within the handle radius); and on BR with the other body half present (wall to wall 170.8 < 195) must be BLOCKED.
    k_, p0_, dv_, own_ = "pe_nut_RB", axis_start(parts["pe_nut_RB"], Vector(*t.bond_axes()["RB"][1]), 1.0), Vector(*t.bond_axes()["RB"][1]), ("pe_nut_RB", "pe_ring_RB", "w_pe_brl_RB")
    pc1 = tool_check(wiha(p0_, dv_), {a: b for a, b in placed.items() if not a.startswith(LID_OFF)}, own_)
    dvb = Vector(*t.bond_axes()["BR"][1])
    pc2 = tool_check(wiha(axis_start(parts["pe_nut_BR"], dvb, 1.0), dvb), {"body_half_A": parts["body_half_A"], "body_half_B": parts["body_half_B"]}, ("pe_nut_BR",))
    ok &= bool(pc1) and bool(pc2)
    lines.append("    positive control: Wiha on RB in the final state -> " + ("rejected (expected; " + ", ".join(sorted(set(a for a, _ in pc1)))[:120] + ")" if pc1 else "accepted: CHECK BROKEN, FAIL")
                 + "; Wiha on BR in the joined shell -> " + ("rejected (expected)" if pc2 else "accepted: CHECK BROKEN, FAIL"))
    lines.append("[service] lid off (lid, its connectors and leads beside the pack): each MRBF fuse lifts 150 mm after only its own nut, lug and leads move")
    closed = {k: v for k, v in placed.items() if not k.startswith(LID_OFF)}
    for fz, gone in SERVICE:
        mv = {k: v for k, v in parts.items() if k.startswith(fz)}
        obst = {k: v for k, v in closed.items() if not k.startswith(gone) and not k.startswith(fz) and not k.startswith(fz.rsplit("_fuse", 1)[0] + "_stud")}
        h = hits(mv, obst, UP, 150.0, ALLOW[1:])
        ok &= not h
        lines.append(f"    {fz} (moved: {', '.join(gone)}): " + ("CLEAR" if not h else "; ".join(f"{a} through {b} ({v} mm3)" for a, b, v in h)))
    gone = ("nut_strap_top", "nut_foot", "hw_foot_disc", "ring_pos_bplus", "w_ring_bplus", "w_h2_bplus")
    obst = {k: v for k, v in closed.items() if not k.startswith(gone) and k != "strap_main" and not k.startswith(("bolt_foot", "bs5191_stud"))}
    h = hits({"strap_main": parts["strap_main"]}, obst, UP, 150.0, ())
    ok &= not h
    lines.append("    strap_main (service disconnect), every other lead in place: " + ("CLEAR" if not h else "; ".join(f"{a} through {b} ({v} mm3)" for a, b, v in h)))
    # step 17 (24 Dec): the lid lies upside down beside the pack; the four rings' nut takes the 7 mm deep socket with the inlet, outlet, button and all four sleeves in place
    dv = Vector(0, 0, -1); p0 = axis_start(parts["lid_pe_nut"], dv, t.BNUT_H + 0.5); own = ("lid_pe_nut", "lid_pe_ring", "pem_lid_panel")
    loose_lid = {k: v for k, v in parts.items() if k.startswith(("lid", "panel_", "screws_panel", "ant_")) and not k.startswith(("panel_spacers", "panel_standoffs", "screws_panelmount"))}
    res = tool_check(wiha5(p0, dv), loose_lid, own); pc = tool_check(wiha5(p0, dv), closed, own); ok &= not res and bool(pc)
    lines.append("    Multicomp MP014811 + adaptor + 7 mm deep socket on lid_pe_nut, lid upside down beside the pack: " + ("clear" if not res else "BLOCKED by " + ", ".join(f"{a} ({v} mm3)" for a, v in res))
                 + "; positive control, lid on the pack -> " + ("rejected (expected)" if pc else "accepted: CHECK BROKEN, FAIL"))
    hole = t.CONNS["outlet_nema515"][2] + 2 * 0.15 - 2 * t.COAT_MAX                     # lid()'s cut for the outlet, less the coat on both edges
    good = max(VHR6N) + 0.5 <= hole; ok &= good
    lines.append(f"    C16's plug JST VHR-6N {VHR6N[0]} x {VHR6N[1]} mm through the coated outlet hole {hole:.2f} mm square: " + (f"passes, {hole - max(VHR6N):.2f} mm to spare" if good else "FAIL"))
    left = [k for k in parts if k not in assigned]
    ok &= not left
    lines.append(f"parts not in any step: {left}")
    ok &= not SWEEP_ERR
    lines.append(f"sweeps whose geometry engine raised (not checked): {len(SWEEP_ERR)}" + (" FAIL: " + "; ".join(sorted(set(SWEEP_ERR))[:8]) if SWEEP_ERR else ""))
    lines.append("OVERALL: " + ("PASS" if ok else "FAIL"))
    lines.append(f"({time.time() - t0:.0f} s)")
    txt = "\n".join(lines); print(txt)
    d = os.path.join(HERE, "..", "versions", "v17-option-d"); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "assembly-check.txt"), "w").write(
        "v17 top-down assembly check (cad/assembly_v17.py). Rigid parts swept out along their insertion path through\n"
        "everything installed before; screws/nuts get a driver or socket path (tool OD in mm).\n\n" + txt + "\n")
    return ok

if __name__ == "__main__":
    main()
