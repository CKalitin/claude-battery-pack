"""Chart for the blog: value-adding time per PCB.

Numbers come from pcb-value-adding-time.md (section 1). Mid = midpoint of the
range; bars show elapsed days at the midpoint, the value-adding hours drawn to
scale in red, and a log-scale panel so the red part is visible.
Run: python plot_value_adding_time.py  -> pcb-value-adding-time.png
"""
from pathlib import Path

import matplotlib.pyplot as plt

HERE = Path(__file__).parent

# name, elapsed days (lo, hi), value-adding hours (lo, hi)
BOARDS = [
    ("BMS\n4-layer, assembled", (21, 47), (8.1, 16.2)),
    ("Front LED\n2-layer, assembled", (19, 46), (6.3, 12.7)),
    ("Flex cell-sense\n2-layer, bare", (9, 18), (5.1, 10.5)),
]

RED, GREY, DARK = "#d62728", "#c9ccd1", "#222222"
plt.rcParams.update({"font.size": 15, "font.family": "DejaVu Sans"})


def mid(r):
    return (r[0] + r[1]) / 2


def main():
    fig, (ax, axl) = plt.subplots(
        2, 1, figsize=(12, 9.5), gridspec_kw={"height_ratios": [1, 1], "hspace": 0.55}
    )
    fig.patch.set_facecolor("white")
    ys = list(range(len(BOARDS)))[::-1]

    # Panel 1: linear days, value-adding drawn to scale
    for y, (name, days, hrs) in zip(ys, BOARDS):
        d, h = mid(days), mid(hrs)
        va_days = h / 24
        frac = h / (d * 24)
        ax.barh(y, d, color=GREY, height=0.6)
        ax.barh(y, va_days, color=RED, height=0.6)
        ax.errorbar(d, y, xerr=[[d - days[0]], [days[1] - d]], fmt="none",
                    ecolor="#777777", capsize=6, lw=1.5)
        ax.text(days[1] + 0.8, y, f"{d:.0f} days total", va="center",
                fontsize=13, color="#555555")
        ax.annotate(f"{frac*100:.1f} % value-adding ({h:.1f} h)",
                    xy=(va_days, y + 0.3), xytext=(1.5, y + 0.48),
                    fontsize=14, color=RED, fontweight="bold", va="bottom",
                    arrowprops=dict(arrowstyle="-", color=RED, lw=1.2), zorder=50)
    ax.set_yticks(ys, [b[0] for b in BOARDS], fontsize=14)
    ax.set_xlim(0, 62)
    ax.set_ylim(-0.6, len(BOARDS) - 0.2)
    ax.set_xlabel("Calendar days from order to delivery (bar = midpoint, whisker = quoted range)")
    ax.set_title("To scale: the red sliver is all the time the board is being made", fontsize=15,
                 loc="left", color=DARK)

    # Panel 2: log hours, so value-adding vs elapsed can be compared
    for y, (name, days, hrs) in zip(ys, BOARDS):
        e = mid(days) * 24
        h = mid(hrs)
        axl.barh(y + 0.17, e, color=GREY, height=0.32)
        axl.barh(y - 0.17, h, color=RED, height=0.32)
        axl.text(e * 1.08, y + 0.17, f"{e:.0f} h elapsed", va="center", fontsize=13,
                 color="#555555")
        axl.text(h * 1.08, y - 0.17, f"{h:.1f} h value-adding", va="center", fontsize=13,
                 color=RED, fontweight="bold")
    axl.set_xscale("log")
    axl.set_xlim(1, 4000)
    axl.set_yticks(ys, [b[0] for b in BOARDS], fontsize=14)
    axl.set_xlabel("Hours (log scale), midpoints")
    axl.set_title("Log scale: value-adding hours vs elapsed hours", fontsize=15, loc="left",
                  color=DARK)

    for a in (ax, axl):
        a.spines[["top", "right"]].set_visible(False)
        a.set_facecolor("white")
        a.tick_params(axis="x", labelsize=13)

    fig.suptitle("Value-adding time per PCB", fontsize=24, fontweight="bold", x=0.02,
                 ha="left", y=0.985)
    fig.text(0.02, 0.012,
             "Source: elapsed days from PCBWay, NextPCB and JLCPCB quotes, 30 Nov to 3 Dec 2026 "
             "(nothing ordered); value-adding hours estimated\nper process step for a batch of 5 "
             "(lamination, plating, ENIG, pick-and-place, reflow). Claude battery pack, "
             "pcb-value-adding-time.md.",
             fontsize=11, color="#555555", ha="left", va="bottom")
    fig.subplots_adjust(left=0.2, right=0.97, top=0.9, bottom=0.14)
    fig.savefig(HERE / "pcb-value-adding-time.png", dpi=150, facecolor="white")


if __name__ == "__main__":
    main()
