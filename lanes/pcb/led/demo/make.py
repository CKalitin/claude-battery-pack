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
(here / 'badapple.bin').write_bytes((q[:, ::2] | q[:, 1::2] << 4).tobytes()); print('film', q.shape[0], 'frames', q.shape[0] * ((N + 1) // 2), 'bytes')
subprocess.run(['g++', '-O2', '-Wall', '-o', out / 'preview', here / 'preview.cpp'], check=True)
subprocess.run([out / 'preview', here / 'badapple.bin', out], check=True)
