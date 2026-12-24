"""core/led_map.h against the board: pcb's REV C map, the front plate's nodes and the placement file the fab got. python3 test_led_map.py
Reads the header as text, not through tools/gen_led_map.py, so a fault in the generator shows here. Ends with planted faults that must be noticed."""
import csv, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "..", "..", "..", ".."); P = os.path.join(R, "lanes", "pcb", "led", "revc")
def read(t):
    d = {k: int(v) for k, v in re.findall(r"#define (LED_\w+) (\d+)", t)}
    slot = [int(x) for x in re.search(r"LED_SLOT\[LED_SLOT_N\] = \{(.*?)\};", t, re.S)[1].replace("\n", "").split(",") if x.strip()]
    mat = [(int(a), int(b)) for a, b in re.findall(r"\{(\d+),(\d+)\}", t)]
    return d, slot, mat
def check(t, rows, nodes, cpl):
    d, slot, mat = read(t); bad = []
    def T(c, m):
        if not c: bad.append(m)
    T((d["LED_MAP_N"], d["LED_SLOT_N"], d["LED_MATRIX_N"]) == (617, 21, 596) and (len(slot), len(mat)) == (21, 596), "617 = 21 top row + 596 matrix")
    T(d["LED_SLOT_FIRST"] == 0 and d["LED_MATRIX_FIRST"] == 21, "top row first on the chain, matrix from index 21")
    chain = [(33, j) for j in slot] + mat                                   # node of chain index i
    T(len(set(chain)) == len(chain), "each LED once")
    T(all(k <= 32 and j <= 20 for k, j in mat), "matrix rows 0-32, columns 0-20")
    # node (32,1): never an LED (J1 pin). Since MB-57 (2026-12-24) it is a hole that stays dark; the older node file doesn't list it. The file's `use` names are not read
    N = {(n["k"], n["j"]): n for n in nodes}; T(len(N) == len(nodes), "each node once"); T((32, 1) not in chain, "no LED at (32,1)")
    T(set(chain) == set(N) - {(32, 1)}, "an LED behind every hole except (32,1), and nowhere else"); d1 = N.get((32, 1))
    T(d1 is None or (abs(d1["y"] + 70.0312) < 0.01 and abs(d1["z"] - 289) < 0.01), "the hole at (32,1) is on the grid")
    T([(int(r["k"]), int(r["j"])) for r in rows] == chain and [int(r["index"]) for r in rows] == list(range(617)), "chain order = led_map.csv")
    T(all(q in N and abs(float(r["y_mm"]) - N[q]["y"]) < 0.01 and abs(float(r["z_mm"]) - N[q]["z"]) < 0.01 for r, q in zip(rows, chain)), "positions = spec/c2_front_nodes.json")
    # fab/led-cpl.csv: LEDn is the n-th on the chain; its origin is the board corner at y -80, z 36 (plus 0.03 mm)
    T(all(abs(float(cpl["LED%d" % (i + 1)]["Mid X"]) - N[q]["y"] - 80) < 0.05 and abs(float(cpl["LED%d" % (i + 1)]["Mid Y"]) - N[q]["z"] + 36) < 0.05 for i, q in enumerate(chain) if q in N) if len(chain) == 617 else False, "positions = the fab's placement file")
    return bad
t = open(os.path.join(H, "..", "core", "led_map.h")).read(); rows = list(csv.DictReader(open(os.path.join(P, "led_map.csv"))))
nodes = json.load(open(os.path.join(R, "spec", "c2_front_nodes.json")))["nodes"]; cpl = {r["Designator"]: r for r in csv.DictReader(open(os.path.join(P, "fab", "led-cpl.csv")))}
bad = check(t, rows, nodes, cpl)
sw = lambda a, b: t.replace(a, "@", 1).replace(b, a, 1).replace("@", b, 1)
E = [("two LEDs swapped", sw("{32,3}", "{32,4}")), ("one LED twice", t.replace("{31,5}", "{31,6}", 1)), ("LED at (32,1)", t.replace("{32,2}", "{32,1}", 1)), ("one LED missing", t.replace("{0,19},", "", 1)),
     ("top row reversed", t.replace("20, 19, 18", "18, 19, 20", 1)), ("matrix off by one", t.replace("LED_MATRIX_FIRST 21", "LED_MATRIX_FIRST 20")), ("top row LED in the matrix", t.replace("{32,0}", "{33,0}", 1)), ("LED behind the lettering", t.replace("{24,5}", "{24,6}", 1))]
for n, u in E:
    if u == t: bad.append("fault not planted: " + n)
    elif not check(u, rows, nodes, cpl): bad.append("fault not noticed: " + n)
# both versions of the node file must pass: without (32,1), and with it as a hole; any other hole without an LED, or LED without a hole, must not
old = [n for n in nodes if (n["k"], n["j"]) != (32, 1)]; new = [dict(n, use="matrix") for n in old] + [{"k": 32, "j": 1, "y": -70.0312, "z": 289.0, "use": "no_led"}]
for n, v in (("without", old), ("with", new)): bad += [f"node file {n} (32,1): {x}" for x in check(t, rows, v, cpl)]
for n, v in (("one hole missing", new[1:]), ("a hole behind no LED", new + [{"k": 24, "j": 6, "y": 0, "z": 0, "use": "matrix"}]), ("(32,1) off the grid", old + [dict(new[-1], z=290.0)])):
    if not check(t, rows, v, cpl): bad.append("fault not noticed: " + n)
moved = [dict(r) for r in rows]; moved[100]["y_mm"] = "0.5"
if not check(t, moved, nodes, cpl): bad.append("fault not noticed: LED moved on the board")
for b in bad: print("FAIL", b)
print(f"led map: 617 LEDs, {len(E) + 4} planted faults, {len(bad)} failures"); sys.exit(bool(bad))
