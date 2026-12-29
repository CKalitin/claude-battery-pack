"""Pictures to check: python look.py WORK OUT.png scene:step or scene:f1,f2,...  -> LED view (top) and fine view (below) of each frame"""
import sys, re, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.'); here = pathlib.Path(__file__).parent
h = (here.parent / 'src/led_map.h').read_text(); MX, MY = [np.array(eval('[' + re.search(n + r'\[\] = \{([^}]*)', h)[1] + ']')) for n in ('MX', 'MY')]
has = np.zeros((34, 21), bool); has[MY, MX] = True
def dots(S):
    yy, xx = np.mgrid[:S, :S]; c = (S - 1) / 2; return np.clip((S * .37) - np.hypot(xx - c, yy - c) + .5, 0, 1)
def pic(f, S=14, gain=55):                              # the board: round dots, gaps black, gamma because an LED looks far brighter than its value
    v = np.clip(f / gain, 0, 1) ** (1 / 1.7) * 235 * has[..., None] + has[..., None] * 9
    return np.clip(np.einsum('ijc,kl->ikjlc', v, dots(S)).reshape(34 * S, 21 * S, 3), 0, 255).astype(np.uint8)
FONT = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s)
if __name__ == '__main__':
    sc, wh = sys.argv[3].split(':'); cut = lambda a, *q: a[:len(a) // int(np.prod(q)) * int(np.prod(q))].reshape(-1, *q); L = cut(np.fromfile(W / f'led_{sc}.f32', np.float32), 34, 21, 3); R = cut(np.memmap(W / f'fine_{sc}.rgb', np.uint8), 272, 168, 3); L = L[:len(R)]
    hd = open(W / 'frames.txt').readline().split(); fr = np.loadtxt(W / 'frames.txt', skiprows=1); fr = fr[fr[:, 0] == int(sc)]; k = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    idx = [int(q) for q in wh.split(',')] if ',' in wh else list(range(0, len(L) * k, int(wh)))
    idx = [i for i in idx if i // k < len(L)]; S = 9; w, ht = 21 * S, 34 * S; A = Image.new('RGB', (len(idx) * (w + 8), 2 * ht + 40), 'white'); d = ImageDraw.Draw(A)
    for n, i in enumerate(idx):
        A.paste(Image.fromarray(pic(np.round(L[i // k]), S)), (n * (w + 8), 0)); A.paste(Image.fromarray(R[i // k]).resize((w, ht)), (n * (w + 8), ht + 6)); d.text((n * (w + 8) + 4, 2 * ht + 12), f'{i}: T {fr[i, 1]:.1f}, {L[i // k][MY, MX].sum() / 51000:.2f} A', fill='black', font=FONT(14))
    A.save(sys.argv[2])
