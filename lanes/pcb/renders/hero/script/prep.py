#!/usr/bin/env python3
"""Make render-only copies of the three boards for the PCB-16 hero shots.

- Board files in the repo are never touched; copies go to work/.
- Recolours the stackup: matte black mask, white silk, ENIG (BMS, LED);
  amber polyimide coverlay on the flex.
- Writes simple VRML stand-in models (mm geometry, written in KiCad's
  0.1-inch VRML units) for parts whose 3D model is missing from the
  KiCad 10 library (Molex Mini-Fit Jr, Keystone 3517 clips, ESP32-S3-WROOM-1U,
  Inolux IN-PI20TAT pixels, small packages) and points the footprints at them.
"""
import math, os, re, sys

REPO = '/home/claude/agents/pcb/lanes/pcb'
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, 'work')
MOD = os.path.join(WORK, 'models')
os.makedirs(MOD, exist_ok=True)

# ---------- tiny VRML writer ----------
class Mesh:
    """Clean stand-in geometry for KiCad's raytracer (v2, 2026-12-04).
    v1 shared corner vertices between faces of a box, so KiCad averaged the
    normals across the 90 deg edges and the large flat faces of the white
    housings showed diagonal shading and sawtooth terminator artifacts.
    v2: every flat face gets its own vertices and is split into triangles
    (flat-shaded, creaseAngle 0); cylinder sides keep shared vertices so
    they stay smooth, end caps are separate. Callers avoid coplanar faces."""
    def __init__(self): self.parts = []          # (color, spec, shin, transp, verts, faces, crease)
    def add(self, col, verts, faces, spec=0.2, shin=0.3, transp=0.0, crease=0.0):
        self.parts.append((col, spec, shin, transp, verts, faces, crease))
    def flat(self, col, verts, faces, **k):
        v, f = [], []
        for fc in faces:
            b = len(v); v += [verts[i] for i in fc]
            f += [(b, b + j, b + j + 1) for j in range(1, len(fc) - 1)]
        self.add(col, v, f, **k)
    def box(self, x0, x1, y0, y1, z0, z1, col, **k):
        v = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
        f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
        self.flat(col, v, f, **k)
    def cyl_x(self, x0, x1, yc, zc, r, col, n=64, **k):
        v = []
        for x in (x0, x1):
            for i in range(n):
                a = 2 * math.pi * i / n
                v.append((x, yc + r * math.cos(a), zc + r * math.sin(a)))
        side = []
        for i in range(n):
            j = (i + 1) % n
            side += [(i, j, n + j), (i, n + j, n + i)]
        self.add(col, v, side, crease=1.0, **k)                 # smooth side
        self.flat(col, v, [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))], **k)
    def cyl_z(self, xc, yc, z0, z1, r, col, n=32, **k):
        v = []
        for z in (z0, z1):
            for i in range(n):
                a = 2 * math.pi * i / n
                v.append((xc + r * math.cos(a), yc + r * math.sin(a), z))
        side = []
        for i in range(n):
            j = (i + 1) % n
            side += [(i, j, n + j), (i, n + j, n + i)]
        self.add(col, v, side, crease=2.0, **k)
        self.flat(col, v, [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))], **k)
    def write(self, path):
        s = ['#VRML V2.0 utf8']
        for col, spec, shin, tr, verts, faces, crease in self.parts:
            pts = ', '.join('%.4f %.4f %.4f' % (x / 2.54, y / 2.54, z / 2.54) for x, y, z in verts)
            idx = ', '.join(', '.join(str(i) for i in fc) + ', -1' for fc in faces)
            c = '%.3f %.3f %.3f' % col
            # explicit per-vertex normals: KiCad otherwise smooths across hard edges
            nv = [[0.0, 0.0, 0.0] for _ in verts]
            for fc in faces:
                a, b, c3 = (verts[i] for i in fc[:3])
                u = [b[k] - a[k] for k in range(3)]; w = [c3[k] - a[k] for k in range(3)]
                n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
                for i in fc:
                    for k in range(3): nv[i][k] += n[k]
            if crease == 0.0:            # flat parts: each vertex belongs to one face already
                pass
            else:                        # cylinder side: radial normal, no axial component
                ax = 0 if crease < 1.5 else 2          # crease 1.0 = x-axis cylinder, 2.0 = z-axis
                for i, p in enumerate(verts): nv[i][ax] = 0.0
            nrm = []
            for n in nv:
                L = math.sqrt(sum(t * t for t in n)) or 1.0
                nrm.append('%.5f %.5f %.5f' % tuple(t / L for t in n))
            s.append('Shape { appearance Appearance { material Material { diffuseColor %s '
                     'specularColor %.2f %.2f %.2f shininess %.2f transparency %.2f ambientIntensity 0.3 } } '
                     'geometry IndexedFaceSet { solid TRUE convex TRUE creaseAngle %.2f coord Coordinate { point [ %s ] } '
                     'normal Normal { vector [ %s ] } normalPerVertex TRUE coordIndex [ %s ] } }'
                     % (c, spec, spec, spec, shin, tr, crease, pts, ', '.join(nrm), idx))
        open(path, 'w').write('\n'.join(s) + '\n')

G = 0.05          # every body sits this far above the board surface (no coplanar faces with pads/mask)

def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
NYLON, DARK, TIN, BLACK = hexc('E4DBC4'), hexc('2A2825'), hexc('C9CCD0'), hexc('151515')
GLASS, CAP, WHITE = hexc('DCE6EA'), hexc('D8D8D8'), hexc('F4F4F2')

def minifit(ncol):
    # 5569 horizontal, front-side footprint coords: body x -2.7..4.2(n-1)+2.7, fab y -13.9..-1.1
    m = Mesh(); x1 = 4.2 * (ncol - 1) + 2.7
    H = 12.9
    m.box(-2.7, x1, 1.1, 13.9, G, H, NYLON, spec=0.15, shin=0.2)
    # mating face at model y = 13.9: dark square cavity faces just proud of the housing
    for c in range(ncol):
        xc = 4.2 * c
        for zc in (H * 0.30, H * 0.30 + 4.2):
            m.box(xc - 1.6, xc + 1.6, 13.92, 13.97, zc - 1.6, zc + 1.6, DARK, spec=0.05)
    # latch ramp on top: sunk 0.5 mm into the housing, set back from the mating face
    xm = (-2.7 + x1) / 2
    m.box(xm - 1.6, xm + 1.6, 8.5, 13.7, H - 0.5, H + 1.2, NYLON, spec=0.15)
    # board-lock pegs (v3): the 3 mm NPTH at y -7.3 (footprint coords) is filled by the housing's
    # nylon peg; without it the hole showed the lit housing through it as a pale disc (LED J1).
    for xp in ({1: (0,), 2: (2.1,), 3: (0, 8.4), 4: (0, 12.6)}[ncol]):
        m.cyl_z(xp, 7.3, -1.6 - 0.1, G + 0.2, 1.42, NYLON, spec=0.15, shin=0.2)
    # pins: see plug() (one per plated hole, added to every THT footprint)
    return m

def keystone3517():
    # pads at x 0, 6.76 (clip 1) and 16.35, 23.11 (clip 2); body x 0.255..22.855
    m = Mesh()
    for xa, xb in ((0.255, 6.505), (16.605, 22.855)):
        m.box(xa, xb, -3.175, 3.175, G, 0.5, TIN, spec=0.7, shin=0.6)
        for s in (-1, 1):
            y0, y1 = sorted((s * 3.15, s * 2.75))
            m.box(xa + 0.6, xb - 0.6, y0, y1, 0.4, 6.2, TIN, spec=0.7, shin=0.6)
    m.cyl_x(1.55, 6.3, 0, 5.0, 2.6, CAP, spec=0.8, shin=0.7)
    m.cyl_x(16.8, 21.55, 0, 5.0, 2.6, CAP, spec=0.8, shin=0.7)
    # v3: opaque frosted glass. The see-through tube refracted the silkscreen under it into
    # mirrored text on the fuse body; a solid milky tube reads as a fuse and shows no text.
    m.cyl_x(6.0, 17.1, 0, 5.0, 2.45, GLASS, spec=0.6, shin=0.7)                # ends hidden in the caps
    return m

def wroom1u():
    m = Mesh()
    m.box(-9, 9, -9.6, 9.6, G, 0.8, hexc('1B1B1B'), spec=0.2)
    m.box(-8.4, 8.4, -9.0, 4.6, 0.7, 3.1, hexc('A7ABB0'), spec=0.6, shin=0.5)   # shield can
    m.box(4.7, 7.3, 5.84, 8.44, 0.7, 2.05, hexc('D4AF37'), spec=0.8)            # U.FL
    return m

def pixel2020():
    m = Mesh()
    m.box(-1, 1, -1, 1, G, 0.62, WHITE, spec=0.2)
    m.box(-0.82, 0.82, -0.82, 0.82, 0.58, 0.84, hexc('F2EFE2'), spec=0.9, shin=0.9, transp=0.25)
    m.box(-0.25, 0.25, -0.25, 0.25, 0.55, 0.66, hexc('3A3A3A'))
    return m

def blk(w, l, h, col=BLACK):
    m = Mesh(); m.box(-w / 2, w / 2, -l / 2, l / 2, G, h, col, spec=0.25); return m

def fuse2410():
    m = Mesh(); m.box(-2.6, 2.6, -1.25, 1.25, G + 0.02, 1.2, hexc('E8E2D0'), spec=0.2)
    for s in (-1, 1): m.box(s * 2.6 - 0.45, s * 2.6 + 0.45, -1.27, 1.27, G, 1.22, TIN, spec=0.7)
    return m

MODELS = {
    'Connector_Molex:Molex_Mini-Fit_Jr_5569-02A2_2x01_P4.20mm_Horizontal': ('minifit_1.wrl', lambda: minifit(1)),
    'Connector_Molex:Molex_Mini-Fit_Jr_5569-04A2_2x02_P4.20mm_Horizontal': ('minifit_2.wrl', lambda: minifit(2)),
    'Connector_Molex:Molex_Mini-Fit_Jr_5569-06A2_2x03_P4.20mm_Horizontal': ('minifit_3.wrl', lambda: minifit(3)),
    'Connector_Molex:Molex_Mini-Fit_Jr_5569-08A2_2x04_P4.20mm_Horizontal': ('minifit_4.wrl', lambda: minifit(4)),
    'Fuse:Fuseholder_Clip-5x20mm_Keystone_3517_Inline_P23.11x6.76mm_D1.70mm_Horizontal': ('k3517.wrl', keystone3517),
    'RF_Module:ESP32-S3-WROOM-1U': ('wroom1u.wrl', wroom1u),
    'led:IN-PI20TAT': ('pixel2020.wrl', pixel2020),
    'led:Fuse_2410_Bel_0680H': ('fuse2410.wrl', fuse2410),
    'bms:Infineon_PG-TSDSON-8_FL': ('tsdson8.wrl', lambda: blk(3.3, 3.3, 1.0)),
    'bms:TI_RAK0009A_WQFN-HR-9_2.5x2mm': ('rak9.wrl', lambda: blk(2.0, 2.5, 0.75)),
    'bms:TI_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm': ('wson8.wrl', lambda: blk(2.0, 2.0, 0.75)),
}
for name, (fn, gen) in MODELS.items():
    gen().write(os.path.join(MOD, fn))

MODEL_BLOCK = ('\t\t(model "%s"\n\t\t\t(offset\n\t\t\t\t(xyz 0 0 0)\n\t\t\t)\n\t\t\t(scale\n\t\t\t\t(xyz 1 1 1)\n'
               '\t\t\t)\n\t\t\t(rotate\n\t\t\t\t(xyz 0 0 0)\n\t\t\t)\n\t\t)\n')

def fix_models(s):
    parts = re.split(r'(\n\t\(footprint )', s)
    out = [parts[0]]; n = 0
    for i in range(1, len(parts), 2):
        sep, fp = parts[i], parts[i + 1]
        name = fp.split('"')[1]
        if name in MODELS:
            fp = re.sub(r'\t\t\(model "[^"]*"\n(?:\t\t\t[^\n]*\n)*?\t\t\)\n', '', fp)
            # insert before the footprint's closing paren (last "\n\t)")
            # footprint ends where its paren depth returns to zero ("(footprint " opened it)
            d = 1; k = 0
            while d:
                c = fp[k]; d += (c == '(') - (c == ')'); k += 1
            k = fp.rfind('\n', 0, k - 1)
            fp = fp[:k + 1] + MODEL_BLOCK % os.path.join(MOD, MODELS[name][0]) + fp[k + 1:]
            n += 1
        out += [sep, fp]
    return ''.join(out), n


def plug(pads, t, bottom=False):
    """Solder-filled pins for every plated hole of a footprint (v2, 2026-12-04).
    KiCad's lower side lights (elevation -67 deg) shine up through any open
    or part-filled plated hole; the 0.64 mm square stubs of v1 sat in 1.8 mm
    holes, so light leaked round them and painted jagged sawtooth arches on the
    nearby housing faces (Chris, J206). Each pin now fills its drill (+0.05 mm,
    so it cuts the barrel instead of sitting on it) through the whole board,
    with a solder fillet on both sides."""
    m = Mesh()
    for x, y, drill, pmin in pads:
        y = -y if not bottom else y              # footprint y down -> model y up (bottom-side
                                                 # footprints store y already mirrored, v3)
        rp = drill / 2 + 0.05; rf = max(rp + 0.1, min(pmin / 2 - 0.1, rp + 0.45))
        m.cyl_z(x, y, -t - 0.9, 0.9, min(rp, 0.45), TIN, spec=0.6, shin=0.4)   # lead/tip
        m.cyl_z(x, y, -t - 0.25, 0.20, rp, TIN, spec=0.6, shin=0.4)            # hole fill
        m.cyl_z(x, y, -0.05, 0.30, rf, TIN, spec=0.7, shin=0.5)                # top fillet
        m.cyl_z(x, y, -t - 0.30, -t + 0.05, rf, TIN, spec=0.7, shin=0.5)       # bottom fillet
    return m

PAD_RE = re.compile(r'\(pad "[^"]*" thru_hole \w+\s*\(at ([-\d.]+) ([-\d.]+)[^)]*\)\s*\(size ([-\d.]+) ([-\d.]+)\)\s*\(drill (?:oval )?([-\d.]+)(?: ([-\d.]+))?\)')

def add_plugs(s, tag):
    t = float(re.search(r'\(general\s*\(thickness ([\d.]+)\)', s).group(1))
    parts = re.split(r'(\n\t\(footprint )', s)
    out = [parts[0]]; n = 0
    for i in range(1, len(parts), 2):
        sep, fp = parts[i], parts[i + 1]
        name = fp.split('"')[1]
        pads = [(float(a), float(b), max(float(d1), float(d2 or 0)), min(float(w), float(h)))
                for a, b, w, h, d1, d2 in PAD_RE.findall(fp)]
        pads = [p for p in pads if p[2] >= 0.5]          # leads only: thermal vias stay as they are
        # parts only: mounting holes and the flex's bolt-on terminal tabs (unnamed) stay open
        if pads and name and 'MountingHole' not in name:
            ref = re.search(r'\(property "Reference" "([^"]+)"', fp).group(1)
            fn = os.path.join(MOD, 'plug_%s_%s.wrl' % (tag, ref))
            bottom = re.search(r'\(layer "([^"]+)"', fp).group(1) == 'B.Cu'
            plug(pads, t, bottom).write(fn)
            d = 1; k = 0
            while d:
                c = fp[k]; d += (c == '(') - (c == ')'); k += 1
            k = fp.rfind('\n', 0, k - 1)
            fp = fp[:k + 1] + MODEL_BLOCK % fn + fp[k + 1:]
            n += 1
        out += [sep, fp]
    return ''.join(out), n

def recolour_rigid(s):
    s = re.sub(r'(\(type "Top Solder Mask"\)\s*\(color )"[^"]*"', r'\1"#0B0B0CF2"', s)
    s = re.sub(r'(\(type "Bottom Solder Mask"\)\s*\(color )"[^"]*"', r'\1"#0B0B0CF2"', s)
    s = re.sub(r'(\(type "Top Silk Screen"\)\s*\(color )"[^"]*"', r'\1"#F7F7F7FF"', s)
    s = re.sub(r'(\(type "Bottom Silk Screen"\)\s*\(color )"[^"]*"', r'\1"#F7F7F7FF"', s)
    return s

FLEX_STACKUP = '''		(stackup
			(layer "F.SilkS" (type "Top Silk Screen") (color "#F7F7F7FF"))
			(layer "F.Paste" (type "Top Solder Paste"))
			(layer "F.Mask" (type "Top Solder Mask") (color "#B4650FB0") (thickness 0.025))
			(layer "F.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 1" (type "core") (color "#7A4210FF") (thickness 0.05) (material "Polyimide") (epsilon_r 3.2) (loss_tangent 0.004))
			(layer "B.Cu" (type "copper") (thickness 0.035))
			(layer "B.Mask" (type "Bottom Solder Mask") (color "#B4650FB0") (thickness 0.025))
			(layer "B.Paste" (type "Bottom Solder Paste"))
			(layer "B.SilkS" (type "Bottom Silk Screen") (color "#F7F7F7FF"))
			(copper_finish "ENIG")
			(dielectric_constraints no)
		)
'''

def main():
    jobs = [('bms/hw/bms.kicad_pcb', 'bms.kicad_pcb', 'rigid'),
            ('led/hw/led.kicad_pcb', 'led.kicad_pcb', 'rigid'),
            ('flex/flex.kicad_pcb', 'flex.kicad_pcb', 'flex')]
    for src, dst, kind in jobs:
        s = open(os.path.join(REPO, src)).read()
        s, n = fix_models(s)
        s, npl = add_plugs(s, dst.split('.')[0])
        if kind == 'rigid':
            s = recolour_rigid(s)
        else:
            s = re.sub(r'\n\t\t\(stackup\n.*?\n\t\t\)\n', '\n', s, flags=re.S)
            s = s.replace('\t(setup\n', '\t(setup\n' + FLEX_STACKUP, 1)
        open(os.path.join(WORK, dst), 'w').write(s)
        print(dst, 'models attached:', n, 'hole plugs:', npl)

if __name__ == '__main__':
    main()
