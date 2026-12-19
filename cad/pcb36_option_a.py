"""PCB-36 option A for Chris: the folded Linx whip replaced by an Abracon PRO-EX-348 stub (Ø12 x 28 mm, RP-SMA plug, per pcb from the
Abracon datasheet) screwed straight onto today's rear-plate RP-SMA socket. Same socket, nylon washers, nut and pigtail. Split of the 28 mm into
coupling and radome is by eye ⚠️ (no drawing read here). Labels in the label-study styles (MB-50): columns for the whole pack, near text for the close-up.
Run: xvfb-run -a ~/.venvs/cad/bin/python cad/pcb36_option_a.py"""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); sys.path.insert(0, os.path.join(D, "label_study"))
import pyvista as pv
import tower17 as t
import render_tower17_plain as R
import capture as C
import styles as S

y, z = t.ANT_YZ
xo = t.XR - t.PT; xn = xo - (1.63 - 0.81); xc = xn - 2.4 - 0.4             # as tower17.ant_parts: coupling face 0.4 off the nut
CPL, BODY = 8.0, 20.0                                                      # 28 mm overall ⚠️ split by eye
stub = pv.Cylinder(center=(xc - CPL / 2, y, z), direction=(-1, 0, 0), radius=5.0, height=CPL).merge(
       pv.Cylinder(center=(xc - CPL - BODY / 2, y, z), direction=(-1, 0, 0), radius=6.0, height=BODY)).merge(
       pv.Sphere(radius=6.0, center=(xc - CPL - BODY, y, z)).clip(normal=(1, 0, 0), origin=(xc - CPL - BODY, y, z)))
R.MAT.update({"ant_stub": ("#1C1C1E", 0.3, 1)})
R.LABELS[:] = [("ant_whip", "Today: folded whip, 57 mm high"), ("ant_stub", "Option A: 28 mm stub"), ("ant_nut", "RP-SMA socket nut"),
               ("ant_insul_out", "Nylon washer"), ("plate_rear", "Rear plate"), ("fan_8015", "80 mm fan")]
S.SHORT.update({"Today: folded whip, 57 mm high": "Today: whip, 57 mm", "Option A: 28 mm stub": "A: 28 mm stub"})
M = R.load()
MA = {k: v for k, v in M.items() if k != "ant_whip"}; MA["ant_stub"] = stub
rear = dict(view=(-1.0, -0.6, 0.35), focal=(-150, -40, 250), dist=520)
C.capture("pcb36_A_rear_today", M, ("ant_whip", "plate_rear"), **rear)
C.capture("pcb36_A_rear", MA, ("ant_stub", "plate_rear"), **rear)
C.capture("pcb36_A_close", MA, ("ant_stub", "ant_nut", "ant_insul_out", "plate_rear"), view=(-0.7, -1.0, 0.35), focal=(xc - 12, y, z), dist=110)
for vn, fn in (("pcb36_A_rear_today", S.style_columns), ("pcb36_A_rear", S.style_columns), ("pcb36_A_close", S.style_near)):
    S.finish(fn(S.View(vn)), vn + ".jpg")
