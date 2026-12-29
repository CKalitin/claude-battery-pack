"""Figures for led-protocol.md. Run: ~/.venvs/cad/bin/python figs.py. No titles on the drawings (Chris prefers them without). Every waveform is drawn from datasheet or firmware numbers, none is a measurement."""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig")
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({
    "font.family": ["Liberation Sans", "DejaVu Sans"], "font.size": 10,
    "axes.labelsize": 10, "xtick.labelsize": 10, "ytick.labelsize": 10,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": "white", "savefig.facecolor": "white", "savefig.dpi": 200,
})
INK, GREY = "#222222", "#777777"
BLUE, ORANGE, GREEN = "#0072B2", "#D55E00", "#009E73"
PERIOD = 1.2                      # µs per bit (BMS firmware)
HIGH = {0: 0.3, 1: 0.9}           # µs high (BMS firmware)


def wave(bits, period=PERIOD, high=HIGH, t0=0.0, lead=0.0, tail=0.0):
    """Corner points of an ideal pulse train."""
    t, v = [t0 - lead], [0]
    for i, b in enumerate(bits):
        s = t0 + i * period
        t += [s, s, s + high[b], s + high[b]]
        v += [0, 1, 1, 0]
    t.append(t0 + len(bits) * period + tail)
    v.append(0)
    return np.array(t), np.array(v)


def save(fig, name):
    fig.savefig(os.path.join(OUT, name))
    plt.close(fig)


# 1. How a bit is read -------------------------------------------------------
def fig_bits():
    bits = [1, 0, 1, 1, 0]
    fig, ax = plt.subplots(figsize=(5.2, 2.2))
    fig.subplots_adjust(left=0.13, right=0.98, top=0.98, bottom=0.23)
    t, v = wave(bits, lead=0.35, tail=0.1)
    ax.plot(t, v, color=INK, lw=1.8)
    for i, b in enumerate(bits):
        s = i * PERIOD
        ax.annotate("", (s, 0.72), (s, 0.3), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.8))
        ax.plot([s + 0.6], [b], "o", color=ORANGE, ms=8, zorder=5)
        ax.text(s + 0.6, 1.2, str(b), ha="center", va="center", fontsize=13, weight="bold", color=ORANGE)
    ax.annotate("", (0.6, -0.27), (0, -0.27), arrowprops=dict(arrowstyle="<->", color=GREY, shrinkA=0, shrinkB=0))
    ax.text(0.68, -0.28, "0.6 µs", va="center", color=INK)
    ax.plot([0, 0], [-0.33, 0], color=GREY, lw=0.8, ls=":")
    ax.plot([0.6, 0.6], [-0.33, 0.95], color=GREY, lw=0.8, ls=":")
    ax.text(-0.2, 1.62, "arrow: start timing", color=BLUE, va="center")
    ax.text(2.4, 1.62, "dot: read the wire, high = 1, low = 0", color=ORANGE, va="center")
    ax.set(xlim=(-0.35, 6.15), ylim=(-0.45, 1.8), yticks=[0, 1], yticklabels=["low", "high"],
           xticks=[i * PERIOD for i in range(6)], xlabel="time (µs)", ylabel="voltage on wire")
    save(fig, "bits.png")


# 2. Where the pulse may end -------------------------------------------------
def fig_window():
    fig, ax = plt.subplots(figsize=(5.2, 2.75))
    fig.subplots_adjust(left=0.13, right=0.98, top=0.98, bottom=0.18)
    ax.axvspan(0.4, 0.7, color="#E6E6E6", lw=0)
    ax.text(0.55, 2.86, "LED decides\nin here", ha="center", va="center", color=INK, linespacing=1.1)
    for y, b, lo, hi, col, txt in ((1.45, 0, 0.2, 0.4, BLUE, "a 0 must\nend here"),
                                   (0.0, 1, 0.7, 1.0, ORANGE, "a 1 must\nend here")):
        ax.fill_between([lo, hi], y, y + 0.85, color=col, alpha=0.28, lw=0)
        t, v = wave([b], lead=0.12)
        ax.plot(t, y + v * 0.85, color=INK, lw=1.8)
        ax.text((lo + hi) / 2, y + 1.13, txt, ha="center", va="center", color=col, linespacing=1.0)
    ax.set(xlim=(-0.12, 1.2), ylim=(-0.1, 3.2), xlabel="time since the rising edge (µs)",
           xticks=[0, 0.2, 0.4, 0.7, 1.0, 1.2], yticks=[0.42, 1.87], yticklabels=["bit 1", "bit 0"])
    ax.tick_params(axis="y", length=0)
    save(fig, "window.png")


# 3. The 24-bit boundary inside LED 1 ----------------------------------------
def fig_boundary():
    bits = [1, 0, 1, 0, 1]        # bits 23..27
    delay = 0.3                   # drawn value; datasheet only gives a maximum of 0.5
    fig, ax = plt.subplots(figsize=(5.2, 2.9))
    fig.subplots_adjust(left=0.2, right=0.98, top=0.98, bottom=0.17)
    dt = 0.002
    tt = np.arange(-0.3, 6.2, dt)
    ideal = np.zeros_like(tt)
    for i, b in enumerate(bits):
        ideal[(tt >= i * PERIOD) & (tt < i * PERIOD + HIGH[b])] = 1
    soft = np.zeros_like(tt)
    for k in range(1, len(tt)):
        soft[k] = soft[k - 1] + (ideal[k] - soft[k - 1]) * dt / 0.04
    y1, y2 = 1.75, 0.0
    ax.plot(tt, y1 + soft, color=INK, lw=1.8)
    t, v = wave(bits[2:], t0=2 * PERIOD + delay)
    t = np.r_[-0.3, t]; v = np.r_[0, v]
    ax.plot(t, y2 + v, color=GREEN, lw=1.8)
    ax.axvline(2 * PERIOD, color=GREY, lw=1, ls="--", ymax=0.93)
    for i in range(5):
        ax.text(i * PERIOD + 0.5, y1 + 1.2, f"bit {23 + i}", ha="center", va="center",
                color=INK if i < 2 else GREEN)
    ax.text(2 * PERIOD - 0.1, 3.42, "LED 1 keeps these", ha="right", va="center", color=INK)
    ax.text(2 * PERIOD + 0.1, 3.42, "LED 1 repeats these", ha="left", va="center", color=GREEN)
    ax.text(1.05, 0.32, "stays low while\nLED 1 is filling", ha="center", va="center", color=GREY, linespacing=1.1)
    ax.annotate("", (2 * PERIOD + delay, 1.27), (2 * PERIOD, 1.27),
                arrowprops=dict(arrowstyle="<->", color=GREY, shrinkA=0, shrinkB=0, mutation_scale=8))
    ax.plot([2 * PERIOD + delay] * 2, [1.0, 1.36], color=GREY, lw=0.8, ls=":")
    ax.text(2 * PERIOD + delay + 0.1, 1.29, "small delay, 0.5 µs at most", va="center", color=INK)
    ax.set(xlim=(-0.3, 6.25), ylim=(-0.12, 3.65), xticks=[i * PERIOD for i in range(6)],
           xticklabels=[f"{(22 + i) * PERIOD:.1f}" for i in range(6)],
           xlabel="time since the picture began (µs)", yticks=[y2 + 0.5, y1 + 0.5],
           yticklabels=["wire out\nof LED 1", "wire into\nLED 1"])
    ax.tick_params(axis="y", length=0)
    save(fig, "boundary.png")


# 4. The chain ----------------------------------------------------------------
def fig_chain():
    fig, ax = plt.subplots(figsize=(5.2, 3.2))
    fig.subplots_adjust(left=0.2, right=0.98, top=0.99, bottom=0.155)
    cols = [BLUE, ORANGE, GREEN]
    g, gap = 1.0, 1.75            # drawn widths: one 24-bit group, and the shortened silence
    second = 3 * g + gap
    end = second + 3 * g
    for row in range(3):
        y = (2 - row) * 1.05
        ax.plot([-0.1, end + 0.1], [y, y], color=INK, lw=1.4, zorder=1)
        for start in (0, second):
            for k in range(row, 3):
                own = k == row
                ax.add_patch(plt.Rectangle((start + k * g + 0.03, y), g - 0.06, 0.62, zorder=2,
                                           facecolor=cols[k] if own else "white", edgecolor=cols[k], lw=1.6))
                ax.text(start + (k + 0.5) * g, y + 0.3, f"for {k + 1}", ha="center", va="center",
                        color="white" if own else cols[k], weight="bold" if own else "normal", zorder=3)
    mid = 3 * g + gap / 2
    ax.add_patch(plt.Rectangle((3 * g, -0.12), gap, 3.02, facecolor="#EFEFEF", edgecolor="none", zorder=0))
    ax.text(mid, 2.5, "low for 200\nµs or more", ha="center", va="center", linespacing=1.15, color=INK)
    ax.text(mid, 1.5, "LEDs show\npicture 1", ha="center", va="center", linespacing=1.15, color=INK)
    for x, fc, lab in ((0.0, GREY, "kept by the LED it enters"), (4.6, "white", "passed on")):
        ax.add_patch(plt.Rectangle((x + 0.03, 3.5), 0.36, 0.26, facecolor=fc, edgecolor=GREY, lw=1.6))
        ax.text(x + 0.5, 3.62, lab, va="center", color=INK)
    ax.text(1.5 * g, 3.08, "picture 1", ha="center", va="center", color=INK)
    ax.text(second + 1.5 * g, 3.08, "picture 2", ha="center", va="center", color=INK)
    ax.set(xlim=(-0.1, end + 0.1), ylim=(-0.12, 3.9),
           yticks=[2.4, 1.35, 0.3], yticklabels=["chip to\nLED 1", "LED 1 to\nLED 2", "LED 2 to\nLED 3"],
           xticks=[0, 1, 2, 3], xticklabels=["0", "28.8", "57.6", "86.4"])
    ax.set_xlabel("time (µs), with the grey silence shortened")
    ax.tick_params(axis="y", length=0)
    save(fig, "chain.png")


# 5. The two peripherals making the same two bits -----------------------------
def fig_peripherals():
    fig, ax = plt.subplots(figsize=(5.2, 3.35))
    fig.subplots_adjust(left=0.2, right=0.98, top=0.99, bottom=0.145)
    top, bot = 2.15, 0.0
    slot = 1 / 3.2
    for i, b in enumerate("11101000"):
        ax.plot([i * slot] * 2, [top - 0.05, top + 1.3], color="#BBBBBB", lw=0.8, zorder=0)
        ax.text((i + 0.5) * slot, top + 1.2, b, ha="center", va="center", color=BLUE, fontsize=11)
    ax.plot([8 * slot] * 2, [top - 0.05, top + 1.3], color="#BBBBBB", lw=0.8, zorder=0)
    t, v = wave([1, 0], period=4 * slot, high={1: 3 * slot, 0: slot}, lead=0.12, tail=0.05)
    ax.plot(t, top + v * 0.9, color=INK, lw=1.8)
    ax.text(0, top + 1.55, "SPI: one bit from memory every 0.3125 µs", color=BLUE, va="center")
    t, v = wave([1, 0], lead=0.12, tail=0.15)
    ax.plot(t, bot + v * 0.9, color=INK, lw=1.8)
    ax.text(0, bot + 1.5, "RMT: a list of levels, lengths in 0.1 µs ticks", color=ORANGE, va="center")
    for a, b, lab in ((0, 0.9, "high, 9"), (0.9, 1.2, "low, 3"), (1.2, 1.5, "high, 3"), (1.5, 2.4, "low, 9")):
        ax.plot([a, a], [bot - 0.05, bot + 1.3], color="#BBBBBB", lw=0.8, zorder=0)
        lines = lab if b - a > 0.5 else lab.replace(", ", "\n")
        ax.text((a + b) / 2, bot + 1.12, lines, ha="center", va="center", color=ORANGE, linespacing=0.95)
    ax.plot([2.4, 2.4], [bot - 0.05, bot + 1.3], color="#BBBBBB", lw=0.8, zorder=0)
    ax.set(xlim=(-0.12, 2.55), ylim=(-0.12, 3.9), xticks=[0, 0.5, 1.0, 1.5, 2.0, 2.5], xlabel="time (µs); each row sends a 1, then a 0",
           yticks=[bot + 0.45, top + 0.45], yticklabels=["BMS\n(ESP32-S3)", "desk demo\n(ESP32-C6)"])
    ax.tick_params(axis="y", length=0)
    save(fig, "peripherals.png")


# 6. Is the data signal high enough? ------------------------------------------
def fig_voltage():
    fig, ax = plt.subplots(figsize=(5.2, 2.6))
    fig.subplots_adjust(left=0.13, right=0.98, top=0.98, bottom=0.2)
    for x, sup, sig, col, res in ((0, 5.0, 3.3, ORANGE, "too low"), (1, 4.5, 3.3, GREEN, "passes"), (2, 5.0, 5.0, GREEN, "passes")):
        need = 0.7 * sup
        ax.add_patch(plt.Rectangle((x - 0.4, need), 0.8, sup - need, facecolor="#E6E6E6", edgecolor="none", zorder=0))
        ax.plot([x - 0.4, x + 0.4], [need] * 2, color=INK, lw=1.6)
        ax.plot([x - 0.4, x + 0.4], [sup] * 2, color=GREY, lw=1, ls=":")
        ax.annotate("", (x + 0.24, sig), (x + 0.24, 0), arrowprops=dict(arrowstyle="-|>", color=col, lw=2.4, shrinkA=0, shrinkB=0))
        ax.text(x + 0.17, 1.62, f"signal\n{sig:g} V", ha="right", va="center", color=col, linespacing=1.1)
        ax.text(x + 0.17, 0.5, res, ha="right", va="center", color=col, weight="bold")
        ax.text(x - 0.38, need + 0.12, f"{need:.2f} V needed" if sup == 4.5 else f"{need:.1f} V needed", va="bottom", color=INK) if sig < 4 else \
            ax.text(x - 0.38, need + 0.12, f"{need:.1f} V\nneeded", va="bottom", color=INK, linespacing=1.0)
    ax.text(-0.42, 5.72, "grey: the LED reads this as high (from 70 % of its supply up)", va="center", color=INK)
    ax.set(xlim=(-0.5, 2.5), ylim=(0, 6.1), xticks=[0, 1, 2], yticks=[0, 1, 2, 3, 4, 5], ylabel="voltage (V)",
           xticklabels=["ESP32 directly,\n5 V supply", "desk demo,\n4.5 V supply", "BMS with buffer,\n5 V supply"])
    ax.tick_params(axis="x", length=0)
    save(fig, "voltage.png")


if __name__ == "__main__":
    for f in (fig_bits, fig_window, fig_boundary, fig_chain, fig_peripherals, fig_voltage):
        f()
