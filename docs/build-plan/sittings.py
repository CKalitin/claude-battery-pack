"""Sittings, what each step is for, and the pages made from them (hours table on page 1, one tick list per sitting).
Class of a step: b = builds the pack; p = check or test that protects you or the pack; n = can wait until the pack is in use."""
import re, glob, os
H = os.path.dirname(os.path.abspath(__file__))
SIT = [("A", "Tools, work area, safety", "2 3", "nothing"), ("B", "Open and count each parcel", "4", "each parcel"),
       ("C", "Sort and mark the cells", "5", "nothing, they're here"), ("D", "Trial crimps, then your own cables", "6.1-6.24", "DigiKey, Powerpole crimper; C10 also the vendor's C05"),
       ("E", "Test the bought parts alone", "8", "each part, a bench supply"), ("F", "Flex and LED board", "7.1-7.5", "those boards, about 31 December to 8 January"),
       ("G", "Metal, earth joints, power bay, decks", "9.1-9.21 9.23", "SendCutSend, from 5 January"), ("H", "Cell module, then its 24 h", "10", "F and G"),
       ("I", "Control board: solder, flash, test", "7.6-7.99", "the board, five vendor cables"), ("J", "Assembly 1: module, charger deck, front", "11.1-11.6", "G and H, a second person"),
       ("K", "Assembly 2: power bay, inverter, board, leads", "9.22 6.25 11.7-11.99", "I and J"), ("L", "Fuse, strap, first close, lid, mains tests", "12.1-12.11 6.26 12.12 6.27 12.13 6.28 12.14-12.99", "K, a second person"),
       ("M", "First power, first charge, load test", "13", "L, a released pack image")]
P = """2 3.4a 3.5 3.6 4 5.1 5.2 6.1a-6.5 6.14-6.22 6.23b 7.2 7.3 7.5 7.10 7.12 7.15 7.16 7.18-7.25 7.27-7.34 7.36 7.37 8.2-8.12 9.2a 9.13 9.19 9.23
10.1 10.7 10.11 10.12 11.1 11.22 12.1 12.5 12.7 12.9 12.16-12.20 12.24 13.2-13.10""".split()
N = "7.35 7.38 8.13 8.14 13.11-13.13".split()
B = {"4.10"}                                         # shopping, not a check
def steps():
    o = []
    for f in sorted(glob.glob(f"{H}/[0-9][0-9]-*.md")):
        if f[-12:] == "15-tables.md": continue
        cur = None
        for l in re.sub(r"<!--.*?-->", "", open(f).read(), flags=re.S).split("\n"):
            m = re.match(r"### ((\d+)\.(\d+)([a-z]?))\s+(.*)", l)
            if m: cur = dict(id=m[1], k=(int(m[2]), int(m[3]), m[4]), name=m[5].strip(), min=0, torque=[], blanks=0, person=False); o.append(cur); continue
            if not cur: continue
            t = re.match(r"\*(?:.*?· )?(?:about )?(\d+) min", l)
            if t and not cur["min"]: cur["min"] = int(t[1])
            cur["torque"] += [v.strip(" .:") for v in re.findall(r"\*\*([^*]*?\d N·m)[^*]*\*\*", l)]
            cur["blanks"] += l.count("____") > 0
            cur["person"] |= l.startswith("**Second person:**")
    return o
S = steps()
def pick(spec):
    r = []
    for x in spec.split() if isinstance(spec, str) else spec:
        a, _, b = x.partition("-"); q = lambda s: (int(s.split(".")[0]), int(re.match(r"\d+", s.split(".")[1])[0]), re.sub(r"^\d+", "", s.split(".")[1]))
        for s in S:
            if "." not in a: ok = s["k"][0] == int(a)
            elif b: ok = q(a) <= s["k"] <= (q(b)[0], q(b)[1], "~")
            else: ok = s["k"] == q(a)
            if ok and s not in r: r.append(s)
    return r
def cls(s): return "b" if s["id"] in B else "p" if s in PP else "n" if s in NN else "b"
PP, NN = pick(P), pick(N)
mins = lambda r: sum(s["min"] for s in r)
h = lambda m: f"{m / 60:.0f}" if m >= 600 else f"{m / 60:.1f}".replace(".0", "")
def check():
    c = {}
    for sit in SIT:
        for s in pick(sit[2]): c.setdefault(s["id"], []).append(sit[0])
    bad = [f"{s['id']} in no sitting" for s in S if s["id"] not in c and s["k"][0] not in (1, 14, 15, 16)] + [f"{k} in {v}" for k, v in c.items() if len(v) > 1]
    return bad
def total(): return sum(mins(pick(x[2])) for x in SIT)
def last(n): return max(s["k"][1] for s in S if s["k"][0] == n)
def span(sp):
    if sp.startswith("12.1-"): return f"12.1 to 12.{last(12)}, with 6.26 to 6.28"
    sp = re.sub(r"(\d+)\.99", lambda m: f"{m[1]}.{last(int(m[1]))}", sp)
    return ", ".join(x.replace("-", " to ") if "." in x else "section " + x for x in sp.split())
def sitting_table():
    return "| | Work | Steps | Hours | Waits for |\n|---|---|---|---|---|\n" + "\n".join(f"| **{a}** | {w} | {span(sp)} | {h(mins(pick(sp)))} | {q} |" for a, w, sp, q in SIT)
def hours_table():
    rows = []
    for a, w, sp, q in SIT:
        r = pick(sp); rows.append((mins(r), w, *[mins([s for s in r if cls(s) == c]) for c in "bpn"]))
    rows.sort(reverse=True); z = lambda m: h(m) if m else ""
    t = [sum(r[i] for r in rows) for i in (0, 2, 3, 4)]
    return "| Work, biggest first | Hours | Building | Checks that protect you or the pack | Can wait |\n|---|---|---|---|---|\n" + "\n".join(f"| {r[1]} | {h(r[0])} | {z(r[2])} | {z(r[3])} | {z(r[4])} |" for r in rows) + f"\n| **All** | **{h(t[0])}** | **{h(t[1])}** | **{h(t[2])}** | **{h(t[3])}** |"
def ticklists(pages):
    o = ["## Tick lists", "", "One page per sitting. Print it, tick each step when its check has passed, and use the page number to find the step. **Torque** is in the order you need it. **Write** means the step has readings to fill in."]
    for a, w, sp, q in SIT:
        r = pick(sp); o += ['', '<div class="pb"></div>', '', f"### Sitting {a}: {w}", "", f"{h(mins(r))} hours. Waits for: {q}. Date: ____________", "", "| ✓ | Step | What | Min | Torque | Write | Page |", "|---|---|---|---|---|---|---|"]
        for s in r:
            tq = ", ".join(dict.fromkeys(re.sub(r"^.*?(\d[\d.]* N·m)$", r"\1", x) for x in s["torque"]))
            nm = f"**{s['name']}**" if s["name"].startswith("Gate") else s["name"]
            o.append(f"| ☐ | {s['id']} | {nm}{' (second person)' if s['person'] else ''} | {s['min'] or ''} | {tq} | {'yes' if s['blanks'] else ''} | {pages.get(s['id'], '')} |")
        o += ["", "Stopped at step ______. State I left it in: ______________________________"]
    return "\n".join(o)
if __name__ == "__main__": print("\n".join(check()) or "every step is in exactly one sitting"); print(sitting_table()); print(hours_table())
