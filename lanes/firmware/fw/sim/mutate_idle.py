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
