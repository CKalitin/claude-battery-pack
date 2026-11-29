#!/usr/bin/env python3
"""Print a library symbol's pins: python3 pins.py Lib:Name [unit]
Shows number, name, type, and the pin tip in sheet coordinates when placed at (0,0), rot 0
(sheet Y down), plus which way the pin points out of the body."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import schlib  # noqa: E402

lib = schlib.Library(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
for lib_id in sys.argv[1:]:
    unit = 1
    if "@" in lib_id:
        lib_id, unit = lib_id.split("@")
        unit = int(unit)
    sym = lib.get(lib_id)
    print(f"== {lib_id} units={sym.units}")
    for p in sym.pins(unit):
        x, y = schlib.pin_position(sym, p, 0, 0, 0, None)
        d = schlib.pin_outward(p, 0, None)
        print(f"  {p['num']:>4} {p['name']:<16} {p['etype']:<14} ({x:7.2f},{y:7.2f}) out={d}")
