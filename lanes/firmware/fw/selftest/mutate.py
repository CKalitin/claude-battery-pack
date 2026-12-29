#!/usr/bin/env python3
"""Mutation check: each change to selftest.c must make test_host fail. python3 mutate.py"""
import os, subprocess, tempfile, shutil
H = os.path.dirname(os.path.abspath(__file__)); S = open(os.path.join(H, "selftest.c")).read()
M = [(" || (h->cfg_mode && h->cfg_mode(h->ctx))) c = E_SPI;", ") c = E_SPI;"), ("if (!h->gpo_restore(h->ctx)) { latch(r, E_GPO); return; }\n        h->delay_ms", "h->gpo_restore(h->ctx);\n        h->delay_ms"), ("if (h->cfg_mode && h->cfg_mode(h->ctx)) {", "if (0) {"), ("t % ST_PUMP_REARM_MS == 0", "t % 400 == 0"), ("OUT_Q901 | OUT_PUMP_RUN, 500, false", "OUT_Q901 | OUT_PUMP_RUN, 5000, false"), ("#define FRESH_MS 300", "#define FRESH_MS 10"), ("link && v == 0xFD", "link"), ("if (r->latched || !required_ok(r, false)) return false;", "if (!required_ok(r, false)) return false;"), ("s.load_mv >= LOAD_IDLE_MV) return;        /* LOAD+ too high", "0) return;        /* LOAD+ too high"),
     ("OUT_GV14_EN | OUT_DDSG_HI, PULSE_US, READ_US) : -1;", "OUT_GV14_EN, PULSE_US, READ_US) : -1;"), ("off = pins && h->reg2(h->ctx, false);", "off = pins;"), ("if (off || !pins || !back) put", "if (off || !back) put"), ("if (off || !pins || !back) put", "if (off || !pins) put"), ("if (off || !pins || !back) put", "put"), ("if (off) h->delay_ms(h->ctx, REG2_OFF_MS);", ""), ("pc < 0 || (pc & sense)", "(pc & sense)"), ("pa >= 0 && (pa & sense)", "(pa & sense)"), ("pb >= 0 && (pb & sense)", "(pb & sense)"), ("px >= 0 && (px &", "(px &"), ("g3 || c3, g3", "true, g3"), ("if (!long_press) return false;", ""),
     ("s.load_mv >= st_bref_mv(s.cell_mv, s.pack_mv) - 1000; put(r, ST_P3", "s.load_mv >= st_bref_mv(s.cell_mv, s.pack_mv) + 1000; put(r, ST_P3"), ("s.load_mv >= st_bref_mv(s.cell_mv, s.pack_mv) - 1000; put(r, ST_P3", "s.load_mv >= s.pack_mv - 1000; put(r, ST_P3"), ("st_bplus_mv(s.cell_mv) > 0 && ", ""), ("WELD_GRACE_MS && s.load_mv >= st_bref_mv(s.cell_mv, s.pack_mv) - 1000", "WELD_GRACE_MS && s.load_mv >= s.pack_mv - 1000"), ("WELD_GRACE_MS && s.load_mv >= st_bref_mv(s.cell_mv, s.pack_mv) - 1000", "WELD_GRACE_MS && s.load_mv >= st_bplus_mv(s.cell_mv) - 1000 + 20000 * (st_bplus_mv(s.cell_mv) < 0)"), ("st_bref_mv(s.cell_mv, s.pack_mv) - 1000; put(r, ST_P3", "st_bplus_mv(s.cell_mv) - 1000; put(r, ST_P3"), ("WELD_GRACE_MS && s.load_mv >= st_bref_mv(s.cell_mv, s.pack_mv) - 1000)", "WELD_GRACE_MS && s.load_mv >= st_bref_mv(s.cell_mv, s.pack_mv) + 1000)"), ("k.ms_since_cmd >= WELD_GRACE_MS && ", ""), ("put(r, ST_P2, ok, mv", "put(r, ST_P2, true, mv"), ("put(r, ST_P1, ok, mv", "put(r, ST_P1, true, mv"), ("put(r, ST_P4, ok, mv", "put(r, ST_P4, true, mv"), ("put(r, ST_P3, ok,", "put(r, ST_P3, true,"),
     ("if (!h->gpo_restore(h->ctx)) latch(r, E_GPO);                           /* spec", "                           /* spec"), ("back = h->reg2(h->ctx, true);", "back = true;"), ("if (g3 != c3) latch", "if (0) latch"), ("s.reset_brownouts < 3", "s.reset_brownouts < 9"),
     ("return r->r[ST_M2] != ST_FAIL && r->r[ST_M1] != ST_FAIL;", "return true;"), ("if (x2_low && !k.gv14 && settled) {", "if (0) {"), ("c = closed_evidence ? E_X2 : E_GV14;", "c = E_GV14;"), ("c = closed_evidence ? E_X2 : E_GV14;", "c = E_X2;"), ("c = closed_evidence ? E_X2 : E_GV14;", "c = E_GV14;"), ("bool closed_evidence = (sh && (ma > IDLE_MA || ma < -IDLE_MA)) ||", "bool closed_evidence ="), ("|| (got && k.ms_since_cmd >= WELD_GRACE_MS && s.load_mv >= st_bref_mv(s.cell_mv, s.pack_mv) - 1000);", ";"), ("if (k.bq_alert) c = E_BQ;", "if (0) c = E_BQ;"), ("k.spi_bad || !got", "!got"), ("else if (sh && oc) c", "else if (0) c"), ("settled && k.gv14 && !x2_low", "0"), ("!!(in & IN_GV14_EN_RB) != k.gv14", "0"), ("(ma > IDLE_MA || ma < -IDLE_MA)) c = E_WELD", "(ma > IDLE_MA)) c = E_WELD"), ("&& !k.chg_rly && !k.pre &&", "&&"), ("r->shunt_misses >= SHUNT_MISS", "0"), ("sh || !h->shunt ? 0 :", "!h->shunt ? 0 :"), ("settled = k.ms_since_cmd >= SETTLE_MS", "settled = true"), ("put(r, ST_L1, f, f", "put(r, ST_L1, true, f"), ("put(r, ST_P4L, ok,", "put(r, ST_P4L, true,"), ("h->set(h->ctx, 0xFF, false); latch(r, c); }", "latch(r, c); }"), ("put(r, ST_V1, on && off && !st && st2", "put(r, ST_V1, on || off || st || st2 || true"),
     ("if (!put(r, ST_B2, ok,", "if (!put(r, ST_B2, true,"), ("if (!put(r, ST_B1, ok,", "if (!put(r, ST_B1, true,"), ("put(r, base, hi0,", "put(r, base, true,"), ("put(r, base + 1, a,", "put(r, base + 1, true,"), ("put(r, base + 2, b,", "put(r, base + 2, true,"),
     ("r->override_used = h->button_held && h->button_held(h->ctx);", "r->override_used = true;"), ("if (r->r[p] == ST_FAIL) return false;", "")]
M += [("#define LINK_MISS 3", "#define LINK_MISS 2"), ("#define LINK_MISS 3", "#define LINK_MISS 4"), ("r->link_misses = ok ? 0 : r->link_misses + 1;", "r->link_misses += !ok;"), ("h->set(h->ctx, 0xFF, false); latch(r, E_SPI); return E_SPI;", "latch(r, E_SPI); return E_SPI;"), ("h->set(h->ctx, 0xFF, false); latch(r, E_SPI); return E_SPI;", "h->set(h->ctx, 0xFF, false); return E_SPI;"), ("h->set(h->ctx, 0xFF, false); latch(r, E_SPI); return E_SPI;", "h->set(h->ctx, OUT_GV14_EN, false); latch(r, E_SPI); return E_SPI;")]
M += [("if (r->fault == E_BQ) {", "if (0) {"), ("s.cell_mv[i] < REQUAL_MV", "s.cell_mv[i] < 2500"), ("if (!long_press) return false;\n    if (r->fault", "\n    if (r->fault"), ("if (r->latched || !required_ok(r, false)) return false;\n    for", "if (!required_ok(r, false)) return false;\n    for"),
      ("if (r->r[p] != ST_NOT_TESTED) return false;\n    if (r->r[ST_P4L]", "\n    if (r->r[ST_P4L]"), ("precharge(h, r); return r->r[ST_P1] != ST_NOT_TESTED;", "precharge(h, r); return true;"), ("return c == E_X2;", "return c == E_X2 || c == E_WELD;"),
      ("if (r->latched) { *id = -1; return ST_LED_RED; }", ""), ("if (r->r[i] == ST_NOT_TESTED) { *id = i; return ST_LED_AMBER; }", ""), ("if (r->r[i] == ST_FAIL) { *id = i; return ST_LED_RED; }", ""), ("u++ ? \",\" : \" not_tested=\"", "\" not_tested=\""), ("if (c == ST_LED_RED && id >= 0)", "if (id >= 0)")]
surv = []
M += [("else if (settled && rly_stuck) c = E_RLY;", ""), ("if (settled && rly_stuck) h->reg2(h->ctx, false);", ""), ("if (settled && rly_stuck) h->reg2(", "if (rly_stuck) h->reg2("), ("rly_stuck = !k.gv14 && ", "rly_stuck = "), ("!k.gv14 && !k.chg_rly && !(in & IN_SNS_RLY);", "!k.gv14 && !(in & IN_SNS_RLY);"), ("if (settled && rly_stuck) h->reg2(", "if (c == E_RLY) h->reg2(")]   # stuck charger relay (L.1)
M += [("if (r->ntc_spread_dc > ST_NTC_SPREAD_FAIL_DC) ok = false;", ""), ("for (int i = 0; i < 5; i++) { if (!between(s.ntc_mv[i], 100, 3200)) continue;", "for (int i = 0; i < 6; i++) { if (!between(s.ntc_mv[i], 100, 3200)) continue;"), ("r->ntc_spread_dc = hi >= lo ? hi - lo : -1;", "r->ntc_spread_dc = 0;"), ("if (t == PC_T_BAD) { ok = false; continue; }", "if (t == PC_T_BAD) continue;")]   # B2 cell-NTC spread (2026-12-17)
M += [("if (!r->latched || c == E_X2) r->fault = c;", "if (!r->latched) r->fault = c;"), ("if (!long_press || r->fault == E_X2) return false;", "if (!long_press) return false;")]
M += [("if (x2_low && !k.gv14 && settled) {", "if (x2_low && settled) {"), ("if (x2_low && !k.gv14 && settled) {", "if (x2_low && !k.gv14) {"), ("h->reg2(h->ctx, false); h->delay_ms(h->ctx, ST_REG2_DROP_MS);", "h->reg2(h->ctx, false);"), ("h->reg2(h->ctx, false); h->delay_ms(h->ctx, ST_REG2_DROP_MS);", "h->delay_ms(h->ctx, ST_REG2_DROP_MS);"),
      ("        h->set(h->ctx, 0xFF, false);\n        if (!(h->inputs", "        if (!(h->inputs"), ("if (h->inputs(h->ctx) & IN_SNS_GV14) c = E_X2; }", "}"), ("if (h->inputs(h->ctx) & IN_SNS_GV14) c = E_X2; }", "c = E_X2; }"),
      ("if (base == ST_G0 && hi0 && a && pb >= 0 && !b)", "if (0)"), ("if (base == ST_G0 && hi0 && a && pb >= 0 && !b)", "if (hi0 && a && pb >= 0 && !b)"), ("if (base == ST_G0 && hi0 && a && pb >= 0 && !b)", "if (base == ST_G0 && pb >= 0 && !b)"), ("if (base == ST_G0 && hi0 && a && pb >= 0 && !b)", "if (base == ST_G0 && hi0 && a && !b)"),
      ("    if (r->fault == E_X2) return; ", ""), ("    if (h->pulse(h->ctx, OUT_DDSG_HI, PULSE_US, READ_US) < 0) return true;\n", ""), ("if (was && p >= 0 && !(p & IN_SNS_GV14)) {", "if (0) {"), ("if (was && p >= 0 && !(p & IN_SNS_GV14)) {", "if (p >= 0 && !(p & IN_SNS_GV14)) {"), ("{ h->reg2(h->ctx, false); r->fault = E_X2; r->latched = true; return false; }", "{ r->fault = E_X2; r->latched = true; return false; }"), ("    h->gpo_restore(h->ctx); return true;", "    return true;"), ("if (!was || p < 0) h->reg2", "if (!was) h->reg2"), ("if (!was || p < 0) h->reg2", "if (p < 0) h->reg2")]   # X2 low without a command (2026-12-29)
for a, b in M:
    if a not in S: print("NOT FOUND", a); continue
    d = tempfile.mkdtemp(); [shutil.copy(os.path.join(H, f), d) for f in os.listdir(H) if f.endswith((".c", ".h"))]; [shutil.copy(os.path.join(H, "..", "core", f), d) for f in ("pc_temp.c", "pc_temp.h")]; open(d + "/selftest.c", "w").write(S.replace(a, b, 1))
    if subprocess.run(["gcc", "-std=c99", "-w", "-O1", "-o", d + "/t", d + "/selftest.c", d + "/test_host.c", d + "/shunt_proto.c", d + "/st_log.c", d + "/st_rate.c", d + "/st_boot_aux.c", d + "/st_button.c", d + "/st_web.c", d + "/pc_temp.c", "-lm"]).returncode: print("NO BUILD", a); continue
    if subprocess.run([d + "/t"], capture_output=True).returncode == 0: surv.append(a)
    shutil.rmtree(d)
A = open(os.path.join(H, "st_boot_aux.c")).read()
MA = [("if (bq_ok) s->sent = false; return false;", "s->sent = false; return false;"), ("if (bq_ok) s->sent = false; return false;", "return false;"), ("!s->sent || now_ms - s->t >= ST_SHUT_GAP_MS", "true"), ("!s->sent || now_ms - s->t >= ST_SHUT_GAP_MS", "!s->sent"), (": !s->sent && !pressed;", ": !s->sent;"), (": !s->sent && !pressed;", ": !pressed;"), ("coil_on ? !s->sent", "coil_on && !pressed ? !s->sent"), ("if (h2 == hi) {", "{"), ("k < 3; k++, hi = h2", "k < 3; k++"), ("    return false;\n}\nbool st_shut_edge", "    *v = 0; return true;\n}\nbool st_shut_edge"), ("return ms < INT_MAX ? (int)ms : INT_MAX;", "return (int)ms;"), ("power_on || ", ""), (" || s->sum != sum(s)", ""), ("if (s->t[i] > now_us) s->t[i] = 0;", ""), ("now_us - s->t[i] < BR_WINDOW_US", "now_us - s->t[i] <= BR_WINDOW_US"), ("if (!now_us) now_us = 1;", ""), ("a < 1500 ? a", "a < 1501 ? a"), ("a < 1500 ? a", "a < 1400 ? a"), ("rd(c, 2)", "a"), ("s->t[i] = s->t[i - 1]", "s->t[i] = 0"), ("s->magic != BR_MAGIC || ", ""), ("!sns_gv14 ? IN_SNS_GV14", "sns_gv14 ? IN_SNS_GV14"), ("!sns_rly ? IN_SNS_RLY", "sns_rly ? IN_SNS_RLY"), ("!inv_state ? IN_INV_STATE", "inv_state ? IN_INV_STATE"), ("led_flt ? IN_LED_FLT_N", "!led_flt ? IN_LED_FLT_N")]
MA += [("if (!coil_on(h)) { if (bq_ok)", "if (0) { if (bq_ok)"), ("{ if (bq_ok) s->sent = false; return false; }\n    const", "{ s->sent = false; return false; }\n    const"), ("{ if (bq_ok) s->sent = false; return false; }\n    const", "return false;\n    const"), ("const bool sent = h->reg2(h->ctx, false);", "const bool sent = false;"), ("if (sent) { h->delay_ms(h->ctx, ST_REG2_DROP_MS);", "{ h->delay_ms(h->ctx, ST_REG2_DROP_MS);"),
       ("if (!coil_on(h)) return false; }", "}"), ("s->sent && (sent || now_ms", "s->sent && (now_ms"), ("(sent || now_ms - s->t < ST_SHUT_GAP_MS)", "sent"), ("(sent || now_ms - s->t < ST_SHUT_GAP_MS)", "true")]   # E_X2: REG2 off first (FW round 6, L.2)
for a, b in MA:
    if a not in A: print("NOT FOUND", a); continue
    d = tempfile.mkdtemp(); [shutil.copy(os.path.join(H, f), d) for f in os.listdir(H) if f.endswith((".c", ".h"))]; [shutil.copy(os.path.join(H, "..", "core", f), d) for f in ("pc_temp.c", "pc_temp.h")]; open(d + "/st_boot_aux.c", "w").write(A.replace(a, b, 1))
    if subprocess.run(["gcc", "-std=c99", "-w", "-O1", "-o", d + "/t", d + "/selftest.c", d + "/test_host.c", d + "/shunt_proto.c", d + "/st_log.c", d + "/st_rate.c", d + "/st_boot_aux.c", d + "/st_button.c", d + "/st_web.c", d + "/pc_temp.c", "-lm"]).returncode: print("NO BUILD", a); continue
    if subprocess.run([d + "/t"], capture_output=True).returncode == 0: surv.append("aux: " + a)
    shutil.rmtree(d)

def other(fname, muts, tag):   # same run for another source file
    T = open(os.path.join(H, fname)).read()
    for a, b in muts:
        if a not in T: print("NOT FOUND", a); continue
        d = tempfile.mkdtemp(); [shutil.copy(os.path.join(H, f), d) for f in os.listdir(H) if f.endswith((".c", ".h"))]; [shutil.copy(os.path.join(H, "..", "core", f), d) for f in ("pc_temp.c", "pc_temp.h")]; open(d + "/" + fname, "w").write(T.replace(a, b, 1))
        if subprocess.run(["gcc", "-std=c99", "-w", "-O1", "-o", d + "/t"] + [d + "/" + f for f in ("selftest.c", "test_host.c", "shunt_proto.c", "st_log.c", "st_rate.c", "st_boot_aux.c", "st_button.c", "st_web.c", "pc_temp.c")] + ["-lm"]).returncode: print("NO BUILD", a); continue
        if subprocess.run([d + "/t"], capture_output=True).returncode == 0: surv.append(tag + a)
        shutil.rmtree(d)
    return len(muts)
MB = [("now - b->raw_t < BTN_DEBOUNCE_MS", "now - b->raw_t < 1"), ("if (b->locked) { b->locked = false; return BTN_NONE; }", ""), ("b->stable = b->raw = b->locked = pressed;", "b->stable = b->raw = pressed; b->locked = false;"),
      ("if (held < BTN_SHORT_MAX_MS) return BTN_SHORT;", ""), ("if (held < BTN_LONG_MS) return BTN_NONE;", ""), ("if (held < BTN_OFF_MS) return BTN_LONG;", ""), ("if (held < BTN_STUCK_MS) return BTN_OFF;", ""), ("return BTN_NONE;\n}\nst_code_t", "return BTN_OFF;\n}\nst_code_t"),
      ("if (b->stable) { b->down_t = b->raw_t; return BTN_NONE; }", "if (b->stable) { b->down_t = now; return BTN_NONE; }"), ("b->raw = pressed; b->raw_t = now; }", "b->raw = pressed; }"), ("uint32_t held = b->raw_t - b->down_t;", "uint32_t held = now - b->down_t;"),
      ("if (b->stable) { b->down_t", "if (!b->stable) { b->down_t"), ("if (r->latched) return r->fault;", ""), ("e && e->code < E_COUNT", "e"),
      ("if (!o->pending) { o->pending = true; o->t = now; }", "{ o->pending = true; o->t = now; }"),   # FW-2 B off sequence (2026-12-16)
      ("if (off_ev) st_off_arm(o, now);", ""), ("if (!o->pending) return OFF_NONE;", ""),
      ("if (!active) { o->pending = false; return OFF_NOW; }", "if (!active) { return OFF_NOW; }"), ("if (!active) { o->pending = false; return OFF_NOW; }", "if (1) { o->pending = false; return OFF_NOW; }"),
      ("now - o->t >= BTN_OFF_WAIT_MS", "now - o->t > BTN_OFF_WAIT_MS"), ("{ o->pending = false; return OFF_DROPPED; }", "{ return OFF_DROPPED; }"), ("{ o->pending = false; return OFF_DROPPED; }", "{ o->pending = false; return OFF_NOW; }"),
      ("return OFF_WAIT;\n}", "return OFF_NOW;\n}")]
MW = [("if (c.gv14 || c.pre || c.chg_rly)", "if (c.gv14 || c.pre)"), ("if (c.gv14 || c.pre || c.chg_rly)", "if (c.gv14 || c.chg_rly)"), ("if (c.gv14 || c.pre || c.chg_rly)", "if (c.pre || c.chg_rly)"), ("if (in & IN_GV14_EN_RB) return", "if (0) return"),
      ("if (!(in & IN_SNS_GV14)) return", "if (0) return"), ("if (!(in & IN_SNS_RLY)) return", "if (0) return"), ("sn[s], id >= 0 ?", "sn[0], id >= 0 ?"), ("w->shown_active ? st_code_name", "1 ? st_code_name"),
      ("k += st_json(r, n > k ? o + k : NULL, n > k ? n - k : 0);", "st_json(r, n > k ? o + k : NULL, n > k ? n - k : 0);"), ("i ? \",\" : \"\"", "\",\""), ("if (m > 0) *k += (size_t)m;", "if (m > 0 && *k + (size_t)m < n) *k += (size_t)m;")]
nb = other("st_button.c", MB, "button: "); nw = other("st_web.c", MW, "web: ")
def bringup(muts):   # st_bringup.c against test_bringup.c (bring-up console gating, fw/spec/bringup-fw.md)
    T = open(os.path.join(H, "st_bringup.c")).read()
    for a, b in muts:
        if a not in T: print("NOT FOUND", a); continue
        d = tempfile.mkdtemp(); [shutil.copy(os.path.join(H, f), d) for f in ("st_bringup.c", "st_bringup.h", "selftest.h", "test_bringup.c")]; open(d + "/st_bringup.c", "w").write(T.replace(a, b, 1))
        if subprocess.run(["gcc", "-std=c99", "-w", "-O1", "-o", d + "/t", d + "/st_bringup.c", d + "/test_bringup.c"]).returncode: print("NO BUILD", a); shutil.rmtree(d); continue
        if subprocess.run([d + "/t"], capture_output=True).returncode == 0: surv.append("bringup: " + a)
        shutil.rmtree(d)
    return len(muts)
MBU = [("l->out == BU_NONE || l->n == CR_N", "l->n == CR_N"), ("l->out == BU_NONE || l->n == CR_N", "l->out == BU_NONE"), ("eq(c, \"rly\") ? BU_RLY", "eq(c, \"rly\") ? BU_GV14"),
       ("in->stack_mv > BU_STACK_FIT_MV", "in->stack_mv > BU_STACK_FIT_MV + 1000"), ("in->cell_mv[i] > BU_CELL_FIT_MV", "in->cell_mv[i] > BU_CELL_FIT_MV + 300"),
       ("for (int i = 0; i < 4; i++) if (in->cell_mv[i] > BU_CELL_FIT_MV)", "for (int i = 0; i < 3; i++) if (in->cell_mv[i] > BU_CELL_FIT_MV)"),
       ("b->sim_ok ? BU_OK : BU_REF_STIFF", "BU_OK"), ("if (!b->sim_ok) return BU_REF_STIFF;", ""), ("r[0] >= BU_SIM_RISE_MV && ", ""), (" && r[1] >= BU_SIM_RISE_MV", ""),
       ("!b->chk_bad && r[0]", "r[0]"),
       ("b->sim_ok = false; b->id_ok = false; b->ram_ok = false; b->full_ok = false;", "b->sim_ok = false;"), ("b->sim_ok = false; b->id_ok = false; b->ram_ok = false; b->full_ok = false;", "b->id_ok = false; b->ram_ok = false; b->full_ok = false;"), ("b->full_ok = false; }", "}"),
       ("if (!b->full_ok) return BU_REF_SEC;", ""), ("b->full_ok = sec == 1;", "b->full_ok = sec != 3;"), ("b->full_ok = sec == 1;", "b->full_ok = sec > 0;"),
       ("const bu_res_t s = bu_gate(b, in); if (s != BU_OK) return s;", "const bu_res_t s = bu_safe(in); if (s != BU_OK) return s;"),
       ("if (in->alert) return BU_REF_ALERT;", ""), ("if (!in->sample_ok) return BU_REF_NOSAMPLE;\n    if (in->alert)", "if (in->alert)"),
       ("if (b->on != BU_NONE) return BU_REF_BUSY;                             /* rule 3: one output at a time */", ""),
       ("now - b->pre_off_t < BU_COOL_PRE_MS", "now - b->pre_off_t < 1"), ("if (b->on == BU_PRE) { b->pre_used = true; b->pre_off_t = now; }", ""),
       ("now - b->on_t >= bu_cap_ms(b->on)", "now - b->on_t > bu_cap_ms(b->on) + 100"), ("if (bu_gate(b, in) != BU_OK || now", "if (now"),
       ("case BU_PRE: return BU_CAP_PRE_MS;", "case BU_PRE: return BU_CAP_GV14_MS;"), ("if (o <= BU_NONE || o >= BU_OUT_N) return BU_REF_BAD;", ""),
       ("if (!otp_build) return BU_REF_BUILD;", ""), ("if (!b->id_ok) return BU_REF_NO_ID;", ""), ("if (!b->ram_ok) return BU_REF_NO_RAM;", ""), ("if (!confirmed) return BU_REF_CONFIRM;", ""),
       ("bplus_mv < BU_OTP_BP_LO_MV || ", ""), (" || bplus_mv > BU_OTP_BP_HI_MV", ""), ("if (check0 != 0x80) return BU_REF_CHECK;", ""),
       ("b->id_ok = device_no == BU_DEVICE_NO;", "b->id_ok = device_no != 0;"), ("b->id_ok = device_no == BU_DEVICE_NO;", "if (device_no == BU_DEVICE_NO) b->id_ok = true;"),
       ("l->otp_confirm = eq(c, \"9236\");", "l->otp_confirm = true;"), ("if (*p && k == 3) return false;", ""),
       ("return en == (hwd ? 0x02 : 0x00) && ", "return "), ("s == (hwd ? 2 : 60) && ", ""), (" && reg == 0x00; }", "; }"), ("en == (hwd ? 0x02 : 0x00)", "en == 0x00"), ("s == (hwd ? 2 : 60)", "s == 60"),
       ("{12, \"TH1301 mV\", 740, 800, false}", "{12, \"TH1301 mV\", 700, 840, false}"), ("{14, \"LOAD+ below B+ at 500 ms mV\", 0, 1000, true}", "{14, \"LOAD+ below B+ at 500 ms mV\", 0, 1000, false}"),
       ("v >= w->lo && v <= w->hi", "v >= w->lo"), ("int bu_inv_n(int n) { return n < 1 ? 1 : n > 1000 ? 1000 : n; }", "int bu_inv_n(int n) { return n; }")]
nbu = bringup(MBU)
MS = [("now_ms - e->t >= SH_STALE_MS", "false"), ("now_ms - e->t >= SH_STALE_MS", "true"), ("{ e->on = false; return false; }", "return false;"), ("if (!e->on) { e->on = true; e->t = now_ms; }", "e->on = true; e->t = now_ms;")]   # shunt echo (safety hunt M2)
nb += other("shunt_proto.c", MS, "shunt: ")

def safe(muts):   # esp/main/safe_off.c against test_safe_off.c (safety hunt H1)
    E = os.path.join(H, "..", "esp", "main"); T = open(os.path.join(E, "safe_off.c")).read()
    for a, b in muts:
        if a not in T: print("NOT FOUND", a); continue
        d = tempfile.mkdtemp(); os.makedirs(d + "/esp/main"); os.makedirs(d + "/st"); [shutil.copy(os.path.join(H, f), d + "/st") for f in ("test_safe_off.c", "safe_off_host.h")]; shutil.copy(os.path.join(E, "pins.h"), d + "/esp/main"); open(d + "/esp/main/safe_off.c", "w").write(T.replace(a, b, 1))
        if subprocess.run(["gcc", "-std=c99", "-w", "-O1", "-DSAFE_OFF_HOST", "-I" + d + "/st", "-I" + d + "/esp/main", "-o", d + "/t", d + "/st/test_safe_off.c"]).returncode: print("NO BUILD", a); shutil.rmtree(d); continue
        if subprocess.run([d + "/t"], capture_output=True).returncode == 0: surv.append("safe_off: " + a)
        shutil.rmtree(d)
    return len(muts)
MO = [("HI(P_GV14_EN) | ", ""), ("HI(P_CHG_RLY) | ", ""), ("HI(P_PRE_EN1) | ", ""), ("HI(P_PRE_PUMP) | ", ""), ("REG_WRITE(GPIO_OUT1_W1TC_REG, MASK1);", ""), ("REG_WRITE(GPIO_OUT_W1TC_REG, MASK0);", ""), ("PLAIN(P_GV14_EN);", ""), ("PLAIN(P_PRE_PUMP);", ""), ("REG_WRITE(GPIO_ENABLE1_W1TC_REG, MASK1);", ""), ("REG_WRITE(GPIO_ENABLE_W1TC_REG, MASK0);", ""),
      ("safe_off(); __real_panicHandler(frame);", "__real_panicHandler(frame);"), ("safe_off(); __real_panicHandler(frame);", "__real_panicHandler(frame); safe_off();"), ("safe_off(); __real_xt", "__real_xt"), ("safe_off(); __real_esp_task", "__real_esp_task"), ("safe_off(); __real_esp_restart", "__real_esp_restart"), ("{ safe_off(); return ESP_OK; }", "{ return ESP_OK; }"), ("#define MASK0 (1u << P_INV_SET)", "#define MASK0 (1u << P_INV_SET | 1u << P_RST_SHUT)")]
nb += safe(MO)

print(len(M) + len(MA) + nb + nw + nbu, "mutants, survived:", surv)
