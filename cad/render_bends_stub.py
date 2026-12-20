"""The stub antenna (PCB-36) and the 3 x OD power leads at the relay and shunt (MB-48), in the MB-50 label style.
Run: xvfb-run -a ~/.venvs/cad/bin/python render_bends_stub.py [stl folder under out_tower17]"""
import sys
import render_tower17_plain as R
M = R.load(sys.argv[1] if len(sys.argv) > 1 else "stl")
R.LABELS[:] = [("ant_whip", "Stub antenna, 28 mm long"), ("plate_rear", "Rear plate"), ("relay_body", "Charger relay"), ("w_p1a", "Charger + to relay"), ("w_p1b", "Relay to fuse"),
               ("w_p2", "Charger \u2212 to shunt"), ("w_p3", "Inverter + to fuse"), ("w_p4", "Inverter \u2212 to shunt"), ("shunt_bar", "Shunt"), ("inverter", "Inverter")]
R.MAT.update({"w_p1a": ("#E0701A", 0.3, 1), "w_p1b": ("#FFC21A", 0.3, 1), "w_p2": ("#2A8FE0", 0.3, 1), "w_p3": ("#E03030", 0.3, 1), "w_p4": ("#35B56A", 0.3, 1)})
R.shot("pcb36_stub_rear.png", "Stub antenna on the rear plate", M, view=(-1.0, -0.45, 0.28), focal=(-10, 0, 180), dist=980, labels=("ant_whip",), sub="Abracon PRO-EX-348, 12 mm across")
OPEN = ("lid", "screws_lid", "pem_body_lid", "pem_lid_panel", "screws_panel", "panel_", "body_half", "plate_", "ant_", "pe_", "w_pe", "w_a", "w_h", "tie_", "bms_", "plug_j", "screws_bms", "fan_", "screws_fan", "diffuser", "ledboard", "flex", "ring_chassis", "feet", "fuseholder", "screws_rear", "screws_front", "pem_bond", "lid_pe_nut")
R.shot("bends_relay.png", "Wire bends at the charger relay", M, hide=OPEN, view=(-0.75, 0.75, 0.75), focal=(-105, 35, 278), dist=300, edges=False,
       labels=("relay_body", "w_p1a", "w_p1b", "inverter"), sub="Every bend is 3 times the wire's diameter")
R.shot("bends_shunt.png", "Wire bends at the shunt", M, hide=OPEN, view=(-0.8, -0.75, 0.6), focal=(-95, -35, 272), dist=320, edges=False,
       labels=("shunt_bar", "w_p2", "w_p4", "w_p3", "w_p1b"), sub="Every bend is 3 times the wire's diameter")
for n in ("pcb36_stub_rear.png", "bends_relay.png", "bends_shunt.png"): R.jpg(n)
