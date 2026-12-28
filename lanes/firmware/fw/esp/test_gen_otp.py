#!/usr/bin/env python3
"""gen_otp.py against changed copies of bq76952.md. TRM=<the manual's text> python3 test_gen_otp.py"""
import os, re, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); MD = open(H + "/../../../pcb/bms/design/parts/bq76952.md", encoding="utf8").read(); n = bad = 0
def gen(md):
    d = tempfile.TemporaryDirectory(); open(d.name + "/b.md", "w", encoding="utf8").write(md); r = subprocess.run([sys.executable, H + "/gen_otp.py", d.name + "/b.md", d.name], capture_output=True, text=True)
    f = {k: open(d.name + "/" + k).read() if os.path.exists(d.name + "/" + k) else None for k in ("otp_table.h", "otp_table_hwd.h")}; return r.returncode, f
def T(ok, what):
    global n, bad; n += 1; bad += not ok
    if not ok: print("FAIL", what)
rc, f = gen(MD); reg = lambda s: re.findall(r"\{0x(\w+), 0x(\w+), (\d)\}", s)
T(rc == 0 and f["otp_table.h"] == open(H + "/main/otp_table.h").read(), "normal table: byte for byte the one in main/"); T(f["otp_table_hwd.h"] == open(H + "/main/otp_table_hwd.h").read(), "HWD table: the one in main/")
a, b = reg(f["otp_table.h"]), reg(f["otp_table_hwd.h"]); T([x for x in b if x not in a] == [("9263", "02", "1"), ("92B2", "0002", "2")] and [x for x in a if x not in b] == [("9263", "00", "1")], "the tables differ in the two rows only"); T(len(b) == len(a) + 1, "one register more")
w1, w2, r18 = (re.search(r"^\| %s \|.*\n" % k, MD, re.M)[0] for k in ("W1", "W2", "18"))
for what, md in {"W1 missing": MD.replace(w1, ""), "W2 missing": MD.replace(w2, ""), "W1 twice": MD.replace(w1, w1 * 2), "W2 twice": MD.replace(w2, w2 * 2), "row 18 missing": MD.replace(r18, ""), "row 18 twice": MD.replace(r18, r18 * 2),
                 "0x9263 also in another row": MD.replace(r18, r18 + r18.replace("| 18 |", "| 99 |")), "row 18 is another register": MD.replace(r18, r18.replace("0x9263", "0x9262")), "W1 other value": MD.replace(w1, w1.replace("0x02", "0x06")),
                 "W2 other value": MD.replace(w2, w2.replace("**2**", "**20**")), "W1 other address": MD.replace(w1, w1.replace("0x9263", "0x9264"))}.items():
    T(md != MD, what + ": nothing changed"); rc, f = gen(md); T(rc != 0 and f["otp_table_hwd.h"] is None and f["otp_table.h"] is None, what + ": must fail and write nothing")
# the temperature offsets (bench check 36), should they be needed: three more rows of 7.3, 1 byte, signed
last = [l for l in MD[MD.index("### 7.3"):MD.index("**Temperature offsets")].splitlines(True) if re.match(r"\| \d", l)][-1]
def off(v): return MD.replace(last, last + "".join("| %d | `%s Temp Offset` | 0x%s | **%s** | x |\n" % (90 + i, n0, a0, v) for i, (n0, a0) in enumerate((("DFETOFF", "91CC"), ("TS1", "91CE"), ("TS3", "91D0")))), 1)
for v, x in (("28", "1C"), ("−28", "E4"), ("127", "7F")):
    rc, f = gen(off(v)); a1, b1 = (reg(f[k] or "") for k in ("otp_table.h", "otp_table_hwd.h")); T(rc == 0 and len(a1) == 45 and len(b1) == 46, "offsets %s: 45 and 46 registers" % v)
    T(all([y for y in t if y[0].startswith("91")] == [("91CC", x, "1"), ("91CE", x, "1"), ("91D0", x, "1")] for t in (a1, b1)), "offsets %s: 1 byte 0x%s in both tables" % (v, x))
for v in ("128", "−129", "280"): rc, f = gen(off(v)); T(rc != 0 and f["otp_table.h"] is None, "offset %s doesn't fit one byte: must fail" % v)
print(f"gen_otp: {n} checks, {bad} failures"); sys.exit(bad != 0)
