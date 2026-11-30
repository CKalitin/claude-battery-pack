"""How easy is each connector to plug, lid off? Rays from the STLs (cad/out_tower17/stl): (1) straight-up view/hand access: share of vertical rays over the
plug footprint grown 10 mm on each side that reach z 400 unblocked; (2) free pull distance along the mating axis (mm before anything else, max 60);
(3) thumb/finger room beside the latch: nearest other part to the plug's two long sides (mm). Leads (w_) and ties count as soft: ignored."""
import glob, os, sys, json
import numpy as np, pyvista as pv, vtk
HERE = os.path.dirname(os.path.abspath(__file__)); STL = os.path.join(HERE, "out_tower17", "stl")
SOFT = ("w_", "tie_", "lid", "screws_lid", "pem_lid", "panel_")
PULL = {"j2": (0, -1, 0), "jg": (0, -1, 0), "j3": (0, -1, 0), "j4": (0, -1, 0), "j5": (0, -1, 0), "j6": (0, 1, 0), "j7": (0, 1, 0), "j8": (-1, 0, 0), "j9": (0, 1, 0),
        "led": (0, 0, 1), "relay": (0, 0, 1), "cn100": (-1, 0, 0), "cn301": (-1, 0, 0), "cn500": (1, 0, 0), "pp45": (-1, 0, 0), "c13": (-1, 0, 0), "shunt": (0, 0, 1)}
def load():
    M = {}
    for f in sorted(glob.glob(os.path.join(STL, "*.stl"))):
        n = os.path.basename(f)[:-4]
        if n.startswith(SOFT) or os.path.getsize(f) < 200: continue
        m = pv.read(f); bb = m.bounds
        if bb[5] > 225: M[n] = m
    return M
def bd(m):
    b = m.bounds; return np.array([[b[0], b[2], b[4]], [b[1], b[3], b[5]]])
class Rays:
    def __init__(self, ms):
        ap = vtk.vtkAppendPolyData()
        for m in ms: ap.AddInputData(m.extract_surface())
        ap.Update(); self.loc = vtk.vtkStaticCellLocator(); self.loc.SetDataSet(ap.GetOutput()); self.loc.BuildLocator()
    def hit(self, o, d, L=600.0):
        o = np.array(o, float); e = o + np.array(d, float) * L; t, x, pc, sid = vtk.mutable(0.0), [0, 0, 0], [0, 0, 0], vtk.mutable(0)
        return t.get() * L if self.loc.IntersectWithLine(o, e, 1e-4, t, x, pc, sid) else None
def main():
    M = load(); names = [n for n in M if n.startswith("plug_")]
    allm = {n: m for n, m in M.items()}
    rows = []
    for n in names:
        b = bd(M[n]); key = next((k for k in PULL if k in n), None); d = np.array(PULL.get(key, (0, 0, 1)), float)
        others = [m for k, m in allm.items() if k != n and not (k.startswith("bms_hdr") and k.endswith(n.split("_")[-1])) and not k.startswith(("screws_bms",))]
        inter = Rays(others)
        g = 10.0; xs = np.linspace(b[0][0] - g, b[1][0] + g, 9); ys = np.linspace(b[0][1] - g, b[1][1] + g, 9)
        up = np.mean([inter.hit((x, y, b[1][2] + 0.3), (0, 0, 1), 150) is None for x in xs for y in ys])
        c = b.mean(axis=0); ax = int(np.abs(d).argmax()); face = c.copy(); face[ax] = b[1][ax] if d[ax] > 0 else b[0][ax]
        oa = [k for k in range(3) if k != ax]; free = 60.0
        for a in (-0.4, 0, 0.4):
            for e in (-0.4, 0, 0.4):
                q = face.copy(); q[oa[0]] += a * (b[1] - b[0])[oa[0]]; q[oa[1]] += e * (b[1] - b[0])[oa[1]]; h_ = inter.hit(q + d * 0.3, d, 60)
                if h_ is not None: free = min(free, h_)
        s2 = oa[0] if oa[0] != 2 else oa[1]
        side = 60.0
        for sgn in (-1, 1):
            v = np.zeros(3); v[s2] = sgn
            for dz in (-0.3, 0.3):
                q = c.copy(); q[s2] = b[1][s2] if sgn > 0 else b[0][s2]; q[2] += dz * (b[1] - b[0])[2]; h_ = inter.hit(q + v * 0.3, v, 60)
                if h_ is not None: side = min(side, h_)
        rows.append((n, up, free, side, c.round(0).tolist()))
    rows.sort(key=lambda r: (r[1], r[2]))
    print(f"{'plug':22s} {'seen from above':>15s} {'pull free mm':>13s} {'side room mm':>13s}  at")
    for n, u, f, s, c in rows:
        print(f"{n:22s} {u*100:14.0f}% {f:13.1f} {s:13.1f}  {c}{'   <-- hard' if u < 0.5 or f < 20 or s < 5 else ''}")
main()
