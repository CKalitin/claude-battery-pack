#!/usr/bin/env python3
"""Freerouting completion: python3 fr_complete.py   (when finish.py leaves long connections open)

Every existing track and via is locked (exported as fixed, so Freerouting only adds), the outer
GND pours are left out of the DSN, fanout is off, and the session is imported back into the real
board (zones kept). Run dogbone.py afterwards: Freerouting may still drop vias into SMD pads.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import route as R  # noqa: E402

TMP = os.path.join(R.WORK, "frc.kicad_pcb")
DSN = os.path.join(R.WORK, "frc.dsn")
SES = os.path.join(R.WORK, "frc.ses")


def export():
    shutil.copy(R.PCB, TMP)
    b = pcbnew.LoadBoard(TMP)
    for t in b.GetTracks():
        t.SetLocked(True)
    for z in list(b.Zones()):
        if not z.GetIsRuleArea() and z.GetLayer() in (pcbnew.F_Cu, pcbnew.B_Cu):
            b.Remove(z)
    print("  DSN export:", pcbnew.ExportSpecctraDSN(b, DSN))
    txt = open(DSN).read()
    txt = txt.replace("(structure", "(structure\n    (control\n      (via_at_smd off)\n    )", 1)
    open(DSN, "w").write(txt)


def main():
    if os.environ.get("FRC_STAGE") != "apply":
        export()
        if os.path.exists(SES):
            os.remove(SES)
        with open(os.path.join(R.WORK, "frc.log"), "w") as f:
            subprocess.run([R.FR, "-de", DSN, "-do", SES, "--router.autorouter.max_passes=20",
                            "--router.fanout.enabled=false", "--router.optimizer.max_passes=1",
                            "--router.max_threads=6"], stdout=f, stderr=subprocess.STDOUT, timeout=3600)
        if not os.path.exists(SES):
            sys.exit("  freerouting produced no session; see frc.log")
        sys.stdout.flush()
        os.environ["FRC_STAGE"] = "apply"           # fresh process: pcbnew dislikes Remove + LoadBoard
        os.execv(sys.executable, [sys.executable, __file__])
    b = pcbnew.LoadBoard(R.PCB)
    print("  SES import:", pcbnew.ImportSpecctraSES(b, SES))
    R.fill(b)
    pcbnew.SaveBoard(R.PCB, b)
    R.drc()


if __name__ == "__main__":
    main()
