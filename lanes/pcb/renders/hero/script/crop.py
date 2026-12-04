#!/usr/bin/env python3
"""crop.py IMG NAME x0 y0 x1 y1 [NAME x0 y0 x1 y1 ...]: full-res crops (2x upscaled) to crops/<img>_<NAME>.png"""
import sys, os
from PIL import Image
img = sys.argv[1]; base = os.path.splitext(os.path.basename(img))[0]
im = Image.open(img); a = sys.argv[2:]
for i in range(0, len(a), 5):
    n, *b = a[i:i + 5]; b = list(map(int, b))
    c = im.crop(b); c = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
    c.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'crops', f'{base}_{n}.png'))
