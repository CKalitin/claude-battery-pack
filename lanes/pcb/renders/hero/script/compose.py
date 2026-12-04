#!/usr/bin/env python3
"""Composite a transparent KiCad render onto a light studio backdrop, fit the
board to ~80 % of a 2400 px frame, deepen the floor shadow, save JPG."""
import sys
from PIL import Image, ImageFilter
src, dst = sys.argv[1], sys.argv[2]
fill = float(sys.argv[3]) if len(sys.argv) > 3 else 0.80
W, H = 2400, 1500
im = Image.open(src).convert('RGBA')
a = im.getchannel('A')
# v3: the floor shadow comes from a second render of the same view with KiCad's post-processing on
# (argv[4]); the board itself comes from the clean render (post-processing off, no sawtooth).
sa = Image.open(sys.argv[4]).getchannel('A') if len(sys.argv) > 4 else a
# deepen KiCad's faint floor shadow (alpha < ~40) so it reads on a light floor
# split into board (opaque) and shadow (faint); soften the shadow so it reads
# as a studio contact shadow rather than a hard offset slab
board_mask = a.point(lambda v: v if v > 60 else 0)
shadow = sa.point(lambda v: 0 if v > 60 else min(255, int(v * 3.2)))
shadow = shadow.filter(ImageFilter.GaussianBlur(radius=max(4, im.size[0] // 300)))
sh = Image.new('RGBA', im.size, (40, 42, 48, 0)); sh.putalpha(shadow)
im.putalpha(board_mask)
im = Image.alpha_composite(sh, im)
box = a.point(lambda v: 255 if v > 200 else 0).getbbox()        # the board itself
bw, bh = box[2] - box[0], box[3] - box[1]
s = min(W * fill / bw, H * fill / bh)
pad = 0.5 * (1 / fill - 1)
cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
crop = im.crop((int(cx - W / 2 / s), int(cy - H / 2 / s), int(cx + W / 2 / s), int(cy + H / 2 / s)))
crop = crop.resize((W, H), Image.LANCZOS)
# backdrop: soft vertical gradient, near-white to light grey
bg = Image.new('RGB', (W, H))
top, bot = (252, 252, 253), (226, 228, 231)
px = bg.load()
for y in range(H):
    t = y / (H - 1); c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
    for x in range(W): px[x, y] = c
bg.paste(crop, (0, 0), crop)
bg.save(dst, quality=93, subsampling=0, optimize=True)
print(dst, 'scale %.2f' % s)
