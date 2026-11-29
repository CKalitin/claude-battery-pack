#!/usr/bin/env python3
"""High-current trunks: python3 trunk.py   (after finish.py / widen.py, before silk.py)

Freerouting necks some power nets to 0.15-0.2 mm (see widen.py). Where a whole high-current path
stays narrow, a dedicated trunk at full width is routed with finish.py's grid router, and the old
narrow path between the same two pads is removed (only if nothing becomes unconnected).

TRUNKS: (from ref, pad, to ref, pad, width mm, vias per layer change, why)
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from collections import defaultdict, deque

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finish as F  # noqa: E402
import route as R  # noqa: E402

TRUNKS = [
    # LED rail: buck output caps -> eFuse U1201 input cap; 2 A LED peak, 2.58 A eFuse limit.
    ("C306", "1", "C1202", "1", 0.8, "LED 2 A: 0.8 mm 1 oz outer ~10 C rise (IPC-2152)"),
]
STATE = os.path.join(R.WORK, "trunk-state.json")
MM = pcbnew.FromMM


def key(p):
    return (round(p.x / 1000), round(p.y / 1000))       # 1 um


def old_path(board, net, a_pad, b_pads):
    """Track/via uuids on the existing copper path between a_pad and any of b_pads (BFS)."""
    items = [t for t in board.GetTracks() if t.GetNetname() == net]
    at = defaultdict(list)
    for t in items:
        pts = [t.GetPosition()] if t.GetClass() == "PCB_VIA" else [t.GetStart(), t.GetEnd()]
        for p in pts:
            at[key(p)].append(t)

    def touching(pad):
        return [t for t in items if any(pad.HitTest(p) for p in
                ([t.GetPosition()] if t.GetClass() == "PCB_VIA" else [t.GetStart(), t.GetEnd()]))]

    goal = {t.m_Uuid.AsString() for p in b_pads for t in touching(p)}
    prev = {}
    q = deque()
    for t in touching(a_pad):
        u = t.m_Uuid.AsString()
        prev[u] = None
        q.append(t)
    while q:
        t = q.popleft()
        u = t.m_Uuid.AsString()
        if u in goal:
            path = []
            while u:
                path.append(u)
                u = prev[u]
            return path
        pts = [t.GetPosition()] if t.GetClass() == "PCB_VIA" else [t.GetStart(), t.GetEnd()]
        for p in pts:
            for n in at[key(p)]:
                v = n.m_Uuid.AsString()
                if v not in prev:
                    prev[v] = u
                    q.append(n)
    return []


def add_twins(b, new, w):
    """A second via beside each trunk via (re-review m3), joined on F.Cu and B.Cu by a stub of the trunk
    width. Each twin is tried at four offsets; stage 2 drops any twin group that DRC rejects."""
    added = []
    segs = [t for t in new if t.GetClass() != "PCB_VIA"]
    for v in [t for t in new if t.GetClass() == "PCB_VIA"]:
        p = v.GetPosition()
        d = v.GetWidth(pcbnew.F_Cu) + MM(0.3)
        # prefer offsets along the trunk (inside its own copper corridor)
        dirs = []
        for t in segs:
            for a, c in ((t.GetStart(), t.GetEnd()), (t.GetEnd(), t.GetStart())):
                if a == p and c != p:
                    L = ((c.x - a.x) ** 2 + (c.y - a.y) ** 2) ** 0.5
                    dirs.append(((c.x - a.x) / L, (c.y - a.y) / L))
        dirs += [(1, 0), (-1, 0), (0, 1), (0, -1)]
        import viapad
        pads = [pd for fp in b.GetFootprints() for pd in fp.Pads() if not pd.HasHole()]
        reach = v.GetDrillValue() // 2 + MM(viapad.MASK)
        q = None
        for dx, dy in dirs:                             # first offset whose hole is clear of every SMD pad
            c = pcbnew.VECTOR2I(int(p.x + dx * d), int(p.y + dy * d))
            if not any(pd.HitTest(c, reach) for pd in pads):
                q = c
                break
        if q is None:
            continue
        tv = pcbnew.PCB_VIA(b)
        tv.SetPosition(q)
        tv.SetWidth(v.GetWidth(pcbnew.F_Cu))
        tv.SetDrill(v.GetDrillValue())
        tv.SetNet(v.GetNet())
        b.Add(tv)
        grp = [tv.m_Uuid.AsString()]
        for lay in (pcbnew.F_Cu, pcbnew.B_Cu):
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(p)
            t.SetEnd(q)
            t.SetWidth(MM(w))
            t.SetLayer(lay)
            t.SetNet(v.GetNet())
            b.Add(t)
            grp.append(t.m_Uuid.AsString())
        added.append(grp)
    return added


def stage1():
    b = pcbnew.LoadBoard(R.PCB)
    remove = []
    twins = []
    for ra, pa, rb, pb, w, why in TRUNKS:
        A = next(p for p in b.FindFootprintByReference(ra).Pads() if p.GetNumber() == pa)
        B = next(p for p in b.FindFootprintByReference(rb).Pads() if p.GetNumber() == pb)
        net = A.GetNetname()
        bp = [p for fp in b.GetFootprints() for p in fp.Pads() if p.GetNetname() == net
              and fp.GetReference() in (rb,) + tuple(r for r in ("U1201",) if net == "+5V")]
        old = old_path(b, net, A, bp)
        narrow = []
        for t in b.GetTracks():
            if t.m_Uuid.AsString() in old and t.GetClass() != "PCB_VIA" and pcbnew.ToMM(t.GetWidth()) + 1e-6 < w:
                narrow.append(t.m_Uuid.AsString())
        before = {t.m_Uuid.AsString() for t in b.GetTracks()}
        ok, msg = F.route_one(b, A, None, B, None, width=w, via_cost=200, margin=8)
        if ok:
            twins += add_twins(b, [t for t in b.GetTracks() if t.m_Uuid.AsString() not in before], w)
        print(f"  trunk {ra}.{pa} -> {rb}.{pb} {w} mm: {'routed' if ok else 'FAILED'} {msg}; old path "
              f"{len(old)} items, {len(narrow)} narrow segments to remove")
        if ok:
            remove += narrow
    print(f"  {len(twins)} twin vias added beside the trunk vias")
    pcbnew.SaveBoard(R.PCB, b)
    json.dump(remove, open(STATE, "w"))
    json.dump(twins, open(STATE + ".twins", "w"))


def stage2():
    remove = set(json.load(open(STATE)))
    backup = os.path.join(R.WORK, "bms.kicad_pcb.trunk-bak")
    shutil.copy(R.PCB, backup)
    b = pcbnew.LoadBoard(R.PCB)
    for t in list(b.GetTracks()):
        if t.m_Uuid.AsString() in remove:
            b.Remove(t)
    pcbnew.SaveBoard(R.PCB, b)
    print(f"  removed {len(remove)} narrow old-path segments")


def check():
    out = os.path.join(R.WORK, "trunk-drc.json")
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--refill-zones", "--save-board",
                    "--severity-all", "-o", out, R.PCB], capture_output=True)
    d = json.load(open(out))
    unc = len(d.get("unconnected_items", []))
    errs = [v for v in d["violations"] if v["severity"] == "error"]
    dangl = [it["uuid"] for v in d["violations"] if v["type"] in ("track_dangling", "via_dangling") for it in v["items"]]
    return unc, errs, dangl


def main():
    if "--stage2" in sys.argv:
        stage2()
        unc, errs, dangl = check()
        bad = {it["uuid"] for v in errs for it in v["items"]}
        drop = [u for g in json.load(open(STATE + ".twins")) if bad & set(g) for u in g]
        if drop:                                        # twin vias that do not fit: take them out again
            json.dump(drop, open(STATE, "w"))
            subprocess.run([sys.executable, __file__, "--strip"])
            print(f"  dropped {len(drop) // 3} twin vias that broke DRC")
            unc, errs, dangl = check()
        if unc:
            shutil.copy(os.path.join(R.WORK, "bms.kicad_pcb.trunk-bak"), R.PCB)
            print(f"  removal left {unc} unconnected: restored (old path kept in parallel)")
            return
        rounds = 0
        while dangl and rounds < 10:                    # stubs the removal left behind
            json.dump(dangl, open(STATE, "w"))
            subprocess.run([sys.executable, __file__, "--strip"])
            unc, errs, dangl = check()
            rounds += 1
        print(f"  trunk done: {len(errs)} errors, {unc} unconnected")
        R.drc()
        return
    if "--strip" in sys.argv:
        stage2()
        return
    stage1()
    sys.stdout.flush()
    os.execv(sys.executable, [sys.executable, __file__, "--stage2"])


if __name__ == "__main__":
    main()
