"""Draw overall dimensions on the three ortho renders (scale from ortho_scale; blender ortho_scale = the longer image side)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out_tower17", "img_blender")
import tower17 as t
X0, X1 = t.XR - t.PT, t.XF + t.PT; Y = t.PW / 2; Z0, Z1 = t.PZ0 - 1.59, t.PZ1
F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s) if os.path.exists("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf") else ImageFont.load_default()
def run(name, scale, fx, fz, a0, a1, b0, b1, la, lb, flipx=False):
    im = Image.open(os.path.join(D, f"v17c_{name}.png")).convert("RGB"); W, H = im.size; k = max(W, H) / scale; d = ImageDraw.Draw(im)
    U = lambda a: W / 2 + (a - fx) * k * (-1 if flipx else 1)
    V = lambda b: H / 2 - (b - fz) * k
    def line(p, q, txt, off, vert):
        d.line([p, q], fill="#ffd24a", width=3)
        for (x, y) in (p, q): d.line([(x - 8, y) if vert else (x, y - 8), (x + 8, y) if vert else (x, y + 8)], fill="#ffd24a", width=3)
        m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); d.text((m[0] + (12 if vert else -60), m[1] + (-12 if vert else (off if p[1] > 60 else 6))), txt, fill="#ffd24a", font=F(30))
    xs = sorted((U(a0), U(a1))); y = V(b1) - 45; line((xs[0], y), (xs[1], y), f"{la} mm", -42, False)
    x = xs[1] + 45; line((x, V(b1)), (x, V(b0)), f"{lb} mm", 0, True)
    im.save(os.path.join(D, f"v17c_{name}_dim.png")); print(name, W, H, round(k, 3))
L, Wd, Ht = X1 - X0, 2 * Y, Z1 - Z0
run("ortho_front", 470, 0, 187, -Y, Y, Z0, Z1, f"{Wd:.1f}", f"{Ht:.1f}")
run("ortho_side", 520, 4, 187, X0, X1, Z0, Z1, f"{L:.1f}", f"{Ht:.1f}")
run("ortho_top", 470, 4, 0, X0, X1, -Y, Y, f"{L:.1f}", f"{Wd:.1f}")
