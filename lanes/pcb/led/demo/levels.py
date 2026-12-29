"""Levels of the sand puzzle -> src/levels.h and the same list in web/index.html. python levels.py
S x colour grains: tap in the top row. C x y w h colour need: inside of a cup. R x y w h: rock. L x y w h: hot, eats sand. G x y w h colour: paints sand. Colours: 1 yellow, 2 cyan, 3 pink.
ink.json: ink a level, from what the solver (solve.cpp) needed."""
import json, pathlib, re
LEVELS = [
 ('First pour',   'S 4 1 90|C 14 28 4 5 1 60'),
 ('Roof',         'S 10 1 100|R 6 19 9 1|C 9 28 4 5 1 60'),
 ('Fair shares',  'S 10 1 110|C 2 28 4 5 1 40|C 15 28 4 5 1 40'),
 ('Hot floor',    'S 3 1 110|L 0 17 9 1|L 12 17 9 1|C 2 28 4 5 1 60'),
 ('Paint shop',   'S 5 1 110|G 13 13 5 2 2|R 12 13 1 4|C 3 28 4 5 2 60'),
 ('Under cover',  'S 17 1 120|R 12 10 9 1|L 0 14 3 1|R 3 20 10 1|L 16 20 5 1|C 5 28 4 5 1 60'),
 ('Two taps',     'S 3 1 80|S 17 2 80|R 10 6 1 14|G 7 14 3 2 2|G 11 14 3 2 1|C 2 28 4 5 2 45|C 15 28 4 5 1 45'),
 ('Zigzag',       'S 4 1 120|L 0 12 11 1|L 8 21 13 1|C 11 28 4 5 1 60'),
 ('Half and half','S 13 1 120|G 0 15 7 2 2|R 10 11 2 12|L 15 19 6 1|C 2 28 4 5 2 40|C 15 28 4 5 1 40'),
 ('Three colours','S 10 1 140|G 0 10 5 1 2|G 16 10 5 1 3|C 8 28 4 5 1 35|C 1 28 4 5 2 35|C 15 28 4 5 3 35'),
 ('Free play',    'S 10 0 0'),
]
here = pathlib.Path(__file__).parent
def items(t):
    for p in t.split('|'):
        k, *n = p.split(); n = [int(x) for x in n]
        yield (k, n[0], 0, 1, 1, n[1], n[2]) if k == 'S' else (k, *n[:4], *(n[4:] + [0, 0])[:2])
if __name__ == '__main__':
    f = here / 'ink.json'; ink = json.loads(f.read_text()) if f.exists() else [99] * len(LEVELS)
    flat = [i for _, t in LEVELS for i in items(t)]; at = [0]
    for _, t in LEVELS: at.append(at[-1] + len(list(items(t))))
    (here / 'src/levels.h').write_text('// made by levels.py: the levels of the sand puzzle\n#pragma once\nstruct Item { char t; int8_t x, y, w, h; uint8_t a, b; };\nstatic const Item ITEMS[] = {\n' + ''.join("  {'%s', %d, %d, %d, %d, %d, %d},\n" % i for i in flat) + '};\nstatic const int LEVELS = %d, LAT[] = {%s}, INK[] = {%s};\n' % (len(LEVELS), ', '.join(map(str, at)), ', '.join(map(str, ink))))
    M = (here / 'src/led_map.h').read_text(); xs, ys = [[int(v) for v in re.search(n + r'\[\] = \{([^}]*)', M)[1].split(',')] for n in ('MX', 'MY')]
    gaps = sorted(set(range(714)) - {y * 21 + x for x, y in zip(xs, ys)})
    p = here / 'web/index.html'; s = p.read_text()
    new = 'const LV=' + json.dumps([[n, k, [list(i) for i in items(t)]] for (n, t), k in zip(LEVELS, ink)], separators=(',', ':')) + ',GAP=' + json.dumps(gaps, separators=(',', ':')) + ';'
    if 'const LV=' in s: p.write_text(re.sub(r'const LV=[^\n]*;', lambda _: new, s, count=1))
