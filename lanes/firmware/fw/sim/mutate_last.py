"""Mutation check for core/pc_last.c and the last fault, weld warning and LOAD+ in core/pc_live.c: each change must make test_last or test_live fail. python3 mutate_last.py"""
import os, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(H, "..")
M = [("core/pc_last.c", a, b) for a, b in [
     ("uint32_t done = n->done;", "uint32_t done = 0;"), ("n->code = E_NONE;   /*", "/*"), ("int i = st_log_list(l, e) - 1; i >= 0; i--", "int i = 0, k = st_log_list(l, e); i < k; i++"),
     ("done |= (uint32_t)e[i].v[0]; continue;", "done = UINT32_MAX; continue;"), ("done |= (uint32_t)e[i].v[0]; continue;", "continue;"), ("e[i].code >= E_COUNT || ", "e[i].code >= 100 || "), ("e[i].code >= E_COUNT", "e[i].code >= E_CHG"), (" || (done & PC_LAST_BIT(c))", ""),
     ("if (pc_last_fuse(c)) { n->code = c; return; }", ""), ("n->code = c; return; }", "n->code = c; }"), ("if (n->code == E_NONE) n->code = c;", "n->code = c;"), ("if (n->code == E_NONE) n->code = c;", "return;"),
     ("return n->seen & PC_LAST_BIT(c) ? E_NONE : c;", "return c;"), ("r->latched ? fresh(n, r->fault) : E_NONE", "E_NONE"), ("r->latched ? fresh(n, r->fault) : E_NONE", "r->latched ? r->fault : E_NONE"), ("c != E_NONE ? c : fresh(n, mon)", "c"), ("c != E_NONE ? c : fresh(n, mon)", "c != E_NONE ? c : mon"),
     (" || (c == E_BOOT && r->latched)", ""), ("c == E_BOOT && r->latched", "c == E_BOOT"), ("(c == E_BOOT && r->latched)", "r->latched"), ("!fault || ", ""), ("? E_NONE : fresh(n, c); }", "? E_NONE : c; }"),
     ("fault && pc_last_fuse(c) && !", "pc_last_fuse(c) && !"), ("fault && pc_last_fuse(c) && !", "fault && !"), (" && !(r->latched && r->fault == E_X2)) return c;", ") return c;"), ("if (fault && pc_last_fuse(c) && !(r->latched && r->fault == E_X2)) return c;", ""), ("return r->latched ? r->fault : fault ? c : E_NONE;", "return r->latched ? r->fault : c;"), ("return r->latched ? r->fault : fault ? c : E_NONE;", "return fault ? c : r->latched ? r->fault : E_NONE;"),
     ("memset(was, 0, 3); return false;", "return false;"), ("if (!dsg) { memset(was, 0, 3); return false; }", ""), ("!ok || !memcmp", "!memcmp"), ("!ok || !memcmp(was, ss, 3)", "!ok"), ("!memcmp(was, ss, 3)", "!memcmp(was, ss, 2)"), ("memcpy(was, ss, 3); return true;", "return true;"),
     ("n->seen |= PC_LAST_BIT(c); ", ""), ("n->seen |= PC_LAST_BIT(c);", "n->seen = PC_LAST_BIT(c);"), ("n->done &= ~PC_LAST_BIT(c); ", ""), ("n->done &= ~PC_LAST_BIT(c); ", "n->done = 0; "), ("    n->closed = false; ", "    "), ("if (pc_last_fuse(c) || !pc_last_fuse(n->code)) n->code = c;", "n->code = c;"),
     ("if (pc_last_fuse(c) || !pc_last_fuse(n->code)) n->code = c;", ""), ("if (pc_last_fuse(c) || !pc_last_fuse(n->code))", "if (!pc_last_fuse(n->code))"), ("n->done |= n->seen;", ""), ("n->done |= n->seen;", "n->done = UINT32_MAX;"), ("n->done |= n->seen;", "n->done = n->seen;"), (" n->seen = 0; pc_last_load(n, l);", " pc_last_load(n, l);"), ("n->seen = 0; pc_last_load(n, l);", "n->seen = 0;"),
     ("if (!n->closed) n->t = now;", ""), ("n->closed = closed;", "n->closed = true;"), ("now - n->t >= PC_LAST_OK_MS", "now >= n->t + PC_LAST_OK_MS"), ("now - n->t >= PC_LAST_OK_MS", "closed"), ("n->code != E_NONE && now", "now"), ("{ n->code = E_NONE; n->done = UINT32_MAX; }", "{ n->done = UINT32_MAX; }"),
     ("{ n->code = E_NONE; n->done = UINT32_MAX; }", "{ n->done = PC_LAST_BIT(n->code); n->code = E_NONE; }"), ("if (!n->done) return;", ""), ("n->done = 0; st_log_add(l, time_s, E_NONE, v);", "if (st_log_add(l, time_s, E_NONE, v)) n->done = 0;"), ("st_log_add(l, time_s, E_NONE, v);", ""), ("(int32_t)n->done, 0", "-1, 0")]]
M += [("core/pc_last.h", "PC_LAST_OK_MS 60000u", "PC_LAST_OK_MS 50000u"), ("core/pc_last.h", "PC_LAST_OK_MS 60000u", "PC_LAST_OK_MS 61000u"), ("core/pc_last.h", "c == E_DROP || ", ""), ("core/pc_last.h", " || c == E_CLOSE", ""), ("core/pc_live.c", "x->last_fault != E_NONE && ", ""),
      ("core/pc_live.c", " && p->state != PC_FAULT && !x->st_latched) {", " && !x->st_latched) {"), ("core/pc_live.c", " && p->state != PC_FAULT && !x->st_latched) {", " && p->state != PC_FAULT) {"), ("core/pc_live.c", "pc_last_fuse(c) ?", "c ?"),
      ("core/pc_live.c", ": is_open(p) && s_up)", ": false)"), ("core/pc_live.c", ": is_open(p) && s_up)", ": is_open(p))"), ("core/pc_live.c", "if (in->sample_ok || !is_open(p)) s_up", "s_up"), ("core/pc_live.c", "if (in->sample_ok || !is_open(p)) s_up", "if (in->sample_ok && is_open(p)) s_up"),
      ("core/pc_live.c", "in->sample_ok ? bus_up(p, in) : is_open(p) && s_up", "is_open(p) && s_up"), ("core/pc_live.c", "if (in->sample_ok) ADD(\",\\\"load_v", "if (1) ADD(\",\\\"load_v")]   # a lost reading and the weld warning; LOAD+ on the page
M += [("core/pc_live.c", "c == E_X2 || c2 == E_X2 ?", "c == E_X2 ?"), ("core/pc_live.c", "c == E_X2 || c2 == E_X2 ?", "c2 == E_X2 ?"), ("core/pc_live.c", "c == E_RLY || c2 == E_RLY ?", "c == E_RLY ?"), ("core/pc_live.c", "c == E_RLY || c2 == E_RLY ?", "c2 == E_RLY ?"), ("core/pc_live.c", "p->no_close && p->state == PC_READY", "p->no_close")]   # stuck relay or coil; why a close didn't happen
bad = []
for f, a, b in [(None, "", "")] + M:                      # first the unchanged code: it must pass
    d = tempfile.mkdtemp(); [shutil.copytree(os.path.join(F, k), d + "/" + k, ignore=shutil.ignore_patterns("test_last", "test_live", "__pycache__")) for k in ("core", "sim", "selftest")]
    if f:
        s = open(d + "/" + f).read()
        if a not in s: bad.append(("NOT FOUND", a)); shutil.rmtree(d); continue
        open(d + "/" + f, "w").write(s.replace(a, b, 1)); mk = d + "/sim/Makefile"; t = open(mk).read(); open(mk, "w").write(t.replace("-Werror", "-w"))
    if subprocess.run(["make", "-s", "test_last", "test_live"], cwd=d + "/sim", capture_output=True).returncode: bad.append(("NO BUILD", a))
    else:
        ok = not subprocess.run(["./test_last"], cwd=d + "/sim", capture_output=True, timeout=60).returncode and not subprocess.run([sys.executable, "test_live.py"], cwd=d + "/sim", capture_output=True, timeout=60).returncode
        if ok == bool(f): bad.append(("SURVIVED" if f else "BASELINE FAILS", a, b))
    shutil.rmtree(d)
print(len(M), "mutants, not killed:", bad); sys.exit(bool(bad))
