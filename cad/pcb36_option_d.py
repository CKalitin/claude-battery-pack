"""PCB-36 option D, for Chris to look at (not the chosen design; the main model keeps the rear RP-SMA whip until he picks).
Rear-plate slot 59.27 x 4.8 (7 x PITCH + HOLE_D, round ends) centred y 0, z 322.5; the RP-SMA hole, both nylon washers, bulkhead, nut and whip
deleted and the 4 grid holes beside the old jack put back. Inside: Abracon AANI-FB-0154-1 flex antenna (15.5 x 6.5 x 0.2, datasheet rev 05-26-25,
per pcb), long axis vertical across the slot, centre y 0, z 319, face 10 mm in from the plate's inner face, on a 15.5 x 6.5 x 10 plastic spacer;
its 93.5 mm Ø1.13 pigtail leaves the bottom end ⚠️ (exit not confirmed) and meets a U.FL extension (⚠️ not picked) at a Ø4 x 6 joint, then follows
the H7 route to the BMS U.FL.
Reads out_tower17/stl, writes out_tower17/stl_D and three renders (rear, section, inside). Run after a full build:
  xvfb-run -a ~/.venvs/cad/bin/python cad/pcb36_option_d.py"""
import os, sys, shutil, glob, json, math
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import tower17 as t
from build123d import export_stl, Box, Pos, Cylinder, Rot

SRC, DST = os.path.join(D, "out_tower17", "stl"), os.path.join(D, "out_tower17", "stl_D")
SLOT_L, SLOT_H, SLOT_Z = 7 * t.PITCH + t.HOLE_D, t.HOLE_D, 322.5
ANT = (15.5, 6.5, 0.2); ANT_ZC = 319.0; GAP = 10.0
VHB = 1.1                                                  # 3M VHB on the plate inner face (pcb, PCB-36)
SPC = (20.0, 10.0)                                         # spacer face z x y: larger than the antenna for an easier stick; ⚠️ SCS plastic sheet thickness (8.9 here)
XA = t.XR + GAP                                            # antenna back face (on the spacer), x -155.75

def build_parts():
    shutil.rmtree(DST, ignore_errors=True); shutil.copytree(SRC, DST)
    for f in glob.glob(os.path.join(DST, "ant_*.stl")) + glob.glob(os.path.join(DST, "w_h7*.stl")):
        os.remove(f)
    t.ANT_YZ = (999.0, 999.0)                                 # no RP-SMA hole, neighbours back
    plate = t.plate(False)
    xo, xi = t.XR - t.PT - 1, t.XR + 1
    slot = Pos((xo + xi) / 2, 0, SLOT_Z) * Box(xi - xo, SLOT_L - SLOT_H, SLOT_H)
    for s in (-1, 1):
        slot += Pos((xo + xi) / 2, s * (SLOT_L - SLOT_H) / 2, SLOT_Z) * Rot(0, 90, 0) * Cylinder(SLOT_H / 2, xi - xo)
    export_stl(plate - slot, os.path.join(DST, "plate_rear.stl"))
    def stad(L, H, x0, x1):
        s_ = Pos((x0 + x1) / 2, 0, SLOT_Z) * Box(x1 - x0, L - H, H)
        for sg in (-1, 1):
            s_ += Pos((x0 + x1) / 2, sg * (L - H) / 2, SLOT_Z) * Rot(0, 90, 0) * Cylinder(H / 2, x1 - x0)
        return s_
    x1 = t.XR - t.PT; x0 = x1 - 0.06                       # label target: a 1 mm rim on the slot edge, flush with the plate's outer face
    export_stl(stad(SLOT_L + 2.0, SLOT_H + 2.0, x0, x1) - stad(SLOT_L, SLOT_H, x0 - 1, x1 + 1), os.path.join(DST, "ant_D_slotrim.stl"))
    export_stl(Pos(t.XR + VHB / 2, 0, ANT_ZC) * Box(VHB, SPC[1], SPC[0]), os.path.join(DST, "ant_D_vhb.stl"))
    export_stl(Pos(t.XR + VHB + (GAP - VHB) / 2, 0, ANT_ZC) * Box(GAP - VHB, SPC[1], SPC[0]), os.path.join(DST, "ant_D_spacer.stl"))
    export_stl(Pos(XA + ANT[2] / 2, 0, ANT_ZC) * Box(ANT[2], ANT[1], ANT[0]), os.path.join(DST, "ant_D_flex.stl"))

def coax_meshes():
    import pyvista as pv
    h7 = np.array(json.load(open(os.path.join(D, "harness17_paths.json")))["w_h7_coax"]["pts"])
    k = int(np.argmin(np.abs(h7[:, 0] + 119.5) + np.abs(h7[:, 1] - 11.5)))     # leave the H7 route over the relay end of the BMS
    zb = ANT_ZC - ANT[0] / 2
    tail = np.array([(-136.0, 8.0, 330.0), (-138.0, 9.0, 314.0), (-146.0, 5.0, 311.0), (XA + 3.0, 1.0, zb - 0.4), (XA + 0.6, 0.0, zb - 0.6), (XA + 0.1, 0.0, zb + 0.8)])      # comes in from the side and below, never across the antenna face
    pts = np.vstack([h7[:k + 1], tail])
    sp = pv.Spline(pts, 400)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(sp.points, axis=0), axis=1))]
    j = int(np.argmin(np.abs(L - (L[-1] - 93.5))))                               # pigtail 93.5 mm from the antenna
    a, b = sp.points[max(j - 3, 0)], sp.points[min(j + 3, len(L) - 1)]
    joint = pv.Cylinder(center=(a + b) / 2, direction=b - a, radius=2.0, height=6.0)
    jc = (a + b) / 2; d_ = (b - a) / np.linalg.norm(b - a)
    tie = pv.ParametricTorus(ringradius=3.2, crosssectionradius=0.6).rotate_vector(np.cross((0, 0, 1), d_) if abs(d_[2]) < 0.99 else (1, 0, 0), float(np.degrees(np.arccos(np.clip(d_[2], -1, 1)))), inplace=False).translate(jc + 6.0 * d_, inplace=False)
    print("joint at", np.round(jc, 1))
    return sp.tube(radius=0.565, n_sides=12), joint, L[-1], tie

if __name__ == "__main__":
    build_parts()
    import render_tower17_plain as R
    R.MAT.update({"ant_D_vhb": ("#7A9CC6", 0.2, 1), "ant_D_slotrim": ("#3E4045", 0.35, 1), "ant_D_flex": ("#C9A94A", 0.4, 1), "ant_D_spacer": ("#E8E4D8", 0.2, 1), "ant_D_coax": ("#00B8D4", 0.3, 1), "ant_D_joint": ("#C9A94A", 0.4, 1)})
    R.LABELS[:] = [("ant_D_flex", "Flex antenna AANI-FB-0154-1"), ("ant_D_spacer", "Plastic spacer 8.9 mm (polycarbonate)"), ("ant_D_vhb", "3M VHB tape 1.1 mm"), ("tie_ant_D", "Tie: coax strain relief"), ("ant_D_joint", "U.FL joint (extension not picked)"),
                   ("ant_D_coax", "Antenna coax to BMS"), ("ant_D_slotrim", "Antenna slot 59.3 x 4.8"), ("plate_rear", "Rear plate"), ("lid", "Lid"),
                   ("relay_body", "Charger relay"), ("fan_8015", "80 mm fan"), ("bms_pcb", "BMS board"), ("inverter", "Inverter")]
    M = R.load("stl_D")
    coax, joint, Lc, tie = coax_meshes(); M["ant_D_coax"] = coax; M["ant_D_joint"] = joint; M["tie_ant_D"] = tie
    print(f"coax route {Lc:.0f} mm; antenna top z {ANT_ZC + ANT[0] / 2:.2f}, lid inner face z {t.LID_IN:.2f}: {t.LID_IN - ANT_ZC - ANT[0] / 2:.2f} mm")
    sub = "PCB-36 option D, not checked yet"
    LO = ("lid", "screws_lid", "pem_body_lid", "pem_lid_panel", "screws_panel", "panel_")
    R.shot("pcb36_D_1_rear.png", "Option D from the rear: one 59 mm slot above the hole grid, centred; no antenna outside", M,
           view=(-1.0, -0.45, 0.28), focal=(-10, -95, 215), dist=900, labels=("ant_D_slotrim",), force_right=("Antenna slot 59.3 x 4.8",), sub=sub)
    lid_gap = t.LID_IN - ANT_ZC - ANT[0] / 2
    R.shot("pcb36_D_2_section.png", f"Section through the slot centre (y 0): antenna 10 mm in, lid {lid_gap:.1f} mm above its top, fan below", M,
           view=(0.0, -1.0, 0.05), clip=((0, -1, 0), (0, 0.0, 0), ""), focal=(t.XR + 8, 0, 312), dist=300, edges=True,
           labels=("ant_D_flex", "ant_D_spacer", "ant_D_vhb", "lid", "fan_8015", "relay_body", "ant_D_coax"), sub=sub, pad=900)
    R.shot("pcb36_D_3_inside.png", "From inside, looking back at the slot: antenna on its spacer, coax tied at the joint", M,
           view=(1.0, 0.25, 0.3), clip=((1, 0, 0), (t.XR + 45, 0, 0), ""), focal=(t.XR + 5, 0, 316), dist=230, hide=LO,
           labels=("ant_D_flex", "ant_D_spacer", "ant_D_coax", "ant_D_joint", "tie_ant_D", "fan_8015", "relay_body"), sub=sub, pad=900)
    R.shot("pcb36_D_4_mount.png", "How it's mounted: plate, VHB tape, plastic spacer, flex antenna on its own adhesive", M,
           view=(0.55, 0.8, 0.25), clip=((1, 0, 0), (t.XR + 30, 0, 0), ""), focal=(t.XR + 6, 0, 318), dist=95, hide=LO,
           labels=("ant_D_flex", "ant_D_spacer", "ant_D_vhb", "ant_D_slotrim", "ant_D_coax", "fan_8015"), sub=sub, pad=900)
    for n in ("pcb36_D_1_rear.png", "pcb36_D_2_section.png", "pcb36_D_3_inside.png", "pcb36_D_4_mount.png"):
        R.jpg(n)
