#!/usr/bin/env python3
"""Via-in-pad gate: python3 viapad.py [board]   (exit 1 if any via sits in an SMD pad)

kicad-cli DRC does not flag a via inside an SMD pad of its own net. An open via in a pad wicks the
joint's solder (layout re-review B1), so every flow step that adds vias ends with this check.
Prints one line per offending via: net, ref.pad, via position, pad size.
"""
from __future__ import annotations

import sys
from collections import Counter

import pcbnew


MASK = 0.15      # mm from pad COPPER: 0.05 mm board mask expansion + 0.1 mm hole edge to mask opening (review 3)


def in_pad_vias(board):
    """Vias whose drilled hole reaches into an SMD pad's mask opening (solder can flow down it)."""
    pads = [p for fp in board.GetFootprints() for p in fp.Pads()
            if not p.HasHole() and (p.IsOnLayer(pcbnew.F_Cu) or p.IsOnLayer(pcbnew.B_Cu))]
    out = []
    for v in board.GetTracks():
        if v.GetClass() != "PCB_VIA":
            continue
        reach = v.GetDrillValue() // 2 + pcbnew.FromMM(MASK)
        for p in pads:
            if p.HitTest(v.GetPosition(), reach):
                out.append((v, p))
                break
    return out


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else __import__("route").PCB
    b = pcbnew.LoadBoard(path)
    bad = in_pad_vias(b)
    for v, p in bad:
        x, y = pcbnew.ToMM(v.GetPosition())
        print(f"  via-in-pad {v.GetNetname():32s} {p.GetParentFootprint().GetReference()}.{p.GetNumber():4s} "
              f"({x:.2f}, {y:.2f}) locked={v.IsLocked()}")
    print(f"  via-in-pad: {len(bad)}; by ref:",
          dict(Counter(p.GetParentFootprint().GetReference() for _, p in bad).most_common()))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
