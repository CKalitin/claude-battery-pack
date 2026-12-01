#!/usr/bin/env python3
"""Mutation check: each change to selftest.c must make test_host fail. python3 mutate.py"""
import os, subprocess, tempfile, shutil
H = os.path.dirname(os.path.abspath(__file__)); S = open(os.path.join(H, "selftest.c")).read()
M = [("link && v == 0xFD", "link"), ("if (r->latched || !required_ok(r, false)) return false;", "if (!required_ok(r, false)) return false;"), ("s.load_mv >= LOAD_IDLE_MV) return;", "s.load_mv >= 99999) return;"),
     ("OUT_GV14_EN | OUT_DDSG_HI, PULSE_US, READ_US) & IN_SNS_GV14; bool back", "OUT_GV14_EN, PULSE_US, READ_US) & IN_SNS_GV14; bool back"), ("g3 || c3, g3", "true, g3"), ("if (!long_press) return false;", ""),
     ("s.load_mv >= s.pack_mv - 2000", "s.load_mv >= s.pack_mv + 2000"), ("put(r, ST_P2, ok,", "put(r, ST_P2, true,"), ("put(r, ST_P1, ok,", "put(r, ST_P1, true,"), ("put(r, ST_P4, ok,", "put(r, ST_P4, true,"), ("put(r, ST_P3, ok,", "put(r, ST_P3, true,"),
     ("if (!h->gpo_restore(h->ctx)) latch(r, E_GPO);                           /* spec", "                           /* spec"), ("bool back = h->reg2(h->ctx, true);", "bool back = true;"), ("if (g3 != c3) latch", "if (0) latch"), ("s.reset_brownouts < 3", "s.reset_brownouts < 9"),
     ("return r->r[ST_M2] != ST_FAIL && r->r[ST_M1] != ST_FAIL;", "return true;"), ("if (x2_low && !gv14_cmd) c = E_X2", "if (0) c = E_X2"), ("if (bq_alert) c = E_BQ;", "if (0) c = E_BQ;"), ("put(r, ST_V1, on && off && st && !st2", "put(r, ST_V1, true"),
     ("if (!put(r, ST_B2, ok,", "if (!put(r, ST_B2, true,"), ("if (!put(r, ST_B1, ok,", "if (!put(r, ST_B1, true,"), ("put(r, base, hi0,", "put(r, base, true,"), ("put(r, base + 1, a,", "put(r, base + 1, true,"), ("put(r, base + 2, b,", "put(r, base + 2, true,"),
     ("r->override_used = h->button_held && h->button_held(h->ctx);", "r->override_used = true;"), ("if (r->r[p] == ST_FAIL) return false;", "")]
surv = []
for a, b in M:
    if a not in S: print("NOT FOUND", a); continue
    d = tempfile.mkdtemp(); [shutil.copy(os.path.join(H, f), d) for f in ("selftest.h", "test_host.c")]; open(d + "/selftest.c", "w").write(S.replace(a, b, 1))
    if subprocess.run(["gcc", "-std=c99", "-w", "-O1", "-o", d + "/t", d + "/selftest.c", d + "/test_host.c"]).returncode: print("NO BUILD", a); continue
    if subprocess.run([d + "/t"], capture_output=True).returncode == 0: surv.append(a)
    shutil.rmtree(d)
print(len(M), "mutants, survived:", surv)
