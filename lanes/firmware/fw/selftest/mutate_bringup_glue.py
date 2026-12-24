#!/usr/bin/env python3
"""Mutants for the bring-up console and /status: each takes one safeguard out; test_bringup, test_bringup_glue or test_status must fail. Run: python3 mutate_bringup_glue.py"""
import os, shutil, subprocess, sys, tempfile
FW = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = 'esp/main/bringup.c'; S = 'selftest/st_bringup.c'
M = [  # what is taken out, file, old, new
 ('A: bq id keeps the proof', B, 'case BU_C_BQ_ID: { bu_sim_clear(&s_b);', 'case BU_C_BQ_ID: {'),
 ('A: a lost sample or POR keeps the proof', S, '    bu_sim_clear(b); return had;', '    return had;'),
 ('A: a lost sample alone keeps the proof', S, 'if (sample_ok && bs_ok && !(bs & 0x08)) return false;', 'if (!sample_ok || (bs_ok && !(bs & 0x08))) return false;'),
 ('A: unreadable Battery Status keeps the proof', S, 'if (sample_ok && bs_ok && !(bs & 0x08)) return false;', 'if (sample_ok && (!bs_ok || !(bs & 0x08))) return false;'),
 ('A: reset inside CONFIG_UPDATE not noticed', S, 'if (!held) bu_sim_clear(b); return held;', '(void)held; (void)b; return true;'),
 ('A: self-test keeps the proof', B, 'end */ bu_sim_clear(&s_b);', 'end */'),
 ('A: reset during the check still proves', B, 'if (bo && !(bs & 0x08) && rd) bu_sim_mark', 'if (rd) bu_sim_mark'),
 ('A: a running output outlives the proof', S, 'if (bu_gate(b, in) != BU_OK || now -', 'if (bu_safe(in) != BU_OK || now -'),
 ('A2: only the LOAD+ interlock', S, 'if (o == BU_GV14 && !bu_bus_ok(in)) return BU_REF_BUS;', ''),
 ('A2: readings from before the command', B, 'vTaskDelay(pdMS_TO_TICKS(PC_GATE_WAIT_MS)); sample();', ''),
 ('A2: SLEEP readings count', S, '!(bs & 0x8009)', '!(bs & 0x0009)'),
 ('A2: no upper limit', S, ' && in->load_mv <= in->stack_mv + BU_BUS_OVER_MV', ''),
 ('A2: no lowest stack', S, 'in->stack_mv >= BU_BUS_MIN_MV && ', ''),
 ('B: own COV never cleared', B, 'if (hal_bq_alert() && bu_cov_own(', 'if (0 && bu_cov_own('),
 ('B: another bit is cleared too', S, 'seen[0] == 0x08 && !seen[1] && !seen[2]', '(seen[0] & 0x08)'),
 ('B: cleared while COV still stands', S, '!now[0] && !now[1] && !now[2] && ', 'now && '),
 ('B: what stood before is cleared', B, 'if (!clean0 && !otp)', 'if (0)'),
 ('F: timer creation not checked', B, 's_b.no_wd = !wd_init();', 'wd_init();'),
 ('F: timer start not checked', B, 'if (r == BU_OK && !wd_arm(bu_cap_ms(o)))', 'wd_arm(bu_cap_ms(o)); if (0)'),
 ('F: inv without a backstop', B, 'if (s_b.no_wd) { printf("refused', 'if (0) { printf("refused'),
 ('F: backstop fires into the self-test', B, 'hal_bu_all_low(); esp_timer_stop(s_wd);', 'hal_bu_all_low();'),
 ('SLEEP: SLEEP_DISABLE not sent', B, 'bo = hal_bu_key(0x009A);', 'bo = true;'),
 ('SLEEP: sent before CONFIG_UPDATE is left', B, 'bo = hal_bu_key(0x009A);', 'bo = hal_bu_key(0x009A); hal_bu_cfg(true); hal_bu_cfg(false);'),
 ('SLEEP: result not checked', B, 'if (!bu_awake(bo, bs))', 'if (0)'),
 ('SLEEP: SLEEP_EN not checked', S, 'return bs_ok && !(bs & 0x800D);', 'return bs_ok && !(bs & 0x8009);'),
 ('SLEEP: reset in the wait ignored', S, 'return bs_ok && !(bs & 0x800D);', 'return bs_ok && !(bs & 0x8005);'),
 ('SLEEP: no wait before the baseline', B, 'k < BU_WAKE_MS / 100', 'k < 5'),
 ('/status: the core left out', 'selftest/st_web.c', 'const bool cf = c && c->on && c->faulted;', 'const bool cf = false;'),
 ('shut keeps the proof', B, 'hal_bu_all_low(); bu_sim_clear(&s_b); vTaskDelay(pdMS_TO_TICKS(50));', 'hal_bu_all_low(); vTaskDelay(pdMS_TO_TICKS(50));'),
]
alive = 0
for name, f, old, new in M:
    with tempfile.TemporaryDirectory() as d:
        for sub in ('selftest', 'core', 'esp/main'): shutil.copytree(f'{FW}/{sub}', f'{d}/{sub}', ignore=shutil.ignore_patterns('test_host', 'test_bringup', 'test_bringup_glue', 'test_status', '__pycache__'))
        s = open(f'{d}/{f}').read()
        if s.count(old) != 1: print('BAD PATTERN', name, s.count(old)); alive += 1; continue
        open(f'{d}/{f}', 'w').write(s.replace(old, new))
        r = subprocess.run(['make', '-s', '-C', f'{d}/selftest', 'test_bringup', 'test_bringup_glue', 'test_status'], capture_output=True, text=True)
        if r.returncode: print('DOES NOT BUILD', name, r.stderr[-300:]); alive += 1; continue
        by = [t for t in ('test_bringup', 'test_bringup_glue', 'test_status') if subprocess.run([f'{d}/selftest/{t}'], capture_output=True).returncode]
        print('caught  ' if by else 'SURVIVED', name, by, flush=True); alive += not by
print(f'{len(M)} mutants, {alive} not caught'); sys.exit(alive != 0)
