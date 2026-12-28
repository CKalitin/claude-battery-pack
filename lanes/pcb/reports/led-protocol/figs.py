"""Figures for led-protocol.md. Run: ~/.venvs/cad/bin/python figs.py"""
import sys, os
sys.path.insert(0, os.path.expanduser('~/agents/rocket-trades/calc'))
from style import plt, check_print_text, INK, INK2
import matplotlib as mpl
mpl.rcParams.update({'savefig.bbox': None, 'savefig.dpi': 260, 'axes.grid': False, 'font.size': 10, 'axes.titlesize': 11.5})
B, O, G, R = '#257de0', '#f47230', '#008a17', '#d92f2f'   # 0 bit, 1 bit, green byte, red byte
HI = {0: .3, 1: .9}; T = 1.2
def save(f, n): check_print_text(f, n); f.savefig(f'fig/{n}.png'); plt.close(f)
def off(a):
    a.set_yticks([]); [a.spines[s].set_visible(False) for s in ('left', 'top', 'right')]
def wave(ax, bits, t0=0, y=0, h=1, cols=None, lw=2.2):
    t = t0
    for i, b in enumerate(bits):
        c = cols[i] if cols else (O if b else B)
        ax.plot([t, t, t+HI[b], t+HI[b], t+T], [y, y+h, y+h, y, y], color=c, lw=lw, solid_joinstyle='miter'); t += T
    return t
def bits(v): return [(v >> (7-i)) & 1 for i in range(8)]

# 1 the two bits
f, ax = plt.subplots(2, 1, figsize=(5.2, 3.1), sharex=True); f.subplots_adjust(.13, .155, .97, .89, hspace=.25)
f.suptitle('A short pulse is a 0, a long pulse is a 1', fontsize=12, fontweight='bold', y=.98)
for a, b, lo, hi in ((ax[0], 0, .2, .4), (ax[1], 1, .7, 1.0)):
    c = O if b else B
    a.axvspan(lo, hi, color='#d9d9d9', lw=0)
    a.plot([-.15, 0, 0, HI[b], HI[b], T, T, T+.15], [0, 0, 5, 5, 0, 0, 5, 5], color=c, lw=2.6, solid_joinstyle='miter')
    a.set_ylim(-.6, 7.4); a.set_xlim(-.15, 1.35); a.set_yticks([0, 5]); a.set_yticklabels(['0 V', '5 V'])
    a.text(HI[b]/2, 2.4, f'{HI[b]} µs\nhigh', ha='center', va='center', color=INK) if b else a.text(.14, 2.4, '0.3 µs\nhigh', ha='center', va='center')
    a.text((HI[b]+T)/2 if not b else 1.1, 2.4, f'{T-HI[b]:.1f} µs\nlow', ha='center', va='center')
    a.text(-.13, 6.2, f'Bit {b}', color=c, fontweight='bold', fontsize=11)
    if not b: a.text(.43, 6.2, 'grey: the fall must land here', color=INK2)
ax[1].set_xlabel('time, µs'); ax[1].set_xticks([0, .2, .4, .6, .8, 1.0, 1.2]); save(f, 'bits')

# 2 one pixel
f, ax = plt.subplots(3, 1, figsize=(5.2, 3.4)); f.subplots_adjust(.04, .135, .97, .85, hspace=.9)
f.suptitle('24 pulses set one LED, here to orange', fontsize=12, fontweight='bold', y=.98)
for k, (a, (n, v, c)) in enumerate(zip(ax, (('Green', 64, G), ('Red', 255, R), ('Blue', 0, B)))):
    bb = bits(v); wave(a, bb, k*8*T, cols=[c]*8)
    for i, x in enumerate(bb): a.text((k*8+i+.5)*T, 1.18, str(x), ha='center', va='bottom')
    a.set_xlim(k*8*T-.1, (k+1)*8*T+.1); a.set_ylim(-.12, 2.2); off(a)
    a.set_title(f'{n} = {v}', loc='left', color=c, fontsize=11, pad=2)
    a.set_xticks([(k*8+j)*T for j in range(0, 9, 2)]); a.set_xticklabels([f'{(k*8+j)*T:.1f}' for j in range(0, 9, 2)])
ax[2].set_xlabel('time, µs'); save(f, 'pixel')

# 3 the chain
f, (a0, a) = plt.subplots(2, 1, figsize=(5.2, 3.3), height_ratios=[1, 2.6]); f.subplots_adjust(.02, .0, .98, .92, hspace=.02)
f.suptitle('Each LED keeps the first 24 bits and passes on the rest', fontsize=11.5, fontweight='bold', y=.985)
a0.axis('off'); a0.set_xlim(0, 10); a0.set_ylim(0, 2.4)
C = ['#6a4ce2', '#c77700', '#00866b']
def box(ax, x, w, y, h, t, c): ax.add_patch(plt.Rectangle((x, y), w, h, fc=c, ec='white', lw=1.5)); ax.text(x+w/2, y+h/2, t, ha='center', va='center', color='white', fontsize=10)
box(a0, .1, 1.5, .4, 1.1, 'MCU', '#444444')
for i in range(3): box(a0, 3.0+2.4*i, 1.3, .4, 1.1, f'LED {i+1}', C[i])
for x0, x1, n in ((1.6, 3.0, 'wire 1'), (4.3, 5.4, 'wire 2'), (6.7, 7.8, 'wire 3')):
    a0.annotate('', (x1, .95), (x0, .95), arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.6)); a0.text((x0+x1)/2, 1.62, n, ha='center')
a.axis('off'); a.set_xlim(0, 10); a.set_ylim(-1.1, 6.2)
for r in range(3):
    y = 4.3-1.75*r; a.text(.05, y+.45, f'wire {r+1}', va='center'); a.plot([1.4, 9.9], [y, y], color=INK, lw=1.2)
    for i in range(r, 3): box(a, 1.5+1.75*i, 1.75, y, .95, f'LED {i+1}', C[i])
    box(a, 8.45, 1.4, y, .95, 'LED 1' if r == 0 else '', C[0]) if r == 0 else None
a.plot([6.75, 6.75], [.4, 5.9], color=INK2, lw=1, ls=':'); a.plot([8.45, 8.45], [.4, 5.9], color=INK2, lw=1, ls=':')
a.text(7.6, 5.55, 'reset', ha='center'); a.text(9.15, 5.55, 'next', ha='center'); a.text(4.1, 5.55, 'one frame', ha='center')
a.text(1.5, -.05, 'time runs to the right, each block is 24 bits (28.8 µs)', color=INK2, va='top'); save(f, 'chain')

# 4 three peripherals, same wave
f, ax = plt.subplots(3, 1, figsize=(5.2, 4.55)); f.subplots_adjust(.03, .02, .98, .87, hspace=.45)
f.suptitle('Three peripherals make the same 1, 0, 1', fontsize=12, fontweight='bold', y=.98)
for a in ax: a.axis('off'); a.set_ylim(-1.0, 1.25); a.set_xlim(-.05, 3.85)
sp = [1,1,1,0, 1,0,0,0, 1,1,1,0]; d = .3125; a = ax[0]; a.set_title('SPI: 4 fast bits for each LED bit', loc='left', fontsize=11)
xs, ys = [], []
for i, s in enumerate(sp): xs += [i*d, (i+1)*d]; ys += [s, s]; a.text((i+.5)*d, -.5, str(s), ha='center', va='center'); a.plot([i*d]*2, [-.3, -.05], color='#bbbbbb', lw=.8)
a.plot([0]+xs, [0]+ys, color=INK, lw=2.2); a.text(0, -.95, 'bytes sent: 11101000 1110…', color=INK2, va='center')
import numpy as np
for k, a in enumerate(ax[1:]):
    t = 0
    for b in (1, 0, 1): wave(a, [b], t, cols=[INK]); t += T
a = ax[1]; a.set_title('Timer PWM: a new duty for each LED bit', loc='left', fontsize=11)
for i, b in enumerate((1, 0, 1)):
    a.plot([i*T, (i+1)*T], [0, 1], color=B, lw=1.3); a.plot([i*T, (i+1)*T], [HI[b]/T]*2, color=O, lw=1.3, ls='--'); a.text((i+.5)*T, -.4, f'duty {HI[b]/T*100:.0f} %', ha='center', va='center')
a.text(0, -.9, 'counter', color=B, va='center'); a.text(.75, -.9, 'compare value, loaded by DMA', color=O, va='center')
a = ax[2]; a.set_title('RMT or PIO: a list of levels and times', loc='left', fontsize=11)
for i, b in enumerate((1, 0, 1)): a.text((i+.5)*T, -.55, f'high {int(HI[b]*10)} ticks\nlow {int(round((T-HI[b])*10))} ticks', ha='center', va='center')
a.text(3.8, 1.38, '1 tick = 0.1 µs', color=INK2, ha='right', va='bottom'); save(f, 'peripherals')

# 5 path
f, a = plt.subplots(figsize=(5.2, 2.5)); f.subplots_adjust(.01, .01, .99, .88); a.axis('off'); a.set_xlim(0, 10.5); a.set_ylim(0, 5)
f.suptitle('What an MCU needs, from memory to the first LED', fontsize=11.5, fontweight='bold', y=.98)
def b2(x, y, w, t, c, s): box(a, x, w, y, 1.0, t, c); a.text(x+w/2, y-.12, s, ha='center', va='top', fontsize=10, color=INK2, linespacing=1.05)
b2(.1, 3.7, 2.4, 'RAM', '#444444', '3 bytes\nper LED'); b2(3.6, 3.7, 2.4, 'DMA', '#444444', 'moves data\nwithout the CPU'); b2(7.1, 3.7, 2.8, 'SPI, timer, RMT', '#257de0', 'or PIO: makes\nthe pulses')
b2(7.1, 1.05, 2.8, '5 V buffer', '#c77700', 'if the MCU\nruns at 3.3 V'); b2(3.6, 1.05, 2.4, 'Resistor', '#c77700', 'about 500 Ω,\ncalms the edges'); b2(.1, 1.05, 2.4, 'LED 1', '#6a4ce2', 'then the chain')
ar = dict(arrowstyle='-|>', color=INK, lw=1.6)
for p, q in (((3.6, 4.2), (2.5, 4.2)), ((7.1, 4.2), (6.0, 4.2)), ((6.0, 1.55), (7.1, 1.55)), ((2.5, 1.55), (3.6, 1.55))): a.annotate('', p, q, arrowprops=ar)
a.plot([9.95, 10.35, 10.35], [4.2, 4.2, 1.55], color=INK, lw=1.6); a.annotate('', (9.88, 1.55), (10.4, 1.55), arrowprops=ar); save(f, 'path')
