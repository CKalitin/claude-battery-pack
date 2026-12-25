#!/usr/bin/env python3
"""Mutants for the bring-up console and /status: each takes one safeguard out; test_bringup, test_bringup_glue or test_status must fail. Run: python3 mutate_bringup_glue.py [name part ...]"""
import os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
FW = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = 'esp/main/bringup.c'; S = 'selftest/st_bringup.c'; H = 'selftest/st_bringup.h'
M = [  # what is taken out, file, old, new
 ('A: bq id keeps the proof', B, 'bu_link(&s_b, true, true, b0); bu_sim_clear(&s_b);', 'bu_link(&s_b, true, true, b0);'),
 ('A: a lost sample or POR keeps the proof', S, '    bu_sim_clear(b); return had;', '    return had;'),
 ('A: a lost sample alone keeps the proof', S, 'if (sample_ok && bs_ok && !(bs & 0x08)) return false;', 'if (!sample_ok || (bs_ok && !(bs & 0x08))) return false;'),
 ('A: unreadable Battery Status keeps the proof', S, 'if (sample_ok && bs_ok && !(bs & 0x08)) return false;', 'if (sample_ok && (!bs_ok || !(bs & 0x08))) return false;'),
 ('A: reset inside CONFIG_UPDATE not noticed', S, 'if (!held) bu_sim_clear(b); return held;', '(void)held; (void)b; return true;'),
 ('A: self-test keeps the proof', B, 'end */ bu_sim_clear(&s_b);', 'end */'),
 ('A: reset during the check still proves', B, 'if (run && bu_awake(bo, bs)) bu_sim_mark', 'if (run) bu_sim_mark'),
 ('A: reset just before the restore still proves', B, 'run = cfg_exit() && run;', 'cfg_exit();'),
 ('A: old threshold written into a BQ that was reset', B, 'if (in2 && !por)', 'if (in2)'),
 ('A: a running output outlives the proof', S, 'if (bu_gate(b, in) != BU_OK || now -', 'if (bu_safe(in) != BU_OK || now -'),
 ('A2: only the LOAD+ interlock', S, 'if (o == BU_GV14 && !bu_bus_ok(in)) return BU_REF_BUS;', ''),
 ('A2: readings from before the command', B, 'static void fresh(void) { vTaskDelay(pdMS_TO_TICKS(PC_GATE_WAIT_MS)); sample();', 'static void fresh(void) {'),
 ('A2: SLEEP readings count', S, '!(bs & 0x8009)', '!(bs & 0x0009)'),
 ('A2: no upper limit', S, ' && in->load_mv <= bp + BU_BUS_OVER_MV', ''),
 ('A2: no lowest stack', S, '&& bp >= BU_BUS_MIN_MV ', ''),
 ('B: a check begins with a safety bit standing', B, 'if (!otp && (!rd ||', 'if (0 && (!rd ||'),
 ('F: timer creation not checked', B, 's_b.no_wd = !wd_init();', 'wd_init();'),
 ('F: timer start not checked', B, 'if (r == BU_OK && !wd_arm(bu_cap_ms(o)))', 'wd_arm(bu_cap_ms(o)); if (0)'),
 ('F: inv without a backstop', B, 'if (s_b.no_wd) { printf("refused', 'if (0) { printf("refused'),
 ('F: backstop fires into the self-test', B, 'hal_bu_all_low(); esp_timer_stop(s_wd);   /* or the backstop', 'hal_bu_all_low();   /* or the backstop'),
 ('SLEEP: SLEEP_DISABLE not sent', B, 'bo = hal_bu_key(0x009A);', 'bo = true;'),
 ('SLEEP: sent before CONFIG_UPDATE is left', B, 'bo = hal_bu_key(0x009A);', 'bo = hal_bu_key(0x009A); hal_bu_cfg(true); hal_bu_cfg(false);'),
 ('SLEEP: result not checked', B, 'if (!bu_awake(bo, bs)) { run = false;', 'if (0) { run = false;'),
 ('SLEEP: SLEEP_EN not checked', S, 'return bs_ok && !(bs & 0x800D);', 'return bs_ok && !(bs & 0x8009);'),
 ('SLEEP: not disabled again after the restore', B, 'lost(hal_bu_key(0x009A), &miss); now = 0;', 'now = 0;'),
 ('M1: cell 2 judged', B, 'C[2] = {0x18, 0x32}', 'C[2] = {0x16, 0x32}'),
 ('M2: a COV trip proves the simulator', B, 'bu_sim_mark(&s_b, r);        /*', '{ bu_sim_mark(&s_b, r); if (seen[0] & 8) s_b.sim_ok = true; }   /*'),
 ('COV: not raised', H, '#define BU_COV_CHECK 90 ', '#define BU_COV_CHECK 73 '),
 ('COV: raising not verified', B, ' && (now & 0xFF) == BU_COV_CHECK', ''),
 ('COV: not restored', B, 'if (in2 && !por) hal_bu_dm_write(BU_COV_ADDR, orig, 1);', '(void)por;'),
 ('COV: restore not read back', B, 'if (back && (por || !miss))', 'if ((back || true) && (por || !miss))'),
 ('COV: read-back value not compared', B, 'back = rb && (', 'back = rb || ('),
 ('COV: a lost reading does not latch', B, 'if (back && (por || !miss))', 'if (back)'),
 ('COV: not marked before the raise', B, 's_b.chk_bad = true;                                      /*', '/*'),
 ('COV: check starts from any threshold', B, 'if (!bu_cov_known(orig))', 'if (0)'),
 ('COV: a cut-short check may be repeated', B, 'if (s_b.chk_bad) return; ', ''),
 ('COV: proof in spite of a cut-short check', S, 'b->sim_ok = !b->chk_bad && ', 'b->sim_ok = '),
 ('COV: gate does not refuse', S, 'b->chk_bad ? BU_REF_CUT : ', ''),
 ('COV: OTP not refused', S, 'if (b->chk_bad) return BU_REF_CUT;', ''),
 ('COV: bq id lifts it without a reset', B, 'cov_look(!ans)', 'cov_look(true)'),
 ('COV: a POR inside CONFIG_UPDATE lifts it', S, '(bs & 0x08) && !(bs & 0x01)', '(bs & 0x08)'),
 ('COV: FULLACCESS not checked', B, 'if ((bs >> 8 & 3) != 1)', 'if (0)'),
 ('REG2: not applied again', B, 'if (!reg2_again()) return BU_REF_REG2;', 'if (0 && !reg2_again()) return BU_REF_REG2;'),
 ('REG2: failure ignored', B, 'if (!reg2_again()) return BU_REF_REG2;', 'reg2_again();'),
 ('REG2: CONFIG_UPDATE after it', B, 'if (!reg2_again()) return BU_REF_REG2;', 'if (!reg2_again()) return BU_REF_REG2;\n    hal_bu_cfg(true); hal_bu_cfg(false);'),
 ('REG2: no wait after off', B, 'BU_REG2_OFF_MS + 10', '0'),
 ('REG2: survives a BQ reset', S, 'b->reg2 = BU_REG2_NONE;', ''),
 ('REG2: applied over the wrong REG12 value', B, 's_b.reg2 = BU_REG2_NONE; ', ''),
 ('cfgupdate: sends 0x0098', B, 'sample(); const bool in = hal_bu_cfg(true), ok = cfg_exit() && in;', 'sample(); const bool in = hal_bu_cfg(true), ok = cfg_exit() && in; reg2_again();'),
 ('cfgupdate: SLEEP allowed after it', B, 'bool w = hal_bu_key(0x009A);', 'bool w = true;'),
 ('cfgupdate: asleep, proof kept', B, 'if (!w) bu_sim_clear(&s_b);', ''),
 ('cfgupdate: a reset in it goes unseen', B, 'ok = cfg_exit() && in;', 'ok = hal_bu_cfg(false) && in;'),
 ('pre: LOAD+ not checked', B, 'if (!bu_pre_empty(&s_in))', 'if (0)'),
 ('stop: backstop stays armed', B, 'esp_timer_stop(s_wd); printf', 'printf'),
 ('inv: backstop stays armed', B, 'hal_bu_all_low(); esp_timer_stop(s_wd);   /* one left over', '/* one left over'),
 ('F1: pins low only when an output was on in the pass before', B, 'if (on == BU_NONE) hal_bu_all_low(); ', 'static bu_out_t w0; if (w0 != BU_NONE && on == BU_NONE) hal_bu_all_low(); w0 = on; '),
 ('F1: an output that ends stays on', B, 'if (on == BU_NONE) hal_bu_all_low(); ', ''),
 ('F2: CONFIG_UPDATE counts as a sample', B, 's_in.sample_ok = got && !cfg;', 's_in.sample_ok = got;'),
 ('F2: leaving CONFIG_UPDATE is not looked at', B, 'out && in && k < 10', '(in = false), out && in && k < 10'),
 ('F2: reg2wrong runs the boot test after a failed exit', B, 'if (!cfg_exit()) break;', 'cfg_exit();'),
 ('F3: inv does not look at the cells', B, 'if (r != BU_OK) { why = bu_res_name(r); break; }', '(void)r;'),
 ('F3: inv looks at old readings', B, 'sample(); const bu_res_t r = bu_gate(&s_b, &s_in); if (r != BU_OK) { why', 'const bu_res_t r = bu_gate(&s_b, &s_in); if (r != BU_OK) { why'),
 ('F3: inv does not hear stop', B, 'if (x.c == BU_C_STOP) { why = "stop"; break; }', ''),
 ('F3: a stopped inv is judged', B, 'if (why) { printf("inverter remote: STOPPED after %d pulses, %d mismatches (%s)\\n", i, bad, why); break; }', '(void)why;'),
 ('F3: a stopped inv leaves the inverter on', B, 's_h.inv_command(s_h.ctx, false); if (why)', 'if (why)'),
 ('F5: a reason after stop', B, 'if (was != BU_NONE && on == BU_NONE) {', 'static bu_out_t w1; const bu_out_t w = w1; w1 = on; if (w != BU_NONE && on == BU_NONE) {'),
 ('F5: ALERT not named', B, 'bu_res_name(bu_gate(&s_b, &s_in)));', '"cells, ALERT or no sample");'),
 ('otp: written although a row reads back wrong', B, 'if (!ram_rows(false)) {', 'if (!ram_rows(false) && 0) {'),
 ('pre: pump not re-armed', B, 'last = t; hal_pump_ms(45);', 'last = t;'),
 ('pre: judged with the run before', B, 's_pre_gap = 1 << 30; s_pre_max = 0;\n', '\n'),
 ('inv: runs beside an output', B, 'if (s_b.on != BU_NONE && !quick(l->c))', 'if (s_b.on != BU_NONE && !quick(l->c) && l->c != BU_C_INV)'),
 ('test: cooling counts from its start', B, 'st_boot(&s_h, &r); bu_off(&s_b, now_ms());', 'bu_off(&s_b, now_ms()); st_boot(&s_h, &r);'),
 ('limit: the loop alone', B, 'static void wd_fire(void *a) { (void)a; hal_bu_all_low(); }', 'static void wd_fire(void *a) { (void)a; }'),
 ('limit: the backstop alone', S, ' || now - b->on_t >= bu_cap_ms(b->on))', ')'),
 ('check: alarm reading lost goes unnoticed', B, 'lost(hal_bq_alarm_read(&al, ss), &miss); for (int i = 0; i < 3; i++) seen[i] |= ss[i];\n        }', 'hal_bq_alarm_read(&al, ss);\n        }'),
 ('check: baseline not checked', B, 'run = lost(hal_bu_i16(C[i], &a[i]), &miss) && run;', 'hal_bu_i16(C[i], &a[i]);'),
 ('LOAD+: upper limit below the reading error', H, '#define BU_BUS_OVER_MV  1000', '#define BU_BUS_OVER_MV  300'),
 ('SLEEP: reset in the wait ignored', S, 'return bs_ok && !(bs & 0x800D);', 'return bs_ok && !(bs & 0x8005);'),
 ('SLEEP: no wait before the baseline', B, 'k < BU_WAKE_MS / 100', 'k < 5'),
 ('/status: the core left out', 'selftest/st_web.c', 'const bool cf = c && c->on && c->faulted;', 'const bool cf = false;'),
 ('shut keeps the proof', B, 'hal_bu_all_low(); bu_sim_clear(&s_b); vTaskDelay(pdMS_TO_TICKS(50));', 'hal_bu_all_low(); vTaskDelay(pdMS_TO_TICKS(50));'),
 ('LOAD+: judged against the stack reading', S, 'const int bp = st_bplus_mv(in->cell_mv);', 'const int bp = in->stack_mv;'),
 ('LOAD+: cells and stack may be apart', S, 'st_sum_ok(bp, in->stack_mv) && ', ''),
 ('load_off: no word on the check', B, 'l->c == BU_C_CAL_SET && !strcmp(l->name, "load_off") ?', '0 ?'),
 ('load_off: check asked for after a clear', B, 'l->c == BU_C_CAL_SET && !strcmp(l->name, "load_off") ?', '!strcmp(l->name, "load_off") ?'),
 ('LOAD+: a cell without a reading passes', 'selftest/selftest.h', 'if (c[i] <= 0 || c[i] > 5500) return -1; ', ''),
 ('load_off: not used after `cal`', B, 's_cal = t; hal_load_offset(cal_get(&s_cal, CAL_LOAD_OFFSET_MV, NULL));', 's_cal = t;'),
 ('load_off: not used from the start', B, 'cal_nvs_load(&s_cal); hal_load_offset(cal_get(&s_cal, CAL_LOAD_OFFSET_MV, NULL));', 'cal_nvs_load(&s_cal);'),
 ('load_off: the stored value ignored at the start', B, 'cal_nvs_load(&s_cal); hal_load_offset(cal_get(&s_cal, CAL_LOAD_OFFSET_MV, NULL));', 'cal_nvs_load(&s_cal); hal_load_offset(0);'),
 ('load_off: adc shows the corrected value as raw', B, 's_load_mv + o, o, m ?', 's_load_mv, o, m ?'),
 ('load_cal: always true', 'selftest/st_web.c', 'w->cal_mask >> CAL_LOAD_OFFSET_MV & 1 ? "true" : "false"', '"true"'),
]
def one(m):
    name, f, old, new = m
    with tempfile.TemporaryDirectory() as d:
        for sub in ('selftest', 'core', 'esp/main'): shutil.copytree(f'{FW}/{sub}', f'{d}/{sub}', ignore=shutil.ignore_patterns('test_host', 'test_bringup', 'test_bringup_glue', 'test_status', '__pycache__'))
        s = open(f'{d}/{f}').read()
        if s.count(old) != 1: return f'BAD PATTERN {name} {s.count(old)}', 1
        open(f'{d}/{f}', 'w').write(s.replace(old, new))
        r = subprocess.run(['make', '-s', '-C', f'{d}/selftest', 'test_bringup', 'test_bringup_glue', 'test_status'], capture_output=True, text=True)
        if r.returncode: return f'DOES NOT BUILD {name} {r.stderr[-300:]}', 1
        by = [t for t in ('test_bringup', 'test_bringup_glue', 'test_status') if subprocess.run([f'{d}/selftest/{t}'], capture_output=True).returncode]
        return f"{'caught  ' if by else 'SURVIVED'} {name} {by}", not by
if len(sys.argv) > 1: M = [m for m in M if any(a in m[0] for a in sys.argv[1:])]   # only the mutants whose name holds one of the arguments
alive = 0
with ThreadPoolExecutor(3) as ex:
    for t, bad in ex.map(one, M): print(t, flush=True); alive += bad
print(f'{len(M)} mutants, {alive} not caught'); sys.exit(alive != 0)
