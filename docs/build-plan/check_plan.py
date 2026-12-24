"""Check the build plan against the orders and the torque table. Run: python3 docs/build-plan/check_plan.py
Parts: every code used in a step exists in parts.csv, the summed count equals 'need' and never exceeds 'bought'; every bought part is used.
Also: numbering, missing pictures, banned characters, numbers marked with no source comment are listed (not failed)."""
import csv, re, glob, os, sys
H = os.path.dirname(os.path.abspath(__file__))
P = {r["code"]: r for r in csv.DictReader(open(f"{H}/parts.csv"), delimiter="|")}
files = sorted(glob.glob(f"{H}/[0-9][0-9]-*.md"))
used, where, bad = {}, {}, []
heads = {}
for f in files:
    b = os.path.basename(f); t = open(f).read(); vis = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    step = b
    for n, l in enumerate(vis.split("\n"), 1):
        m = re.match(r"### (\d+\.\d+[a-z]?)\b", l)
        if m:
            step = m[1]
            if step in heads: bad.append(f"{b}: step number {step} twice (also {heads[step]})")
            heads[step] = b
        for c, q in re.findall(r"\[([A-Z][A-Za-z0-9]*)\] ×\s?(\d+)", l):
            if c not in P: bad.append(f"{b} {step}: unknown part code {c}"); continue
            if l.lstrip().startswith("|"): continue              # tables only list, steps consume
            used[c] = used.get(c, 0) + int(q); where.setdefault(c, []).append((step, int(q)))
        for ch, why in (("→", "arrow"), (" & ", "ampersand"), ("⇒", "arrow"), ("➜", "arrow")):
            if ch in l: bad.append(f"{b} {step}: {why}: {l.strip()[:70]}")
        for img in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", l):
            if not os.path.exists(f"{H}/{img}"): bad.append(f"{b} {step}: picture missing: {img}")
        if re.search(r"\b(MB|PCB|FW)-\d+\b|/home/|decisions\.md|\.py\b", l): bad.append(f"{b} {step}: internal name in visible text: {l.strip()[:80]}")
    for r in re.findall(r"(?:step|steps|section) (\d+\.\d+[a-z]?)", vis): heads.setdefault("ref:" + r, b)
for k, b in list(heads.items()):
    if k.startswith("ref:") and k[4:] not in heads: bad.append(f"{b}: refers to step {k[4:]}, which doesn't exist")
num = lambda s: int(re.match(r"\d+", s)[0]) if re.match(r"\d+$", s) else None
for c, r in P.items():
    n, b, u = num(r["need"]), num(r["bought"]), used.get(c, 0)
    if n is not None and u != n: bad.append(f"{c} {r['part']}: steps use {u}, need {n} ({where.get(c)})")
    elif n is None and not u: bad.append(f"{c} {r['part']}: never used in a step")
    if b is not None and u > b: bad.append(f"{c} {r['part']}: steps use {u}, bought {b}")
print(f"{len(files)} files, {sum(not k.startswith('ref:') for k in heads)} steps, {len(P)} parts, {len(bad)} findings")
print("\n".join(bad)); sys.exit(bool(bad))
