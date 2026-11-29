#!/usr/bin/env python3
"""Rip up and re-route: python3 ripup.py   (after finish.py, when finish.py reports "no path")

Freerouting fills the space a high-clearance net needs before it gets to that net. This pass
re-orients the parts listed in ROTATE (mirrored in placement.py NEAR so a rebuild matches), removes
every other net's tracks and vias crossing the CORRIDORS (rects in board mm, KiCad y down), and
hands over to finish.py, which routes the HV classes first and then re-routes what was ripped.
"""
from __future__ import annotations

import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import route as R  # noqa: E402

MM = pcbnew.FromMM
# CHG_RLY_X (RLY_X, 1.25 mm): J206.3 sits in the connector's far row, so the route goes round
# the right end of J206 (pins 3/6) and enters Q1001's drain from above; R1005 turned so its
# X pad faces Q1001.
ROTATE = {"R1005": 270}
KEEP_NETS = {"GND", "+BATT"}
CORRIDORS = [
    (144.4, 112.0, 149.0, 124.4),      # right of J206 pins 3 and 6
    (141.2, 121.6, 149.0, 124.4),      # under J206 pin 6, down to Q1001 pad 3
    (144.0, 124.4, 147.6, 128.4),      # Q1001 -> R1005 pad 1
]


def hits(item):
    bb = item.GetBoundingBox()
    x0, y0, x1, y1 = (pcbnew.ToMM(v) for v in (bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom()))
    return any(x0 < c[2] and x1 > c[0] and y0 < c[3] and y1 > c[1] for c in CORRIDORS)


def rip_nets(names):
    """python3 ripup.py --nets NET...: remove every unlocked track/via of these nets, then finish.py."""
    b = pcbnew.LoadBoard(R.PCB)
    gone = [t for t in b.GetTracks() if t.GetNetname() in names and not t.IsLocked()]
    for t in gone:
        b.Remove(t)
    print(f"  ripped {len(gone)} tracks/vias of {', '.join(names)}")
    pcbnew.SaveBoard(R.PCB, b)
    sys.stdout.flush()
    os.execv(sys.executable, [sys.executable, os.path.join(HERE, "finish.py")])


def main():
    if "--nets" in sys.argv:
        rip_nets(sys.argv[sys.argv.index("--nets") + 1:])
    b = pcbnew.LoadBoard(R.PCB)
    for ref, rot in ROTATE.items():
        fp = b.FindFootprintByReference(ref)
        if abs(fp.GetOrientationDegrees() % 360 - rot % 360) > 0.1:
            fp.SetOrientationDegrees(rot)
            print(f"  {ref} -> {rot} deg")
    rotated = {p.GetNetname() for ref in ROTATE for p in b.FindFootprintByReference(ref).Pads()}
    gone = []
    for t in list(b.GetTracks()):
        n = t.GetNetname()
        if n in KEEP_NETS or t.IsLocked():
            continue
        near_rot = n in rotated and any(
            t.GetBoundingBox().Intersects(b.FindFootprintByReference(r).GetBoundingBox()) for r in ROTATE)
        if hits(t) or near_rot:
            gone.append((n, t))
    for n, t in gone:
        b.Remove(t)
    print(f"  ripped {len(gone)} tracks/vias on {len({n for n, _ in gone})} nets: "
          + ", ".join(sorted({n for n, _ in gone})))
    pcbnew.SaveBoard(R.PCB, b)
    sys.stdout.flush()
    os.execv(sys.executable, [sys.executable, os.path.join(HERE, "finish.py")])


if __name__ == "__main__":
    main()
