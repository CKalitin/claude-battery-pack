"""Hours per section or step range, read from the step lines. python3 docs/build-plan/times.py 11.1-11.10 7"""
import re, glob, os, sys
H = os.path.dirname(os.path.abspath(__file__))
def steps():
    o = []
    for f in sorted(glob.glob(f"{H}/[0-9][0-9]-*.md")):
        if f.endswith("15-tables.md"): continue
        cur = None
        for l in open(f):
            m = re.match(r"### (\d+)\.(\d+)([a-z]?)\s", l)
            if m: cur = [int(m[1]), int(m[2]), m[3], 0]; o.append(cur); continue
            t = re.match(r"\*(?:.*?· )?(?:about )?(\d+) min", l)
            if t and cur and not cur[3]: cur[3] = int(t[1])
    return o
def minutes(spec):
    a, _, b = spec.partition("-"); k = lambda s: tuple(int(x) for x in s.split("."))
    if "." not in a: return sum(s[3] for s in steps() if s[0] == int(a))
    return sum(s[3] for s in steps() if k(a) <= (s[0], s[1]) <= k(b or a))
if __name__ == "__main__":
    for s in sys.argv[1:]: m = minutes(s); print(s, m, "min", round(m / 60, 1), "h")
