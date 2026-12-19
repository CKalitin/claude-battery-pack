"""Label study, step 1: render the two test views once, unlabelled, and save what any label style needs.
Same camera, meshes and anchor rule as render_tower17_plain.shot (visible-surface samples, no x-ray labels).
For each view writes cad/label_study/cache/<view>/: base.png (the plain render, 2x), ids.png (flat-colour pass:
white = background, black = unlabelled geometry, palette colour i = labelled part i) and parts.json (label text,
shot() anchor, visible samples in px).
Run: heavy-run xvfb-run -a ~/.venvs/cad/bin/python cad/label_study/capture.py"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); CAD = os.path.dirname(HERE)
sys.path.insert(0, CAD)
import pyvista as pv
import render_tower17_plain as R

IDCOL = [(230, 25, 75), (60, 180, 75), (255, 225, 25), (0, 130, 200), (245, 130, 48), (145, 30, 180), (70, 240, 240), (240, 50, 230),
         (210, 245, 60), (250, 190, 212), (0, 128, 128), (220, 190, 255), (170, 110, 40), (255, 250, 200), (128, 0, 0), (170, 255, 195),
         (128, 128, 0), (255, 215, 180), (0, 0, 128), (128, 128, 128)]


def cam(p, view, focal, dist, zoom):
    p.camera.position = tuple(focal[i] + view[i] * dist for i in range(3))
    p.camera.focal_point = focal; p.camera.up = (0, 0, 1); p.camera.zoom(zoom)


def shown_meshes(meshes, hide, clip):
    out = {}
    for n, m in meshes.items():
        if any(n.startswith(h) for h in hide):
            continue
        if clip is not None and n.startswith(clip[2]):
            m = m.clip(normal=clip[0], origin=clip[1], invert=True)
            if m.n_points == 0:
                continue
        out[n] = m
    return out


def capture(view_name, meshes, labels, hide=(), view=(1.0, -1.15, 0.62), focal=(-10, 0, 165), dist=750, zoom=1.0, clip=None,
            edges=True, size=(1920, 1440)):
    od = os.path.join(HERE, "cache", view_name); os.makedirs(od, exist_ok=True)
    shown = shown_meshes(meshes, hide, clip)
    # which labelled key owns each mesh (same matching as shot(): first LABELS entry whose key starts the name)
    keys = [(k, t) for k, t in R.LABELS if any(k.startswith(l) for l in labels) and any(n.startswith(k) for n in shown)]
    owner = {}
    for n in shown:
        for i, (k, _) in enumerate(keys):
            if n.startswith(k):
                owner[n] = i; break
    # pass 1: the plain render, exactly as shot() draws it
    p = pv.Plotter(off_screen=True, window_size=size)
    p.set_background("#141416", top="#3A3A40"); p.enable_anti_aliasing("ssaa")
    for n, m in shown.items():
        col, spec, op = R.mat(n)
        p.add_mesh(m, color=col, opacity=op, smooth_shading=True, split_sharp_edges=True, specular=spec, specular_power=40, ambient=0.18, diffuse=0.85)
        if edges and n.startswith(("plate", "body_half", "lid", "deck")):
            p.add_mesh(m.extract_feature_edges(25, boundary_edges=False, non_manifold_edges=False), color="#0A0A0B", line_width=1.0, opacity=0.7)
    cam(p, view, focal, dist, zoom)
    p.show(auto_close=False)
    depth = p.get_image_depth(fill_value=np.inf)
    c0 = np.array(p.camera.position); vdir = np.array(p.camera.focal_point) - c0; vdir /= np.linalg.norm(vdir)
    ren = p.renderer
    parts = []
    for i, (k, text) in enumerate(keys):
        ms = [m for n, m in shown.items() if owner.get(n) == i]
        m = (ms[0] if len(ms) == 1 else ms[0].merge(ms[1:])).triangulate()
        cs = m.compute_cell_sizes(length=False, volume=False); a = cs["Area"]; tri = m.faces.reshape(-1, 4)[:, 1:]
        rng = np.random.default_rng(0); idx = rng.choice(len(tri), size=4000, p=a / a.sum())
        u, v = rng.random(4000), rng.random(4000); fl = u + v > 1; u[fl], v[fl] = 1 - u[fl], 1 - v[fl]
        P = m.points; pts = P[tri[idx, 0]] + u[:, None] * (P[tri[idx, 1]] - P[tri[idx, 0]]) + v[:, None] * (P[tri[idx, 2]] - P[tri[idx, 0]])
        vis = []
        for q in pts:
            ren.SetWorldPoint(*q, 1.0); ren.WorldToDisplay(); x, y, _ = ren.GetDisplayPoint()
            col, row = int(round(x)), int(round(size[1] - 1 - y))
            if 0 <= col < size[0] and 0 <= row < size[1]:
                dz = abs(depth[row, col]); dq = float(np.dot(q - c0, vdir))
                if np.isfinite(dz) and dq <= dz + 2.0:
                    vis.append((2 * x, 2 * (size[1] - y)))
        ok = len(vis) >= 0.08 * len(pts) and len(vis) >= 150
        va = np.array(vis) if vis else np.zeros((0, 2)); anc = None
        if ok:
            c = va.mean(0); anc = va[np.argmin(((va - c) ** 2).sum(1))].tolist()
        parts.append(dict(key=k, text=text, colour=R.mat(next(n for n in shown if owner.get(n) == i))[0], id=list(IDCOL[i]),
                          visible=bool(ok), anchor=anc, samples=va.round(1).tolist()))
        print(view_name, text, "visible" if ok else "NOT visible", len(vis))
    p.screenshot(os.path.join(od, "base.png"), scale=2); p.close()
    # pass 2: flat ID colours, no lighting, no anti-aliasing
    q = pv.Plotter(off_screen=True, window_size=size); q.set_background("white")
    for n, m in shown.items():
        c = IDCOL[owner[n]] if n in owner else (0, 0, 0)
        q.add_mesh(m, color=[x / 255 for x in c], lighting=False, opacity=1.0)
    cam(q, view, focal, dist, zoom); q.show(auto_close=False)
    q.screenshot(os.path.join(od, "ids.png"), scale=2); q.close()
    json.dump(dict(view=view_name, parts=parts), open(os.path.join(od, "parts.json"), "w"))


if __name__ == "__main__":
    which = sys.argv[1:] or ["top", "mount"]
    if "top" in which:
        M = R.load()
        capture("top", M, ("sb175", "contactor", "bs5191_fuse", "bs2151_fuse", "strap_main", "shunt_bar", "inverter", "bms_pcb", "relay_body",
                           "fan_8015", "fuseholder", "ledboard", "w_a1", "w_p3", "w_p1b"),
                hide=R.LIDOFF, view=(0.0, -0.001, 1.0), focal=(3, 0, 270), dist=720, edges=False)
    if "mount" in which:
        import pcb36_option_d as P36
        import tower17 as t
        R.MAT.update({"ant_D_vhb": ("#7A9CC6", 0.2, 1), "ant_D_slotrim": ("#3E4045", 0.35, 1), "ant_D_flex": ("#C9A94A", 0.4, 1),
                      "ant_D_spacer": ("#E8E4D8", 0.2, 1), "ant_D_coax": ("#00B8D4", 0.3, 1), "ant_D_joint": ("#C9A94A", 0.4, 1)})
        R.LABELS[:] = [("ant_D_flex", "Flex antenna AANI-FB-0154-1"), ("ant_D_spacer", "Plastic spacer 8.9 mm (polycarbonate)"),
                       ("ant_D_vhb", "3M VHB tape 1.1 mm"), ("ant_D_coax", "Antenna coax to BMS"), ("ant_D_slotrim", "Antenna slot 59.3 x 4.8"),
                       ("fan_8015", "80 mm fan")]
        M = R.load("stl_D")
        coax, joint, Lc, tie = P36.coax_meshes(); M["ant_D_coax"] = coax; M["ant_D_joint"] = joint; M["tie_ant_D"] = tie
        LO = ("lid", "screws_lid", "pem_body_lid", "pem_lid_panel", "screws_panel", "panel_")
        capture("mount", M, ("ant_D_flex", "ant_D_spacer", "ant_D_vhb", "ant_D_slotrim", "ant_D_coax", "fan_8015"),
                view=(0.55, 0.8, 0.25), clip=((1, 0, 0), (t.XR + 30, 0, 0), ""), focal=(t.XR + 6, 0, 318), dist=95, hide=LO)
