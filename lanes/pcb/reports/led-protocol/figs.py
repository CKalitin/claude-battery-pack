"""Figures for led-protocol.md. Run: ~/.venvs/cad/bin/python figs.py"""
import sys, os
sys.path.insert(0, os.path.expanduser('~/agents/rocket-trades/calc'))
from style import plt, check_print_text, INK, INK2
import matplotlib as mpl
mpl.rcParams.update({'savefig.bbox': None, 'savefig.dpi': 260, 'axes.grid': False, 'font.size': 10, 'axes.titlesize': 11})
B, O, G, R, V = '#257de0', '#e0601a', '#008a17', '#d92f2f', '#6a4ce2'   # 0 bit, 1 bit, green byte, red byte, the moment the LED looks
HI = {0: .3, 1: .9}; T, LOOK = 1.2, .6
def save(f, n): check_print_text(f, n); f.savefig(f'fig/{n}.png'); plt.close(f)
def fig(h, title, n=1, **k):
    f, a = plt.subplots(n, 1, figsize=(5.2, h), **k); f.suptitle(title, fontsize=11.5, fontweight='bold', y=.985, linespacing=1.1); return f, a
def pulses(ax, seq, end, lw=2.4):
    """seq: (start, high time, colour). Draws the wire, low between the pulses."""
    ax.plot([-.2, seq[0][0]], [0, 0], color=INK2, lw=lw)
    for i, (t, h, c) in enumerate(seq):
        nxt = seq[i+1][0] if i+1 < len(seq) else end
        ax.plot([t, t, t+h, t+h, nxt], [0, 1, 1, 0, 0], color=c, lw=lw, solid_joinstyle='miter')
def look(ax, t, high, top=1.12):
    ax.plot([t, t], [-.12, top], color=V, lw=1.3, ls=(0, (4, 2.5)), zorder=5); ax.plot([t], [1 if high else 0], 'o', color=V, ms=7.5, zorder=6)
def span(ax, x0, x1, y, t, c=INK, **k):
    ax.annotate('', (x0, y), (x1, y), arrowprops=dict(arrowstyle='<->', color=c, lw=1.1, shrinkA=0, shrinkB=0)); ax.text((x0+x1)/2, y+.05, t, ha='center', va='bottom', color=c, **k)

# 1 the central idea
f, a = fig(2.5, 'The LED looks 0.6 µs after each rising edge:\nstill high is a 1, already low is a 0'); f.subplots_adjust(.01, .01, .99, .85)
a.axis('off'); a.set_xlim(-.25, 3.85); a.set_ylim(-1.02, 1.72)
pulses(a, [(i*T, HI[b], O if b else B) for i, b in enumerate((1, 0, 1))], 3*T)
for i, b in enumerate((1, 0, 1)):
    look(a, i*T+LOOK, b, 1.22); a.text(i*T+LOOK, -.15, f'{"high" if b else "low"} = {b}', ha='center', va='top', color=O if b else B, fontweight='bold', fontsize=11)
    a.annotate('', (i*T, .66), (i*T, .3), arrowprops=dict(arrowstyle='-|>', color=INK, lw=0, mutation_scale=17), zorder=7)
    span(a, i*T, i*T+LOOK, 1.24, '0.6 µs', V)
    a.plot([i*T]*2, [1.02, 1.32], color=V, lw=.9)
a.plot([3*T]*2, [0, .35], color=INK2, lw=1.2, ls=':')
for x in (0, T, 2*T, 3*T): a.plot([x]*2, [-.62, -.44], color=INK, lw=.9)
for i in range(3): a.annotate('', (i*T, -.53), ((i+1)*T, -.53), arrowprops=dict(arrowstyle='<->', color=INK, lw=1.1, shrinkA=0, shrinkB=0)); a.text((i+.5)*T, -.53, '1 bit, 1.2 µs', ha='center', va='center', bbox=dict(fc='white', ec='none', pad=1.5))
a.plot([-.2], [-.86], marker='^', color=INK, ms=7); a.text(-.12, -.87, 'rising edge: the LED starts timing', va='center')
a.plot([2.0], [-.86], 'o', color=V, ms=7.5); a.text(2.09, -.87, 'the LED looks at the wire', va='center'); save(f, 'read')

# 2 late start, late fall
f, ax = fig(2.5, 'A late start does no harm, a late fall flips the bit', 2); f.subplots_adjust(.01, .02, .99, .82, hspace=.55)
for a in ax: a.axis('off'); a.set_xlim(-.25, 3.35); a.set_ylim(-.5, 1.32)
a = ax[0]; a.set_title('The second bit starts 0.5 µs late: both are read correctly', loc='left', fontweight='normal', fontsize=10.5, pad=2)
a.axvspan(T, T+.5, .16, .86, color='#ececec', lw=0); pulses(a, [(0, .3, B), (T+.5, .9, O)], T+.5+T); a.text(T+.25, .5, '0.5 µs\nlate', ha='center', va='center')
look(a, LOOK, 0); look(a, T+.5+LOOK, 1); a.text(LOOK, -.15, 'low = 0', color=B, ha='center', va='top', fontweight='bold'); a.text(T+.5+LOOK, -.15, 'high = 1', color=O, ha='center', va='top', fontweight='bold')
a = ax[1]; a.set_title('A 0 falls 0.4 µs late: it is read as a 1', loc='left', fontweight='normal', fontsize=10.5, pad=2)
a.axvspan(.3, .7, .16, .86, color='#ececec', lw=0); pulses(a, [(0, .7, B)], T+.5+T); a.plot([.3, .3], [0, 1], color=B, lw=1.4, ls=':')
look(a, LOOK, 1); a.text(LOOK, -.15, 'high = 1, wrong', color=R, ha='center', va='top', fontweight='bold')
a.text(.8, .5, 'grey: 0.4 µs late. It should have\nfallen at the dotted line, at 0.3 µs', va='center'); save(f, 'late')

# 3 what the datasheet allows
f, a = fig(1.45, 'The BMS keeps at least 0.1 µs from every limit'); f.subplots_adjust(.03, .31, .97, .82)
a.set_xlim(0, 1.2); a.set_ylim(0, 1); a.set_yticks([]); [a.spines[s].set_visible(False) for s in ('left', 'top', 'right')]
for x0, x1, c, t in ((.2, .4, B, 'read as 0'), (.7, 1.0, O, 'read as 1')):
    a.axvspan(x0, x1, .0, .62, color=c, alpha=.22, lw=0); a.text((x0+x1)/2, .8, t, color=c, ha='center', va='center', fontweight='bold')
a.text(.55, .3, 'not\nguaranteed', ha='center', va='center', color=INK2)
for x, c in ((.3, B), (.9, O)): a.plot([x]*2, [0, .62], color=c, lw=2.4); 
a.text(.17, .3, 'BMS: 0.3', ha='right', va='center', color=B); a.text(1.02, .3, 'BMS: 0.9', ha='left', va='center', color=O)
a.set_xticks([0, .2, .4, .6, .7, .9, 1.0, 1.2]); a.set_xticklabels(['0', '0.2', '0.4', '0.6', '0.7', '0.9', '1.0', '1.2']); a.set_xlabel('time the wire stays high, µs', labelpad=1); save(f, 'windows')

# 4 one LED
def bits(v): return [(v >> (7-i)) & 1 for i in range(8)]
f, a = fig(1.55, '24 bits set one LED, here to orange'); f.subplots_adjust(.02, .27, .98, .84); a.set_yticks([]); [a.spines[s].set_visible(False) for s in ('left', 'top', 'right')]
a.set_xlim(-.3, 24*T+.3); a.set_ylim(-.1, 2.35)
for k, (n, v, c) in enumerate((('green', 64, G), ('red', 255, R), ('blue', 0, B))):
    t0 = k*8*T
    for i, b in enumerate(bits(v)):
        t = t0+i*T; a.plot([t, t, t+HI[b], t+HI[b], t+T], [0, 1, 1, 0, 0], color=c, lw=1.8, solid_joinstyle='miter'); a.text(t+T/2, 1.12, str(b), ha='center', va='bottom', color=c)
    a.text(t0+4*T, 1.78, f'{n} = {v}', color=c, ha='center', va='bottom', fontweight='bold')
    if k: a.plot([t0-.02]*2, [-.1, 2.3], color='#bbbbbb', lw=.9, zorder=0)
a.set_xticks([0, 9.6, 19.2, 28.8]); a.set_xticklabels(['0', '9.6', '19.2', '28.8']); a.set_xlabel('time, µs', labelpad=1); save(f, 'pixel')

# 5 the chain
f, (a0, a) = fig(2.5, 'Each LED keeps the first 24 bits and passes on the rest', 2, height_ratios=[1, 2.7]); f.subplots_adjust(.01, .0, .99, .9, hspace=.02)
a0.axis('off'); a0.set_xlim(0, 10); a0.set_ylim(.2, 2.3)
C = ['#6a4ce2', '#b56b00', '#00806a']
def box(ax, x, w, y, h, t, c): ax.add_patch(plt.Rectangle((x, y), w, h, fc=c, ec='white', lw=1.5)); ax.text(x+w/2, y+h/2, t, ha='center', va='center', color='white', fontsize=10)
box(a0, .1, 1.5, .3, 1.25, 'MCU', '#444444')
for i in range(3): box(a0, 3.0+2.4*i, 1.3, .3, 1.25, f'LED {i+1}', C[i])
for x0, x1, n in ((1.6, 3.0, 'wire 1'), (4.3, 5.4, 'wire 2'), (6.7, 7.8, 'wire 3')):
    a0.annotate('', (x1, .92), (x0, .92), arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.6)); a0.text((x0+x1)/2, 1.2, n, ha='center')
a.axis('off'); a.set_xlim(0, 10); a.set_ylim(-.95, 6.1)
for r in range(3):
    y = 4.0-1.65*r; a.text(.05, y+.5, f'wire {r+1}', va='center'); a.plot([1.4, 9.9], [y, y], color=INK, lw=1.2)
    for i in range(r, 3): box(a, 1.5+1.75*i, 1.75, y, 1.1, f'LED {i+1}', C[i])
    if r == 0: box(a, 8.45, 1.4, y, 1.1, 'LED 1', C[0])
for x in (6.75, 8.45): a.plot([x]*2, [.4, 5.9], color=INK2, lw=1, ls=':')
a.text(7.6, 5.3, 'reset', ha='center'); a.text(9.15, 5.3, 'next', ha='center'); a.text(4.1, 5.3, 'one picture', ha='center')
a.text(1.5, .25, 'time runs to the right, each block is 24 bits (28.8 µs)', color=INK2, va='top'); save(f, 'chain')

# 6 our two boards, the same 1 0 1
f, ax = fig(2.5, 'Both our boards make the same 1, 0, 1', 2); f.subplots_adjust(.01, .01, .99, .82, hspace=.36)
for a in ax: a.axis('off'); a.set_xlim(-.25, 3.8)
a = ax[0]; a.set_ylim(-.62, 1.1); a.set_title('Desk demo: SPI sends 4 fast bits for each LED bit', loc='left', fontweight='normal', fontsize=10.5, pad=3); d = .3125
pulses(a, [(0, 3*d, O), (4*d, d, B), (8*d, 3*d, O)], 12*d)
for i, s in enumerate('111010001110'): a.text((i+.5)*d, -.36, s, ha='center', va='center', color=O if i//4 != 1 else B, fontweight='bold', fontsize=11)
for i in range(13): a.plot([i*d]*2, [-.56 if i % 4 == 0 else -.3, -.08], color='#777777' if i % 4 == 0 else '#c4c4c4', lw=1)
a = ax[1]; a.set_ylim(-.62, 1.1); a.set_title('BMS: RMT plays a list of levels and times, 1 tick = 0.1 µs', loc='left', fontweight='normal', fontsize=10.5, pad=3)
pulses(a, [(i*T, HI[b], O if b else B) for i, b in enumerate((1, 0, 1))], 3*T)
for i, b in enumerate((1, 0, 1)): a.text((i+.5)*T, -.36, f'{int(HI[b]*10)} high, {int(round((T-HI[b])*10))} low', ha='center', va='center', color=O if b else B, fontweight='bold')
for i in range(4): a.plot([i*T]*2, [-.56, -.08], color='#777777', lw=1)
save(f, 'peripherals')

# 7 the BMS path
f, a = fig(2.5, 'The BMS path, from memory to the first LED'); f.subplots_adjust(.01, .01, .99, .9); a.axis('off'); a.set_xlim(0, 10.4); a.set_ylim(0, 5)
X = [.15 + 2.0*i for i in range(5)]; W = 1.62; ar = dict(arrowstyle='-|>', color=INK, lw=1.6, shrinkA=0, shrinkB=0)
for x, w, y, t in ((0, 9.92, 2.75, 'on the BMS'), (5.85, 4.07, .1, 'on the LED board')):
    a.add_patch(plt.Rectangle((x, y), w, 2.2, fc='#f0f0f0', ec='none', zorder=0)); a.text(x+.2, y+2.08, t, va='top', color=INK, fontweight='bold')
def b2(x, y, t, c, s): box(a, x, W, y, .72, t, c); a.text(x+W/2, y-.07, s, ha='center', va='top', color=INK2, linespacing=1.05)
for x, (t, c, s) in zip(X, (('RAM', '#444444', 'colours\nand buffer'), ('DMA', '#444444', 'copies\nthe buffer'), ('RMT', '#257de0', 'makes\nthe pulses'), ('5 V buffer', '#b56b00', '3.3 V in,\n5 V out'), ('100 Ω', '#b56b00', 'calms\nthe edges'))): b2(x, 3.72, t, c, s)
b2(X[4], 1.07, '820 Ω', '#b56b00', 'calms\nthe edges'); b2(X[3], 1.07, 'LED 1', '#6a4ce2', 'passes on\nthe rest')
for i in range(4): a.annotate('', (X[i+1], 4.08), (X[i]+W, 4.08), arrowprops=ar)
a.annotate('', (X[3]+W, 1.43), (X[4], 1.43), arrowprops=ar); e = X[4]+W
a.plot([e, 10.2, 10.2], [4.08, 4.08, 1.43], color=INK, lw=1.6); a.annotate('', (e, 1.43), (10.23, 1.43), arrowprops=ar)
a.text(5.6, 1.43, 'the line on the right is\nthe cable between the boards', ha='right', va='center')
save(f, 'path')
