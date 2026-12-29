"""Makes src/led_map.h, badapple.bin and the preview pictures.
usage: python make.py bad_apple.mp4 OUTDIR   (the film and badapple.bin are not in the repo)"""
import csv, subprocess, sys, pathlib
import numpy as np
here = pathlib.Path(__file__).parent; vid, out = sys.argv[1], pathlib.Path(sys.argv[2])
R = list(csv.DictReader(open(here / '../revc/led_map.csv')))
x = np.array([int(r['j']) for r in R]); y = np.array([33 - int(r['k']) for r in R]); N = len(R)
(here / 'src/led_map.h').write_text('// made by make.py from ../revc/led_map.csv: column and row of each LED, in chain order\n#pragma once\n#include <stdint.h>\n'
    f'static const int N = {N};\nstatic const uint8_t MX[] = {{{",".join(map(str, x))}}};\nstatic const uint8_t MY[] = {{{",".join(map(str, y))}}};\n')
# film: 31 of 34 columns, one row cropped at top and bottom; on its side, so film column = y and film row = 20 - x
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', vid, '-vf', 'fps=30,format=gray,scale=31:23:flags=area,crop=31:21,pad=34:21:1:0:black',
                      '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE, check=True).stdout
v = np.frombuffer(raw, np.uint8).reshape(-1, 21, 34)[:, 20 - x, y].astype(float)
q = np.clip((v - 20) / (235 - 20) * 15 + 0.5, 0, 15).astype(np.uint8)
q = np.pad(q, ((0, 0), (0, N % 2)))
b = (q[:, ::2] | q[:, 1::2] << 4).astype(np.uint8); (out / 'film4.raw').write_bytes(b.tobytes())
KEY = 150                                               # packing, see src/film.h
def pack(r):
    o, i, n = bytearray(), 0, len(r)
    while i < n:
        j = i
        while j < n and j - i < 128 and r[j] == 0: j += 1
        if j - i >= 2 or (j == n and j > i): o.append(127 + j - i); i = j; continue
        j = i
        while j < n and j - i < 128 and not (r[j] == 0 and (j + 1 == n or r[j + 1] == 0)): j += 1
        o.append(j - i - 1); o += r[i:j]; i = j
    return o
x_ = b.copy(); x_[1:] ^= b[:-1]; x_[::KEY] = b[::KEY]
keys = -(-len(b) // KEY); body = bytearray(); at = []
for i, r in enumerate(x_):
    if i % KEY == 0: at.append(4 + 4 * keys + len(body))
    body += pack(r.tobytes())
(here / 'badapple.bin').write_bytes(np.array([len(b)] + at, '<u4').tobytes() + body)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-vn', '-map_metadata', '-1', '-ac', '2', '-ar', '44100', '-c:a', 'libmp3lame', '-b:a', '160k', here / 'web/music.mp3'], check=True)
subprocess.run(['g++', '-O2', '-Wall', '-o', out / 'preview', here / 'preview.cpp'], check=True)
subprocess.run([out / 'preview', here / 'badapple.bin', out], check=True)
