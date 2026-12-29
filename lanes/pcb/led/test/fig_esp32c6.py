"""led_test_esp32c6.png, the full wiring for the ESP32-C6. Run: ~/.venvs/cad/bin/python fig_esp32c6.py"""
import sys, os
sys.path.insert(0, os.path.expanduser('~/agents/rocket-trades/calc'))
from style import plt, check_print_text, INK, INK2
import matplotlib as mpl
mpl.rcParams.update({'savefig.bbox': None, 'savefig.dpi': 260, 'axes.grid': False, 'font.size': 10})
RED, BLUE = '#c00000', '#0050c0'
f, a = plt.subplots(figsize=(5.2, 5.4)); f.subplots_adjust(.01, .01, .99, .93); a.axis('off'); a.set_xlim(0, 10.4); a.set_ylim(0, 10.05)
f.suptitle('ESP32-C6 to LED board: full wiring', fontsize=12, fontweight='bold', y=.985)
def box(x, y, w, h, c): a.add_patch(plt.Rectangle((x, y), w, h, fc=c, ec=INK, lw=1.4, zorder=1))
def wire(p, c, edge=False):
    if edge: a.plot(*zip(*p), color='white', lw=5, solid_joinstyle='round', solid_capstyle='butt', zorder=5)
    a.plot(*zip(*p), color=c, lw=3, solid_joinstyle='round', solid_capstyle='butt', zorder=6)
def T(x, y, s, **k): a.text(x, y, s, **{'ha': 'center', 'va': 'center', 'zorder': 8, **k})
# supply and ESP
box(.6, 7.1, 2.4, 1.9, '#eeeeee'); T(1.55, 8.3, '5 V supply'); T(1.55, 7.8, '1 A limit'); T(2.75, 8.1, '+', fontsize=13); T(.85, 7.35, '−', fontsize=13)
box(.9, 2.6, 2.4, 3.4, '#e3f1e3'); T(2.1, 4.35, 'ESP32-C6\n(on USB)'); T(3.2, 5.5, 'GPIO 2', ha='right'); T(2.7, 2.9, 'GND')
# LED board, back side, connector corner
box(6.1, .6, 4.1, 8.9, '#262626'); T(8.15, 9.1, 'LED board, back', color='white', fontweight='bold')
H = {1: (7.5, 8.1), 2: (9.0, 8.1), 3: (7.5, 6.3), 4: (9.0, 6.3)}
for n, (x, y) in H.items(): a.plot([x], [y], 'o', ms=17, mfc='#dcdce8', mec='#ffd21f', mew=3, zorder=4)
T(6.8, 8.45, '1', color='white'); T(9.65, 8.1, '2', color='white'); T(6.8, 6.3, '3', color='white'); T(9.65, 6.3, '4', color='white')
T(8.25, 5.6, 'J1: leave 3 and 4 empty', color='white')
for y in (4.6, 2.0): a.add_patch(plt.Rectangle((7.65, y-.35), 1.2, .7, fc='#c4c4c4', ec='none', zorder=4))
T(8.25, 3.6, 'F1: use the pad\nfarther from J1', color='white', va='center')
# wires
wire([(3.0, 8.1), (7.5, 8.1)], RED, True); wire([(3.3, 5.5), (4.6, 5.5), (4.6, 7.2), (9.0, 7.2), (9.0, 8.1)], BLUE, True)
wire([(.6, 7.35), (.25, 7.35), (.25, 2.0), (8.25, 2.0)], INK, True); wire([(2.7, 2.6), (2.7, 2.0)], INK)
for x, y, c in ((7.5, 8.1, RED), (9.0, 8.1, BLUE), (8.25, 2.0, INK), (2.7, 2.0, INK)): a.plot([x], [y], 'o', color=c, ms=8, zorder=9)
# diode
a.add_patch(plt.Rectangle((3.9, 7.8), 1.4, .6, fc='#111111', ec='none', zorder=7)); a.add_patch(plt.Rectangle((4.9, 7.8), .2, .6, fc='#dddddd', ec='none', zorder=8))
T(4.55, 9.2, 'diode 1N4007\nif you have one,\nstripe on the right', va='center')
T(4.7, 6.35, 'data', color=BLUE, ha='left'); T(4.5, 2.35, 'ground')
T(5.2, .25, "Don't connect supply + to the ESP. Its power comes from USB.", color=INK2)
check_print_text(f, 'c6'); f.savefig('led_test_esp32c6.png')
