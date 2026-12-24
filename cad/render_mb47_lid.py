"""MB-47 before / after: the lid front corner with the lid see-through (PE splice moved from the front-plate stud onto the lid; C16 soldered on
the outlet lugs, no WAGOs). Depth-buffered pyvista render per panel; numbered balloons drawn on top in matplotlib, each anchor snapped to a
visible pixel of its own part (depth test against a render without the see-through lid; a part with no visible pixel is not labelled and is
reported). Figure drawn at 5.2 in wide (chat / md2pdf width): body text >= 10 pt, key 9 pt.
Run: xvfb-run -a ~/.venvs/cad/bin/python cad/render_mb47_lid.py BEFORE_STL_DIR AFTER_STL_DIR OUT.png"""
import os, sys, glob
import numpy as np
import pyvista as pv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PE, MAINS, BLK, LID, PLATE, LED, TIN, TIE = "#2E9E4F", "#E6E6E6", "#1C1C1E", "#B0121C", "#5A5D63", "#2B7A3D", "#B8BCC2", "#3A3A3E"
STYLE = [  # prefix, colour, opacity (first match wins)
    ("lid_pe_barrel", "#F2C80F", 1), ("lid_pe_ring", TIN, 1), ("pe_ring_F", TIN, 1), ("w_pe_brl_F", TIN, 1), ("pe_nut_F", TIN, 1),
    ("pem_lid_panel", TIN, 1), ("lid_pe_nut", TIN, 1), ("panel_outlet_lug", TIN, 1), ("w_pe_barrel", "#F2C80F", 1),
    ("w_a3", PE, 1), ("w_a1_pe", PE, 1), ("w_pe", PE, 1), ("w_a2_fg", PE, 1),
    ("w_a1", MAINS, 1), ("w_a2", MAINS, 1), ("panel_outlet_hs", BLK, 1), ("panel_wago", "#F28C28", 1),
    ("panel_", BLK, 1), ("tie_w_a", TIE, 1), ("ledboard", LED, 1), ("plate_front", PLATE, 1), ("lid", LID, 0.16),
]
KEEP = ("lid", "lid_pe_", "plate_front", "panel_", "w_a1_ac_in", "w_a1_pe", "w_a2", "w_a3", "w_pe_bf", "w_pe_brl_F", "w_pe_barrel",
        "pe_ring_F", "pe_nut_F", "pem_lid_panel", "screws_panel", "tie_w_a")
CAM = dict(position=(20.0, -40.0, 225.0), focal_point=(160.0, 42.0, 318.0), viewup=(0.45, 0.2, 0.87))   # from inside the pack, below the lid, looking up at the front corner
W, H = 1040, 720

def style(n):
    for p, c, o in STYLE:
        if n.startswith(p):
            return c, o
    return "#888888", 1

def load(d):
    out = {}
    for f in sorted(glob.glob(os.path.join(d, "*.stl"))):
        n = os.path.basename(f)[:-4]
        if n.startswith(KEEP) and not n.startswith("panel_pushbutton"):
            out[n] = pv.read(f)
    return out

def render(parts, skip_lid=False):
    pl = pv.Plotter(off_screen=True, window_size=(W, H)); pl.set_background("white")
    pl.enable_depth_peeling(10)
    for n, m in parts.items():
        if skip_lid and n == "lid":
            continue
        c, o = style(n)
        pl.add_mesh(m, color=c, opacity=o, smooth_shading=False, specular=0.2, show_edges=False)
    pl.camera_position = [CAM["position"], CAM["focal_point"], CAM["viewup"]]
    pl.camera.view_angle = 34.0
    pl.reset_camera_clipping_range()
    img = pl.screenshot(return_img=True)
    depth = pl.get_image_depth(fill_value=np.nan, reset_camera_clipping_range=False)
    ren = pl.renderer
    def proj(p):
        ren.SetWorldPoint(p[0], p[1], p[2], 1.0); ren.WorldToDisplay(); x, y, z = ren.GetDisplayPoint()
        return x, H - 1 - y
    cam = np.array(CAM["position"]); vd = np.array(CAM["focal_point"]) - cam; vd /= np.linalg.norm(vd)
    return img, depth, proj, cam, vd, pl

def anchor(parts, name, want, proj, depth, cam, vd):
    """Visible point of part `name` (prefix) nearest to world point `want` (None: part centre), as image pixels."""
    pts = np.vstack([m.points for n, m in parts.items() if n.startswith(name)]) if any(n.startswith(name) for n in parts) else None
    if pts is None:
        return None
    want = pts.mean(0) if want is None else np.array(want, float)
    order = np.argsort(np.linalg.norm(pts - want, axis=1))
    for i in order[:4000]:
        p = pts[i]; x, y = proj(p)
        xi, yi = int(round(x)), int(round(y))
        if not (5 <= xi < W - 5 and 5 <= yi < H - 5):
            continue
        d = np.dot(p - cam, vd)
        zb = -depth[yi, xi]
        if np.isfinite(zb) and abs(zb - d) < 1.0:
            return x, y
    return None

def balloons(ax, anchors, used):
    """Greedy: each balloon on the free ring position (42 px) nearest its anchor, no balloon overlap; leaders drawn on top (zorder 50)."""
    placed = []
    for k, (x, y) in anchors:
        best = None
        for r in (40, 55, 70, 90):
            for a in np.linspace(0, 2 * np.pi, 24, endpoint=False):
                bx, by = x + r * np.cos(a), y + r * np.sin(a)
                if not (18 <= bx <= W - 18 and 18 <= by <= H - 18):
                    continue
                if any(np.hypot(bx - px, by - py) < 46 for px, py in placed + used):
                    continue
                best = (bx, by); break
            if best: break
        bx, by = best
        placed.append((bx, by))
        ax.plot([x, bx], [y, by], color="black", lw=1.0, zorder=50)
        ax.plot([x], [y], "o", color="black", ms=3.5, zorder=51)
        ax.text(bx, by, str(k), ha="center", va="center", fontsize=10, zorder=52, fontweight="bold",
                bbox=dict(boxstyle="circle,pad=0.25", fc="white", ec="black", lw=1.0))
    return placed

def panel(ax, parts, labels, title):
    img, _, _, _, _, p1 = render(parts); p1.close()
    _, depth, proj, cam, vd, p2 = render(parts, skip_lid=True)
    ax.imshow(img); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
    ax.set_title(title, fontsize=11, loc="left")
    anchors, key, miss = [], [], []
    for k, (name, want, text) in enumerate(labels, 1):
        a = anchor(parts, name, want, proj, depth, cam, vd)
        if a is None:
            miss.append(name); continue
        anchors.append((len(anchors) + 1, a)); key.append(f"{len(anchors)}  {text}")
    p2.close()
    balloons(ax, anchors, [])
    return key, miss

def main():
    bdir, adir, out = sys.argv[1:4]
    before, after = load(bdir), load(adir)
    LB = [("pe_ring_F1", None, "PE splice ring on the front-plate stud (TE 35605)"),
          ("w_a3_pe_lid", None, "lid earth lead, 150 mm loop"),
          ("w_a3_pe_in", None, "inlet earth lead, 150 mm loop"),
          ("w_a3_pe_out", None, "outlet earth lead, 150 mm loop"),
          ("panel_wago", None, "WAGO 221-412 pair (C16 L, N)"),
          ("pem_lid_panel", None, "lid M3 bond stud")]
    LA = [("lid_pe_ring", None, "PE splice ring on the lid FH-M4-12 stud (TE 35605)"),
          ("w_a3_pe_ch", (152.0, 30.0, 300.0), "chassis lead, tied to A1: the one lid-to-body earth"),
          ("pe_ring_F1", None, "front-plate stud ring F1 (Panduit PN18-8R-C)"),
          ("w_a3_pe_in", None, "inlet earth lead, 28 mm"),
          ("w_a3_pe_out", None, "outlet earth lead, 67 mm"),
          ("panel_outlet_hs", None, "heat-shrink over the soldered L and N lugs"),
          ("tie_w_a2_lugs", None, "tie: C16 leads 20 mm below the lugs")]
    fig = plt.figure(figsize=(5.2, 9.6), dpi=200)
    a1 = fig.add_axes([0.0, 0.645, 1.0, 0.33]); a2 = fig.add_axes([0.0, 0.215, 1.0, 0.33])
    kb, mb = panel(a1, before, LB, "Before: splice on the front plate, 3 earth loops to the lid")
    ka, ma = panel(a2, after, LA, "After (MB-47): splice on the lid, 1 lead to the body")
    fig.text(0.02, 0.64, "\n".join(kb), fontsize=9, va="top")
    fig.text(0.02, 0.21, "\n".join(ka), fontsize=9, va="top")
    fig.text(0.02, 0.018, "Colours: green = earth (PE) leads; white = mains leads (A1, A2);\nblack = outlet, inlet, heat-shrink; tin = rings, stud, nut;\n"
             "grey = front plate; red, see-through = lid.\nView from inside the pack, looking up at the lid's front corner.",
             fontsize=9, va="bottom")
    fig.savefig(out, dpi=200)
    print("wrote", out, "| not visible, not labelled: before", mb, "after", ma)

if __name__ == "__main__":
    main()
