"""Mutation check for core/pc_lock.c and core/pc_hours.c: each change must make test_lock fail. python3 mutate_lock.py"""
import os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(H, "..")
L, U = "core/pc_lock.c", "core/pc_hours.c"
M = [(L, a, b) for a, b in [
     ("l->b.version == PC_LOCK_VERSION && ", ""), (" && l->b.crc == pc_crc32(&l->b, offsetof(pc_lock_blob_t, crc))", ""), ("if (never) return;", ""), ("l->b.on = PC_LOCK_ON; l->bad = true;", "l->bad = true;"), ("raw && len == sizeof l->b", "raw"),
     ("if (l->b.on != PC_LOCK_ON) l->b.on = on;", ""), ("if (l->b.on != PC_LOCK_ON) l->b.on = on;", "l->b.on = on;"), ("if (v[0] > l->b.max_ma)", "if (1)"), ("l->ev = l->dirty = true;", "l->ev = true;"), ("l->ev = l->dirty = true;", "l->dirty = true;"), ("r->chk == (MAGIC ^ (uint32_t)r->ma ^ 0xA5A5A5A5u)", "1"),
     ("book(l, v, PC_LOCK_CHECK); }   /* age", "}   /* age"), ("    r->magic = 0;\n}", "}"), ("(l->wait == 2 || l->wait == 4) && now - l->t_open >= PC_GATE_WAIT_MS", "(l->wait == 2 || l->wait == 4)"), ("in->load_mv > in->bplus_mv + PC_LOAD_OVER_MV", "0"), ("in->load_mv > in->bplus_mv + PC_LOAD_OVER_MV", "1"), ("if (in->driven) l->v[3] |= PC_LOCK_AFTER;", ""),
     ("l->drv && since < PC_RLY_SETTLE_MS;", "false;"), ("l->ma = -in->ma;", "l->ma = in->ma;"), ("if (l->have && now - l->t_ma >= PC_LOCK_BACK_MS) l->have = false;", ""), ("l->ma > PC_EXT_MA", "l->ma > 0"), ("feeding = in->driven || (chg && !lately);", "feeding = in->driven;"), ("feeding = in->driven || (chg && !lately);", "feeding = in->driven || chg;"), ("feeding = in->driven || (chg && !lately);", "feeding = chg && !lately;"),
     ("if (in->on && (in->driven || chg))", "if (in->on && in->driven)"), ("if (in->on && (in->driven || chg))", "if (in->driven || chg)"), ("else r->magic = 0;", ""), ("in->by != E_TEMP && ", ""), ("in->by < PC_LOCK_BY_UV && ", ""), ("l->fed && now - l->t_fed < PC_LOCK_BACK_MS;", "l->fed;"), ("feeding || back ? 1", "feeding ? 1"), (": chg ? 2 : 0;", ": 0;"),
     ("!l->tried || now - l->t_try >= PC_LOCK_RETRY_MS", "true"), ("l->dirty = !ok;", "l->dirty = false;"), ("ma < PC_LOCK_MIN_MA || ", ""), (" || ma > PC_LOCK_MAX_MA", ""), ("n < (uint64_t)PC_LOCK_MIN_UOHM * ma ? PC_OHM_METER : ", ""), ("n > (uint64_t)PC_LOCK_MAX_UOHM * ma ? PC_OHM_HIGH : PC_OHM_OK", "PC_OHM_OK"),
     ("n > (uint64_t)PC_LOCK_MAX_UOHM * ma", "n >= (uint64_t)PC_LOCK_MAX_UOHM * ma"), ("!pc_lock_measure(l) || l->wait || ", "!pc_lock_measure(l) || "), ("!pc_lock_measure(l) || l->wait || ", "l->wait || "), (" || pc_lock_judge(uv, ma) != PC_OHM_OK) {", ") {"), ("if (!save(pc_lock_seal(&n))) {", "if (save(pc_lock_seal(&n)), 0) {"), ("n.on = PC_LOCK_NO;", ""), ("l->bad = l->dirty = false; l->ev = true;", "l->bad = l->dirty = false;"),
     # the relay shown open, not known, to be checked
     ("l->b.count++;", "l->b.count += 0;"), ("if (on == PC_LOCK_ON) l->b.count++;", "if (1) l->b.count++;"), ("else if (on == PC_LOCK_NO) l->b.healthy++;", ""), ("l->b.healthy++;", "l->b.healthy = 1;"), ("on == PC_LOCK_NO ? PC_LOCK_OK : 0", "0"), ("(v[3] & ~PC_LOCK_TOCHECK)", "v[3]"), ("on == PC_LOCK_CHECK ? PC_LOCK_TOCHECK : ", ""), ("book(l, v, PC_LOCK_CHECK); }   /* age", "book(l, v, PC_LOCK_ON); }   /* age"),
     ("if (in->rly_on) l->t_rly = now;", ""), ("now - l->t_rly >= PC_RLY_SETTLE_MS", "now - l->t_open >= PC_RLY_SETTLE_MS"), ("now - l->t_rly >= PC_RLY_SETTLE_MS", "now - l->t_rly > PC_RLY_SETTLE_MS"), ("l->wait == 3 || in->driven || (in->shunt_ok", "l->wait == 3 || (in->shunt_ok"), (" || (in->shunt_ok && -in->ma > PC_EXT_MA)) {", ") {"), ("-in->ma > PC_EXT_MA)) {", "-in->ma >= PC_EXT_MA)) {"),
     ("if (!in->shunt_ok || !in->sample_ok) l->v[3]", "if (!in->sample_ok) l->v[3]"), ("if (!in->shunt_ok || !in->sample_ok) l->v[3]", "if (!in->shunt_ok) l->v[3]"), ("over || !in->sample_ok || (l->v[3]", "!in->sample_ok || (l->v[3]"), ("over || !in->sample_ok || (l->v[3]", "over || (l->v[3]"), (" || (l->v[3] & PC_LOCK_TOCHECK) ? PC_LOCK_CHECK", " ? PC_LOCK_CHECK"), ("feeding && !in->driven ? 3 : ", ""),
     ("if (over) l->v[2] = in->load_mv;", ""), ("l->b.on == PC_LOCK_CHECK && !l->wait", "l->b.on && !l->wait"), ("!in->was_on && !in->on) {   /* are", "1) {   /* are"), ("open = !in->driven && ", "open = "), ("!in->driven && in->shunt_ok &&", "!in->driven &&"), ("-in->ma <= PC_EXT_MA && ", ""), ("in->sample_ok && in->ac_mv", "in->ac_mv"), ("in->ac_mv >= 0 && ", ""), ("(d >= PC_LOCK_APART_MV || -d", "(-d"), ("d >= PC_LOCK_APART_MV || -d >= PC_LOCK_APART_MV", "d >= PC_LOCK_APART_MV"),
     ("in->pre && in->sample_ok &&", "in->sample_ok &&"), ("in->load_mv >= in->bplus_mv - PC_PRE_DONE_GAP_MV ? 2", "1 ? 2"), ("if (see != l->see) { l->see = see; l->t_see = now; }", "if (see != l->see) l->see = see;"), ("now - l->t_see >= PC_LOCK_SEE_MS", "1"), ("if (see == 2) l->v[2] = in->load_mv;", ""), ("if (in->driven) l->v[3] |= PC_LOCK_AFTER; book(l, l->v, see", "book(l, l->v, see"), ("see == 1 ? PC_LOCK_NO : PC_LOCK_ON", "PC_LOCK_NO"), ("see == 1 ? PC_LOCK_NO : PC_LOCK_ON", "PC_LOCK_ON"),
     ("l->b.on == PC_LOCK_ON || (l->b.on", "(l->b.on"), ("l->b.on == PC_LOCK_NO && l->b.healthy", "l->b.healthy"), ("l->b.healthy >= PC_LOCK_MANY", "l->b.healthy > PC_LOCK_MANY"), ("n.healthy = 0;", "")]]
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
