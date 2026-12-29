"""Draws the preview: python look.py OUTDIR -> sheet pictures and led_demo_preview.mp4"""
import re, subprocess, sys, pathlib
import numpy as np
from PIL import Image
o = pathlib.Path(sys.argv[1]); h = (pathlib.Path(__file__).parent / 'src/led_map.h').read_text()
MX, MY = [np.array(eval('[' + re.search(n + r'\[\] = \{([^}]*)', h)[1] + ']')) for n in ('MX', 'MY')]
has = np.zeros((34, 21), bool); has[MY, MX] = True
load = lambda n: np.fromfile(o / f'{n}.raw', np.uint8).reshape(-1, 34, 21, 3)
S = 14; d = np.zeros((S, S)); yy, xx = np.mgrid[:S, :S]; d[(xx - 6.5) ** 2 + (yy - 6.5) ** 2 < 26] = 1
def pic(f, gain):                                       # an LED looks far brighter than its value: gamma for the screen
    v = (np.clip(f / gain, 0, 1) ** (1 / 1.7) * 235 + 0)[..., None, None, :] * np.ones((1, 1, S, S, 1))
    v = v * d[None, None, :, :, None] + (has[..., None, None, None] * d[None, None, :, :, None]) * 20
    return np.clip(v.transpose(0, 2, 1, 3, 4).reshape(34 * S, 21 * S, 3), 0, 255).astype(np.uint8)
F, P, B, G = load('fire'), load('pac'), load('film'), load('games')
def sheet(name, ims, cols):
    h, w = ims[0].shape[:2]; r = -(-len(ims) // cols); A = np.full((r * (h + 10), cols * (w + 10), 3), 255, np.uint8)
    for i, m in enumerate(ims): A[i // cols * (h + 10):i // cols * (h + 10) + h, i % cols * (w + 10):i % cols * (w + 10) + w] = m
    Image.fromarray(A).save(o / name)
sheet('s_games.png', [pic(G[n], 55) for n in range(15)], 5)
sheet('s_alien.png', [pic(G[n], 55) for n in range(15, 25)], 5)
sheet('s_runner.png', [pic(G[n], 55) for n in range(25, 50)], 9)
sheet('s_firefly.png', [pic(G[n], 55) for n in range(50, 60)], 5)
sheet('s_night.png', [pic(G[n], 55) for n in range(60, 75)], 5)
sheet('s_battle.png', [pic(G[n], 55) for n in range(75, 90)], 5)
sheet('s_sand.png', [pic(G[n], 55) for n in range(90, len(G))], 9)
land = lambda m: np.rot90(m)                            # board on its side, wire end left
sheet('s_fire.png', [pic(F[n], 45) for n in (60, 100, 101, 180, 300)], 5)
sheet('s_pac.png', [pic(P[min(n, len(P) - 1)], 60) for n in (30, 300, 700, 1100, 1500, 2000, 2600, 3200, 3800, len(P) - 40)], 5)
sheet('s_film.png', [land(pic(B[n], 24)) for n in [0, 1, 2] + [3 + int(30 * t) for t in (4, 12, 20, 28, 37, 45, 60, 75, 90, 105, 120, 150, 180)]], 4)
if len(sys.argv) > 2:
    H = 34 * S; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{H}x{H}', '-r', '30', '-i', '-', '-pix_fmt', 'yuv420p', '-crf', '20', o / 'led_demo_preview.mp4'], stdin=subprocess.PIPE)
    def put(m): A = np.full((H, H, 3), 255, np.uint8); y, x = (H - m.shape[0]) // 2, (H - m.shape[1]) // 2; A[y:y + m.shape[0], x:x + m.shape[1]] = m; p.stdin.write(A.tobytes())
    for t in range(8 * 30): put(pic(F[40 + int(t / 30 / .045)], 45))
    for t in range(30 * 30): put(pic(P[min(len(P) - 1, int(t / 30 / .025))], 60))
    for t in range(20 * 30): put(land(pic(B[3 + 30 * 28 + t], 24)))
    p.stdin.close(); p.wait()
