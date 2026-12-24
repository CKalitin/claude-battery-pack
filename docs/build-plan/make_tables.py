"""Write 15-tables.md from the steps: torque card, times per section, parts by order with the step that uses them. Run after any change: python3 docs/build-plan/make_tables.py
The record sheet (record.md) is written by hand and appended."""
import csv, re, glob, os
H = os.path.dirname(os.path.abspath(__file__))
P = {r["code"]: r for r in csv.DictReader(open(f"{H}/parts.csv"), delimiter="|")}
steps, use, torque = [], {}, []
for f in sorted(glob.glob(f"{H}/[0-9][0-9]-*.md")):
    if f.endswith("15-tables.md"): continue
    vis = re.sub(r"<!--.*?-->", "", open(f).read(), flags=re.S)
    cur = None
    for l in vis.split("\n"):
        m = re.match(r"### (\d+\.\d+[a-z]?)\s+(.*)", l)
        if m: cur = m[1]; steps.append([cur, m[2].strip(), 0, ""]); continue
        if cur is None: continue
        t = re.match(r"\*(.+?) · (\d+) min(?:utes)?\b(.*)\*\s*$", l)
        if t: steps[-1][2] = int(t[2]); steps[-1][3] = t[1]
        if not l.lstrip().startswith("|"):
            for c, q in re.findall(r"\[([A-Z][A-Za-z0-9]*)\] ×\s?(\d+)", l): use.setdefault(c, []).append((cur, int(q)))
            for v in re.findall(r"\*\*([^*]*?\d(?:\.\d+)? N·m[^*]*)\*\*", l):
                torque.append((cur, steps[-1][1], v.strip(), re.sub(r"[*`]", "", re.sub(r"^\s*(\d+\.|-)\s*", "", l)).strip()))
o = ["## 15. Tables", "", "### Torque card", "", "Every tightening in the plan, in order. Tick each one when the stripe is painted.", "", "| Step | Torque | Which joint | Done |", "|---|---|---|---|"]
for s, n, v, l in torque: o.append(f"| {s} | {v} | {n} | |")
o += ["", "### Time per section", "", "| Section | Hands-on time, estimate |", "|---|---|"]
sec = {}
for s, n, m, r in steps: sec.setdefault(int(s.split('.')[0]), []).append(m)
for k, v in sorted(sec.items()): o.append(f"| {k} | {sum(v) // 60} h {sum(v) % 60:02d} min, {len(v)} steps |")
tot = sum(sum(v) for v in sec.values()); o.append(f"| **All** | **{tot // 60} h {tot % 60:02d} min** |")
o += ["", "### Every part, by order, and the step that uses it", ""]
by = {}
for r in P.values(): by.setdefault(r["order"], []).append(r)
for k, rs in by.items():
    o += [f"**{k}**", "", "| Code | Part | Number | Bought | Used in step |", "|---|---|---|---|---|"]
    for r in rs: o.append(f"| {r['code']} | {r['part']} | {r['number']} | {r['bought']} | {', '.join(f'{s} (×{q})' for s, q in use.get(r['code'], [])) or 'not used'} |")
    o.append("")
if os.path.exists(f"{H}/record.md"): o.append(open(f"{H}/record.md").read())
open(f"{H}/15-tables.md", "w").write("\n".join(o) + "\n"); print(len(steps), "steps,", len(torque), "torques,", tot, "min; steps without a time:", [s[0] for s in steps if not s[2]])
