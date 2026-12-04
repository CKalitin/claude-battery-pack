#!/usr/bin/env python3
"""Flat-lay group shot: the three top-view renders at one common mm scale."""
import re, sys
from PIL import Image, ImageFilter
H = sys.argv[1]; dst = sys.argv[2]
def edge_bbox(pcb):
    s = open(pcb).read(); xs = []; ys = []
    for blk in re.findall(r'\(gr_(?:line|arc|rect|circle|poly)[^\n]*\n(?:[^\n]*\n){0,12}?[^\n]*\(layer "Edge.Cuts"\)', s):
        for x, y in re.findall(r'\((?:start|end|mid|xy) ([-\d.]+) ([-\d.]+)\)', blk):
            xs.append(float(x)); ys.append(float(y))
    return max(xs) - min(xs), max(ys) - min(ys)
boards = []
for n in ('bms', 'led', 'flex'):
    im = Image.open(f'{H}/work/raw/{n}_top.png').convert('RGBA')
    a = im.getchannel('A'); box = a.point(lambda v: 255 if v > 200 else 0).getbbox()
    wmm, hmm = edge_bbox(f'{H}/work/{n}.kicad_pcb')
    boards.append((n, im.crop(box), (box[2] - box[0]) / wmm))
W, Hh = 4800, 3000
mm = {n: (im.size[0] / p, im.size[1] / p) for n, im, p in boards}
mm['led'] = mm['led'][::-1]                          # LED board turned landscape
g = 30.0                                             # gap, mm
lay_w = max(mm['led'][0] + g + mm['bms'][0], mm['flex'][0])
lay_h = max(mm['led'][1], mm['bms'][1]) + g + mm['flex'][1]
k = min(0.86 * W / lay_w, 0.86 * Hh / lay_h)          # px per mm, same for all boards
src = {n: im for n, im, p in boards}; ppm = {n: p for n, im, p in boards}
src['led'] = src['led'].rotate(90, expand=True)
sc = {n: src[n].resize((round(mm[n][0] * k), round(mm[n][1] * k)), Image.LANCZOS) for n in src}
bg = Image.new('RGB', (W, Hh)); px = bg.load()
for y in range(Hh):
    t = y / (Hh - 1); c = tuple(int(a + (b - a) * t) for a, b in zip((252, 252, 253), (226, 228, 231)))
    for x in range(W): px[x, y] = c
x0 = (W - lay_w * k) / 2; y0 = (Hh - lay_h * k) / 2
top_h = max(mm['led'][1], mm['bms'][1]) * k
pos = {'led': (x0, y0 + (top_h - sc['led'].size[1]) / 2),
       'bms': (x0 + (mm['led'][0] + g) * k, y0 + (top_h - sc['bms'].size[1]) / 2),
       'flex': ((W - sc['flex'].size[0]) / 2, y0 + top_h + g * k)}
pos = {n: (int(x), int(y)) for n, (x, y) in pos.items()}
for n in ('led', 'bms', 'flex'):
    im = sc[n]; a = im.getchannel('A').point(lambda v: 255 if v > 60 else 0)
    sh = Image.new('L', bg.size, 0); sh.paste(a, (pos[n][0] + 14, pos[n][1] + 22))
    sh = sh.filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * 0.45))
    bg.paste(Image.new('RGB', bg.size, (40, 42, 48)), (0, 0), sh)
    im.putalpha(a); bg.paste(im, pos[n], im)
bg = bg.resize((2400, 1500), Image.LANCZOS)
bg.save(dst, quality=93, subsampling=0, optimize=True); print(dst, bg.size)
