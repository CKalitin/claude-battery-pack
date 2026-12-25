"""Mutation check for core/pc_lock.c and core/pc_hours.c: each change must make test_lock fail. python3 mutate_lock.py"""
import os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(H, "..")
L, U = "core/pc_lock.c", "core/pc_hours.c"
M = [(L, a, b) for a, b in [
     ("l->b.version == PC_LOCK_VERSION && ", ""), (" && l->b.crc == pc_crc32(&l->b, offsetof(pc_lock_blob_t, crc))", ""), ("if (never) return;", ""), ("l->b.on = 1; l->bad = true;", "l->bad = true;"), ("raw && len == sizeof l->b", "raw"),
     ("memcpy(l->b.v, v, sizeof l->b.v); l->b.on = 1;", "memcpy(l->b.v, v, sizeof l->b.v);"), ("l->b.count++;", ""), ("if (v[0] > l->b.max_ma)", "if (1)"), ("l->ev = l->dirty = true;", "l->ev = true;"), ("l->ev = l->dirty = true;", "l->dirty = true;"), ("r->chk == (MAGIC ^ (uint32_t)r->ma ^ 0xA5A5A5A5u)", "1"),
     ("book(l, v); }   /* age", "}   /* age"), ("    r->magic = 0;\n}", "}"), ("l->wait == 2 && now - l->t_open >= PC_GATE_WAIT_MS", "l->wait == 2"), ("in->load_mv > in->bplus_mv + PC_LOAD_OVER_MV", "0"), ("in->load_mv > in->bplus_mv + PC_LOAD_OVER_MV", "1"), ("if (in->driven) l->v[3] |= PC_LOCK_AFTER;", ""),
     ("l->drv && since < PC_RLY_SETTLE_MS;", "false;"), ("l->ma = -in->ma;", "l->ma = in->ma;"), ("if (l->have && now - l->t_ma >= PC_LOCK_BACK_MS) l->have = false;", ""), ("l->ma > PC_EXT_MA", "l->ma > 0"), ("feeding = in->driven || (chg && !lately);", "feeding = in->driven;"), ("feeding = in->driven || (chg && !lately);", "feeding = in->driven || chg;"), ("feeding = in->driven || (chg && !lately);", "feeding = chg && !lately;"),
     ("if (in->on && (in->driven || chg))", "if (in->on && in->driven)"), ("if (in->on && (in->driven || chg))", "if (in->driven || chg)"), ("else r->magic = 0;", ""), ("in->by != E_TEMP && ", ""), ("in->by < PC_LOCK_BY_UV && ", ""), ("l->fed && now - l->t_fed < PC_LOCK_BACK_MS;", "l->fed;"), ("feeding || back ? 1", "feeding ? 1"), (": chg ? 2 : 0;", ": 0;"),
     ("!l->tried || now - l->t_try >= PC_LOCK_RETRY_MS", "true"), ("l->dirty = !ok;", "l->dirty = false;"), ("ma < PC_LOCK_MIN_MA || ", ""), (" || ma > PC_LOCK_MAX_MA", ""), ("n < (uint64_t)PC_LOCK_MIN_UOHM * ma ? PC_OHM_METER : ", ""), ("n > (uint64_t)PC_LOCK_MAX_UOHM * ma ? PC_OHM_HIGH : PC_OHM_OK", "PC_OHM_OK"),
     ("n > (uint64_t)PC_LOCK_MAX_UOHM * ma", "n >= (uint64_t)PC_LOCK_MAX_UOHM * ma"), ("!l->b.on || l->wait || ", "!l->b.on || "), (" || pc_lock_judge(uv, ma) != PC_OHM_OK) {", ") {"), ("if (!save(pc_lock_seal(&n))) {", "if (save(pc_lock_seal(&n)), 0) {"), ("n.on = 0;", ""), ("l->bad = l->dirty = false; l->ev = true;", "l->bad = l->dirty = false;")]]
M += [(U, a, b) for a, b in [
     ("r->magic == MAGIC && ", ""), ("r->chk == chk(r->ms) && ", ""), (" && r->ms <= PC_CHG_MAX_MS) return", ") return"), ("if (never) return 0;", ""), ("b->version == PC_HOURS_VERSION && ", ""), ("b->crc == pc_crc32(b, offsetof(pc_hours_blob_t, crc)) && ", ""), ("&& b->ms < PC_CHG_MAX_MS ? b->ms : PC_CHG_MAX_MS", "? b->ms : PC_CHG_MAX_MS"), ("? b->ms : PC_CHG_MAX_MS", "? b->ms : 0"), ("return b && ", "return "), ("r->magic = MAGIC; }", "}")]]
def run(f, a, b):                                # own copy each; None = no build
    d = tempfile.mkdtemp()
    try:
        for k in ("core", "sim", "selftest"): shutil.copytree(os.path.join(F, k), d + "/" + k, ignore=shutil.ignore_patterns("test_core", "test_host", "test_lock", "build", "__pycache__"))
        if f:
            s = open(d + "/" + f).read()
            if a not in s: return "NOT FOUND"
            open(d + "/" + f, "w").write(s.replace(a, b, 1))
        mk = d + "/sim/Makefile"; t = open(mk).read(); open(mk, "w").write(t.replace("-Werror", "-w"))
        if subprocess.run(["make", "-s", "test_lock"], cwd=d + "/sim", capture_output=True).returncode: return "NO BUILD"
        return "" if subprocess.run(["./test_lock"], cwd=d + "/sim", capture_output=True, timeout=60).returncode else "SURVIVED"
    finally: shutil.rmtree(d)
assert run(None, "", "") == "SURVIVED", "the unchanged code must pass"
with ThreadPoolExecutor(3) as ex: R = list(ex.map(lambda m: run(*m), M))
for r, m in zip(R, M):
    if r: print(r, m[1], "=>", m[2])
print(len(M), "mutants, not killed:", sum(map(bool, R))); sys.exit(any(R))
