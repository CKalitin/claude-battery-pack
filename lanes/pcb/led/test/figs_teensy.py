"""led_test_teensy.png and led_test_levels.png. Run: ~/.venvs/cad/bin/python figs_teensy.py"""
import sys, os
sys.path.insert(0, os.path.expanduser('~/agents/rocket-trades/calc'))
from style import plt, check_print_text, INK, INK2
import matplotlib as mpl
mpl.rcParams.update({'savefig.bbox': None, 'savefig.dpi': 260, 'axes.grid': False, 'font.size': 10})
RED, BLUE = '#c00000', '#0050c0'
f, a = plt.subplots(figsize=(5.2, 4.6)); f.subplots_adjust(.01, .01, .99, .92); a.axis('off'); a.set_xlim(0, 10.4); a.set_ylim(0, 8.5)
f.suptitle('Teensy to LED board: three wires and a diode', fontsize=12, fontweight='bold', y=.98)
def box(x, y, w, h, c): a.add_patch(plt.Rectangle((x, y), w, h, fc=c, ec=INK, lw=1.4, zorder=3))
def wire(p, c): a.plot(*zip(*p), color=c, lw=3, solid_joinstyle='round', solid_capstyle='butt', zorder=2)
def dot(x, y, c): a.plot([x], [y], 'o', color=c, ms=8, zorder=5)
box(.7, 6.1, 2.6, 1.9, '#eeeeee'); a.text(1.75, 7.05, '5 V supply\n1 to 2 A', ha='center', va='center', zorder=4)
box(1.0, 2.2, 2.3, 2.6, '#e3f1e3'); a.text(1.95, 3.5, 'Teensy 4.1\n(on USB)', ha='center', va='center', zorder=4)
box(7.3, .5, 2.9, 7.5, '#262626'); a.text(8.95, 7.6, 'LED board', ha='center', va='center', color='white', fontweight='bold', zorder=4)
wire([(3.3, 7.0), (7.7, 7.0)], RED); wire([(3.3, 4.2), (7.7, 4.2)], BLUE)
wire([(.7, 6.5), (.3, 6.5), (.3, 1.2), (7.7, 1.2)], INK); wire([(2.9, 2.2), (2.9, 1.2)], INK); dot(2.9, 1.2, INK)
a.text(3.2, 7.0, '+', ha='right', va='center', fontsize=13, zorder=4); a.text(.82, 6.45, '−', ha='left', va='center', fontsize=13, zorder=4)
a.text(3.2, 4.2, 'pin 2', ha='right', va='center', zorder=4); a.text(2.9, 2.45, 'GND', ha='center', va='center', zorder=4)
for y, c, t in ((7.0, RED, 'J1, hole 1'), (4.2, BLUE, 'J1, hole 2'), (1.2, '#888888', 'F1, pad\nfarther\nfrom J1')):
    a.plot([7.7], [y], 'o', ms=12, mfc=c, mec='#ffd21f', mew=2.5, zorder=5); a.text(8.1, y, t, color='white', va='center', zorder=4)
a.add_patch(plt.Rectangle((4.55, 6.7), 1.5, .6, fc='#111111', ec='#111111', zorder=4)); a.add_patch(plt.Rectangle((5.65, 6.7), .2, .6, fc='#dddddd', ec='none', zorder=5))
a.text(5.25, 7.45, 'diode 1N4007', ha='center', va='bottom')
a.text(4.95, 5.75, 'stripe on the\nLED board side', ha='center', va='center', color=INK2); a.plot([5.6, 5.75], [6.2, 6.66], color=INK2, lw=1, zorder=6)
a.text(5.3, 4.4, 'data, 3.3 V', ha='center', va='bottom', color=BLUE); a.text(5.3, 1.4, 'ground', ha='center', va='bottom')
check_print_text(f, 'teensy'); f.savefig('led_test_teensy.png'); plt.close(f)

f, ax = plt.subplots(1, 2, figsize=(5.2, 3.0), sharey=True); f.subplots_adjust(.12, .13, .98, .78, wspace=.12)
f.suptitle('The diode lowers what counts as "high"', fontsize=12, fontweight='bold', y=.98)
for x, v, t in ((ax[0], 5.0, 'No diode'), (ax[1], 4.2, 'With diode')):
    need = .7*v; ok = 3.3 >= need
    x.bar([0], [v-need], bottom=need, color='#bfe3c6', width=1.6); x.axhline(3.3, color=BLUE, lw=2.6, zorder=4)
    x.text(0, (need+v)/2 + (.12 if ok else 0), f'LED sees "high"\n{need:.1f} to {v:.1f} V', ha='center', va='center')
    x.text(0, 2.45, 'Teensy data 3.3 V', ha='center', va='center', color=BLUE); x.plot([0, 0], [2.65, 3.27], color=BLUE, lw=1)
    x.set_title(f'{t}: {"works" if ok else "not sure"}', fontsize=11, color='#008a17' if ok else RED); x.set_xlim(-.9, .9); x.set_xticks([]); x.set_ylim(2, 5.2); x.set_yticks([2, 3, 4, 5]); x.set_yticklabels(['2 V', '3 V', '4 V', '5 V'])
check_print_text(f, 'levels'); f.savefig('led_test_levels.png')
