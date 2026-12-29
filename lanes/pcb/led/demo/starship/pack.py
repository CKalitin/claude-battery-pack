"""LED frames of all scenes -> starship.bin (see src/cfilm.h).  python pack.py WORK OUT.bin
Rounding: a value changes only when the picture has moved clearly past it, so nothing flickers between two steps; dim values get a fixed grain so that the sky has no bands."""
import sys, pathlib, struct, zlib, re
import numpy as np
W, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); KEY, FPS, GAIN = 50, 25, 1.0
h = (pathlib.Path(__file__).parent.parent / 'src/led_map.h').read_text(); MX, MY = [np.array(eval('[' + re.search(n + r'\[\] = \{([^}]*)', h)[1] + ']')) for n in ('MX', 'MY')]
L = np.concatenate([np.fromfile(W / f'led_{s}.f32', np.float32).reshape(-1, 34, 21, 3) for s in (0, 1, 2, 3, 4)])[:, MY, MX] * GAIN
g = np.modf(52.9829189 * np.modf(.06711056 * MX + .00583715 * MY)[0])[0][:, None] - .5     # fixed grain, one per LED
Q = np.zeros(L.shape, np.uint8); now = np.zeros(L.shape[1:], np.float32)
for i, f in enumerate(L):
    want = f + g * .8 * np.clip(1.6 - f / 5, 0, 1) * np.clip(f * 2, 0, 1); d = np.abs(want - now); new = np.floor(want + .5); step = .56 + .012 * now
    now = np.where((d > step) | (f < .02), new, now); Q[i] = np.clip(now, 0, 255)
P = Q.transpose(0, 2, 1).reshape(len(Q), -1); blocks = []
for a in range(0, len(P), KEY):
    b = P[a:a + KEY].copy(); b[1:] -= P[a:a + KEY][:-1]; best = None
    for st in (zlib.Z_DEFAULT_STRATEGY, zlib.Z_FILTERED): z = zlib.compressobj(9, zlib.DEFLATED, -15, 9, st); r = z.compress(b.tobytes()) + z.flush(); best = r if best is None or len(r) < len(best) else best
    blocks.append(best)
pos = [16 + 4 * (len(blocks) + 1)]
for b in blocks: pos.append(pos[-1] + len(b))
data = b'CFM1' + struct.pack('<III', len(P), FPS, KEY) + struct.pack(f'<{len(pos)}I', *pos) + b''.join(blocks); out.write_bytes(data)
Q.tofile(W / 'packed.raw'); s = Q.astype(int).sum((1, 2)); print(f'{len(P)} frames, {len(P) / FPS:.1f} s, {len(data)} bytes, largest 2 s block {max(map(len, blocks))}; light {s.max() / 51000:.2f} A at most (frame {s.argmax()}), {s.mean() / 51000:.2f} A mean; brightest value {Q.max()}; LEDs changing a frame {(np.diff(Q.astype(int), axis=0) != 0).any(2).mean() * 100:.0f} %')
