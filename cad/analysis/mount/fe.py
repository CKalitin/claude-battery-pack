"""Small linear FE helper: build123d solid -> gmsh tet10 -> CalculiX. Units N, mm, MPa, t/mm3."""
import os, sys, subprocess, tempfile, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import gmsh
from build123d import export_step

def mesh(solid, size, order=2, curv=6):
    d = tempfile.mkdtemp(dir=os.environ.get("FE_TMP", os.path.expanduser("~/.cache"))); f = os.path.join(d, "a.step"); export_step(solid, f)
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.occ.importShapes(f); gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", size); gmsh.option.setNumber("Mesh.MeshSizeMin", size * 0.25)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", curv); gmsh.option.setNumber("Mesh.SecondOrderLinear", 1); gmsh.option.setNumber("Mesh.Algorithm3D", 10)
    gmsh.model.mesh.generate(3); gmsh.model.mesh.setOrder(order)
    nt, xyz, _ = gmsh.model.mesh.getNodes(); X = np.zeros((int(nt.max()) + 1, 3)); X[nt.astype(int)] = xyz.reshape(-1, 3)
    et, etag, en = gmsh.model.mesh.getElements(3); T = en[0].reshape(-1, 10).astype(int)
    st, _, sn = gmsh.model.mesh.getElements(2); S = sn[0].reshape(-1, 6).astype(int)
    gmsh.finalize()
    T = T[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]              # gmsh -> ccx ordering
    used = np.unique(T)
    return dict(X=X, T=T, S=S, used=used, dir=d)

def face_load(m, pred, Fvec, weight=None):
    """Spread Fvec over boundary triangles whose mid-nodes all satisfy pred(X)->mask. Quadratic triangle: mid nodes carry it."""
    X, S = m["X"], m["S"]
    ok = pred(X[S]).all(axis=1) if X[S].ndim == 3 else None
    tri = S[ok]
    a = 0.5 * np.linalg.norm(np.cross(X[tri[:, 1]] - X[tri[:, 0]], X[tri[:, 2]] - X[tri[:, 0]]), axis=1)
    if weight is not None: a = a * weight(X[tri[:, :3]].mean(axis=1))
    F = {}
    for t_, ai in zip(tri, a / a.sum()):
        for n in t_[3:]: F[n] = F.get(n, 0.0) + ai / 3
    return {n: np.array(Fvec) * w for n, w in F.items()}, a.sum()

def nodes(m, pred):
    u = m["used"]; return u[pred(m["X"][u])]

def solve(m, E, nu, rho, fix, loads=None, body=None, modes=0, springs=(), masses=()):
    """fix: list of (nodes, dofs). loads: list of dicts node->vec. body: accel vec [mm/s2]. springs: (nodes, dof, k_total). masses: (nodes, mass_t)."""
    X, T = m["X"], m["T"]; L = ["*NODE"]
    L += [f"{n},{X[n,0]:.6g},{X[n,1]:.6g},{X[n,2]:.6g}" for n in m["used"]]
    L += ["*ELEMENT,TYPE=C3D10,ELSET=E"]
    for i, t_ in enumerate(T):
        L.append(f"{i+1}," + ",".join(map(str, t_)))
    ne = len(T) + 1
    L += ["*MATERIAL,NAME=M", "*ELASTIC", f"{E},{nu}", "*DENSITY", f"{rho}", "*SOLID SECTION,ELSET=E,MATERIAL=M"]
    for k, (ns, dof, kt) in enumerate(springs):
        L += [f"*ELEMENT,TYPE=SPRING1,ELSET=SP{k}"]
        for n in ns: L.append(f"{ne},{n}"); ne += 1
        L += [f"*SPRING,ELSET=SP{k}", f"{dof}", f"{kt/len(ns):.8e}"]
    for k, (ns, mt) in enumerate(masses):
        L += [f"*ELEMENT,TYPE=MASS,ELSET=MS{k}"]
        for n in ns: L.append(f"{ne},{n}"); ne += 1
        L += [f"*MASS,ELSET=MS{k}", f"{mt/len(ns):.8e}"]
    L += ["*BOUNDARY"]
    for ns, dofs in fix:
        for n in ns:
            for d in dofs: L.append(f"{n},{d},{d}")
    if modes:
        L += ["*STEP", "*FREQUENCY", f"{modes}", "*END STEP"]
    else:
        L += ["*STEP", "*STATIC"]
        if loads:
            tot = {}
            for ld in loads:
                for n, v in ld.items(): tot[n] = tot.get(n, np.zeros(3)) + v
            L += ["*CLOAD"] + [f"{n},{i+1},{v[i]:.6g}" for n, v in tot.items() for i in range(3) if abs(v[i]) > 1e-12]
        if body is not None:
            g = np.linalg.norm(body); L += ["*DLOAD", f"E,GRAV,{g:.6g},{body[0]/g:.6g},{body[1]/g:.6g},{body[2]/g:.6g}"]
        L += ["*NODE FILE", "U", "*EL FILE", "S", "*END STEP"]
    f = os.path.join(m["dir"], "j"); open(f + ".inp", "w").write("\n".join(L) + "\n")
    r = subprocess.run(["ccx", "j"], cwd=m["dir"], capture_output=True, text=True, env={**os.environ, "OMP_NUM_THREADS": "1"})
    if modes:
        out = []
        for ln in open(f + ".dat"):
            p = ln.split()
            if len(p) == 5 and p[0].isdigit():
                try: out.append(float(p[3]))
                except ValueError: pass
        if not out: raise RuntimeError(r.stdout[-800:])
        return out
    U, S = {}, {}; mode = None
    for ln in open(f + ".frd"):
        if ln.startswith(" -4"): mode = ln.split()[1]
        elif ln.startswith(" -3"): mode = None
        elif ln.startswith(" -1") and mode in ("DISP", "STRESS"):
            n = int(ln[3:13]); v = [float(ln[13 + 12 * i:25 + 12 * i]) for i in range((len(ln.rstrip("\n")) - 13) // 12)]
            (U if mode == "DISP" else S)[n] = v
    if not U: raise RuntimeError(r.stdout[-800:])
    u = np.zeros((len(X), 3)); s = np.zeros(len(X))
    for n, v in U.items(): u[n] = v[:3]
    for n, v in S.items():
        a, b, c, d, e, g_ = v[:6]; s[n] = np.sqrt(0.5 * ((a - b) ** 2 + (b - c) ** 2 + (c - a) ** 2) + 3 * (d * d + e * e + g_ * g_))
    return u, s
