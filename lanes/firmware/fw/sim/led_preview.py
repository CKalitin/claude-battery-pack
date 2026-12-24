"""What the front display shows, drawn from the real renderer (test_led's frame dump) and the board's LED positions.
python3 led_preview.py OUT.png [TRUE.png [CHOICE.png]]
OUT: brightness stretched for the eye (which LEDs are lit). TRUE: the same four states at true relative brightness. CHOICE: the matrix as a fill (firmware) or as digits
(PREVIEW ONLY, drawn here, not in the firmware), also at true relative brightness. Light page, black panel.
True relative brightness: light = PWM level (linear), one scale for all panels of a picture, converted with the sRGB curve so that the screen emits in that ratio. Not included: diffuser,
the different strengths of red, green and blue, room light."""
import csv, os, subprocess, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection
from matplotlib.patches import Circle, Rectangle
H = os.path.dirname(os.path.abspath(__file__)); pos = list(csv.DictReader(open(os.path.join(H, "../../../pcb/led/revc/led_map.csv"))))
V = [("Charge 23 %", ["soc", "23"]), ("Charge 87 %", ["soc", "87"]), ("Charge 9 % (amber below 15 %)", ["soc", "9"]), ("Fault 12 at 87 % charge", ["fault", "12", "87"])]
KJ = [(int(q["k"]), int(q["j"])) for q in pos]; SLOT, LEVEL = 21, 60          # slot LEDs come first on the chain; the level main.c asks for
def frame(*arg):
    px = [tuple(map(int, l.split())) for l in subprocess.run([os.path.join(H, "test_led"), *map(str, arg)], capture_output=True, text=True, check=True).stdout.splitlines()]; assert len(px) == len(pos) == 617
    return px
def ma(px): return len(px) + sum(map(sum, px)) * 5 / 255
def cap(px):                                                                   # cap_frame() of pc_led.c: the matrix gets what idle and the slot leave of 1000 mA
    slot_ma = int(ma(px[:SLOT])) + 1; budget = 1000 - slot_ma - (len(px) - SLOT); lit = sum(map(sum, px[SLOT:])) * 5 / 255
    f = 65536 if lit <= budget else int(budget * 65536 / lit)
    return px[:SLOT] + [tuple(v * f >> 16 for v in p) for p in px[SLOT:]]
def fill(soc):
    top = soc * 33 * 256 // 100; v = [LEVEL * max(0, min(256, top - 256 * k)) // 256 for k, j in KJ]
    return cap(frame("soc", soc)[:SLOT] + [(x,) * 3 for x in v[SLOT:]])
def digits(soc, level=LEVEL):                                                  # the fault code's digits in white instead of the fill, moved from rows k 25-32 to k 1-7 (one of the two middle rows left out): below the lettering, clear of the top row
    f = frame("fault", soc, soc); on = {(k - 25 if k > 28 else k - 24, j) for p, (k, j) in zip(f[SLOT:], KJ[SLOT:]) if p[1] and k >= 25 and k != 28}; assert on <= set(KJ[SLOT:])
    return cap(f[:SLOT] + [(level if kj in on else 0,) * 3 for kj in KJ[SLOT:]])
def panel(a, px, title, true=None):                                            # true = the level drawn as full white
    enc = (lambda x: 12.92 * x if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055) if true else (lambda x: x ** .45)
    a.add_patch(Rectangle((-86, 32), 172, 272.9, color="black" if true else "#101010"))
    if not true:                                                               # the one hole without an LED, node (32, 1): never lit (MB-57: the top row is 21 round holes, no slot)
        at = {k_j: (float(q["y_mm"]), float(q["z_mm"])) for k_j, q in zip(KJ, pos)}; a.add_patch(Circle(((at[32, 0][0] + at[32, 2][0]) / 2, at[32, 0][1]), 2.4, color=(.17, .17, .17)))
    P, C = [], []
    for (g, r, b), q in zip(px, pos):
        y, z = float(q["y_mm"]), float(q["z_mm"]); lit = g or r or b
        if true and not lit: continue
        P.append(Circle((y, z), 2.4))
        C.append(tuple(enc(v / (true or 120)) for v in (r, g, b)) if lit else (.17, .17, .17))
    a.add_collection(PatchCollection(P, facecolors=C, edgecolors="none")); a.set_xlim(-88, 88); a.set_ylim(30, 307); a.set_aspect("equal"); a.axis("off"); a.set_title(title, fontsize=12, color="#111")
def amps(px): return f"{ma(px) / 1000:.2f} A, {ma(px) / 200:.1f} W"
def level(px): return max(map(max, px[SLOT:]))
def save(fig, out, title, note):
    fig.suptitle(title, fontsize=15, color="#111", y=0.985); fig.text(0.5, 0.012, note, ha="center", fontsize=10.5, color="#333")
    fig.tight_layout(rect=(0, 0.05, 1, 0.97)); fig.savefig(out, dpi=110, facecolor="white"); print(out)
CUR = "Currents are calculated (1 mA idle per LED, 5 mA per colour at full level). "
for n, out in enumerate(sys.argv[1:3]):
    fig, ax = plt.subplots(1, len(V), figsize=(15, 7.6), facecolor="white")
    for a, (name, arg) in zip(ax, V): px = frame(*arg); panel(a, px, f"{name}\n{amps(px)} (cap 1.00 A, 5.0 W)" + (f"\nmatrix level {level(px)}, top row {LEVEL} of 255" if n else ""), 120 if n else None)
    if n: save(fig, out, "Front display at true relative brightness (level 120 drawn as full brightness)", CUR + "Unlit holes are not drawn.\nOn a real screen only the ratios are right: the diffuser and the room light are not included.")
    else: save(fig, out, "Front display, REV C board: the renderer's own frames, seen from the front", CUR + "Brightness is stretched for this picture. Dark gaps are the panel's lettering.")
if len(sys.argv) > 3:
    for s in range(101): assert fill(s) == frame("soc", s) or s < 15, s        # this file's copy of the cap gives the firmware's frames (15 % and up: white)
    for s in range(100): assert level(digits(s)) == LEVEL and ma(digits(s)) <= 1000, s   # digits are never dimmed by the cap
    fig, ax = plt.subplots(1, 4, figsize=(15, 7.9), facecolor="white")
    for i, s in enumerate((23, 87)):
        for a, px, n in ((ax[2 * i], frame("soc", s), "fill (firmware today)"), (ax[2 * i + 1], digits(s), "digits (preview only)")):
            on = sum(any(p) for p in px[SLOT:]); panel(a, px, f"{s} %: {n}\n{on} more LEDs at level {level(px)} of 255\n{amps(px)}", LEVEL); print(s, n, on, "lit, level", level(px), "max level under the cap", level(digits(s, 255)) if "dig" in n else "-", amps(px))
    save(fig, sys.argv[3], "Charge on the front lights: fill or digits? True relative brightness, the top row is at level 60 in all four", CUR + "Cap 1.00 A, 5.0 W. Unlit holes are not drawn.\nOnly the ratios between LEDs are right: the diffuser and the room light are not included.")
