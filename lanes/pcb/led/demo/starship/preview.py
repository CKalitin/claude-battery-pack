"""Previews from the packed film (what the board gets): python preview.py WORK OUTDIR -> led_demo_starship.png, led_demo_starship.mp4; and measures the picture against the real sizes."""
import sys, json, pathlib, subprocess
import numpy as np
from PIL import Image, ImageDraw
from look import pic, MX, MY, FONT
W, O = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); FPS = 25
Q = np.fromfile(W / 'packed.raw', np.uint8).reshape(-1, 617, 3); hd = open(W / 'frames.txt').readline().split(); fr = np.loadtxt(W / 'frames.txt', skiprows=1); assert len(fr) == len(Q)
fine = [np.memmap(W / f'fine_{s}.rgb', np.uint8, mode='r').reshape(-1, 272, 168, 3) for s in range(5)]; first = [int(np.argmax(fr[:, 0] == s)) for s in range(5)]
def led(i, S): f = np.zeros((34, 21, 3)); f[MY, MX] = Q[i]; return Image.fromarray(pic(f, S, 70))
def ren(i): s = int(fr[i, 0]); return Image.fromarray(np.asarray(fine[s][i - first[s]]))
def clock(i):                                           # time since liftoff
    s, T = int(fr[i, 0]), fr[i, 1]
    if s == 3: T = 22 * 3600 + 10 * 60 + 1 + T
    if s == 4: T = 22 * 3600 + 32 * 60 + 9 + T
    a = abs(T); m = f'{int(a // 60 % 60):02d}:{int(a % 60):02d}'; return ('T-' if T < 0 else 'T+') + (f'{int(a // 3600)}:' if a >= 3600 else '') + m
f1 = lambda T, s=None: int(np.argmax((fr[:, 0] <= 2) & (fr[:, 1] >= T))); f4 = lambda T: int(np.argmax((fr[:, 0] == 4) & (fr[:, 1] >= T)))
KEYS = [(f1(-10), 'Water deluge'), (f1(-1.2), 'Engines starting'), (f1(2.6), 'Liftoff'), (f1(5.6), 'Steam lit by 33 engines'), (f1(9.0), 'Tower cleared'), (f1(57), 'After max Q'), (f1(100), 'In sunlight, 30 km'), (f1(140.35), 'Hot staging, 64 km'),
        (f1(152), 'Boostback burn'), (f1(369), 'Landing burn, 13 engines'), (f1(381), 'Coming in, 3 engines'), (f1(388.4), 'Booster caught'), (first[3] + 66, 'Re-entry, 68 km'), (f4(-15.3), 'Ship flips'), (f4(-.4), 'Ship caught')]
S = 14; w, h = 21 * S, 34 * S; gap, tx = 26, 78; sheet = Image.new('RGB', (5 * (w + gap) + gap, 3 * (h + tx + gap) + gap), 'white'); d = ImageDraw.Draw(sheet)
for k, (i, t) in enumerate(KEYS):
    x, y = gap + k % 5 * (w + gap), gap + k // 5 * (h + tx + gap); sheet.paste(led(i, S), (x, y)); d.text((x + 2, y + h + 8), clock(i), fill='black', font=FONT(30)); d.text((x + 2, y + h + 46), t, fill='#333', font=FONT(20))
sheet.save(O / 'led_demo_starship.png')
if len(sys.argv) < 4:
    S = 24; w, h = 21 * S, 34 * S; WW, HH = 2 * w + 90, h + 130
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{WW}x{HH}', '-r', str(FPS), '-i', '-', '-pix_fmt', 'yuv420p', '-crf', '20', '-movflags', '+faststart', O / 'led_demo_starship.mp4'], stdin=subprocess.PIPE)
    for i in range(len(Q)):
        A = Image.new('RGB', (WW, HH), 'white'); d = ImageDraw.Draw(A); A.paste(led(i, S), (30, 70)); A.paste(ren(i).resize((w, h), Image.LANCZOS), (w + 60, 70)); d.text((30, 18), 'What the LED board shows', fill='black', font=FONT(28)); d.text((w + 60, 18), 'The simulation behind it', fill='black', font=FONT(28)); d.text((30, h + 80), clock(i), fill='black', font=FONT(34)); p.stdin.write(A.tobytes())
    p.stdin.close(); p.wait()
# --- sizes, measured in the picture of the quiet pad
i = 40; s = fr[i, hd.index('s')]; x0, z0 = fr[i, 2], fr[i, 3]; A = np.asarray(ren(i)).astype(float).sum(2); px = s / 8; X = lambda c: x0 + c * px; Z = lambda r: z0 - r * px
cx = int(round((0 - x0) / px)); colm = A[:, cx]; sky = np.median(A[:, :20], axis=1); on = np.where(colm > sky + 150)[0]; row = A[int((z0 - 45) / px)]; ro = np.where(row[cx - 15:cx + 15] > row[cx - 40] + 150)[0] + cx - 15
tc = int(round((-30 - x0) / px)); band = A[:, tc - 14:tc + 15]; mid = A[int((z0 - 60) / px), :cx - 20]; to = np.where(mid > np.median(mid[:40]) + 60)[0]; tt = np.where(A[:, tc - 9] > sky + 60)[0]
print(f'scale {s:.2f} m per LED, {px:.3f} m per sample; measured, +-{px:.1f} m:'); print(f'  nose at {Z(on[0]):.1f} m, engine end at {15.4:.1f} m: height {Z(on[0]) - 15.4:.1f} m (real 124.4); width {(ro[-1] - ro[0] + 1) * px:.1f} m (9.0); tower top {Z(tt[0]):.1f} m (146); tower width {(to[-1] - to[0] + 1) * px:.1f} m (12, estimate); tower axis to vehicle axis {(ro[0] + ro[-1]) / 2 * px - (to[0] + to[-1]) / 2 * px:.1f} m (30, estimate)')
print(json.dumps({t: [round(i / FPS, 1), clock(i)] for i, t in KEYS}))
