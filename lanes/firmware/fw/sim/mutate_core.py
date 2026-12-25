#!/usr/bin/env python3
"""Mutation check for core/pack_core.c: each change must make sim/test_core fail. python3 mutate_core.py [numbers]"""
import os, subprocess, sys, tempfile, shutil
H0 = os.path.dirname(os.path.abspath(__file__))
SNAP = tempfile.mkdtemp(); shutil.copytree(os.path.join(H0, ".."), SNAP + "/fw", ignore=shutil.ignore_patterns("web", ".pio", "build", "test_core", "test_sim", "test_host", "test_temp"))
H = SNAP + "/fw/sim"   # one snapshot at start: edits to the repo during a long run can't mix into it (2026-12-03: it did, twice)
C = os.path.join(H, "..", "core", "pack_core.c"); S = open(C).read()
M = [
     ("        *skip_gate = true;", "        ;"),
     ("if (!in->unsure && dt >= PC_GATE_WAIT_MS && in->load_mv >= bp - (p->skipped ? PC_TOPUP_GAP_MV : PC_PRE_DONE_GAP_MV) && in->load_mv <= bp + PC_LOAD_OVER_MV) { go(p, PC_CLOSING", "if (!in->unsure && dt >= PC_GATE_WAIT_MS) { go(p, PC_CLOSING"),
     ("&& in->load_mv <= bp + PC_LOAD_OVER_MV) { go(p, PC_CLOSING", ") { go(p, PC_CLOSING"),
     ("if (dt >= PC_X2_DRIVE_MS && !in->x2_low) { fault(p, E_CLOSE", "if (0) { fault(p, E_CLOSE"),
     ("if (in->load_mv < bp - PC_PRE_DONE_GAP_MV) { fault(p, E_CLOSE", "if (0) { fault(p, E_CLOSE"),
     ("if (!in->shunt_ok) { fault(p, E_SHUNT", "if (0) { fault(p, E_SHUNT"),
     ("fault(p, E_DROP, \"coil drive released", "go(p, PC_CLOSED, now); (void)(\"coil drive released"),
     ("if (held(&p->w_hv, mx >= PC_HV_MV, ms, PC_HV_MS)) {", "if (0) {"),
     ("if (held(&p->w_ext, !p->chg_on && settled && now - p->t_rly >= 1000 && ich > PC_EXT_MA, ms, PC_EXT_MS))", "if (0)"), ("held(&p->w_ext, !p->chg_on && settled && now - p->t_rly >= 1000 &&", "held(&p->w_ext, settled && now - p->t_rly >= 1000 &&"),
     ("{ p->t_stop = now; p->stop_hold = true; }", "{ p->t_stop = now; }"),
     ("in->cell_dc[i] < PC_CHG_T_LO_DC + PC_CHG_BAND_DC || in->cell_dc[i] > PC_CHG_T_HI_DC - PC_CHG_BAND_DC", "0"),
     ("&& ich < PC_DEAD_MA && ich > -PC_DEAD_MA)", "&& ich < PC_DEAD_MA)"),
     ("if (p->ac_ok && in->stack_mv >= PC_FLOAT_MV)", "if (0)"), ("the stack is under 13.3 V\"; p->chg_full = true; }", "the stack is under 13.3 V\"; }"), ("if (in->off_press) return begin_open(p, in, PC_BY_ORDER, \"button off\");", "if (in->off_press) { go(p, PC_OPENING, now); o.outs = 0; break; }"),
     ("else if (now - p->t_drop >= PC_GATE_WAIT_MS) {", "else if (0) {"),
     ("if (in->bq_dsg_fault) { fault(p, E_BQ", "if (0) { fault(p, E_BQ"),
     ("if (!in->sample_ok || sum < 0) { fault(p, E_SPI", "if (0) { fault(p, E_SPI"),
     ("if (!in->selftest_ok) return", "if (0) return"),
     ("if (in->stack_mv < PC_MIN_STACK_MV) return", "if (0) return"),
     ("{ *weld = true; return \"current with", "{ if (0) return \"current with"),
     ("pc_init(p); p->t_last_open = lo;", "p->state = PC_READY; p->fault = E_NONE; p->t_last_open = lo;"),
     ("bool closed = in->shunt_ok && (in->current_ma > PC_IDLE_MA || in->current_ma < -PC_IDLE_MA);", "bool closed = false;"),
     ("if (!p->retried) { p->retried = true; p->t_pre_last = now; go(p, PC_PRECHARGE, now); }", "if (1) { go(p, PC_PRECHARGE, now); }"),
     ("if (dt < PC_OPERATE_MS) {", "if (0) {")]
# not mutated, equivalent today (kept as defence): first-wins in fault() (fault() is never called from FAULT) and the final outs = 0 in FAULT (every fault path returns zero outputs)
M += [("int c = t_dc >= 250 ? 300 : t_dc >= 200 ? 282 : t_dc >= 0 ? 218 : 100;", "int c = 300;"),
      ("int s = soc < 0 ? 75 : soc >= 30 ? 300 : soc >= 20 ? 150 : 75;", "int s = soc < 0 ? 300 : soc >= 30 ? 300 : soc >= 20 ? 150 : 100;"),
      ("*ib = *fuse < PC_BURST_CAP_A ? *fuse : PC_BURST_CAP_A;", "*ib = *fuse;"),
      ("if (in->cell_dc[i] >= PC_HOT_CELL_DC)", "if (0)"), ("if (in->cell_dc[i] <= PC_COLD_CELL_DC)", "if (0)"), ("if (in->cell_dc[i] == PC_T_BAD)", "if (0)"),
      ("if (in->board_dc >= PC_HOT_BOARD_DC)", "if (0)"),
      ("if (held(&p->w_hot, bad, ms, PC_TEMP_MS))", "if (0)"),
      ("if (held(&p->w_uv, mn < PC_UV_MV, ms, PC_UV_MS))", "if (0)"),
      ("(i > fc && p->burst_as2 > (fuse * fuse - fc * fc) * PC_BURST_S) ||", "0 ||"), ("|| (p->over_on && now - p->t_over >= PC_OVER_MS))", ")"),
      ("return t < *ib ? t : *ib;", "return 0;"), ("return t < *ib ? t : *ib;", "return *ib;"),
      ("if (p->weld_on && now - p->t_weld >= PC_WELD_MS", "if (0"),
      ("bool low = in->current_ma <= PC_BREAK_MAX_A * 1000 && in->current_ma >= -PC_BREAK_MAX_A * 1000;", "bool low = 1;"),
      ("    { const char *w; if (!temps_window(in, &w)) return w; }", "")]
M += [("if (!in->unsure && dt >= PC_GATE_WAIT_MS && in->load_mv >= bp - (p->skipped", "if (!in->unsure && in->load_mv >= bp - (p->skipped"),
      ("if (p->state != PC_FAULT || p->fault == E_X2) return false;", "if (p->state != PC_FAULT) return false;"),
      ("if (in->bq_dsg_fault || in->bq_any) return", "if (in->bq_dsg_fault) return"),
      ("if (!in->selftest_ok) { fault(p, E_BOOT", "if (0) { fault(p, E_BOOT"),
      ("if (!in->shunt_ok) { fault(p, E_SHUNT, PC_TXT_SHUNT", "if (0) { fault(p, E_SHUNT, PC_TXT_SHUNT"),
      ("if (in->off_press) { p->why = \"button off during close\";", "if (0) { p->why = \"button off during close\";"),
      ("const char *w; if (!temps_window(in, &w)) { fault(p, E_TEMP, w, now); return o; }", "const char *w; (void)w;"),
      ("if (!temps_window(in, &w)) { fault(p, E_TEMP, w, now); o.outs = 0; return o; }", "(void)w;"),
      ("else if (dt >= PC_BREAK_WAIT_MS) {", "else if (0) {"),
      ("if (p->weld_on && p->fault != E_WELD", "if (0 && p->weld_on && p->fault != E_WELD"),
      ("p->t_pre_last = now; p->why = \"closing\";", "p->why = \"closing\";")]
M += [("case PC_READY: case PC_OPENING: case PC_FAULT: o.outs = 0; o.pump_kick = false; break;", "case PC_READY: case PC_OPENING: case PC_FAULT: break;")]
MH = [("#define PC_UV_MV           2900", "#define PC_UV_MV           2800"), ("#define PC_UV_MS           5000", "#define PC_UV_MS           6000"),
      ("#define PC_X1_MS           50", "#define PC_X1_MS           100"), ("#define PC_WELD_MS         1000", "#define PC_WELD_MS         2000"),
      ("#define PC_HOT_BOARD_DC    700", "#define PC_HOT_BOARD_DC    800"), ("#define PC_HOT_CELL_DC     600", "#define PC_HOT_CELL_DC     650"),
      ("#define PC_COLD_CELL_DC    (-200)", "#define PC_COLD_CELL_DC    (-250)"), ("#define PC_TEMP_MS         2000", "#define PC_TEMP_MS         3000"),
      ("#define PC_CONT_A          175", "#define PC_CONT_A          200"), ("#define PC_BURST_CAP_A     175", "#define PC_BURST_CAP_A     180"), ("#define PC_FUSE_A          300", "#define PC_FUSE_A          350"),
      ("#define PC_BURST_S         30", "#define PC_BURST_S         40"), ("#define PC_OVER_MS         1000", "#define PC_OVER_MS         2000"),
      ("#define PC_BREAK_MAX_A     400", "#define PC_BREAK_MAX_A     500"), ("#define PC_BREAK_WAIT_MS   10000", "#define PC_BREAK_WAIT_MS   30000"),
      ("#define PC_GATE_WAIT_MS    400", "#define PC_GATE_WAIT_MS    100"), ("#define PC_PRE_DONE_GAP_MV 1000", "#define PC_PRE_DONE_GAP_MV 3000"),
      ("#define PC_PRE_TIMEOUT_MS  600", "#define PC_PRE_TIMEOUT_MS  3000"), ("#define PC_OPERATE_MS      20", "#define PC_OPERATE_MS      0"),
      ("#define PC_MIN_STACK_MV    10500", "#define PC_MIN_STACK_MV    9000"), ("#define PC_CELL_LO_MV      3000", "#define PC_CELL_LO_MV      2500"),
      ("#define PC_CELL_HI_MV      3600", "#define PC_CELL_HI_MV      3700"), ("#define PC_IDLE_MA         2000", "#define PC_IDLE_MA         20000"),
      ("#define PC_GATE_LO_MV      3000", "#define PC_GATE_LO_MV      0"), ("#define PC_GATE_HI_GAP_MV  2000", "#define PC_GATE_HI_GAP_MV  0"),
      ("#define PC_REOPEN_MS       60000", "#define PC_REOPEN_MS       600000"),
      ("#define PC_HV_MV           3650", "#define PC_HV_MV           3800"), ("#define PC_EXT_MA          2000", "#define PC_EXT_MA          20000"),
      ("#define PC_STOP_HOLD_MS    600000", "#define PC_STOP_HOLD_MS    1000"), ("#define PC_CHG_BAND_DC     20", "#define PC_CHG_BAND_DC     0"),
      ("#define PC_RLY_RELEASE_MS  20", "#define PC_RLY_RELEASE_MS  0")]
HD = open(os.path.join(H, "..", "core", "pack_core.h")).read()
M += [("if (in->rly_driven) { p->ac_ok = false; p->t_rly_open = now; }", "if (0) { }"),
      ("const bool mismatch = settled && (", "const bool mismatch = 0 && ("),
      ("p->chg_latched = true; p->chg_why = \"charge current over 25 A (C2)\";", ""),
      ("if (in->bq_chg_stop) { stop =", "if (0) { stop ="),
      ("else if (cold || hot) stop =", "else if (0) stop ="),
      ("else if (p->chg_hot) stop =", "else if (0) stop ="),
      ("else if (in->board_dc < PC_CHG_RESUME_DC) p->chg_hot = false;", "else p->chg_hot = false;"),
      ("{ p->chg_full = true; stop = \"full\"; p->full_stops++; p->chg_ms = 0; }", "{ }"),
      ("if (p->chg_full && in->stack_mv < PC_RESTART_MV) p->chg_full = false;", "p->chg_full = false;"),
      ("&& mx < PC_CHG_START_MV &&", "&&")]
# equivalent today, kept as defence: "!in->bq_chg_stop" in the relay mismatch (a BQ stop also ends chg_on in the same step) and the INV_OFF relay mask (no INV_OFF path sets the relay bit)
M += [("pc_out_t o = step(p, in);", "pc_out_t o = step(p, in); if (p->state == PC_PRE_GATE) o.pump_ms = 0;"),
      ("o.pump_kick = true; o.pump_ms = PC_GATE_PULSE_MS;", "o.pump_kick = true;"),
      ("else if (p->gate_n < PC_GATE_MAX_PULSES)", "else if (false)"),
      ("if (in->load_mv > PC_GATE_LO_MV) { go(p, PC_PRECHARGE", "if (in->load_mv > 0) { go(p, PC_PRECHARGE"),
      ("if (in->load_mv >= bp - PC_GATE_HI_GAP_MV) { fault(p, E_PRE_OPEN", "if (false) { fault(p, E_PRE_OPEN"),
      ("if (bad) { opened(p, now); go(p, PC_READY, now);", "if (0) { opened(p, now); go(p, PC_READY, now);"),
      ("go(p, PC_CLOSING, now); p->w_hv = 0;", "go(p, PC_CLOSING, now);"),
      ("held(&p->w_hv, mx >= PC_HV_MV, ms, PC_HV_MS); }   /* B1 counts", "(void)mx; }   /* B1 counts"), ("held(&p->w_hv, mx >= PC_HV_MV, ms, PC_HV_MS); }   /* B1 counts", "held(&p->w_hv, true, ms, PC_HV_MS); }   /* B1 counts"),
      ("p->retried = p->t_pre_last && now - p->t_pre_last < PC_REOPEN_MS;", "p->retried = false;"),
      ("else { opened(p, now); go(p, PC_READY, now); } return o; }", "else { go(p, PC_READY, now); } return o; }"),
      ("if (p->state != PC_READY && p->state != PC_FAULT) opened(p, now);", "if (p->state == PC_CLOSING || p->state == PC_CLOSED || p->state == PC_INV_OFF || p->state == PC_OPENING) opened(p, now);"),
      ("if (!in->x2_low) { fault(p, E_DROP, \"coil drive released while opening (X1)\"", "if (0) { fault(p, E_DROP, \"coil drive released while opening (X1)\""),
      ("if (in->bq_dsg_fault) { fault(p, E_BQ, \"BQ discharge-side fault (B1)\", now); o.outs = 0; return o; }\n        if (!in->sample_ok || !in->shunt_ok", "if (in->bq_dsg_fault && 0) { }\n        if (!in->sample_ok || !in->shunt_ok"),
      ("if (p->state == PC_CLOSING) { go(p, PC_OPENING, now); }", "if (p->state == PC_CLOSING) { go(p, PC_READY, now); }")]
M += [("if (p->state == PC_CLOSED) o.inv_on = true; else if", "if"), ("else if (was == PC_CLOSED) o.inv_off = true;", ""), ("if (in->k1101_fitted && p->state != was)", "if (p->state != was)"), ("if (in->k1101_fitted && p->state != was)", "if (in->k1101_fitted)"), ("if (p->state == PC_CLOSED) o.inv_on = true;", "if (p->state == PC_CLOSING) o.inv_on = true;"), ("h->inv_command(h->ctx, !o.inv_off);", "h->inv_command(h->ctx, false);")]
M += [("o.outs = OUT_GV14_EN | OUT_Q901; o.pump_kick = true; p->t_pump = now; break; }", "o.outs = OUT_GV14_EN | OUT_Q901; p->t_pump = now; break; }"),   # CLOSING without its burst at entry
      ("if (now - p->t_pump >= PC_PUMP_REARM_MS) {", "if (now - p->t_pump >= 2 * PC_PUMP_REARM_MS) {"),
      ("if (dt < PC_OPERATE_MS) { o.outs = OUT_GV14_EN | OUT_Q901;", "if (dt < PC_OPERATE_MS) { o.outs = OUT_GV14_EN | OUT_Q901; o.pump_kick = true;")]
M += [("!in->rly_driven && !in->bq_chg_stop :", "!in->rly_driven && !in->bq_chg_stop && !in->bq_any :"), ("!in->rly_driven && !in->bq_chg_stop :", "!in->rly_driven :"), ("!in->rly_driven && !in->bq_chg_stop : in->rly_driven);", "!in->rly_driven && !in->bq_chg_stop : in->rly_driven && !in->bq_any);"), ("!in->rly_driven && !in->bq_chg_stop :", "false :"),   # FW-11
      ("p->hot_why = w;\n", "p->hot_why = w; else p->hot_why = NULL;\n"), ("p->gap_on = false; p->hot_why = NULL;", "p->gap_on = false;")]
M += [(" || dt >= PC_RLY_RELEASE_MS + PC_RLY_SETTLE_MS)) && low)", ")) && low)"), ("(dt >= PC_RLY_RELEASE_MS && !in->rly_driven) || dt >=", "dt >="), ("|| dt >= PC_RLY_RELEASE_MS + PC_RLY_SETTLE_MS)) && low)", "|| dt >= PC_RLY_RELEASE_MS + 2 * PC_RLY_SETTLE_MS)) && low)")]   # H2-4
M += [("p->why = \"closed\"; p->w_uv", "p->why = \"closed\"; p->burst_as2 = 0; p->w_uv"), ("p->why = \"boot\"; p->burst_as2 = PC_BURST_FULL_AS2;", "p->why = \"boot\";"), ("p->t_prev = tp; p->burst_as2 = used;", "p->t_prev = tp;"), ("p->t_prev = tp; p->burst_as2 = used;", "p->t_prev = tp; p->burst_as2 = 0;"),   # C1 burst budget (heat study, 2026-12-24)
      ("if ((i > fc && p->burst_as2 >", "if ((p->burst_as2 >"), ("    burst_step(p, in, ms);", "    if (p->state == PC_CLOSED) burst_step(p, in, ms);"), ("if (in->shunt_ok) p->burst_as2 +=", "p->burst_as2 +="), ("(ms < 1000 ? ms : 1000)", "ms"), ("ms = p->t_prev ? now - p->t_prev : 0;", "ms = now - p->t_prev;"), ("if (p->burst_as2 < 0) p->burst_as2 = 0;", "")]
# B+ against LOAD+ = the cells, each place put back to the stack reading; and a cell without a reading
M += [("if (in->load_mv > bp + PC_LOAD_OVER_MV) return", "if (in->load_mv > in->stack_mv + PC_LOAD_OVER_MV) return"), ("if (in->load_mv >= bp - PC_GATE_HI_GAP_MV) { fault(p, E_PRE_OPEN", "if (in->load_mv >= in->stack_mv - PC_GATE_HI_GAP_MV) { fault(p, E_PRE_OPEN"),
      ("in->load_mv >= bp - (p->skipped", "in->load_mv >= in->stack_mv - (p->skipped"), ("&& in->load_mv <= bp + PC_LOAD_OVER_MV) { go(p, PC_CLOSING", "&& in->load_mv <= in->stack_mv + PC_LOAD_OVER_MV) { go(p, PC_CLOSING"),
      ("if (in->load_mv < bp - PC_PRE_DONE_GAP_MV) { fault(p, E_CLOSE", "if (in->load_mv < in->stack_mv - PC_PRE_DONE_GAP_MV) { fault(p, E_CLOSE"), ("if (in->load_mv < bp - PC_PRE_DONE_GAP_MV) {   /* X1b", "if (in->load_mv < in->stack_mv - PC_PRE_DONE_GAP_MV) {   /* X1b"), ("if (in->load_mv >= bp - PC_GATE_HI_GAP_MV) {\n", "if (in->load_mv >= in->stack_mv - PC_GATE_HI_GAP_MV) {\n"),
      ("if (!in->sample_ok || sum < 0) { fault(", "if (!in->sample_ok) { fault("), ("if (!in->sample_ok || sum < 0) { fault(p, E_SPI,", "if (!in->sample_ok || sum < 0) { fault(p, E_BOOT,")]
# a wrong cell: the sum must agree with the stack reading (review r5)
M += [("    if (!st_sum_ok(bp, in->stack_mv)) return PC_TXT_SUM;\n", ""), ("const int bp = apart && in->stack_mv > sum ? in->stack_mv : sum;", "const int bp = sum;"), ("const int bp = apart && in->stack_mv > sum ? in->stack_mv : sum;", "const int bp = apart ? in->stack_mv : sum;"),
      ("const int bp = apart && in->stack_mv > sum ? in->stack_mv : sum;", "const int bp = in->stack_mv > sum ? in->stack_mv : sum;"), ("if (!apart || !driven) p->sum_on = false; else if", "if (!driven) p->sum_on = false; else if"), ("if (!apart || !driven) p->sum_on = false; else if", "if ((!apart && now - p->t_sum > 500) || !driven) p->sum_on = false; else if"), ("if (!apart || !driven) p->sum_on = false; else if", "if (!apart) p->sum_on = false; else if"),
      ("else if (!p->sum_on) { p->sum_on = true; p->t_sum = now; }", "else { p->sum_on = true; p->t_sum = now; }"), ("p->state == PC_CLOSING || p->state == PC_CLOSED; const int bp", "p->state == PC_CLOSED; const int bp"), ("p->state == PC_CLOSING || p->state == PC_CLOSED; const int bp", "p->state == PC_CLOSING; const int bp"),
      ("if (p->sum_on && now - p->t_sum >= PC_SUM_MS)", "if (0)"), ("fault(p, E_SPI, PC_TXT_SUM", "fault(p, E_BOOT, PC_TXT_SUM"), ("now - p->t_sum >= PC_SUM_MS)", "now - p->t_sum > PC_SUM_MS)"),
      ("PC_TXT_LOCK : apart ? PC_TXT_SUM : NULL;", "PC_TXT_LOCK : NULL;"), ("else if (in->cell_mv[i] < PC_CELL_LO_MV) bad =", "else if (0) bad ="), ("else if (in->cell_mv[i] < PC_CELL_LO_MV) bad =", "else if (in->cell_mv[i] <= PC_CELL_LO_MV) bad ="),
      ("if (p->state != PC_CLOSING) { const char *bad", "if (1) { const char *bad"), ("if (bad) { opened(p, now); go(p, PC_READY, now);", "if (bad) { go(p, PC_READY, now);"),
      ("in->sample_ok && !in->shunt_ok ? PC_TXT_SHUNT : \"link or self-test lost while opening\"", "\"link or self-test lost while opening\""), ("in->sample_ok && !in->shunt_ok ? PC_TXT_SHUNT :", "!in->shunt_ok || !in->sample_ok ? PC_TXT_SHUNT :")]
SH = open(os.path.join(H, "..", "selftest", "selftest.h")).read()
MS = [("#define ST_SUM_GAP_MV 600", "#define ST_SUM_GAP_MV 590"), ("#define ST_SUM_GAP_MV 600", "#define ST_SUM_GAP_MV 610"), ("bp - stack <= ST_SUM_GAP_MV && ", ""), (" && stack - bp <= ST_SUM_GAP_MV", "")]
# FW-10: good time winds the six timers back a quarter
M += [("p->t_prev = now ? now : UINT32_MAX;", "p->t_prev = now;"), ("*w > dt ? *w - dt : 0; return bad", "0; return bad"), ("*w > dt ? *w - dt : 0; return bad", "*w; return bad"), ("return bad && *w >=", "return *w >="), ("*w + PC_WIND_BACK * dt :", "*w + dt :"), ("*w >= PC_WIND_BACK * ms;", "*w > PC_WIND_BACK * ms + 80;"), ("p->w_uv = p->w_hot =", "p->w_hot ="), ("= p->w_ext = p->w_oc = p->w_step = 0;", "= p->w_ext = p->w_step = 0;"), ("= p->w_ext = p->w_oc = p->w_step = 0;", "= p->w_oc = p->w_step = 0;"), ("p->w_uv = p->w_hot = p->w_ext", "p->w_uv = p->w_ext"), ("p->t_dead = now; p->w_ov = 0;", "p->t_dead = now;")]
MH += [("#define PC_WIND_BACK       4 ", "#define PC_WIND_BACK       1 "), ("#define PC_WIND_BACK       4 ", "#define PC_WIND_BACK       3 "), ("#define PC_WIND_BACK       4 ", "#define PC_WIND_BACK       5 ")]
# X1 (safety hunt): LOAD+ partly charged at the close request
M += [(" && p->part_mv && p->gate_n == 1 &&", " && p->gate_n == 1 &&"), (" && p->part_mv && p->gate_n == 1 &&", " && 0 &&"), (" && in->load_mv < bp - PC_TOPUP_GAP_MV) {", ") {"), (" && in->load_mv < bp - PC_TOPUP_GAP_MV) {", " && in->load_mv < bp - 600) {"), (" && p->part_mv && p->gate_n == 1 &&", " && p->part_mv &&"), ("p->bus_good = false; p->why = p->txt; return o; }", "p->why = p->txt; return o; }"), ("p->part_mv = !skip && in->load_mv > PC_GATE_LO_MV ? in->load_mv : 0;", ""),
      ("p->no_close = p->state == PC_READY ? p->why : NULL;", "p->no_close = p->why;"), ("p->no_close = p->state == PC_READY ? p->why : NULL;", "")]
# round 6 N (lock), O (largest gap), C (first-use steps, table 12), D (8 h of charging)
M += [("    if (in->locked) return PC_TXT_LOCK;\n", ""), ("if (in->unsure && in->load_mv > PC_GATE_LO_MV) return PC_TXT_UNSURE;", ""), ("in->unsure && in->load_mv > PC_GATE_LO_MV", "in->unsure"), ("if (!in->unsure && dt >= PC_GATE_WAIT_MS", "if (dt >= PC_GATE_WAIT_MS"), ("const char *bad = in->locked ? PC_TXT_LOCK : apart", "const char *bad = apart"),
      ("abs(sum - in->stack_mv) > abs(p->gap_mv)", "sum - in->stack_mv > p->gap_mv"), ("(!p->gap_on || abs(sum - in->stack_mv) > abs(p->gap_mv))", "1"), ("p->t_gap = now; }   /* every", "}   /* every"), ("p->gap_on = false; p->hot_why", "p->hot_why"), ("&& p->state == PC_CLOSED && (!p->gap_on", "&& (!p->gap_on"),
      ("if (p->state != PC_CLOSED) { p->gap_on = true; p->gap_mv = sum - in->stack_mv; p->t_gap = now; } fault(p, E_SPI, PC_TXT_SUM", "fault(p, E_SPI, PC_TXT_SUM"),
      ("held(&p->w_step, in->current_ma > pc_step_a(in->step_a) * 1000, ms, PC_STEP_MS)", "0"), ("pc_step_a(in->step_a) * 1000, ms", "in->step_a * 1000, ms"), ("in->current_ma > pc_step_a(", "in->current_ma >= pc_step_a("), ("p->w_oc = p->w_step = 0;", "p->w_oc = 0;"),
      ("if (i > ic && ic < ib && p->burst_as2 > (ib * ib - ic * ic) * PC_BURST_S)", "if (0)"), ("p->burst_as2 > (ib * ib - ic * ic) * PC_BURST_S)", "p->burst_as2 > (ib * ib) * PC_BURST_S)"), ("return t < *ib ? t : *ib;", "return *ib;"), ("t = c < h ? c : h;", "t = c;"), ("t = c < h ? c : h;", "t = h;"),
      ("pc_step_a(in->step_a) == 175 ? in->soc_pct : -1", "in->soc_pct"), ("if (STEPS[i] == a) return a; return PC_STEP_MIN_A;", "if (STEPS[i] == a) return a; return a;"), ("if (s <= ic) { *why", "if (s < ic) { *why"),
      ("{6, 12, 25, 50}", "{6, 12, 30, 50}"), ("{28, 56, 100, 100}", "{28, 60, 100, 100}"), ("{0, 0, 0, 0}};", "{38, 75, 100, 100}};"), ("soc < 0 || soc > 30 ? 30", "soc > 30 ? 30"), ("while (i < 4 && t > T[i + 1])", "while (i < 3 && t > T[i + 1])"), ("while (j < 2 && s > S[j + 1])", "while (j < 1 && s > S[j + 1])"),
      ("    if (p->chg_on) p->chg_ms = ms", "    p->chg_ms = ms"), ("else if (wait) stop = PC_TXT_HOURS;", ""), ("p->full_stops++; p->chg_ms = 0;", "p->full_stops++;"), ("p->burst_as2 = used; p->chg_ms = hours;", "p->burst_as2 = used;"), ("ms < PC_CHG_MAX_MS - p->chg_ms ? p->chg_ms + ms : PC_CHG_MAX_MS", "p->chg_ms + ms")]
MH += [("#define PC_STEP_MS         2000", "#define PC_STEP_MS         3000"), ("#define PC_STEP_MIN_A      40", "#define PC_STEP_MIN_A      80"), ("#define PC_CHG_MAX_MS      28800000u", "#define PC_CHG_MAX_MS      36000000u")]
surv = []
d0 = tempfile.mkdtemp(); shutil.copytree(os.path.join(H, ".."), d0 + "/fw", ignore=shutil.ignore_patterns("web", ".pio", "build", "test_core", "test_sim", "test_host"))
assert subprocess.run("make -s test_core >/dev/null 2>&1 && ./test_core >/dev/null 2>&1", shell=True, cwd=d0 + "/fw/sim").returncode == 0, "baseline must pass"; shutil.rmtree(d0)
from concurrent.futures import ThreadPoolExecutor
def one(m):                                      # each mutant in its own copy of the snapshot. 60 s: a clean run takes 3.5 s alone; a hang counts as killed
    name, text, a, b = m
    if a not in text: return "NOT FOUND"
    d = tempfile.mkdtemp(); shutil.copytree(os.path.join(H, ".."), d + "/fw", ignore=shutil.ignore_patterns("web", ".pio", "build", "test_core", "test_sim", "test_host"))
    open(d + "/fw/core/" + name, "w").write(text.replace(a, b, 1))
    mk = d + "/fw/sim/Makefile"; t = open(mk).read(); assert "-Werror" in t; open(mk, "w").write(t.replace("-Werror", "-w"))   # a warning (unused variable) must not pass for a kill
    if subprocess.run("make -s test_core >/dev/null 2>&1", shell=True, cwd=d + "/fw/sim").returncode: r = "NO BUILD"
    else: r = "survived" if subprocess.run("timeout 180 ./test_core >/dev/null 2>&1", shell=True, cwd=d + "/fw/sim").returncode == 0 else "killed"
    shutil.rmtree(d); return r
ALL = [("pack_core.h", HD, a, b) for a, b in MH] + [("pack_core.c", S, a, b) for a, b in M] + [("../selftest/selftest.h", SH, a, b) for a, b in MS]; bad = []
if len(sys.argv) > 1: ALL = [ALL[int(i) - 1] for i in sys.argv[1:]]   # only these numbers
with ThreadPoolExecutor(4) as ex:                # 4 at most: more ASan builds at once ran the VM low on memory (2026-12-03)
    for k, (m, res) in enumerate(zip(ALL, ex.map(one, ALL))):
        print(k + 1, res, m[2][:70], flush=True)
        if not res.startswith("killed"): bad.append((res, m[2][:60]))
shutil.rmtree(SNAP)
print(len(ALL), "mutants (" + str(len(MH)), "in the header), not killed:", bad)
