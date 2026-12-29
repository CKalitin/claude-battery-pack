"""Mutation check for core/pc_lock.c and core/pc_hours.c: each change must make test_lock fail. python3 mutate_lock.py"""
import os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(H, "..")
L, U = "core/pc_lock.c", "core/pc_hours.c"
M = [(L, a, b) for a, b in [
     # the record
     ("l->b.version == PC_LOCK_VERSION && ", ""), (" && l->b.crc == pc_crc32(&l->b, offsetof(pc_lock_blob_t, crc))", ""), ("if (never) return;", ""), ("l->b.on = PC_LOCK_ON; l->bad = true;", "l->bad = true;"), ("raw && len == sizeof l->b", "raw"),
     ("if (l->b.on != PC_LOCK_ON) l->b.on = on;", ""), ("if (l->b.on != PC_LOCK_ON) l->b.on = on;", "l->b.on = on;"), ("if (l->b.v[0] > l->b.max_ma)", "if (1)"), ("l->dirty = true; l->tried = false;", "l->tried = false;"), ("l->dirty = true; l->tried = false;", "l->dirty = true;"),
     ("l->ev = true; if (l->b.v[0]", "if (l->b.v[0]"), ("quiet = on != PC_LOCK_ON && (", "quiet = ("), ("(by == PC_LOCK_BY_ORDER || by == PC_LOCK_BY_POWER)", "by == PC_LOCK_BY_ORDER"), ("(by == PC_LOCK_BY_ORDER || by == PC_LOCK_BY_POWER)", "by == PC_LOCK_BY_POWER"),
     ("l->b.count++;", "l->b.count += 0;"), ("if (on == PC_LOCK_ON) l->b.count++;", "if (1) l->b.count++;"), ("on == PC_LOCK_NO && !quiet", "on == PC_LOCK_NO"), ("on == PC_LOCK_NO && !quiet", "!quiet"), ("l->b.healthy++;", "l->b.healthy = 1;"), ("on == PC_LOCK_NO ? PC_LOCK_OK : 0", "0"), ("on == PC_LOCK_CHECK ? PC_LOCK_TOCHECK :", ""), ("l->b.v[3] & ~(PC_LOCK_TOCHECK | PC_LOCK_OK)", "l->b.v[3]"),
     # after a start
     ("r->magic == MAGIC && r->chk", "r->chk"), ("r->magic == MAGIC && r->chk == (MAGIC ^ (uint32_t)r->ma ^ 0xA5A5A5A5u)", "r->magic == MAGIC"), ("l->b.on == PC_LOCK_NO && (crash || lost)", "(crash || lost)"), ("(crash || lost)", "crash"), ("(crash || lost)", "lost"), ("crash ? r->ma : PC_LOCK_UNKNOWN", "r->ma"), ("crash ? PC_LOCK_BY_RESTART : PC_LOCK_BY_POWER", "PC_LOCK_BY_RESTART"),
     ("if (in->was_on && l->chg) {", "if (in->on && l->chg) {"), ("if (in->was_on && l->chg) {", "if (in->on && in->driven) {"), ("else if (in->on || !l->dirty) r->magic = 0;", ""), ("else if (in->on || !l->dirty) r->magic = 0;", "else r->magic = 0;"), ("(in->on || !l->dirty)", "(!l->dirty)"),
     # the first 400 ms
     ("if (in->rly_on) l->t_rly = now;", ""), ("now - l->t_rly >= PC_RLY_SETTLE_MS)", "now - l->t_rly > PC_RLY_SETTLE_MS)"), ("now - l->t_rly >= PC_RLY_SETTLE_MS)", "now - l->t_open >= PC_RLY_SETTLE_MS)"), ("(cur && now - l->t_rly >= PC_LOCK_ENDED_MS)", "(cur && now - l->t_rly >= PC_RLY_SETTLE_MS)"), ("(cur && now - l->t_rly >= PC_LOCK_ENDED_MS)", "(cur && now - l->t_rly > PC_LOCK_ENDED_MS)"), ("(cur && now - l->t_rly >= PC_LOCK_ENDED_MS)", "false"), ("(in->driven && now - l->t_rly >= PC_RLY_SETTLE_MS)", "false"), ("cur = in->shunt_ok && ", "cur = "), ("-in->ma > PC_EXT_MA", "-in->ma >= PC_EXT_MA"),
     ("l->late || late ||", "late ||"), ("l->late || late ||", "l->late ||"), ("(over && l->first)", "over"), (" || (over && l->first)", ""), ("over = end && in->sample_ok", "over = in->sample_ok"), ("over = end && in->sample_ok &&", "over = end &&"), ("in->load_mv > in->bplus_mv + PC_LOAD_OVER_MV", "in->load_mv >= in->bplus_mv + PC_LOAD_OVER_MV"), ("if (over) l->b.v[2] = in->load_mv;", ""), ("else if (end) l->wait = false;", ""), ("book(l, PC_LOCK_ON); l->wait = false;", "book(l, PC_LOCK_ON);"),
     ("else if (end) l->wait = false; ", "else if (end) { l->wait = false; if (!over) book(l, PC_LOCK_NO); } "), ("l->first = !in->driven && ", "l->first = "), ("now - l->t_rly >= PC_RLY_RELEASE_MS", "1"),
     # what counts as charging
     ("if (in->rly_on || in->driven || cur)", "if (in->driven || cur)"), ("if (in->rly_on || in->driven || cur)", "if (in->rly_on || in->driven)"), ("if (in->rly_on || in->driven || cur)", "if (in->rly_on || cur)"), ("else if (in->shunt_ok && now - l->t_chg", "else if (now - l->t_chg"), ("now - l->t_chg >= PC_LOCK_ENDED_MS", "1"), ("now - l->t_chg >= PC_LOCK_ENDED_MS", "now - l->t_chg > PC_LOCK_ENDED_MS"), ("now - l->t_chg >= PC_LOCK_ENDED_MS", "0"), ("if (!in->on && l->chg) {", "if (!in->on) {"),
     ("l->have = l->fed = false;", ""), ("(cur || !l->fed)", "1"), ("(cur || !l->fed)", "cur"), ("(cur || !l->fed)", "!l->fed"), ("l->ma = -in->ma;", "l->ma = in->ma;"), ("in->sample_ok ? in->load_mv : -1, in->by", "in->load_mv, in->by"), ("(in->driven ? PC_LOCK_BEFORE : 0)", "0"), ("if (in->driven) l->b.v[3] |= PC_LOCK_AFTER; book(l, PC_LOCK_ON);", "book(l, PC_LOCK_ON);"),
     # to be checked
     ("l->b.on == PC_LOCK_CHECK && !in->was_on", "l->b.on && !in->was_on"), ("!in->was_on && !in->on) {   /* are", "1) {   /* are"), ("both = in->sample_ok && in->ac_mv >= 0", "both = in->sample_ok"), ("both = in->sample_ok && in->ac_mv >= 0", "both = in->ac_mv >= 0"), ("d >= PC_LOCK_APART_MV || -d", "-d"), (" || -d >= PC_LOCK_APART_MV", ""), ("(d >= PC_LOCK_APART_MV", "(d > PC_LOCK_APART_MV"),
     ("apart && !in->driven && ", "apart && "), ("&& in->shunt_ok && !cur ? 1", "&& !cur ? 1"), ("&& in->shunt_ok && !cur ? 1", "&& in->shunt_ok ? 1"), ("in->pre && in->sample_ok &&", "in->sample_ok &&"), ("in->load_mv >= in->bplus_mv - PC_PRE_DONE_GAP_MV && ", ""), ("(in->driven || (both && !apart))", "1"), ("(in->driven || (both && !apart))", "(both && !apart)"), ("(in->driven || (both && !apart))", "(in->driven || !apart)"),
     ("{ l->see = see; l->t_see = now; l->lo", "{ l->see = see; l->lo"), (" || now - l->t_look > PC_LOCK_GAP_MS", ""), ("now - l->t_look > PC_LOCK_GAP_MS", "now - l->t_look >= PC_LOCK_GAP_MS"), ("l->t_look = now; ", ""), ("if (in->ac_mv < l->lo) l->lo = in->ac_mv; ", ""), ("if (in->ac_mv > l->hi) l->hi = in->ac_mv;", ""),
     ("if (see == 1 && in->load_mv <", "if (0 && in->load_mv <"), ("in->load_mv < l->hi + PC_LOCK_APART_MV && ", ""), (" && in->load_mv > l->lo - PC_LOCK_APART_MV", ""), ("l->lo = l->hi = in->ac_mv; }", "}"), ("now - l->t_see >= PC_LOCK_SEE_MS", "1"), ("if (see == 2) l->b.v[2] = in->load_mv;", ""), ("if (in->driven) l->b.v[3] |= PC_LOCK_AFTER; book(l, see", "book(l, see"),
     # flash and the measurement
     ("!l->tried || now - l->t_try >= PC_LOCK_RETRY_MS", "true"), ("l->dirty = !ok;", "l->dirty = false;"), ("ma < PC_LOCK_MIN_MA || ", ""), (" || ma > PC_LOCK_MAX_MA", ""), ("n < (uint64_t)PC_LOCK_MIN_UOHM * ma ? PC_OHM_METER : ", ""), ("n > (uint64_t)PC_LOCK_MAX_UOHM * ma", "n >= (uint64_t)PC_LOCK_MAX_UOHM * ma"),
     ("!pc_lock_measure(l) || l->wait || ", "!pc_lock_measure(l) || "), ("!pc_lock_measure(l) || l->wait || ", "l->wait || "), (" || pc_lock_judge(uv, ma) != PC_OHM_OK) {", ") {"), ("if (!save(pc_lock_seal(&n)))", "save(pc_lock_seal(&n)); if (0)"), ("n.healthy = 0;", ""),
     ("l->b.on == PC_LOCK_ON || (l->b.on", "(l->b.on"), ("l->b.on == PC_LOCK_NO && l->b.healthy", "l->b.healthy"), ("l->b.healthy >= PC_LOCK_MANY", "l->b.healthy > PC_LOCK_MANY")]]
M += [(U, a, b) for a, b in [
     ("r->magic == MAGIC && ", ""), ("r->chk == chk(r->ms) && ", ""), (" && r->ms <= PC_CHG_MAX_MS; }", "; }"), ("return never ? 0 : ", "return "), ("b->version == PC_HOURS_VERSION && ", ""), ("b->crc == pc_crc32(b, offsetof(pc_hours_blob_t, crc)) && ", ""), (" && b->ms != PC_HOURS_IN_USE", ""), ("!kept(r) && ", ""), ("&& !never &&", "&&"), ("!(b && b->version", "!(b->version"), ("if (kept(r)) return r->ms;", "")]]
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
