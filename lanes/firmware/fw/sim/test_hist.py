import json, subprocess, sys
L = subprocess.run(["./test_hist"], capture_output=True, text=True, check=True).stdout.splitlines()
d = [json.loads(l) for l in L]; n = f = 0
def check(w, ok):
    global n, f; n += 1
    if not ok: f += 1; print("FAIL", w)
fine, coarse, empty, early = d
check("fine ring: 10 s points, at most 60, all columns the same length", fine["period_s"] == 10 and 0 < len(fine["t"]) <= 60 and all(len(fine[k]) == len(fine["t"]) for k in ("v", "i", "cell_min_mv", "cell_max_mv", "temp_max")))
check("fine ring covers the last 10 min only", fine["t"][0] >= 30 * 3600 - 600 and fine["t"] == sorted(fine["t"]))
check("coarse ring: 1 min points, 24 h max (1440)", coarse["period_s"] == 60 and len(coarse["t"]) in (1439, 1440) and coarse["t"][0] >= 30 * 3600 - 86400)
check("means: V in volts, I in A (+ discharge), cells mV, temp ignores missing samples", abs(coarse["v"][-1] - (13.2 + ((coarse["t"][-1] % 600) + 29.5) / 1000)) < 0.02 and coarse["i"][-1] == 18.0 and coarse["cell_min_mv"][-1] == 3290 and coarse["temp_max"][-1] == 24.1)
check("empty history: empty arrays", empty["t"] == [] and empty["v"] == [])
check("charge shows negative, all-missing temps are null", early["i"][0] == -12.4 and early["temp_max"][0] is None)
print(f"{n} checks, {f} failures"); sys.exit(f != 0)
