"""v17 (option D) build + pairwise interference check + STEP / STL export (cad/out_tower17/, gitignored; the STEP is
also written to versions/v17-option-d/). Every ALLOW entry is justified; anything else that overlaps is a failure.
Run: ~/.venvs/cad/bin/python cad/run_tower17.py [--fast]   (--fast: check only, no export)"""
import itertools, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tower17 as t
from build123d import Compound, export_step, export_stl

# (prefix A, prefix B, why the two solids are allowed to overlap)
ALLOW = [
    ("screws_term", "cell_", "M4 into the cell pole thread"),
    ("screws_tap", "flex_ccs", "24 Dec: the flex is drawn unstretched on its 36.7 mm pattern; with 36.35 mm cells T2/T4 stretch 0.70 mm and T1/T5 1.05 mm onto the taps (pcb: accepted down to 290.7 mm for 8 bare cells, MB-52)"),
    ("flex_ccs", "bms_hdr_j1", "flex tail seated in the J1 FPC connector"),
    ("bs2151_", "bs2151_", "purchased block: its own internal parts"),
    ("bs5191_", "bs5191_", "purchased block: its own internal parts"),
    ("w_h3_coil", "contactor", "flying leads leave the contactor's notch"),
    ("w_h7_coax", "ant_bulkhead", "one bought pigtail: the coax ends in its own crimp ferrule"),
    ("w_h5_acsense", "w_p1a", "piggyback shares pin 30 with the charger + lead"),
    ("w_p2", "w_h1_shunt", "22 Dec: insulated leads touching (1.7 mm; 12 V pack, both insulated): the 8-wire H1 just leaves its fixed solder pads where C12 passes; they lie against each other, no clamp"),
    ("w_a1_ac_in", "panel_inlet", "A1 leads end in their solder joints behind the inlet"),
    ("w_a2", "w_a2", "C16's L / N / FG leave the A2 bundle together under the outlet (one cable splitting at the lug tie, MB-47)"),
    ("w_a2_", "panel_outlet_hs", "C16 L / N soldered along their outlet lugs, inside the lugs' heat-shrink (MB-47)"),
    ("w_a1_ac_in", "w_a1_pe", "A1's own PE conductor leaving the A1 bundle by the inlet (MB-47)"),
]

def allowed(a, b):
    return any((a.startswith(p) and b.startswith(q)) or (b.startswith(p) and a.startswith(q)) for p, q, _ in ALLOW)

def overlap(ba, bb):
    return not (ba.min.X >= bb.max.X or bb.min.X >= ba.max.X or ba.min.Y >= bb.max.Y or bb.min.Y >= ba.max.Y
                or ba.min.Z >= bb.max.Z or bb.min.Z >= ba.max.Z)

def wire_meshes(parts, names):
    import numpy as np, vtk
    from vtk.util.numpy_support import numpy_to_vtk
    out = {}
    for n in names:
        v, f = parts[n].tessellate(0.05, 0.2)
        pd = vtk.vtkPolyData(); P = vtk.vtkPoints(); P.SetData(numpy_to_vtk(np.array([[a.X, a.Y, a.Z] for a in v], float), deep=True)); C = vtk.vtkCellArray()
        for tri in f:
            C.InsertNextCell(3); [C.InsertCellPoint(i) for i in tri]
        pd.SetPoints(P); pd.SetPolys(C); cl = vtk.vtkCleanPolyData(); cl.SetInputData(pd); cl.Update(); d = vtk.vtkImplicitPolyDataDistance(); d.SetInput(cl.GetOutput()); out[n] = d
    return out

def wire_hits(parts, bbs):
    """Routed spline wires: centre line (0.75 mm steps) against every part's surface (signed distance) and every other wire."""
    import numpy as np, harness17 as h
    L = {}
    for n, w in h.PATHS.items():
        p = np.array(w["pts"]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; tt = np.linspace(0, s[-1], int(s[-1] / 0.75) + 2)
        L[n] = (np.stack([np.interp(tt, s, p[:, i]) for i in range(3)], 1), w["r"])
    res = []
    for a, b in itertools.combinations(L, 2):
        d = np.sqrt(((L[a][0][:, None] - L[b][0][None]) ** 2).sum(2)).min() - L[a][1] - L[b][1]
        if d < -0.15: res.append((a, b, round(float(-d), 2)))
    others = [n for n in parts if n not in L and bbs[n].max.Z > 225]
    M = wire_meshes(parts, others)
    from par17 import pmap                                  # wires are independent (24 Dec); the signed-distance functions are per part and stay in memory
    def one(nqr):
        n, (q, r) = nqr; res = []
        for m in others:
            q_ = q[max(1, int((r + 0.5) / 0.75) + 1): -max(1, int((r + 0.5) / 0.75) + 1)]       # flat ends: skip the last r of the centre line
            b = bbs[m]; k = ((q_ > np.array([b.min.X, b.min.Y, b.min.Z]) - r) & (q_ < np.array([b.max.X, b.max.Y, b.max.Z]) + r)).all(1)
            if k.any():
                d = min(M[m].EvaluateFunction(*x) for x in q_[k]) - r
                if d < -0.15: res.append((n, m, round(-d, 2)))
        return res
    return res + [x for h_ in pmap(one, list(L.items())) for x in h_]

_SOL = {}
def _pair_volume(ab):
    """Shared volume of two parts, solid by solid: compounds of many solids are slow and unreliable."""
    v = 0.0
    bbb = [bb for _, bb in _SOL[ab[1]]]
    for sa, ba in _SOL[ab[0]]:
        for (sb, _), bb in zip(_SOL[ab[1]], bbb):
            if not overlap(ba, bb):
                continue
            try:
                x = sa & sb
                v += x.volume if x is not None else 0.0
            except Exception:
                v += 1e9
    return v

def interferences(parts):
    bbs = {k: v.bounding_box() for k, v in parts.items()}
    _SOL.clear(); _SOL.update({k: [(s, s.bounding_box()) for s in v.solids()] for k, v in parts.items()})
    # the pairs are independent: IFC_JOBS separate processes each build the model and take every n-th pair (24 Dec). Forked workers hung on OCC's inherited locks.
    import json, subprocess, harness17 as _h
    pairs = [(a, b) for a, b in itertools.combinations(parts, 2) if a not in _h.PATHS and b not in _h.PATHS and overlap(bbs[a], bbs[b])]
    if "--pairs" in sys.argv:                           # child: its share, one JSON line
        i, n = map(int, sys.argv[sys.argv.index("--pairs") + 1].split("/"))
        print("PAIRS " + json.dumps([[a, b, _pair_volume((a, b))] for a, b in pairs[i::n]]), flush=True); sys.exit(0)
    n = max(1, int(os.environ.get("IFC_JOBS", "3")))
    kids = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "--pairs", f"{i}/{n}"], stdout=subprocess.PIPE, text=True) for i in range(1, n)]
    got = {(a, b): _pair_volume((a, b)) for a, b in pairs[0::n]}
    for k in kids:
        out = k.communicate(timeout=900)[0]; line = [l for l in out.splitlines() if l.startswith("PAIRS ")]
        if k.returncode or not line: raise SystemExit(f"FAIL: interference worker exit {k.returncode}, no result")
        got.update({(a, b): v for a, b, v in json.loads(line[0][6:])})
    missing = [q for q in pairs if q not in got]
    if missing: raise SystemExit(f"FAIL: {len(missing)} pairs not checked, first {missing[0]}")
    vols = [got[q] for q in pairs]
    print(f"{len(pairs)} close pairs checked in {n} processes", flush=True)
    bad, used = [], set()
    hits = {(a, b): v for a, b, v in wire_hits(parts, bbs)}
    for (a, b), v in hits.items():
        if allowed(a, b):
            for p, q, _ in ALLOW:
                if (a.startswith(p) and b.startswith(q)) or (b.startswith(p) and a.startswith(q)):
                    used.add((p, q)); break
        else:
            bad.append((a, b, f'{v} mm deep'))
    for (a, b), v in zip(pairs, vols):
        if v > 0.5:
            if allowed(a, b):
                for p, q, _ in ALLOW:
                    if (a.startswith(p) and b.startswith(q)) or (b.startswith(p) and a.startswith(q)):
                        used.add((p, q)); break
            else:
                bad.append((a, b, round(v, 1)))
    return bad, used

if __name__ == "__main__":
    t0 = time.time()
    parts = t.build()
    print(f"built {len(parts)} parts in {time.time() - t0:.0f} s", flush=True)
    if "--export" in sys.argv:                          # STL only (renders, wire_router)
        bad, used = [], set()
    else:
        bad, used = interferences(parts)
    print(f"interferences ({len(bad)}):" if bad else "interferences: none")
    for x in bad:
        print("   ", x)
    unused = [(p, q) for p, q, _ in ALLOW if (p, q) not in used]
    print(f"allow entries used {len(used)} of {len(ALLOW)}; unused: {unused}")
    print(f"check done at {time.time() - t0:.0f} s", flush=True)
    if "--fast" in sys.argv:
        sys.exit()
    OUT = os.path.join(HERE, "out_tower17" + (("_" + t.VARIANT) if t.VARIANT else "")); stl = os.path.join(OUT, "stl")
    os.makedirs(stl, exist_ok=True)
    for f in os.listdir(stl):
        os.remove(os.path.join(stl, f))
    for n, s in parts.items():
        s.label = n
        w_ = n.startswith("w_")                       # spline pipes: coarse STL (the Blender renderer draws wires from the paths)
        export_stl(s, os.path.join(stl, f"{n}.stl"), tolerance=0.2 if w_ else 0.05, angular_tolerance=0.6 if w_ else 0.15)
    ver = os.path.join(HERE, "..", "versions", "v17-option-d"); os.makedirs(ver, exist_ok=True)
    if not t.VARIANT:
      export_step(Compound(label="claude_battery_pack_v17_assembly", children=list(parts.values())),
                os.path.join(ver, "claude_battery_pack_v17_assembly.step"))
    bb = Compound(children=[v for v in parts.values()]).bounding_box()
    print("overall", [round(v, 1) for v in (bb.size.X, bb.size.Y, bb.size.Z)], f"total {time.time() - t0:.0f} s")
