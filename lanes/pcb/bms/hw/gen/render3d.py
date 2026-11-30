#!/usr/bin/env python3
"""3D renders of the board: python3 render3d.py [board.kicad_pcb]   -> route-work/render/*.png

Renders a COPY of the board with kicad-cli (KiCad's 3D library: apt kicad-packages3d). Parts the
library has no model for get a stand-in so the render shows their bulk:
- Molex Mini-Fit Jr 5569 headers (no Mini-Fit models in KiCad's library): a housing box on the
  footprint's F.Fab outline, HOUSING_H tall. ⚠️ approximate, not Molex's geometry.
- ESP32-S3-WROOM-1U: a box on its F.Fab outline, 3.2 mm (Espressif datasheet module height ⚠️).
- Texas DSG0008A (WSON-8 2x2): KiCad's identical WSON-8-1EP_2x2mm model.
- Anything else missing: a box on its F.Fab outline, 0.6 mm.
Stand-ins are built with build123d in ~/.venvs/cad (subprocess), in footprint-local coordinates.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import route as R  # noqa: E402

LIB = "/usr/share/kicad/3dmodels"
OUT = os.path.join(R.WORK, "render")
CADPY = os.path.expanduser("~/.venvs/cad/bin/python")
HOUSING_H = 12.6      # mm, Mini-Fit Jr dual-row right-angle housing height above the board ⚠️ approx
SUBST = {"Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm.step":
         "Package_SON.3dshapes/WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm.step"}
MM = pcbnew.FromMM

BOX_SCRIPT = r'''
import sys
from build123d import Box, Location, export_step
x0, y0, x1, y1, h, out = [float(v) for v in sys.argv[1:6]] + [sys.argv[6]]
b = Box(x1 - x0, y1 - y0, h).locate(Location(((x0 + x1) / 2, (y0 + y1) / 2, h / 2)))
export_step(b, out)
'''


def resolve(path):
    return path.replace("${KICAD10_3DMODEL_DIR}", LIB).replace("${KIPRJMOD}", os.path.dirname(R.PCB))


def fab_box_local(fp):
    """F.Fab outline bounding box in footprint-local 3D model coordinates (x right, y up), mm."""
    c = pcbnew.FOOTPRINT(fp)
    c.SetOrientationDegrees(0)
    c.SetPosition(pcbnew.VECTOR2I(0, 0))
    xs, ys = [], []
    for g in c.GraphicalItems():
        if g.GetLayer() == pcbnew.F_Fab and g.GetClass() != "PCB_TEXT":
            bb = g.GetBoundingBox()
            xs += [bb.GetLeft(), bb.GetRight()]
            ys += [bb.GetTop(), bb.GetBottom()]
    if not xs:
        c.BuildCourtyardCaches()
        bb = c.GetCourtyard(pcbnew.F_CrtYd).BBox()
        xs, ys = [bb.GetLeft(), bb.GetRight()], [bb.GetTop(), bb.GetBottom()]
    x0, x1 = pcbnew.ToMM(min(xs)), pcbnew.ToMM(max(xs))
    y0, y1 = -pcbnew.ToMM(max(ys)), -pcbnew.ToMM(min(ys))     # board y down -> model y up
    return x0, y0, x1, y1


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else R.PCB
    os.makedirs(os.path.join(OUT, "models"), exist_ok=True)
    pcb = os.path.join(OUT, "bms-render.kicad_pcb")
    shutil.copy(src, pcb)
    shutil.copy(os.path.splitext(R.PCB)[0] + ".kicad_pro", os.path.join(OUT, "bms-render.kicad_pro"))
    b = pcbnew.LoadBoard(pcb)
    made = {}
    swaps = {}
    stand = []
    for fp in b.GetFootprints():
        for m in fp.Models():
            if os.path.exists(resolve(m.m_Filename)):
                continue
            base = os.path.basename(m.m_Filename)
            if base in SUBST:
                swaps[m.m_Filename] = os.path.join(LIB, SUBST[base])
                continue
            name = fp.GetFPID().GetLibItemName().wx_str()
            if name not in made:
                h = HOUSING_H if "Mini-Fit" in name else 3.2 if "ESP32" in name else 0.6
                x0, y0, x1, y1 = fab_box_local(fp)
                out = os.path.join(OUT, "models", re.sub(r"[^A-Za-z0-9_.-]", "_", name) + ".step")
                subprocess.run([CADPY, "-c", BOX_SCRIPT, str(x0), str(y0), str(x1), str(y1), str(h), out],
                               check=True, capture_output=True)
                made[name] = out
                stand.append(f"{name} ({x1 - x0:.1f} x {y1 - y0:.1f} x {h} mm)")
            swaps[m.m_Filename] = made[name]
    # fp.Models() hands back copies through SWIG, so the paths are swapped in the saved file
    txt = open(pcb).read()
    for old, new in swaps.items():
        txt = txt.replace(f'(model "{old}"', f'(model "{new}"')
    open(pcb, "w").write(txt)
    print("  stand-in models:", "; ".join(stand) or "none")
    views = {"top": ["--side", "top", "--zoom", "1.5"],
             "bottom": ["--side", "bottom", "--zoom", "1.5"],
             "iso": ["--side", "top", "--rotate", "-40,0,-30", "--perspective", "--zoom", "0.85"]}
    for name, args in views.items():
        png = os.path.join(OUT, f"bms-3d-{name}.png")
        r = subprocess.run(["kicad-cli", "pcb", "render", "-o", png, "--width", "2400", "--height", "1250",
                            "--quality", "high", "--background", "opaque", "--floor", "--use-board-stackup-colors"] + args + [pcb],
                           capture_output=True, text=True)
        print(f"  {name}: {'ok' if os.path.exists(png) else 'FAILED ' + r.stderr[-300:]} {png}")


if __name__ == "__main__":
    main()
