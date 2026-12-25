"""Verdict on a full_run.sh log: lists EVERY failing line (no hand filter), and says NOT CLEAN if any stage is missing.
Usage: run_summary.py LOG. Exit 0 only if clean. (2026-12-01: a hand-written grep hid a deck-2 web FAIL.)"""
import re, sys
L = open(sys.argv[1], errors="replace").read().split("\n")
BAD = re.compile(r"\bFAIL\b|OUTSIDE|Traceback|Error\b|matches no fastener|hit:|BLOCK|break-out|<-- FAIL|^\s*(bs\d+_fuse_\d|strap_main) .* through ")
OK = re.compile(r"hit None|holes vs fasteners: PASS|^controls ok: .* as it must;")      # the last: worst_gaps17's own positive control, 24 Dec
stages = [l[4:].strip() for l in L if l.startswith("=== ")]
need = ["export", "route", "bends", "plugs", "run", "flats", "clearance", "assembly"]
bad = [(i + 1, l.strip()) for i, l in enumerate(L) if BAD.search(l) and not OK.search(l)]
inter = [l for l in L if l.startswith("interferences")]
if inter and not inter[-1].startswith("interferences: none"): bad.append((0, inter[-1]))
missing = [s for s in need if s not in stages] + ([] if "ALLDONE" in L else ["ALLDONE"]) + ([] if inter else ["interference line"])
passes = [l for l in L if l.strip() == "OVERALL: PASS"]
if len(passes) < 2: missing.append(f"OVERALL: PASS lines ({len(passes)} of 2: clearance, assembly)")
if not any(l.startswith("worst-case gaps: PASS") for l in L): missing.append("worst-case gaps: PASS")
print("stages:", " ".join(stages)); print("interferences:", inter[-1] if inter else "none found")
for s in missing: print("MISSING:", s)
for n, l in bad: print(f"FAILED (line {n}):", l[:170])
t = [l for l in L if "under 3 x OD" in l]
if t: print("info:", t[-1])
clean = not bad and not missing
print("VERDICT:", "CLEAN" if clean else f"NOT CLEAN ({len(bad)} failing lines, {len(missing)} missing)"); sys.exit(0 if clean else 1)
