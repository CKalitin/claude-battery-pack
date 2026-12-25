"""Mutation check for core/pc_idle.c: each change must make test_idle fail. python3 mutate_idle.py"""
import os, shutil, subprocess, tempfile
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(H, "..", "core")
S = open(os.path.join(C, "pc_idle.c")).read()
M = [("in->hold || ", ""), ("in->ac || (in->web", "(in->web"), (" && !in->closed);", ");"),
     ("else if ((uint32_t)(now - s->t_shunt) >= PC_IDLE_BLIND_MS) busy = true;", ""),
     ("if (in->closed && !s->base_ok) busy = true;", ""),
     ("if (!in->closed) { if (a > s->band_ma || a < -s->band_ma) busy = true; }", "if (!in->closed) { }"),
     ("if (in->ac || a > PC_IDLE_OWN_MAX_MA", "if (a > PC_IDLE_OWN_MAX_MA"),
     ("|| a < -PC_IDLE_OWN_MAX_MA) learn_restart(s, now);", ") learn_restart(s, now);"),
     ("if (d > s->band_ma) { busy = true; s->low = false; }", "if (d > s->band_ma) { s->low = false; }"),
     ("else if ((uint32_t)(now - s->t_low) >= PC_IDLE_LOW_MS) learn_restart(s, now);", ""),
     ("(uint32_t)(now - s->t_low) >= PC_IDLE_LOW_MS", "1"),
     ("(uint32_t)(now - s->t_ask) >= PC_IDLE_ASK_MS", "0"), ("if (!s->asked ||", "if (1 ||"),
     ("if (busy) s->t_idle = now;", ""),
     ("(uint32_t)(now - s->t_acc) >= PC_IDLE_AVG_MS", "1"),
     ("o.warn = !o.off && lim - idle <= PC_IDLE_WARN_MS;", "o.warn = false;"),
     ("if (!lim) { s->asked = false; return o; }", "")]
surv = []
for a, b in M:
    if a not in S: print("NOT FOUND", a); continue
    d = tempfile.mkdtemp(); os.makedirs(d + "/core"); os.makedirs(d + "/sim")
    shutil.copy(os.path.join(C, "pc_idle.h"), d + "/core"); open(d + "/core/pc_idle.c", "w").write(S.replace(a, b, 1)); shutil.copy(os.path.join(H, "test_idle.c"), d + "/sim")
    if subprocess.run(["gcc", "-std=c99", "-w", "-O1", "-o", d + "/t", d + "/sim/test_idle.c", d + "/core/pc_idle.c"]).returncode: print("NO BUILD", a); shutil.rmtree(d); continue
    if subprocess.run([d + "/t"], capture_output=True).returncode == 0: surv.append(a)
    shutil.rmtree(d)
print(len(M), "mutants, survived:", surv)
# auto-off against the weld warning (pc_live.c pc_weld_wait): test_weldwait must fail
L = open(os.path.join(C, "pc_live.c")).read(); W = "return bus_up(p, in) && in->now_ms - p->t_last_open < PC_WELD_SUSPECT_MS;"; surv = []
V = [(W, "(void)bus_up; return false;"), (W, "return bus_up(p, in);"), (W, "return in->now_ms - p->t_last_open < PC_WELD_SUSPECT_MS;"), (W, "return bus_up(p, in) && in->now_ms - p->t_last_open < 600000u;"), ("&& p->ever_opened; }", "; }"), ("return is_open(p) && in->sample_ok &&", "return is_open(p) &&"),
     ("(p->state == PC_READY || p->state == PC_FAULT)", "p->state == PC_READY"),
     ("st_bref_mv(in->cell_mv, in->stack_mv) - PC_WELD", "in->stack_mv - PC_WELD"), ("st_bref_mv(in->cell_mv, in->stack_mv) - PC_WELD", "st_bplus_mv(in->cell_mv) - PC_WELD"), ("x->cal_mask >> CAL_LOAD_OFFSET_MV & 1 ?", "x->cal_mask >> (CAL_LOAD_OFFSET_MV - 1) & 1 ?"), ("x->cal_mask >> CAL_LOAD_OFFSET_MV & 1 ?", "x->cal_mask ?")]
for a, b in V:
    assert L.count(a) == 1, a
    d = tempfile.mkdtemp(); F = os.path.join(H, ".."); [shutil.copytree(os.path.join(F, k), d + "/" + k, ignore=shutil.ignore_patterns("test_*[!c]", "*.bin")) for k in ("core", "sim", "selftest")]
    open(d + "/core/pc_live.c", "w").write(L.replace(a, b))
    r = subprocess.run(["make", "-s", "-B", "test_weldwait", "CFLAGS=-std=c99 -O1 -w -I../selftest -I../core"], cwd=d + "/sim")
    if r.returncode: print("NO BUILD", b)
    elif subprocess.run([d + "/sim/test_weldwait"], capture_output=True).returncode == 0: surv.append(b)
    shutil.rmtree(d)
print(len(V), "weld-wait mutants, survived:", surv)
