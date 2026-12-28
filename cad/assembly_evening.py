"""Assembly proof of the ONE-EVENING order (part2.md, 24 Dec 2026): clamped cells without bars go into the shell; bars and flex fitted between the walls;
deck 1, power bay and deck 2 lowered as one wired unit; deck-1 screws by a cut L-key; rear plate with its fan, LED board, front plate, strap. Same sweeps, tools and tolerances as assembly_v17.py.
Independent stages, each in its own process. Run: python cad/assembly_evening.py OUT.txt"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assembly_v17 as A
import tower17 as t
from build123d import Vector, Pos, Cylinder, Solid, Plane
UP = A.UP
MODULE = ("cell_", "g10_spacers", "module_endplates", "tnuts", "rods", "rodnuts", "g10_floor", "mylar_", "rail_", "so_deck1", "so_rail_studs", "bus_A", "bus_B", "bus_C",
          "screws_term", "screws_tap", "flex_ccs", "bus_pack_pos", "bus_pack_neg", "bolt_nodeA", "bolt_5191", "panel_standoffs")
SHELL0 = ("body_half", "side_pads", "pem_body_lid", "pem_bond_clinch", "pe_nut_BF", "pe_nut_BR", "pe_nut_AR", "pe_ring_BF", "pe_ring_BR", "pe_ring_AR", "w_pe_brl_BF", "w_pe_brl_BR", "w_pe_brl_AR")
D1 = ("deck1", "charger_npb360", "term_chg", "screws_chg", "chg_brackets", "chg_pads", "bay_standoffs", "screws_bay_bot", "posts_d2", "screws_d2_bot", "w_p1a", "plug_c13", "w_a1_ac_rib")
BAY = ("g10_bay", "shunt_", "sb175", "hw_sb", "contactor", "hw_ct", "nut_ct", "bus_mod", "bs2151_strap", "bs2151_body", "bs2151_stud", "bolt_2151", "nut_2151_m10", "bolt_nodeB", "bolt_foot", "screws_bay_top")
F2151 = ("bs2151_fuse",)
D2 = ("deck2", "inverter_nts400p", "spacers_inv", "screws_inv", "bms_", "screws_bms", "screws_d2_top", "plug_pp45", "plug_cn", "plug_j7", "w_h3_cn301", "tie_w_h3_cn301", "fan_8015", "w_h6")
RELAY = ("relay_", "screws_relay", "plug_relay_")
LEADS = ("w_p4b", "lug_neg_inv", "washer_nodeC", "screw_nodeC", "w_p1b", "w_p2", "lug_pos_chg", "lug_neg_chg", "nut_2151_chg", "w_p3", "w_p4", "lug_pos_inv", "ring_pos_load", "w_ring_load", "nut_2151_inv", "nut_nodeB",
         "w_h1", "w_h2_load", "w_h3", "w_h5", "plug_j4", "plug_j6", "tie_shelf", "tie_w_h1", "tie_w_h3", "tie_acsense")
UNIT = D1 + BAY + F2151 + D2 + RELAY + LEADS
# plugged or fitted after the unit has landed on the module
AFTER = [("A3 GND ring and node-A nut", ("ring_neg_gnd", "w_ring_gnd", "nut_nodeA")), ("A4 G10 key", ("g10_key",)), ("A5 5191 with its fuse, M10 nut", ("bs5191_", "nut_5191")),
         ("E12 chassis ring on the board", ("screws_h201", "ring_chassis_bms", "w_ring_chassis_bms"))]
IN_SHELL = ("bs5191_", "nut_5191", "g10_key", "ring_neg_gnd", "w_ring_gnd", "nut_nodeA", "plug_j2", "plug_j3", "plug_j4", "plug_j5", "plug_j6", "w_h2_gnd", "screws_deck1")
LAST = [("C1 rear plate slides on along +x", ("plate_rear", "flex_strip", "screws_rear", "pe_nut_RA", "pe_nut_RB", "pe_ring_RA", "pe_ring_RB", "w_pe_brl_RA", "w_pe_brl_RB"), Vector(-1, 0, 0), 40.0),
        ("C2 LED board and diffuser", ("ledboard", "panel_spacers", "diffuser", "screws_panelmount"), UP, 360.0),
        ("C3 front plate slides on", ("plate_front", "screws_front", "pe_nut_F", "pe_ring_F", "w_pe_brl_F"), Vector(1, 0, 0), 40.0),
        ("C3b signal plugs J2, J3, J5, LED", ("plug_j2", "plug_j3", "plug_j5", "plug_led", "w_h2_gnd", "w_h4_led"), UP, 80.0),
        ("C4 Z-strap, B+ ring, two nuts", ("strap_main", "nut_strap_top", "nut_foot", "hw_foot_disc", "ring_pos_bplus", "w_ring_bplus", "w_h2_bplus", "tie_post_bplus"), UP, 150.0)]
sel = lambda P, pre: {k: v for k, v in P.items() if k.startswith(pre)}
SIDE_OK = 22.0        # mm: room a low right-angle driver or L-key needs over a deck-1 screw head ⚠️ set by the named tool

def step(name, mv, placed, d, H, L, plate=False, extra=()):
    """One insertion, judged like assembly_v17.main: rigid parts swept, bench-mated plugs and plate riders go with their carrier, others make their mating stroke."""
    mov = {k: v for k, v in mv.items() if not k.startswith(A.NOSWEEP) or k.startswith(A.SWEEP_RIGID) or (plate and k.startswith(A.RIDERS))}
    ride = {k: v for k, v in mov.items() if plate or not k.startswith(tuple(A.MATE)) or k.startswith(extra or ("\0",))}
    h = A.hits(ride, placed, d, H, A.ALLOW)
    for k, v in mov.items():
        if k in ride: continue
        md, ml = next(A.MATE[n] for n in A.MATE if k.startswith(n))
        h += A.hits({k: v}, placed, md, ml, A.ALLOW) + A.hits({k: v.moved(Pos(md.X * ml, md.Y * ml, md.Z * ml))}, placed, UP, H, A.ALLOW)
    soft = [x for x in h if x[1].startswith(("w_", "flex_ccs", "tie_"))]; h = [x for x in h if x not in soft]
    L.append(f"[{name}] {len(mv)} parts, {len(ride)} swept {H:.0f} mm: " + ("CLEAR" if not h else f"{len(h)} HIT(S)"))
    L += [f"    hit: {a} through {b} ({v} mm3)" for a, b, v in h]
    if soft: L.append("    leads to hold aside (final routes crossed): " + ", ".join(f"{b} by {a} ({v})" for a, b, v in soft))
    if abs(d.Z) > .9:
        g = A.sleeve_gaps(ride, placed, d, H)
        if g: L.append(f"    least gap past an earth-ring sleeve {g[0][2]:.2f} mm ({g[0][0]} past {g[0][1]})" + ("" if g[0][2] >= A.SLEEVE_GAP else "  FAIL")); h += [x for x in g if x[2] < A.SLEEVE_GAP]
    return not h

def tools(names, P, placed, L):
    ok = True
    for k in names:
        bb = P[k].bounding_box(); cx, cy = (bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2
        if k in A.SOCKETS:
            od = A.SOCKETS[k]; z0 = max(bb.min.Z + .5, bb.max.Z - 5.0); c = Pos(cx, cy, z0 + 60) * (Cylinder(od / 2, 120.0) - Cylinder(od / 2 - 2, 120.0)); r = A.tool_check(c, placed, (k, "bolt_", "bs5191_stud", "bs2151_stud"))
            hard = [x for x in r if not x[0].startswith("w_")]; ok &= not hard
            L.append(f"    socket {od} on {k}: " + ("clear" if not hard else "BLOCKED by " + ", ".join(f"{a} ({v})" for a, v in hard)) + ("; hold aside " + ", ".join(a for a, _ in r if a.startswith("w_")) if len(r) > len(hard) else ""))
        else:
            for s in P[k].solids():
                b = s.bounding_box(); x, y = (b.min.X + b.max.X) / 2, (b.min.Y + b.max.Y) / 2; dia = b.max.X - b.min.X + 1
                r = A.tool_check(Pos(x, y, b.max.Z + 75.05) * Cylinder(dia / 2, 150.0), placed, (k,))
                L.append(f"    {k} at ({x:.0f}, {y:.0f}): straight driver from above " + ("clear" if not r else "blocked by " + ", ".join(f"{a}" for a, _ in r)))
                if r:       # room over the head for a right-angle tool: raise a disc until something stops it
                    room = 0.0
                    for z in range(1, 61):
                        if A.tool_check(Pos(x, y, b.max.Z + z / 2) * Cylinder(dia / 2, max(z, .1)), {a: q for a, q in placed.items() if not a.startswith("w_")}, (k,)): break
                        room = float(z)
                    L.append(f"        free height over the head {room:.0f} mm (needs {SIDE_OK:.0f})" + ("" if room >= SIDE_OK else "  FAIL")); ok &= room >= SIDE_OK
                    side = []
                    for nm, dv in (("+y", Vector(0, 1, 0)), ("-y", Vector(0, -1, 0)), ("+x", Vector(1, 0, 0)), ("-x", Vector(-1, 0, 0))):
                        c = Solid.make_cylinder(5.0, 90.0, Plane(origin=Vector(x, y, b.max.Z + 6.0) + dv * 1.0, z_dir=dv))
                        if not A.tool_check(c, {a: q for a, q in placed.items() if not a.startswith("w_")}, (k,)): side.append(nm)
                    L.append("        side lanes 90 mm long, 10 mm wide, free: " + (", ".join(side) or "NONE  FAIL")); ok &= bool(side)
    return ok

def stage_unit(P, L):
    """The unit is built on the bench without the module, in the order of today's steps 2, 5, 6, 9, 9a, 12 to 14."""
    placed, ok = sel(P, D1), True
    for n, pre in (("U1 bay onto its standoffs on deck 1", BAY), ("U2 2151 fuses", F2151), ("U3 deck 2 with inverter and board", D2), ("U4 charger relay", RELAY), ("U5 leads", LEADS)):
        mv = {k: v for k, v in sel(P, pre).items() if k not in placed}
        ok &= step(n, mv, placed, UP, 360.0 if n[1] != "2" else 150.0, L, extra=A.BENCH_MATED + ("plug_j7", "plug_relay")); placed.update(mv)
        ok &= tools([k for k in ("screws_bay_top", "screws_d2_top", "nut_2151_chg", "nut_2151_inv") if k in mv], P, placed, L)
        if n[:2] == "U3": ok &= tools(["nut_nodeB"], P, placed, L)      # tightened before the leads are laid over it (24 Dec)
    return ok

BARS = ("bus_", "bolt_nodeA", "bolt_5191", "screws_term", "screws_tap", "flex_ccs", "mylar_cap")
STACK = tuple(x for x in MODULE if x not in ("bus_A", "bus_B", "bus_C", "screws_term", "screws_tap", "flex_ccs", "bus_pack_pos", "bus_pack_neg", "bolt_nodeA", "bolt_5191"))      # the sheet on the cell tops goes in with them, under the bars
DX = A.PARK_DX       # the fan rides on deck 2 (its plug is under the board) and is screwed to the rear plate at the end
def shell(P):
    """The shell on its blocks, both plates parked."""
    return {**sel(P, SHELL0), **A.fixtures(P)}
def unit_of(P): return sel(P, UNIT)

def stage_stack(P, L):
    pl = shell(P); mv = sel(P, STACK); ok = step("1 clamped cells, no bars, into the shell", mv, pl, UP, 360.0, L)
    for s_ in P["screws_hold"].solids() if "screws_hold" in P else []:
        b = s_.bounding_box(); r = A.tool_check(Pos((b.min.X + b.max.X) / 2, (b.min.Y + b.max.Y) / 2, b.min.Z - 10.5) * Cylinder(3.0, 21.0), {k: v for k, v in pl.items() if k.startswith("fix_")}, ())
        ok &= not r; L.append("    hold-down key from below: " + ("clear" if not r else "BLOCKED"))
    pc = A.hits({"cells_off": P["module_endplates"].moved(Pos(0, 4, 0))}, pl, UP, 360.0, A.ALLOW); ok &= bool(pc)
    L.append("    positive control: stack lowered 4 mm to the side -> " + ("rejected (expected)" if pc else "accepted: CHECK BROKEN, FAIL")); return ok

def nut_tool(x, y, z):
    pl = lambda d: Plane(origin=(x, y, z + d), z_dir=(0, 0, 1))
    return Solid.make_cylinder(8.5, 60.0, pl(0.2)) + Solid.make_cylinder(13.0, 70.0, pl(60.2)) + Solid.make_cylinder(27.5, 125.0, pl(130.2))      # socket and extension Ø17, driver nose Ø26, handle and hand Ø55

def stage_bars(P, L):
    pl = {**shell(P), **sel(P, STACK)}; ok = True
    for n, pre in (("2a - bar", ("bus_pack_neg", "bolt_nodeA")), ("2b + bar", ("bus_pack_pos", "bolt_5191")), ("2c series bar", ("bus_A",)), ("2d series bar", ("bus_C",)), ("2e series bar B, last", ("bus_B",))):
        mv = sel(P, pre); ok &= step(n + " down between the walls", mv, pl, UP, 200.0, L); pl.update(mv)
    bad = []
    for s_ in P["screws_term"].solids():
        b = s_.bounding_box(); x, y = (b.min.X + b.max.X) / 2, (b.min.Y + b.max.Y) / 2; w = b.max.X - b.min.X
        r = A.tool_check(nut_tool(x, y, b.max.Z if w > 8 else b.max.Z), pl, ("screws_term",))
        if r: bad.append(f"({x:.0f}, {y:.0f}) by " + ", ".join(f"{a} {v}" for a, v in r))
    ok &= not bad; L.append(f"    torque driver upright on {len(P['screws_term'].solids())} terminal solids, both plates parked: " + ("clear" if not bad else "BLOCKED at " + "; ".join(bad))); return ok

def key_arcs(P, pl, L):
    """2.5 mm L-key, standing leg 18, lying leg 36 mm: free swing over each deck-1 screw, every 10 degrees. A hexagon needs 60."""
    import math; ok = True; hard = {k: v for k, v in pl.items() if not k.startswith(("w_", "tie_", "flex_ccs", "screws_deck1"))}
    for s_ in P["screws_deck1"].solids():
        b = s_.bounding_box(); x, y, z = (b.min.X + b.max.X) / 2, (b.min.Y + b.max.Y) / 2, b.max.Z
        up = A.tool_check(Solid.make_cylinder(1.8, 17.0, Plane(origin=(x, y, z), z_dir=(0, 0, 1))), hard, ()); free = []
        for a in range(0, 360, 10):
            d = Vector(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
            free.append(not A.tool_check(Solid.make_cylinder(1.8, 36.0, Plane(origin=(x, y, z + 17.0), z_dir=d)), hard, ()))
        best = run = 0
        for f in free + free:
            run = run + 1 if f else 0; best = max(best, run)
        arc = min(360, max(0, best - 1) * 10); good = not up and arc >= 70; ok &= good
        L.append(f"    L-key on the deck-1 screw at ({x:.0f}, {y:.0f}): swings {arc} deg free" + ("" if good else "  FAIL" + (": standing leg blocked by " + ", ".join(a for a, _ in up) if up else ""))); 
    return ok

def stage_drop(P, L):
    pl = {**shell(P), **sel(P, MODULE)}; un = {k: v for k, v in unit_of(P).items() if k not in pl}; ok = step("3 wired unit down onto the cells, inside the shell", un, pl, UP, 300.0, L, extra=("plug_",))
    pl.update(un); pl.update(sel(P, ("screws_deck1",))); return key_arcs(P, pl, L) and ok

def off(dx, dy):
    def f(P, L):
        pl = {**shell(P), **sel(P, MODULE)}; un = {k: v.moved(Pos(dx, dy, 45.0)) for k, v in unit_of(P).items() if k not in pl and not k.startswith(A.NOSWEEP)}
        h = [x for x in A.hits(un, pl, UP, 255.0, A.ALLOW) if not x[1].startswith(("w_", "flex_ccs", "tie_"))]
        L.append(f"[3 room for the hands: unit {dx:+.1f} / {dy:+.1f} mm off, down to 45 mm above its seat] " + ("CLEAR" if not h else "touches " + ", ".join(sorted({f"{b} (by {a})" for a, b, _ in h})[:6]))); return True      # a number, not a verdict
    f.__name__ = f"off_{dx:g}_{dy:g}"; return f

def stage_close(P, L):
    pl = {**shell(P), **sel(P, MODULE)}; pl.update({k: v for k, v in unit_of(P).items() if k not in pl}); pl.update(sel(P, ("screws_deck1",))); ok = True
    for n, pre in AFTER:
        mv = {k: v for k, v in sel(P, pre).items() if k not in pl}; ok &= step("4 " + n, mv, pl, UP, 200.0, L); pl.update(mv)
        ok &= tools([k for k in ("nut_nodeA", "nut_5191_m10") if k in mv], P, pl, L)
    for n, pre, d, H in LAST:
        k_ = {"C1": "R", "C3": "F"}.get(n[:2])
        if k_ == "R":
            pre = pre + ("screws_fan",)
        if k_:
            for q in [q for q in pl if q.startswith((f"fix_spacer_{k_}", f"fix_washer_{k_}", f"fix_screw_{k_}")) or (q.startswith("parked_") and q[7:].startswith(A.PARK_GROUP[k_]))]: pl.pop(q)
        mv = {k: v for k, v in sel(P, pre).items() if k not in pl}; ok &= step("5 " + n, mv, pl, d, H, L, plate=bool(k_)); pl.update(mv)
        ok &= tools([k for k in ("nut_strap_top", "nut_foot") if k in mv], P, pl, L)
    left = [k for k in P if k not in pl]; L.append("not in this run (lid, its leads, earth leads, ties, feet, chassis lead, button): " + ", ".join(left)); return ok

STAGES = [stage_unit, stage_stack, stage_bars, stage_drop, stage_close, off(1.5, 0), off(-1.5, 0), off(0, 1.5), off(0, -1.5)]
if __name__ == "__main__":
    out = sys.argv[1]; t0 = time.time(); P = t.build(); print(f"built {len(P)} parts in {time.time() - t0:.0f} s", flush=True); pids = []
    todo = list(STAGES); bad = 0
    from par17 import _serial_occ
    while todo or pids:
        if len(pids) >= int(os.environ.get("STAGE_JOBS", "4")) or not todo:
            q, st = os.wait(); pids.remove(q); bad += st != 0; continue
        fn = todo.pop(0)
        pid = os.fork()
        if pid == 0:
            L = []; t1 = time.time(); _serial_occ()      # OCC's threads don't survive a fork: without this the child waits for ever (24 Dec)
            try: ok = fn(P, L)
            except Exception as e:
                import traceback; L.append("FAIL: crashed: " + traceback.format_exc()[-900:]); ok = False
            if A.SWEEP_ERR: L.append(f"geometry engine raised {len(A.SWEEP_ERR)}: FAIL " + "; ".join(sorted(set(A.SWEEP_ERR))[:6])); ok = False
            open(f"{out}.{fn.__name__}", "w").write(f"=== {fn.__name__}: {'PASS' if ok else 'FAIL'} ({time.time() - t1:.0f} s)\n" + "\n".join(L) + "\n"); os._exit(0 if ok else 1)
        pids.append(pid)
    txt = "".join(open(f"{out}.{n}").read() for n in (f.__name__ for f in STAGES)) + f"OVERALL: {'PASS' if not bad else 'FAIL'} ({time.time() - t0:.0f} s)\n"
    open(out, "w").write(txt); print(txt)
