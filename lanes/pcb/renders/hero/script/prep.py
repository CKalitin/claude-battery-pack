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
    def __init__(self): self.parts = []          # (color, spec, verts, faces)
    def add(self, col, verts, faces, spec=0.2, shin=0.3, transp=0.0):
        self.parts.append((col, spec, shin, transp, verts, faces))
    def box(self, x0, x1, y0, y1, z0, z1, col, **k):
        v = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
        f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
        self.add(col, v, f, **k)
    def cyl_x(self, x0, x1, yc, zc, r, col, n=28, **k):
        v = []
        for x in (x0, x1):
            for i in range(n):
                a = 2 * math.pi * i / n
                v.append((x, yc + r * math.cos(a), zc + r * math.sin(a)))
        f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        f.append(tuple(range(n - 1, -1, -1))); f.append(tuple(range(n, 2 * n)))
        self.add(col, v, f, **k)
    def write(self, path):
        s = ['#VRML V2.0 utf8']
        for col, spec, shin, tr, verts, faces in self.parts:
            pts = ', '.join('%.4f %.4f %.4f' % (x / 2.54, y / 2.54, z / 2.54) for x, y, z in verts)
            idx = ', '.join(', '.join(str(i) for i in fc) + ', -1' for fc in faces)
            c = '%.3f %.3f %.3f' % col
            s.append('Shape { appearance Appearance { material Material { diffuseColor %s '
                     'specularColor %.2f %.2f %.2f shininess %.2f transparency %.2f ambientIntensity 0.3 } } '
                     'geometry IndexedFaceSet { creaseAngle 0.5 coord Coordinate { point [ %s ] } coordIndex [ %s ] } }'
                     % (c, spec, spec, spec, shin, tr, pts, idx))
        open(path, 'w').write('\n'.join(s) + '\n')

def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
NYLON, DARK, TIN, BLACK = hexc('E4DBC4'), hexc('2A2825'), hexc('C9CCD0'), hexc('151515')
GLASS, CAP, WHITE = hexc('DCE6EA'), hexc('D8D8D8'), hexc('F4F4F2')

def minifit(ncol):
    # 5569 horizontal, front-side footprint coords: body x -2.7..4.2(n-1)+2.7, fab y -13.9..-1.1
    m = Mesh(); x1 = 4.2 * (ncol - 1) + 2.7
    H = 12.9
    m.box(-2.7, x1, 1.1, 13.9, 0.0, H, NYLON, spec=0.15, shin=0.2)
    # mating face at model y = 13.9: dark square cavities, 2 rows
    for c in range(ncol):
        xc = 4.2 * c
        for zc in (H * 0.30, H * 0.30 + 4.2):
            m.box(xc - 1.6, xc + 1.6, 13.9, 13.95, zc - 1.6, zc + 1.6, DARK, spec=0.05)
    # latch ramp on top
    xm = (-2.7 + x1) / 2
    m.box(xm - 1.6, xm + 1.6, 8.5, 13.9, H, H + 1.2, NYLON, spec=0.15)
    # rear pin row stubs
    for c in range(ncol):
        for yy in (0.0, 5.5):
            m.box(4.2 * c - 0.32, 4.2 * c + 0.32, -yy - 0.32, -yy + 0.32, 0, 0.8, TIN, spec=0.6)
    return m

def keystone3517():
    # pads at x 0, 6.76 (clip 1) and 16.35, 23.11 (clip 2); body x 0.255..22.855
    m = Mesh()
    for xa, xb in ((0.255, 6.505), (16.605, 22.855)):
        m.box(xa, xb, -3.175, 3.175, 0, 0.5, TIN, spec=0.7, shin=0.6)
        for s in (-1, 1):
            y0, y1 = sorted((s * 3.175, s * 2.75))
            m.box(xa + 0.6, xb - 0.6, y0, y1, 0, 6.2, TIN, spec=0.7, shin=0.6)
    m.cyl_x(1.55, 6.3, 0, 5.0, 2.6, CAP, spec=0.8, shin=0.7)
    m.cyl_x(16.8, 21.55, 0, 5.0, 2.6, CAP, spec=0.8, shin=0.7)
    m.cyl_x(6.3, 16.8, 0, 5.0, 2.45, GLASS, spec=0.9, shin=0.9, transp=0.35)
    m.cyl_x(6.3, 16.8, 0, 5.0, 0.15, hexc('8A6A3A'))          # fuse wire
    return m

def wroom1u():
    m = Mesh()
    m.box(-9, 9, -9.6, 9.6, 0, 0.8, hexc('1B1B1B'), spec=0.2)
    m.box(-8.4, 8.4, -9.0, 4.6, 0.8, 3.1, hexc('A7ABB0'), spec=0.6, shin=0.5)   # shield can
    m.box(4.7, 7.3, 5.84, 8.44, 0.8, 2.05, hexc('D4AF37'), spec=0.8)            # U.FL
    return m

def pixel2020():
    m = Mesh()
    m.box(-1, 1, -1, 1, 0, 0.62, WHITE, spec=0.2)
    m.box(-0.82, 0.82, -0.82, 0.82, 0.62, 0.84, hexc('F2EFE2'), spec=0.9, shin=0.9, transp=0.25)
    m.box(-0.25, 0.25, -0.25, 0.25, 0.60, 0.66, hexc('3A3A3A'))
    return m

def blk(w, l, h, col=BLACK):
    m = Mesh(); m.box(-w / 2, w / 2, -l / 2, l / 2, 0, h, col, spec=0.25); return m

def fuse2410():
    m = Mesh(); m.box(-2.6, 2.6, -1.25, 1.25, 0, 1.2, hexc('E8E2D0'), spec=0.2)
    for s in (-1, 1): m.box(s * 2.6 - 0.45, s * 2.6 + 0.45, -1.27, 1.27, 0, 1.22, TIN, spec=0.7)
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
        if kind == 'rigid':
            s = recolour_rigid(s)
        else:
            s = re.sub(r'\n\t\t\(stackup\n.*?\n\t\t\)\n', '\n', s, flags=re.S)
            s = s.replace('\t(setup\n', '\t(setup\n' + FLEX_STACKUP, 1)
        open(os.path.join(WORK, dst), 'w').write(s)
        print(dst, 'models attached:', n)

if __name__ == '__main__':
    main()
