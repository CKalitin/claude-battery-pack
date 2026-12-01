#!/usr/bin/env python3
"""Mutation check: each change to selftest.c must make test_host fail. python3 mutate.py"""
import os, subprocess, tempfile, shutil
H = os.path.dirname(os.path.abspath(__file__)); S = open(os.path.join(H, "selftest.c")).read()
M = [("t % REARM_MS == 0", "t % 400 == 0"), ("OUT_Q901 | OUT_PUMP_RUN, 500, false", "OUT_Q901 | OUT_PUMP_RUN, 5000, false"), ("#define FRESH_MS 300", "#define FRESH_MS 10"), ("link && v == 0xFD", "link"), ("if (r->latched || !required_ok(r, false)) return false;", "if (!required_ok(r, false)) return false;"), ("s.load_mv >= LOAD_IDLE_MV) return;        /* LOAD+ too high", "0) return;        /* LOAD+ too high"),
     ("OUT_GV14_EN | OUT_DDSG_HI, PULSE_US, READ_US); bool x", "OUT_GV14_EN, PULSE_US, READ_US); bool x"), ("pc < 0 || (pc & sense)", "(pc & sense)"), ("pa >= 0 && (pa & sense)", "(pa & sense)"), ("pb >= 0 && (pb & sense)", "(pb & sense)"), ("px >= 0 && (px &", "(px &"), ("g3 || c3, g3", "true, g3"), ("if (!long_press) return false;", ""),
     ("s.load_mv >= s.pack_mv - 2000", "s.load_mv >= s.pack_mv + 2000"), ("k.ms_since_cmd >= WELD_GRACE_MS && ", ""), ("put(r, ST_P2, ok, mv", "put(r, ST_P2, true, mv"), ("put(r, ST_P1, ok, mv", "put(r, ST_P1, true, mv"), ("put(r, ST_P4, ok, mv", "put(r, ST_P4, true, mv"), ("put(r, ST_P3, ok,", "put(r, ST_P3, true,"),
     ("if (!h->gpo_restore(h->ctx)) latch(r, E_GPO);                           /* spec", "                           /* spec"), ("bool back = h->reg2(h->ctx, true);", "bool back = true;"), ("if (g3 != c3) latch", "if (0) latch"), ("s.reset_brownouts < 3", "s.reset_brownouts < 9"),
     ("return r->r[ST_M2] != ST_FAIL && r->r[ST_M1] != ST_FAIL;", "return true;"), ("if (x2_low && !k.gv14 && settled) c = E_X2", "if (0) c = E_X2"), ("if (k.bq_alert) c = E_BQ;", "if (0) c = E_BQ;"), ("k.spi_bad || !got", "!got"), ("else if (sh && oc) c", "else if (0) c"), ("settled && k.gv14 && !x2_low", "0"), ("!!(in & IN_GV14_EN_RB) != k.gv14", "0"), ("ma > IDLE_MA || ma < -IDLE_MA", "ma > IDLE_MA"), ("&& !k.chg_rly && !k.pre &&", "&&"), ("r->shunt_misses >= SHUNT_MISS", "0"), ("sh || !h->shunt ? 0 :", "!h->shunt ? 0 :"), ("settled = k.ms_since_cmd >= SETTLE_MS", "settled = true"), ("put(r, ST_L1, f, f", "put(r, ST_L1, true, f"), ("put(r, ST_P4L, ok,", "put(r, ST_P4L, true,"), ("h->set(h->ctx, 0xFF, false); latch(r, c); }", "latch(r, c); }"), ("put(r, ST_V1, on && off && st && !st2", "put(r, ST_V1, true"),
     ("if (!put(r, ST_B2, ok,", "if (!put(r, ST_B2, true,"), ("if (!put(r, ST_B1, ok,", "if (!put(r, ST_B1, true,"), ("put(r, base, hi0,", "put(r, base, true,"), ("put(r, base + 1, a,", "put(r, base + 1, true,"), ("put(r, base + 2, b,", "put(r, base + 2, true,"),
     ("r->override_used = h->button_held && h->button_held(h->ctx);", "r->override_used = true;"), ("if (r->r[p] == ST_FAIL) return false;", "")]
surv = []
for a, b in M:
    if a not in S: print("NOT FOUND", a); continue
    d = tempfile.mkdtemp(); [shutil.copy(os.path.join(H, f), d) for f in ("selftest.h", "test_host.c", "shunt_proto.c", "shunt_proto.h", "st_log.c", "st_log.h", "st_rate.c", "st_rate.h")]; open(d + "/selftest.c", "w").write(S.replace(a, b, 1))
    if subprocess.run(["gcc", "-std=c99", "-w", "-O1", "-o", d + "/t", d + "/selftest.c", d + "/test_host.c", d + "/shunt_proto.c", d + "/st_log.c", d + "/st_rate.c"]).returncode: print("NO BUILD", a); continue
    if subprocess.run([d + "/t"], capture_output=True).returncode == 0: surv.append(a)
    shutil.rmtree(d)
print(len(M), "mutants, survived:", surv)
