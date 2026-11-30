#!/usr/bin/env python3
"""stackup.py BOARD: 4-layer stack-up, black mask, white silk, ENIG (B24, B26)"""
import sys
p = sys.argv[1]; s = open(p).read()
if "(stackup" not in s:
    L = lambda n, t, x="": f'\t\t\t(layer "{n}" (type "{t}"){x})\n'
    d = ' (color "FR4 natural") (thickness %s) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02)'
    st = "\n\t\t(stackup\n" + L("F.SilkS", "Top Silk Screen", ' (color "White")') + L("F.Paste", "Top Solder Paste") + L("F.Mask", "Top Solder Mask", ' (color "Black") (thickness 0.01)') \
        + L("F.Cu", "copper", " (thickness 0.035)") + L("dielectric 1", "prepreg", d % 0.2) + L("In1.Cu", "copper", " (thickness 0.035)") + L("dielectric 2", "core", d % 1.04) + L("In2.Cu", "copper", " (thickness 0.035)") \
        + L("dielectric 3", "prepreg", d % 0.2) + L("B.Cu", "copper", " (thickness 0.035)") + L("B.Mask", "Bottom Solder Mask", ' (color "Black") (thickness 0.01)') + L("B.Paste", "Bottom Solder Paste") + L("B.SilkS", "Bottom Silk Screen", ' (color "White")') \
        + '\t\t\t(copper_finish "ENIG")\n\t\t\t(dielectric_constraints no)\n\t\t)'
    i = s.index("(setup") + 6; open(p, "w").write(s[:i] + st + s[i:])
