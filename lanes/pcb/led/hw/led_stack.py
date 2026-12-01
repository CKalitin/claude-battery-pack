#!/usr/bin/env python3
"""Black solder mask, white silk, 1.6 mm FR-4 in the board file (Chris 2026-12-01: all PCBs black). Text edit, copper untouched; run after led_silk.py."""
import os, re
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "led.kicad_pcb"); s = open(p).read()
st = '''(stackup
			(layer "F.SilkS" (type "Top Silk Screen") (color "White"))
			(layer "F.Paste" (type "Top Solder Paste"))
			(layer "F.Mask" (type "Top Solder Mask") (color "Black") (thickness 0.01))
			(layer "F.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 1" (type "core") (color "FR4 natural") (thickness 1.51) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
			(layer "B.Cu" (type "copper") (thickness 0.035))
			(layer "B.Mask" (type "Bottom Solder Mask") (color "Black") (thickness 0.01))
			(layer "B.Paste" (type "Bottom Solder Paste"))
			(layer "B.SilkS" (type "Bottom Silk Screen") (color "White"))
			(copper_finish "ENIG")
			(dielectric_constraints no)
		)
		'''
if "(stackup" not in s:
    i = s.index("(setup") + len("(setup"); s = s[:i] + "\n\t\t" + st + s[i:]; open(p, "w").write(s); print("stackup added")
else: print("stackup present")
