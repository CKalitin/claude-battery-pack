"""Reads the bytes test_hist wrote as the page does (web/api.md): JSON columns and int16 rows."""
import json, os, struct, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); T = tempfile.mkdtemp()
p = subprocess.run([os.path.join(H, "test_hist")], capture_output=True, text=True, cwd=T); print(p.stdout, end=""); n = 0; f = int(p.returncode != 0)
def check(w, ok):
    global n, f; n += 1
    if not ok: f += 1; print("FAIL", w)
rd = lambda k: open(os.path.join(T, k), "rb").read()
fine, coarse, empty = (json.loads(rd(f"hist_{k}.json")) for k in ("fine", "coarse", "empty"))
K = ("v", "i", "cell_min_mv", "cell_max_mv", "temp_max")
check("old JSON, 10 min: 60 points of 10 s, columns the same length", fine["period_s"] == 10 and len(fine["t"]) == 60 and all(len(fine[k]) == len(fine["t"]) for k in K))
check("old JSON, 24 h: 1 min points, the gap left out", coarse["period_s"] == 60 and len(coarse["t"]) == 1439 and 100020 not in coarse["t"] and all(len(coarse[k]) == 1439 for k in K))
check("old JSON: units", coarse["i"][-1] == ((30 * 60 - 2) % 300) / 10 and abs(coarse["v"][-1] - 13.2) < .06 and 3280 < coarse["cell_min_mv"][-1] <= coarse["cell_max_mv"][-1] <= 3303 and coarse["temp_max"][-1] == 24.4)
check("old JSON, 10 min: hottest cell from the minute rows, null in the unfinished minute", fine["temp_max"] == [24.4] * 55 + [None] * 5)
check("old JSON: nothing measured gives empty columns", empty["t"] == [] and empty["temp_max"] == [])
b = rd("hist_24h.bin"); magic, per, up0, up, unix, row, boot = struct.unpack("<4s4I2H", b[:24]); R = list(struct.iter_unpack(f"<{row // 2}h", b[24:]))
check("binary: header and rows", magic == b"PCH1" and (per, row, boot, len(R)) == (60, 40, 7, 1440) and up0 + 1440 * 60 <= up)
c = [r for r in R if r[2] != -32768]; mean = [(r[2] + (r[3] - r[2]) * r[4] / 1e4) / 10 for r in c]
check("binary and JSON agree on current", all(abs(a - b) < .051 for a, b in zip(mean, coarse["i"])))
print(f"{n} checks, {f} failures"); sys.exit(bool(f))
