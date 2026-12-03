#!/usr/bin/env python3
"""neck_time.py: adiabatic (Onderdonk) neck opening time for a one-cell short across adjacent taps at J201, from the live board.
Replaces the 2026-12-01 scaling script (it needed old/flex.kicad_pcb). Reproduces fan-study M2 (T4-T5 84 ms at 0.10 mm, 3.3 V).
  python3 neck_time.py [board] [--w 0.10] [--v 3.3]
Model: loop = tap copper of both nets (every track, 35 um) + 2 necks (w x 3.2 mm) ; I = V / loop ; t = A_cmil^2 * log10(1 + (1083-25)/(234+25)) / (33 I^2).
Polyimide heat loss is ignored (real time longer). Estimate, not measured."""
import sys, math, collections
RHO, T_CU, L_NECK = 1.72e-8, 35e-6, 3.2e-3
def loop_r(board):
    import pcbnew
    b = pcbnew.LoadBoard(board) if isinstance(board, str) else board; R = collections.defaultdict(float)
    for t in b.GetTracks():
        if t.GetClass() != "PCB_TRACK": continue
        R[t.GetNetname()] += RHO * (t.GetLength() / 1e9) / (t.GetWidth() / 1e9 * T_CU)
    return R
def times(board, w=0.10, v=3.3, t_cu=T_CU):
    R = loop_r(board); rn = RHO * L_NECK / (w * 1e-3 * t_cu); out = []
    a_cmil = w * 1e-3 * t_cu * 1e6 / 5.067e-4          # mm2 -> circular mil
    for i in range(4):
        a, c = "CELL%d" % i, "CELL%d" % (i + 1)
        loop = R[a] + R[a + "R"] + R[c] + R[c + "R"] + 2 * rn; I = v / loop
        out.append(("T%d-T%d" % (i + 1, i + 2), loop, I, 1e3 * a_cmil ** 2 * math.log10(1 + 1058 / 259) / (33 * I * I)))
    return out
if __name__ == "__main__":
    a = sys.argv[1:]; w = float(a[a.index("--w") + 1]) if "--w" in a else .10; v = float(a[a.index("--v") + 1]) if "--v" in a else 3.3
    brd = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or a[i - 1] not in ("--w", "--v"))]
    for n, loop, I, t in times(brd[0] if brd else "flex.kicad_pcb", w, v): print("%s  loop %.3f ohm  I %.2f A  t %.0f ms  (neck %.3f mm, %.1f V)" % (n, loop, I, t, w, v))
