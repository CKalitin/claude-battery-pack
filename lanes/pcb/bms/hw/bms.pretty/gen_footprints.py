#!/usr/bin/env python3
"""Generate the project footprints in this library. Run: python3 gen_footprints.py

Every number comes from the manufacturer drawing named in README.md. Coordinates are
KiCad footprint coordinates (mm, +x right, +y DOWN), top view.
"""
import math
import subprocess
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent


def f(v):
    s = f"{round(v, 4):.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


class FP:
    def __init__(self, name, descr, tags, ref_y, mask_margin=None):
        self.name, self.descr, self.tags, self.ref_y = name, descr, tags, ref_y
        self.items = []
        self.n = 0
        self.model = None
        self.clearance = None

    def uid(self):
        self.n += 1
        return f'(uuid "{uuid.uuid5(uuid.NAMESPACE_URL, f"bms/{self.name}/{self.n}")}")'

    # ---- graphics
    def line(self, p1, p2, layer, width):
        self.items.append(
            f'\t(fp_line (start {f(p1[0])} {f(p1[1])}) (end {f(p2[0])} {f(p2[1])})'
            f' (stroke (width {f(width)}) (type solid)) (layer "{layer}") {self.uid()})')

    def rect(self, x0, y0, x1, y1, layer, width):
        self.items.append(
            f'\t(fp_rect (start {f(x0)} {f(y0)}) (end {f(x1)} {f(y1)})'
            f' (stroke (width {f(width)}) (type solid)) (fill no) (layer "{layer}") {self.uid()})')

    def poly(self, pts, layer, width, fill):
        p = " ".join(f"(xy {f(x)} {f(y)})" for x, y in pts)
        self.items.append(
            f'\t(fp_poly (pts {p}) (stroke (width {f(width)}) (type solid))'
            f' (fill {"yes" if fill else "no"}) (layer "{layer}") {self.uid()})')

    def circle(self, c, r, layer, width, fill=False):
        self.items.append(
            f'\t(fp_circle (center {f(c[0])} {f(c[1])}) (end {f(c[0] + r)} {f(c[1])})'
            f' (stroke (width {f(width)}) (type solid)) (fill {"yes" if fill else "no"})'
            f' (layer "{layer}") {self.uid()})')

    def text(self, txt, at, layer, size=0.5, thick=0.08):
        self.items.append(
            f'\t(fp_text user "{txt}" (at {f(at[0])} {f(at[1])} 0) (layer "{layer}") {self.uid()}'
            f' (effects (font (size {f(size)} {f(size)}) (thickness {f(thick)}))))')

    # ---- pads
    @staticmethod
    def _layers(layers):
        return " ".join(f'"{x}"' for x in layers)

    def smd(self, num, x0, y0, x1, y1, layers, r=0.0, mask=None):
        """Rectangle (optionally rounded) given by its edges."""
        w, h = x1 - x0, y1 - y0
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        shape = "roundrect" if r > 0 else "rect"
        extra = f" (roundrect_rratio {f(r / min(w, h))})" if r > 0 else ""
        if mask is not None:
            extra += f" (solder_mask_margin {f(mask)})"
        self.items.append(
            f'\t(pad "{num}" smd {shape} (at {f(cx)} {f(cy)}) (size {f(w)} {f(h)})'
            f' (layers {self._layers(layers)}){extra} {self.uid()})')

    def custom(self, num, pts, anchor, layers, mask=None, anchor_size=0.1):
        """Polygon pad. `anchor` must lie inside the polygon."""
        ax, ay = anchor
        p = " ".join(f"(xy {f(x - ax)} {f(y - ay)})" for x, y in pts)
        extra = f" (solder_mask_margin {f(mask)})" if mask is not None else ""
        self.items.append(
            f'\t(pad "{num}" smd custom (at {f(ax)} {f(ay)}) (size {f(anchor_size)} {f(anchor_size)})'
            f' (layers {self._layers(layers)}){extra}'
            f' (options (clearance outline) (anchor rect))'
            f' (primitives (gr_poly (pts {p}) (width 0) (fill yes))) {self.uid()})')

    def write(self):
        def prop(name, value, y, layer, hide=False):
            h = " (hide yes)" if hide else ""
            return (f'\t(property "{name}" "{value}" (at 0 {f(y)} 0) (layer "{layer}"){h} {self.uid()}'
                    f' (effects (font (size 1 1) (thickness 0.15))))')
        head = [
            f'(footprint "{self.name}"',
            '\t(version 20260206)',
            '\t(generator "pcbnew")',
            '\t(generator_version "10.0")',
            '\t(layer "F.Cu")',
            f'\t(descr "{self.descr}")',
            f'\t(tags "{self.tags}")',
            prop("Reference", "REF**", -self.ref_y, "F.SilkS"),
            prop("Value", self.name, self.ref_y, "F.Fab"),
            prop("Datasheet", "", 0, "F.Fab", True),
            prop("Description", "", 0, "F.Fab", True),
            '\t(attr smd)',
        ]
        if self.clearance is not None:
            head.insert(-1, f'\t(clearance {f(self.clearance)})')
        tail = []
        if self.model:
            tail.append(f'\t(model "{self.model}" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))')
        out = "\n".join(head + self.items + tail + [")", ""])
        (HERE / f"{self.name}.kicad_mod").write_text(out)


def round_poly(corners, n=8):
    """corners: list of (x, y, r). All corners are 90 degrees. Works for convex and
    concave corners (arc centre = vertex + r*(u_prev + u_next))."""
    out = []
    N = len(corners)
    for i, (x, y, r) in enumerate(corners):
        px, py, _ = corners[i - 1]
        qx, qy, _ = corners[(i + 1) % N]
        if r <= 0:
            out.append((x, y))
            continue
        d1 = math.hypot(px - x, py - y)
        d2 = math.hypot(qx - x, qy - y)
        u1 = ((px - x) / d1, (py - y) / d1)
        u2 = ((qx - x) / d2, (qy - y) / d2)
        cx, cy = x + r * (u1[0] + u2[0]), y + r * (u1[1] + u2[1])
        a0 = math.atan2(y + r * u1[1] - cy, x + r * u1[0] - cx)
        a1 = math.atan2(y + r * u2[1] - cy, x + r * u2[0] - cx)
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        for k in range(n + 1):
            a = a0 + da * k / n
            out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def bezier(p0, p1, p2, p3, n=6):
    out = []
    for k in range(n + 1):
        t = k / n
        s = 1 - t
        out.append(tuple(s**3 * p0[i] + 3 * s * s * t * p1[i] + 3 * s * t * t * p2[i] + t**3 * p3[i]
                         for i in (0, 1)))
    return out


# ---------------------------------------------------------------- TI RAK0009A
def rak0009a():
    fp = FP("TI_RAK0009A_WQFN-HR-9_2.5x2mm",
            "TI RAK0009A WQFN-HR 9-pin 2x2.5mm HotRod (LMR60430x), land pattern and 0.125mm stencil "
            "per TI drawing 4229353/J (04/2025), LMR60430-Q1 datasheet SNAS875E",
            "TI RAK0009A WQFN-HR HotRod LMR604305", 2.6)
    CU = ["F.Cu", "F.Mask", "F.Paste"]
    NP = ["F.Cu", "F.Mask"]
    r, rc = 0.05, 0.1   # convex / concave corner radius
    M = 0.05            # NSMD solder mask expansion ("0.05 MAX all around")
    fp.clearance = 0.12  # TI's own pad 2 to pad 6/7 copper gap is 0.125 mm

    # Pins 1 and 3: L-shaped. Drawn for the top-left (pin 1) quadrant; pin 3 mirrors in y.
    def l13(sy, xin):
        pts = round_poly([(-0.85, -1.45, r), (xin, -1.45, r), (xin, -0.755, r),
                          (-1.2, -0.755, r), (-1.2, -1.1, r), (-0.85, -1.1, rc)])
        return [(x, y * sy) for x, y in pts]
    for num, sy in (("1", 1), ("3", -1)):
        anc = (-0.725, -0.9275 * sy)
        fp.custom(num, l13(sy, -0.6), anc, NP, mask=M)
        fp.custom("", l13(sy, -0.64), (-0.745, -0.9275 * sy), ["F.Paste"])   # 0.21 wide aperture

    # Pins 8 and 5: L-shaped on the right (pin 8 top, pin 5 bottom).
    def l85(sy):
        pts = round_poly([(0.55, -1.45, r), (0.85, -1.45, r), (0.85, -1.1, rc),
                          (1.2, -1.1, r), (1.2, -0.9, r), (0.55, -0.9, r)])
        return [(x, y * sy) for x, y in pts]
    for num, sy in (("8", 1), ("5", -1)):
        fp.custom(num, l85(sy), (0.7, -1.0 * sy), CU, mask=M)

    # Straight pins
    fp.smd("9", -0.2, -1.45, 0.05, -0.8, CU, r, mask=M)
    fp.smd("4", -0.2, 0.8, 0.05, 1.45, CU, r, mask=M)
    fp.smd("7", 0.55, -0.65, 1.2, -0.4, CU, r, mask=M)
    fp.smd("6", 0.55, 0.4, 1.2, 0.65, CU, r, mask=M)

    # Pin 2 (PGND bar): solder-mask-defined. Copper 2.5 x 0.55 (R0.1) under mask.
    fp.smd("2", -1.25, -0.275, 1.25, 0.275, ["F.Cu"], 0.1)
    # Mask opening: 0.45 tall left of x=-0.059, 0.3 tall right of x=+0.069 (TI bezier transition)
    top = (round_poly([(-1.2, 0.0, 0), (-1.2, -0.225, r), (-0.5, -0.225, 0)])[:-1]
           + bezier((-0.059, -0.225), (-0.047, -0.225), (-0.036, -0.221), (-0.027, -0.214))
           + bezier((0.037, -0.161), (0.046, -0.154), (0.057, -0.15), (0.069, -0.15))
           + round_poly([(0.5, -0.15, 0), (1.2, -0.15, r), (1.2, 0.0, 0)])[1:])
    bot = [(x, -y) for x, y in reversed(top)][1:-1]
    fp.custom("", top + bot, (-0.65, 0.0), ["F.Mask"], mask=0)
    # Paste: two windows (84 % coverage)
    fp.smd("", -1.2, -0.205, -0.1, 0.205, ["F.Paste"], r)
    fp.smd("", 0.1, -0.15, 1.2, 0.15, ["F.Paste"], r)

    # Fab: 2.0 x 2.5 body, pin-1 chamfer
    fp.poly([(-0.6, -1.25), (1.0, -1.25), (1.0, 1.25), (-1.0, 1.25), (-1.0, -0.85)], "F.Fab", 0.1, False)
    fp.text("${REFERENCE}", (0, 0), "F.Fab", 0.4, 0.06)
    # Silk: corner brackets (pin-1 corner open) + triangle at pin 1
    sx, sy = 1.43, 1.66
    for (a, b) in [((1.05, -sy), (sx, -sy)), ((sx, -sy), (sx, -1.3)),
                   ((1.05, sy), (sx, sy)), ((sx, sy), (sx, 1.3)),
                   ((-1.05, sy), (-sx, sy)), ((-sx, sy), (-sx, 1.3))]:
        fp.line(a, b, "F.SilkS", 0.12)
    fp.poly([(-1.42, -0.93), (-1.75, -1.17), (-1.75, -0.69)], "F.SilkS", 0.12, True)
    fp.rect(-1.5, -1.7, 1.5, 1.7, "F.CrtYd", 0.05)
    fp.write()


# ---------------------------------------------------------------- Infineon PG-TSDSON-8 FL
def tsdson8fl():
    fp = FP("Infineon_PG-TSDSON-8_FL",
            "Infineon PG-TSDSON-8 FL (package PG-TSDSON-8-26 / outline PG-TSDSON-8-U03), 3.3x3.3mm, "
            "solder-mask-defined land pattern and stencil per Infineon footprint drawing "
            "infineon-pg-tsdson-8-26 (BSZ146N10LS5). Pads 1-3 S, 4 G, 5-8 D",
            "Infineon TSDSON S3O8 BSZ146N10LS5", 3.0)
    CU = ["F.Cu"]
    o = 0.005   # half-overlap between abutting same-net pads
    # Copper = mask opening + 0.05 mm. Drain: x +/-1.195, y -1.95..0.51
    for num, xa, xb in (("8", -1.195, -0.65 + o), ("7", -0.65 - o, 0.0 + o),
                        ("6", 0.0 - o, 0.65 + o), ("5", 0.65 - o, 1.195)):
        fp.smd(num, xa, -1.95, xb, 0.51, CU)
    # Source: x -1.195..0.545, y 0.95..1.95
    for num, xa, xb in (("1", -1.195, -0.65 + o), ("2", -0.65 - o, 0.0 + o), ("3", 0.0 - o, 0.545)):
        fp.smd(num, xa, 0.95, xb, 1.95, CU)
    # Gate: x 0.755..1.195
    fp.smd("4", 0.755, 0.95, 1.195, 1.95, CU)

    # Mask openings (comb shapes)
    drain = [(-1.145, -1.9), (-0.805, -1.9), (-0.805, -1.25), (-0.495, -1.25), (-0.495, -1.9),
             (-0.155, -1.9), (-0.155, -1.25), (0.155, -1.25), (0.155, -1.9), (0.495, -1.9),
             (0.495, -1.25), (0.805, -1.25), (0.805, -1.9), (1.145, -1.9), (1.145, 0.46),
             (-1.145, 0.46)]
    fp.custom("", drain, (0.0, -0.4), ["F.Mask"], mask=0)
    source = [(-1.145, 1.0), (0.495, 1.0), (0.495, 1.9), (0.155, 1.9), (0.155, 1.45),
              (-0.155, 1.45), (-0.155, 1.9), (-0.495, 1.9), (-0.495, 1.45), (-0.805, 1.45),
              (-0.805, 1.9), (-1.145, 1.9)]
    fp.custom("", source, (-0.325, 1.225), ["F.Mask"], mask=0)
    fp.smd("", 0.805, 1.0, 1.145, 1.9, ["F.Mask"], mask=0)

    # Stencil apertures, all radii 0.075
    R = 0.075

    def ap(cx, cy, w, h):
        fp.smd("", cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, ["F.Paste"], R)
    for x in (-0.975, -0.325, 0.325, 0.975):
        ap(x, -1.55, 0.24, 0.6)
    for x in (-0.975, 0.975):
        ap(x, -0.35, 0.24, 1.4)
    ap(0.0, -0.35, 1.09, 1.4)
    for x in (-0.76, 0.11):
        ap(x, 1.225, 0.67, 0.35)
    for x in (-0.975, -0.325, 0.325):
        ap(x, 1.7, 0.24, 0.3)
    ap(0.975, 1.5, 0.24, 0.7)

    # Fab: 3.3 x 3.3 body, pin-1 chamfer bottom-left
    fp.poly([(-1.65, -1.65), (1.65, -1.65), (1.65, 1.65), (-1.15, 1.65), (-1.65, 1.15)], "F.Fab", 0.1, False)
    fp.text("${REFERENCE}", (0, 0), "F.Fab", 0.7, 0.1)
    # Silk
    s = 1.76
    for x in (-s, s):
        fp.line((x, -s), (x, s), "F.SilkS", 0.12)
        for y in (-s, s):
            fp.line((x, y), (math.copysign(1.4, x), y), "F.SilkS", 0.12)
    fp.poly([(-1.42, 2.02), (-1.78, 1.9), (-1.78, 2.14)], "F.SilkS", 0.1, True)
    fp.rect(-1.95, -2.2, 1.95, 2.2, "F.CrtYd", 0.05)
    fp.write()


# ---------------------------------------------------------------- TI DSG0008A (corrected copy)
def dsg0008a(vias):
    name = "TI_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm" + ("_ThermalVias" if vias else "")
    fp = FP(name,
            "TI DSG0008A WSON-8 2x2mm, land pattern and 0.125mm stencil per TI drawing 4218900/E "
            "(08/2022), TPS2595 datasheet SLVSE57C. Pad 9 = exposed pad"
            + (". Vias 0.2mm under paste: order them filled and capped" if vias else ""),
            "TI DSG0008A WSON TPS259530", 2.2)
    CU = ["F.Cu", "F.Mask", "F.Paste"]
    for i, y in enumerate((-0.75, -0.25, 0.25, 0.75)):
        fp.smd(str(i + 1), -1.2, y - 0.125, -0.7, y + 0.125, CU, 0.05, mask=0.05)
        fp.smd(str(8 - i), 0.7, y - 0.125, 1.2, y + 0.125, CU, 0.05, mask=0.05)
    fp.smd("9", -0.45, -0.8, 0.45, 0.8, ["F.Cu", "F.Mask"], 0.05, mask=0.05)
    for y in (-0.45, 0.45):
        fp.smd("", -0.45, y - 0.35, 0.45, y + 0.35, ["F.Paste"], 0.05)
    if vias:
        for y in (-0.55, 0.55):
            fp.items.append(
                f'\t(pad "9" thru_hole circle (at 0 {f(y)}) (size 0.5 0.5) (drill 0.2)'
                f' (property pad_prop_heatsink) (layers "*.Cu") (remove_unused_layers no)'
                f' (zone_connect 2) {fp.uid()})')
        fp.smd("9", -0.25, -0.8, 0.25, 0.8, ["B.Cu"])
    fp.poly([(-0.5, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0), (-1.0, -0.5)], "F.Fab", 0.1, False)
    fp.text("${REFERENCE}", (0, 0), "F.Fab", 0.4, 0.06)
    for y in (-1.11, 1.11):
        fp.line((-1.0, y), (1.0, y), "F.SilkS", 0.12)
    fp.poly([(-1.38, -0.75), (-1.68, -0.97), (-1.68, -0.53)], "F.SilkS", 0.1, True)
    fp.rect(-1.45, -1.25, 1.45, 1.25, "F.CrtYd", 0.05)
    fp.model = ("${KICAD10_3DMODEL_DIR}/Package_SON.3dshapes/"
                "Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm.step")
    fp.write()


# ---------------------------------------------------------------- Diodes SOT89 (corrected copy)
def diodes_sot89():
    fp = FP("Diodes_SOT89-3",
            "Diodes Inc. SOT89 suggested pad layout (FCX491A datasheet DS33055 Rev. 6-2, p.6). "
            "Pad 1 = B, 2 = C (tab), 3 = E",
            "Diodes SOT89 FCX491A", 3.4)
    CU = ["F.Cu", "F.Mask", "F.Paste"]
    fp.smd("1", -2.5, -1.79, -0.77, -1.21, CU)
    fp.smd("3", -2.5, 1.21, -0.77, 1.79, CU)
    fp.custom("2", [(-2.5, -0.38), (-1.0, -0.38), (-1.0, -0.9665), (2.03, -0.9665),
                    (2.03, 0.9665), (-1.0, 0.9665), (-1.0, 0.38), (-2.5, 0.38)],
              (0.5, 0.0), CU, anchor_size=0.5)
    fp.poly([(-0.65, -2.25), (1.25, -2.25), (1.25, 2.25), (-1.25, 2.25), (-1.25, -1.65)], "F.Fab", 0.1, False)
    fp.poly([(1.25, -0.87), (1.8, -0.87), (1.8, 0.87), (1.25, 0.87)], "F.Fab", 0.1, False)
    fp.text("${REFERENCE}", (0, 0), "F.Fab", 0.6, 0.09)
    for s in (-1, 1):
        fp.line((-1.36, s * 2.41), (1.36, s * 2.41), "F.SilkS", 0.12)
        fp.line((1.36, s * 2.41), (1.36, s * 1.2), "F.SilkS", 0.12)
        fp.line((-1.36, s * 2.41), (-1.36, s * 2.05), "F.SilkS", 0.12)
    fp.poly([(-2.72, -1.5), (-3.05, -1.74), (-3.05, -1.26)], "F.SilkS", 0.1, True)
    fp.rect(-2.75, -2.55, 2.28, 2.55, "F.CrtYd", 0.05)
    fp.model = "${KICAD10_3DMODEL_DIR}/Package_TO_SOT_SMD.3dshapes/SOT-89-3.step"
    fp.write()


if __name__ == "__main__":
    rak0009a()
    tsdson8fl()
    dsg0008a(vias=False)
    dsg0008a(vias=True)
    diodes_sot89()
    # rewrite in KiCad's canonical format
    subprocess.run(["kicad-cli", "fp", "upgrade", "--force", str(HERE)], check=True)
