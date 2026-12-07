#!/usr/bin/env python3
"""Gate: every IC on the board has a row in the per-IC datasheet layout table (PCB-25, Chris 2026-12-07).
Usage: layout_guidelines_gate.py board.kicad_pcb design/layout-guidelines.md [prefixes=U]
Refs written as 'U801/802/1001' count for U801, U802 and U1001. Exit 1 if any IC is missing."""
import re, sys, pcbnew
board, md = sys.argv[1], open(sys.argv[2]).read()
pre = tuple((sys.argv[3] if len(sys.argv) > 3 else "U").split(","))
seen = set()
for m in re.finditer(r"\b([A-Z]+)(\d+)((?:/\d+)*)", md):
    seen.add(m.group(1) + m.group(2))
    for n in m.group(3).split("/")[1:]: seen.add(m.group(1) + n)
refs = sorted({f.GetReference() for f in pcbnew.LoadBoard(board).GetFootprints()
               if re.fullmatch(r"[A-Z]+\d+", f.GetReference()) and f.GetReference().rstrip("0123456789") in pre})
miss = [r for r in refs if r not in seen]
print(f"layout-guidelines gate: {len(refs)} ICs, {len(miss)} without a datasheet-layout row" + (": " + " ".join(miss) if miss else ""))
sys.exit(bool(miss))
