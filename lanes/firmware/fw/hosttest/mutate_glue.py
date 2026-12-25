#!/usr/bin/env python3
"""Takes one protection at a time out of the chip-facing files, builds the firmware and runs the behaviour tests. A mutant is CAUGHT only if a scenario that passes on the real code fails.
An edit that no longer finds its place exactly once, or doesn't compile, is an ERROR, not a catch. Scenarios that already fail on the real code are findings and can't catch anything.
R = the reviewer's 44 of 2026-12-24; H = own. usage: mutate_glue.py [--out DIR] [-j N (at most 4)] [text in file or name ...]"""
import concurrent.futures as cf, os, re, shutil, subprocess, sys, tempfile, time
import build
E = build.FW + "/esp/main/"; M, H, W, BU, SO = "main.c", "hal_esp.c", "web.c", "bringup.c", "safe_off.c"; ST, CO = "../../selftest/selftest.c", "../../core/pack_core.c"
OK = {}                                                      # name: reason, for mutants that may survive
def m(who, f, name, a, b, var="on", harmless=None):
    if harmless: OK[name] = harmless
    L.append((who, f, name, a, b, var.split()))
L = []
# ---- the reviewer's 44, in the words of today's source ----
m("R", M, "watchdog never started", "    hal_wdt_start();  ", "    ")
m("R", M, "DSG fault not passed to the core", "s_bq_dsg = q == ST_BQ_DSG_FAULT;", "s_bq_dsg = false;")
m("R", M, "CHG stop not passed to the core", "s_bq_chg = q == ST_BQ_CHG_STOP;", "s_bq_chg = false;")
m("R", M, "unread Safety Status counts as OK", ": ST_BQ_DSG_FAULT;", ": ST_BQ_NONE;")
m("R", M, "E_X2 never shuts down (loop)", "if (shut_edge(&h, x2, al_ok)) h.bq_shutdown(h.ctx);", "(void)x2;")
m("R", M, "core E_X2 ignored for shutdown", " || (s_core.state == PC_FAULT && st_needs_bq_shutdown(s_core.fault))", "")
m("R", M, "alert no longer masks relay and Q901", "if (alert) o.outs &= (uint8_t)~(OUT_Q901 | OUT_CHG_RLY_EN);", "")
m("R", M, "alarm mask not re-asserted", "        hal_bq_alarm_mask();                                                    /* re-assert", "        /* re-assert")
m("R", M, "NTC4 and 5 read a fixed 25 C", ": pc_dc_from_esp_mv_rail(sm.ntc_mv[i], rail);", ": 250;")
m("R", M, "board NTC fixed at 25 C", "sm.ntc_mv[5] < 0 ? PC_T_BAD : pc_dc_from_esp_mv_rail(sm.ntc_mv[5], rail);", "250;")
m("R", M, "failed ADC read counts as 25 C", "for (int i = 3; i < 5; i++) x.cell_dc[i] = sm.ntc_mv[i] < 0 ? PC_T_BAD", "for (int i = 3; i < 5; i++) x.cell_dc[i] = sm.ntc_mv[i] < 0 ? 250")
m("R", M, "BQ NTC offset wrong by 20 K", "pc_dc_from_bq_dk(sm.ntc_mv[i] + 2231)", "pc_dc_from_bq_dk(sm.ntc_mv[i] + 2031)")
m("R", M, "shunt sign dropped", " * CONFIG_BMS_SHUNT_SIGN,", ",", "neg")
m("R", M, "calibration bypassed", "cal_shunt_ma(&s_cal, ma)", "ma")
m("R", M, "shunt failure hidden", ".shunt_ok = sh, .current_ma = cal", ".shunt_ok = true, .current_ma = cal")
m("R", M, "sample failure hidden", ".sample_ok = ok, .stack_mv", ".sample_ok = true, .stack_mv")
m("R", M, "core sees the relay always released", ".rly_driven = !(in & IN_SNS_RLY)", ".rly_driven = false")
m("R", M, "X2 always follows", ".x2_low = !(in & IN_SNS_GV14)", ".x2_low = true")
m("R", M, "BQ link check removed", "if (st_link(&h, &r, h.otp_read(h.ctx, a, &v_)) != E_NONE || hal_bq_alert()) early = true;", "(void)v_;")
m("R", M, "update: hard-fault guard off", "s_hard = x2 || dsg_fault;", "s_hard = false;")
m("R", M, "update: min cell guard off", ".min_cell_mv = s_pub.min_cell_mv,", ".min_cell_mv = 3300,")
m("R", M, "update: outputs-off guard off", ".outputs_off = st_selftest_allowed(s_in, s_cmd) == ST_REQ_OK,", ".outputs_off = true,")
m("R", M, "monitor told GV14 always commanded", "{.gv14 = s_core_outs & OUT_GV14_EN,", "{.gv14 = true,")
m("R", M, "monitor never told of a BQ alert", ".chg_rly = s_core_outs & OUT_CHG_RLY_EN, .bq_alert = dsg_fault, .spi_bad = st_rate_bad(&rate),", ".chg_rly = s_core_outs & OUT_CHG_RLY_EN, .bq_alert = false, .spi_bad = false,")
m("R", M, "balancing runs in a fault", ".fault = s_core.state == PC_FAULT || !sh ||", ".fault = !sh ||")
m("R", M, "self-test while the core is active", "if (req && core_active()) {", "if (0 && core_active()) {")
m("R", H, "ALERT interrupt empty", "gpio_set_level(P_CHG_RLY, 0); gpio_set_level(P_PRE_EN1, 0); s_alert_isr++;", "s_alert_isr++;")
m("R", H, "BQ CRC check off", " && crc8(rx, 2) == rx[2]", "")
m("R", H, "stale data-memory echo accepted", "if ((uint16_t)(e | f << 8) == a) return true; }", "return true; }")
m("R", H, "SHUTDOWN hold 100 ms", "h_delay(c, 1200)", "h_delay(c, 100)")
m("R", H, "SHUTDOWN does nothing", "{ gpio_set_level(P_RST_SHUT, 1); h_delay(c, 1200);", "{ (void)c;")
m("R", H, "watchdog not subscribed", "s_wdt_task = xTaskGetCurrentTaskHandle(); esp_task_wdt_add(NULL); }", "s_wdt_task = xTaskGetCurrentTaskHandle(); }")
m("R", H, "GV14 sense pin ignored", "gpio_get_level(P_SNS_GV14), gpio_get_level(P_SNS_RLY)", "true, gpio_get_level(P_SNS_RLY)")
m("R", H, "outputs not driven low at init", "    safe_off(); gpio_set_level(P_RST_SHUT, 0);", "    gpio_set_level(P_RST_SHUT, 0);")
m("R", H, "ADC failure returns 1000 mV", "!= ESP_OK) return -1;\n    return adc_cali", "!= ESP_OK) return 1000;\n    return adc_cali")
m("R", H, "shunt parse failure ignored", "|| !sh_parse(rx, &v)", "|| (sh_parse(rx, &v), 0)")
m("R", H, "brown-out count ignored", "s->reset_brownouts = s_brown;", "s->reset_brownouts = 0;")
m("R", BU, "console: BQ reset not noticed", "if (bu_link(&s_b, s_in.sample_ok, bo, bs))", "if (bu_link(&s_b, true, bo, bs & ~8))", "bu")
m("R", BU, "console: output without the gate", "case BU_C_OUT: case BU_C_PRE: case BU_C_LED_ON: {\n        if (!gate()) break;", "case BU_C_OUT: case BU_C_PRE: case BU_C_LED_ON: {\n        sample();", "bu")
m("R", BU, "console: OTP check byte ignored", "s_stack_mv, c0); printf", "s_stack_mv, 0x80); printf", "bu")
m("R", BU, "console: backstop timer off", "esp_timer_stop(s_wd); return esp_timer_start_once(s_wd, (uint64_t)(cap_ms + 50) * 1000) == ESP_OK;", "(void)cap_ms; return true;", "bu")
m("R", W, "update: final guard dropped", "if (bms_ota(1, true, len, &why) != OTA_OK) {", "if (0) {")
m("R", W, "update: start guard dropped", "if (bms_ota(0, authed, len, &why) != OTA_OK)", "if (0)")
m("R", W, "self-test without the token", "if (!authed_req(q)) {", "if (0) {")
# ---- own: main.c ----
m("H", M, "relay and Q901 let through on an unread ALERT", "if (alert) x.bq_any = true;", "")
m("H", M, "core not told of a standing BQ bit", "s_bq_any = !al_ok || ss[0] || ss[1] || ss[2];", "s_bq_any = false;")
m("H", M, "stack voltage from LOAD+", ".stack_mv = sm.pack_mv,", ".stack_mv = sm.load_mv,")
m("H", M, "LOAD+ from the stack", ".load_mv = sm.load_mv,", ".load_mv = sm.pack_mv,")
m("H", M, "cell 4 not looked at", "for (int i = 0; i < 4; i++) x.cell_mv[i] = sm.cell_mv[i];", "for (int i = 0; i < 4; i++) x.cell_mv[i] = sm.cell_mv[i & 1];")
m("H", M, "NTC1 to 3 fixed at 25 C", "sm.ntc_mv[i] < 0 ? PC_T_BAD : pc_dc_from_bq_dk(sm.ntc_mv[i] + 2231);", "250;")
m("H", M, "failed board ADC read counts as 25 C", "x.board_dc = sm.ntc_mv[5] < 0 ? PC_T_BAD", "x.board_dc = sm.ntc_mv[5] < 0 ? 250")
m("H", M, "AC always seen", ".ac_sense = ac >= AC_PRESENT_MV,", ".ac_sense = true,")
m("H", M, "AC limit 0 V", "#define AC_PRESENT_MV 12000", "#define AC_PRESENT_MV -1")
m("H", M, "self-test latch not passed to the core", ".selftest_ok = !r->latched,", ".selftest_ok = true,")
m("H", M, "self-test latch doesn't open a running core", "if (r->latched && core_active()) x.selftest_ok = false;", "", "on", "the line repeats .selftest_ok = !r->latched above it")
m("H", M, "off press not passed", ".off_press = off,", ".off_press = false,")
m("H", M, "K1101 not known to the core", ".k1101_fitted = K1101,", ".k1101_fitted = false,", "k1101")
m("H", M, "pump runs on after the precharge", "if (s_pumping && !pre) h->set(h->ctx, OUT_PUMP_RUN, false);", "", "on", "Q901 is already off through PRE_EN1; the burst ends by itself within 45 ms")
m("H", M, "balancing not stopped by an output change", "if (hal_bq_balance(0)) want = 0;", "", "on", "the mask is chosen again within 1 s, and the BQ stops by itself on every fault other than COV")
m("H", M, "balancing without the shunt", "|| !sh || alert", "|| alert")
m("H", M, "failed boot test still arms the core", "    boot_test(&h, &r); hal_wdt_feed();", "    boot_test(&h, &r); r.latched = false; hal_wdt_feed();")
m("H", M, "no SHUTDOWN at the start", "if (shut_edge(&h, true, true)) h.bq_shutdown(h.ctx); }", "}", "on off", "the loop does it, after Wi-Fi has started (some seconds); DDSG is held low until then (the scenario boot_parts allows it)")
m("H", M, "RST_SHUT edges not rationed", "return st_shut_edge(&s, want, bq_ok, !(h->inputs(h->ctx) & IN_SNS_GV14), hal_button(), now_ms());", "(void)s; (void)bq_ok; (void)h; return want;")
m("H", M, "Safety Status ignored in the core-off build", "if (q == ST_BQ_DSG_FAULT) dsg_fault = true;", "if (0) dsg_fault = true;", "off")
m("H", M, "ALERT not polled between the seconds", "!= E_NONE || hal_bq_alert()) early = true;", "!= E_NONE) early = true;")
m("H", M, "close allowed during an update", "static bool io_close_begin(void *c) { if (s_ota_busy) return false;", "static bool io_close_begin(void *c) {", "on", "NOT harmless on the chip, not testable here: the web server may run on the other CPU and set busy between ctl_tick's test and the close; only this line, under the lock, closes that race. The model has one CPU. check_glue.py holds the line in place")
m("H", M, "website and button not told of an update", ".ota_busy = s_ota_busy, .job = s_job,", ".ota_busy = false, .job = s_job,", "on", "io_close_begin refuses the close (the previous mutant's twin)")
m("H", M, "neither of the two update blocks", None, None)
m("H", M, "close allowed before the image is verified", ".ota_unverified = s_ota_pending,", ".ota_unverified = false,")
m("H", M, "self-test during an update", "const bool ok = !s_ota_busy; if (ok) {", "const bool ok = true; if (ok) {")
m("H", M, "self-test request kept during an update", "bool req = s_req && !s_ota_busy;", "bool req = s_req;", "on", "job_claim refuses it; and the one web task can't take a request while it takes an upload")
m("H", M, "update busy flag never set", "if (r == OTA_OK && step == 0) { s_ota_busy = true;", "if (r == OTA_OK && step == 0) {")
m("H", M, "update busy flag never cleared", "if (step == 2) { s_ota_busy = false;", "if (step == 2) {")
m("H", M, "update while the core is closed", "c.core_ready = s_core_pub.state == PC_READY || s_core_pub.state == PC_FAULT;", "c.core_ready = true;")
m("H", M, "neither core state nor outputs stop an update", None, None)
m("H", M, "new image marked valid at once", "ota_verify(true, web_up(), web_served(), now_ms())", "ota_verify(true, true, true, now_ms())")
m("H", M, "no rollback", "esp_ota_mark_app_invalid_rollback_and_reboot()", "ESP_FAIL")
m("H", M, "calibration not loaded", "!cal_nvs_load(&s_cal)", "(cal_defaults(&s_cal), false)")
m("H", M, "auto-off never fires", "if (s_idle_fire && !down", "if (0 && !down")
m("H", M, "off press doesn't switch off", "if (e == BTN_OFF) st_off_arm(&off, now_ms());", "", "on", "st_off_step arms it again with ev in the same second")
m("H", M, "watchdog not fed is not noticed: feed in the loop removed", "            hal_wdt_feed(); vTaskDelay(pdMS_TO_TICKS(10) ? pdMS_TO_TICKS(10) : 1);", "            vTaskDelay(pdMS_TO_TICKS(10) ? pdMS_TO_TICKS(10) : 1);")
m("H", M, "safety task below the web server", "vTaskPrioritySet(NULL, 6);", "")
m("H", M, "/selftest runs over a latch", "bool rerun = req && !r.latched;", "bool rerun = req;")
m("H", M, "/selftest: outputs not checked again", "rerun = q == ST_REQ_OK && job_claim();", "rerun = job_claim();", "on", "core_active() has just refused it, and the self-test drops every output first")
m("H", M, "fault not logged", "log_fault(c, v); printf(\"fault %s\\n\"", "s_last.seen |= PC_LAST_BIT(c); printf(\"fault %s\\n\"")
m("H", M, "SHUTDOWN order: outputs not dropped at off", "h.set(h.ctx, 0xFF, false);\n", "\n", "on", "the core has already opened everything before OFF_NOW")
m("H", M, "balancing during precharge and opening", " || (s_core.state != PC_READY && s_core.state != PC_CLOSED)};", "};")
m("H", M, "balancing in every core state", None, None)
m("H", M, "BQ fault reaches neither core nor monitor", None, None)
m("H", M, "a silent BQ reaches neither core nor link check", None, None)
m("H", M, "self-test latch never reaches the core", None, None)
m("H", M, "unread ALERT ignored altogether", None, None)
m("H", M, "/selftest at any time", None, None)
# ---- own: hal_esp.c, safe_off.c ----
m("H", H, "ALERT interrupt not installed", "gpio_isr_handler_add(P_ALERT, alert_isr, NULL);", "")
m("H", H, "ALERT on the wrong edge", "GPIO_INTR_NEGEDGE", "GPIO_INTR_POSEDGE")
m("H", H, "ALERT interrupt leaves Q901 on", "gpio_set_level(P_PRE_EN1, 0); s_alert_isr++;", "s_alert_isr++;")
m("H", H, "ALERT interrupt leaves the relay on", "gpio_set_level(P_CHG_RLY, 0); gpio_set_level(P_PRE_EN1, 0); s_alert", "gpio_set_level(P_PRE_EN1, 0); s_alert")
m("H", H, "ALERT pin inverted", "return !gpio_get_level(P_ALERT);", "return gpio_get_level(P_ALERT);")
m("H", H, "BQ answer of another register accepted", "rx[0] == ((wr ? 0x80 : 0) | addr) && ", "")
m("H", H, "BQ failures not counted", "    s_bad++; return false;", "    return true;")
m("H", H, "Safety Status B never read", "bq_rd(0x05, &ss[1])", "(ss[1] = 0, true)")
m("H", H, "Safety Status A never read", "return bq_rd(0x03, &ss[0])", "return (ss[0] = 0, true)")
m("H", H, "cell 4 read from the wrong register", "{0x14, 0x16, 0x18, 0x32}", "{0x14, 0x16, 0x18, 0x18}")
m("H", H, "two NTCs swapped with one", "TS[3] = {0x70, 0x74, 0x6C}; int v;", "TS[3] = {0x70, 0x70, 0x6C}; int v;")
m("H", H, "NTC5 read from NTC4", "s->ntc_mv[3 + i] = adc_mv(5 + i);", "s->ntc_mv[3 + i] = adc_mv(5);")
m("H", H, "a failed cell read goes on", "if (!bq_i16(CELL[i], &v)) return false;", "bq_i16(CELL[i], &v);")
m("H", H, "relay sense pin ignored", "gpio_get_level(P_SNS_RLY), gpio_get_level(P_LED_FLT)", "true, gpio_get_level(P_LED_FLT)")
m("H", H, "coil pulse 500 us", ".duration0 = (uint32_t)us * 10,", ".duration0 = (uint32_t)us * 100,")
m("H", H, "coil pin left to the RMT", "rmt_disable(g); rmt_del_channel(g); pin_low(P_GV14_EN);", "")
m("H", H, "lower FETs stay in GPO mode", "static bool h_restore(void *c) { (void)c; return pins_cfg(ALT_CFG, ALT_CFG); }", "static bool h_restore(void *c) { (void)c; return true; }")
m("H", H, "alarm mask 0xF800", "#define ALARM_ENABLE 0xC000u", "#define ALARM_ENABLE 0xF800u")
m("H", H, "feeds from any task count", "if (s_wdt_task && xTaskGetCurrentTaskHandle() == s_wdt_task) esp_task_wdt_reset();", "esp_task_wdt_reset();", "on", "no other task calls it")
m("H", H, "watchdog not armed again after Wi-Fi", "else { esp_task_wdt_add(NULL); esp_task_wdt_reset(); }", "")
m("H", H, "shunt echo accepted", " || sh_echo(&s_echo, rx, (uint32_t)(esp_timer_get_time() / 1000))", "")
m("H", H, "shunt OC pin ignored", "*oc = gpio_get_level(P_SH_OC);", "*oc = false;")
m("H", H, "shunt never started again", "{ s_sh_ok = false; return false; }", "{ return false; }")
m("H", H, "AC divider wrong", "mv * 215 / 15", "mv * 215 / 5")
m("H", H, "AC failure counts as mains", "return mv < 0 ? -1 : mv", "return mv < 0 ? 99999 : mv")
m("H", H, "pump burst without an end", "if (ms <= 0 || ms > 45) return false;\n    return pump_burst((int)(ms * PUMP_HZ / 1000));", "return pump_burst(1000000);")
m("H", H, "precharge burst without an end", "        pump_burst(450);", "        pump_burst(1000000);")
m("H", H, "inverter pulse without the timer", "if (esp_timer_start_once(s_inv_t, 30000) != ESP_OK) { gpio_set_level(p, 0); return false; }", "", "k1101")
m("H", H, "inverter command swapped", "on ? P_INV_RESET : P_INV_SET;", "on ? P_INV_SET : P_INV_RESET;", "k1101")
m("H", H, "inverter off lost during the on pulse", "esp_timer_stop(s_inv_t); ", "if (esp_timer_is_active(s_inv_t)) return false; ", "k1101")
m("H", H, "inverter pulse holds up the loop", "#if CONFIG_BMS_BRINGUP\n    vTaskDelay(pdMS_TO_TICKS(50));", "#if 1\n    vTaskDelay(pdMS_TO_TICKS(50));", "k1101")
m("H", H, "one blind tick for a data-memory read", "if (!bq_answer(a) || !bq_rd(0x40, &x)) return false;", "vTaskDelay(1); uint8_t e, f; if (!bq_rd(0x3E, &e) || !bq_rd(0x3F, &f) || (uint16_t)(e | f << 8) != a || !bq_rd(0x40, &x)) return false;")
m("H", H, "two ticks for a data-memory read", "uint8_t x, y = 0; if (!bq_answer(a)", "uint8_t x, y = 0; vTaskDelay(2); if (!bq_answer(a)")
m("H", H, "BQ pins not waited for", "return -1; } esp_rom_delay_us(2000); }", "return -1; } }")
m("H", H, "CONFIG_UPDATE at every pulse", "!(pins_are(GPO_CFG, GPO_CFG) || pins_cfg(GPO_CFG, GPO_CFG))", "!pins_cfg(GPO_CFG, GPO_CFG)")
m("H", H, "REG2 off changes the voltage bits", "on ? 0xFD : 0xED", "on ? 0xFD : 0x0D")
m("H", H, "pull-ups set once only", "gpio_pullup_en(PU[i]);", "(void)PU[i];")
m("H", H, "shunt start waits by ticks", "s_sh_ok = sh_xfer(SH_INIT[i], NULL, SH_LEN); esp_rom_delay_us(2000);", "s_sh_ok = sh_xfer(SH_INIT[i], NULL, SH_LEN); vTaskDelay(1);")
m("H", M, "a new fault waits for the end of the second", "if (!was_fault && s_core.state == PC_FAULT) early = true;", "(void)was_fault;")
m("H", ST, "I1r: REG2 off before the pins are taken", "pins = h->pulse(h->ctx, OUT_DDSG_HI, PULSE_US, READ_US) >= 0, off =", "pins = true, off =")
m("H", ST, "I1r: no wait for REG2 to fall", "if (off) h->delay_ms(h->ctx, REG2_OFF_MS);", "")
m("H", CO, "inverter not switched on at the close", "if (p->state == PC_CLOSED) o.inv_on = true; else if", "if", "k1101")
m("H", CO, "inverter stays on after a trip", "else if (was == PC_CLOSED) o.inv_off = true;", "", "k1101")
m("H", H, "watchdog resets not counted", "bad = why == ESP_RST_BROWNOUT || why == ESP_RST_TASK_WDT || why == ESP_RST_INT_WDT || why == ESP_RST_WDT || why == ESP_RST_PANIC;", "bad = why == ESP_RST_BROWNOUT;")
m("H", H, "balance mask of cell 4 wrong", "((m4 & 0x8) ? 0x8000 : 0)", "((m4 & 0x8) ? 0x0008 : 0)")
m("H", H, "sense pull-ups missing", ".mode = GPIO_MODE_INPUT, .pull_up_en = GPIO_PULLUP_ENABLE};", ".mode = GPIO_MODE_INPUT};")
m("H", SO, "safe_off empty", "    REG_WRITE(GPIO_OUT1_W1TC_REG, MASK1); REG_WRITE(GPIO_OUT_W1TC_REG, MASK0);\n    PLAIN(P_GV14_EN); PLAIN(P_CHG_RLY); PLAIN(P_PRE_EN1); PLAIN(P_PRE_PUMP); PLAIN(P_LED_EN); PLAIN(P_INV_SET); PLAIN(P_INV_RESET);\n    REG_WRITE(GPIO_ENABLE1_W1TC_REG, MASK1); REG_WRITE(GPIO_ENABLE_W1TC_REG, MASK0);", "", "on rt")
m("H", SO, "safe_off: GV14 not in the mask", "(HI(P_GV14_EN) | HI(P_CHG_RLY)", "(HI(P_CHG_RLY)", "on rt")
m("H", SO, "safe_off: relay not in the mask", "HI(P_CHG_RLY) | ", "", "on rt")
m("H", SO, "safe_off: Q901 not in the mask", "HI(P_PRE_EN1) | ", "", "on rt")
m("H", SO, "no safe_off at a panic", "__wrap_panicHandler(void *frame) { safe_off();", "__wrap_panicHandler(void *frame) {", "rt")
m("H", SO, "no safe_off at a crash", "__wrap_xt_unhandled_exception(void *frame) { safe_off();", "__wrap_xt_unhandled_exception(void *frame) {", "rt")
m("H", SO, "no safe_off at the task watchdog", "__wrap_esp_task_wdt_impl_timeout_triggered(void *ctx) { safe_off();", "__wrap_esp_task_wdt_impl_timeout_triggered(void *ctx) {", "rt")
m("H", SO, "no safe_off at a restart", "__wrap_esp_restart(void) { safe_off();", "__wrap_esp_restart(void) {", "rt")
m("H", SO, "no safe_off at the start", "ESP_SYSTEM_INIT_FN(safe_off_start, CORE, BIT(0), 1) { safe_off();", "ESP_SYSTEM_INIT_FN(safe_off_start, CORE, BIT(0), 1) {")
m("H", SO, "neither start hook nor hal_esp drops the outputs", None, None)
# ---- own: web.c ----
m("H", W, "any token right", "ota_token_ok(tok, CONFIG_BMS_OTA_TOKEN, OTA_TOKEN_PLACEHOLDER);\n", "true;\n")
m("H", W, "no lockout", "return auth_check(&s_auth, right, (uint32_t)(esp_timer_get_time() / 1000));", "return right;")
m("H", W, "a missing token counts as wrong", "if (httpd_req_get_hdr_value_len(q, \"X-BMS-Token\") == 0) return false;", "")
m("H", W, "placeholder token accepted", "#define OTA_TOKEN_PLACEHOLDER \"CHANGE-ME-ota-token\"", "#define OTA_TOKEN_PLACEHOLDER \"\"", "off")
m("H", W, "upload without a time limit", "if (esp_timer_get_time() > t_end) {", "if (0) {")
m("H", W, "a dead client holds the update", "if (n == HTTPD_SOCK_ERR_TIMEOUT && ++to < 5) continue;", "if (n == HTTPD_SOCK_ERR_TIMEOUT) continue;")
m("H", W, "bad image started", "    if (e != ESP_OK) { bms_ota(2, true, 0, &why); return ota_fail(q, true, \"400 Bad Request\", e ==", "    if (0) { bms_ota(2, true, 0, &why); return ota_fail(q, true, \"400 Bad Request\", e ==")
m("H", W, "busy not cleared after a refusal", "if (bms_ota(1, true, len, &why) != OTA_OK) { bms_ota(2, true, 0, &why);", "if (bms_ota(1, true, len, &why) != OTA_OK) {")
m("H", W, "website control without the token", "static bool ctl_authed(void *c) { return authed_req(c); }", "static bool ctl_authed(void *c) { return true; }")
# ---- own: bringup.c ----
m("H", BU, "console: caps not enforced", "if (on == BU_NONE) hal_bu_all_low();", ";", "bu", "the backstop timer drops the output 50 ms after the cap")
m("H", BU, "console: neither cap nor backstop", None, None, "bu")
m("H", BU, "console: ALERT not looked at", "s_in.alert = hal_bq_alert();", "s_in.alert = false;", "bu")
m("H", BU, "console: old LOAD+ for GV14", "bu_bus_read(&s_in, bo, bs); }", "s_in.bus_fresh = true; s_in.load_mv = s_in.stack_mv; }", "bu")
m("H", BU, "console: simulator check always passes", "bu_sim_mark(&s_b, r);", "{ r[0] = r[1] = 900; bu_sim_mark(&s_b, r); }", "bu")
m("H", BU, "console: OTP without the typed number", "wr ? l->otp_confirm : true", "true", "bu")
m("H", BU, "console: a second output while one is on", "if (s_b.on != BU_NONE && !quick(l->c)) {", "if (0) {", "bu")
m("H", BU, "console: stop leaves the output on", "case BU_C_LED_OFF: case BU_C_STOP: bu_off(&s_b, t); hal_bu_all_low();", "case BU_C_LED_OFF: case BU_C_STOP:", "bu")
m("H", BU, "console: writes the OTP on a check", "if (wr && r == BU_OK) {", "if (r == BU_OK) {", "bu")
# ---- after the review of 2026-12-24 ----
m("H", H, "BQ set-up mode: one tick", "vTaskDelay(2); return enter ||", "vTaskDelay(1); return enter ||")
m("H", H, "BQ set-up mode: no wait", "vTaskDelay(2); return enter ||", "return enter ||")
m("H", H, "BQ answer polled without a wait", "uint8_t e, f; esp_rom_delay_us(1000); if", "uint8_t e, f; if")
m("H", H, "BQ answer polled once", "for (int k = 0; k < 5; k++) { uint8_t e, f;", "for (int k = 0; k < 1; k++) { uint8_t e, f;")
m("H", H, "refused static pump level not noticed", "s_high_bad = rmt_transmit(s_pump, s_copy, &s_sym_high, sizeof s_sym_high, &t) != ESP_OK;", "rmt_transmit(s_pump, s_copy, &s_sym_high, sizeof s_sym_high, &t);")
m("H", H, "failed BQ pin command ignored", "    return ok;\n}\nstatic void h_led", "    return true;\n}\nstatic void h_led")
m("H", H, "shunt read right after the start sequence", "sh_xfer(SH_READ, NULL, SH_LEN); esp_rom_delay_us(2000); }", "sh_xfer(SH_READ, NULL, SH_LEN); }")
m("H", M, "core fault not in /status", "c = (st_web_core_t){.on = true, .faulted = s_core_pub.state == PC_FAULT, .fault = s_core_pub.fault};", "")
m("H", M, "no turn for the idle task between two logged faults", "if (now_ms() - t > 30) hal_wdt_rest();", "")
m("H", M, "watchdog not fed at switch-off", "hal_wdt_rest(); last_write();", "last_write();")
m("H", H, "idle task starved between two erases", "{ hal_wdt_feed(); vTaskDelay(2); }", "{ hal_wdt_feed(); }")
m("H", ST, "no wait after leaving CONFIG_UPDATE at the start", "        h->delay_ms(h->ctx, FRESH_MS);\n    }", "    }")
m("H", ST, "CONFIG_UPDATE left alone at the start", "if (h->cfg_mode && h->cfg_mode(h->ctx)) {", "if (0) {")
m("H", SO, "test image: no safe_off at the task watchdog", "__wrap_esp_task_wdt_impl_timeout_triggered(void *ctx) { safe_off();", "__wrap_esp_task_wdt_impl_timeout_triggered(void *ctx) {", "hang")
m("H", SO, "test image: no safe_off at the interrupt watchdog", "__wrap_panicHandler(void *frame) { safe_off();", "__wrap_panicHandler(void *frame) {", "hangint")
m("H", M, "test image: does not hang", "    if (CONFIG_BMS_HANG_TEST == 2) portENTER_CRITICAL(&mx);\n    for (;;) { }", "", "hang")
m("H", W, "test image: page not marked", "chunk_emit(k, T, sizeof T - 1);", "", "hang")
m("H", H, "LOAD+ offset not subtracted", "v * 10 - s_load_off;", "v * 10;")
m("H", H, "LOAD+ offset with the wrong sign", "v * 10 - s_load_off;", "v * 10 + s_load_off;")
m("H", M, "LOAD+ offset not taken from the calibration", " hal_load_offset(cal_get(&s_cal, CAL_LOAD_OFFSET_MV, NULL));", "")
m("H", CO, "precharge judged against the stack reading", "in->load_mv >= bp - (p->skipped", "in->load_mv >= in->stack_mv - (p->skipped")
m("H", CO, "a cell without a reading goes unnoticed", "if (!in->sample_ok || bp < 0) {", "if (!in->sample_ok) {")
m("H", CO, "E_SHUNT text replaced", "fault(p, E_SHUNT, PC_TXT_SHUNT, now)", 'fault(p, E_SHUNT, "shunt lost", now)')
m("H", "../../core/pc_live.c", "E_SHUNT text missing for a self-test latch", 'x->st_fault == E_SHUNT ? PC_TXT_SHUNT : ', "")
PAIR = {"balancing in every core state": ["balancing runs in a fault", "balancing during precharge and opening"], "BQ fault reaches neither core nor monitor": ["DSG fault not passed to the core", "monitor never told of a BQ alert"],
        "a silent BQ reaches neither core nor link check": ["sample failure hidden", "BQ link check removed"], "self-test latch never reaches the core": ["self-test latch not passed to the core", "self-test latch doesn't open a running core"],
        "unread ALERT ignored altogether": ["alert no longer masks relay and Q901", "relay and Q901 let through on an unread ALERT"], "/selftest at any time": ["self-test while the core is active", "/selftest: outputs not checked again"],
        "neither of the two update blocks": ["close allowed during an update", "website and button not told of an update"], "neither core state nor outputs stop an update": ["update while the core is closed", "update: outputs-off guard off"],
        "neither start hook nor hal_esp drops the outputs": ["no safe_off at the start", "outputs not driven low at init"], "console: neither cap nor backstop": ["console: caps not enforced", "console: backstop timer off"]}
OK["outputs not driven low at init"] = "the start hook (safe_off_start) has already dropped them; with both gone it is caught"
OK["DSG fault not passed to the core"] = "the monitor latches E_BQ from the same reading in the same pass, and the core opens on that latch; without both it is caught"
OK["sample failure hidden"] = "the 100 ms link check and the monitor latch E_SPI in time, and zeros can't pass the close guard; without the link check too it is caught"
OK["balancing runs in a fault"] = "the end of the same line refuses every state but READY and CLOSED, FAULT included; without both it is caught"
OK["balancing during precharge and opening"] = "every output change stops it for a second, longer than the precharge states hold one output; opening over 400 A is refused by the current limit; FAULT is covered by the first word of the line"
OK["self-test latch not passed to the core"] = "the next line does it for a running core, and pc_ctl refuses a close over a latch; without both it is caught"
def edits(k):
    out = {}
    for q in PAIR.get(L[k][2], [L[k][2]]):
        f, a, b = next((x[1], x[3], x[4]) for x in L if x[2] == q); p = os.path.normpath(E + f); s = out.get(p) or open(p).read(); n = s.count(a)
        if q == "console: OTP without the typed number": n = 1 if n == 3 else n
        if n != 1: raise ValueError(f"edit found {n} times")
        out[p] = s.replace(a, b)
    return out
def run(so, t, skip): r = subprocess.run([f"{OUT}/hosttest", "-x", so] + ["~" + x for x in skip], capture_output=True, text=True, timeout=1800); return r.returncode, r.stdout
def one(k):
    who, f, name, a, b, var = L[k]; t0 = time.time(); d = tempfile.mkdtemp(prefix=f"m{k}_", dir=OUT)
    try:
        ed = edits(k)
        for v in var:
            so = build.build(v, d, edits=ed, base=BASE, warn=False, jobs=1); rc, o = run(so, v, KNOWN[v])
            if rc: r = re.search(r"^FAIL (\S+) (\S+): (.*)", o, re.M); return k, "CAUGHT" if r else "ERROR", f"{r[1]}/{r[2]}: {r[3]}" if r else f"{v}: the tests didn't run (code {rc})", time.time() - t0
        return k, "HARMLESS" if name in OK else "SURVIVED", OK.get(name, ""), time.time() - t0
    except ValueError as e: return k, "ERROR", str(e), 0
    except subprocess.CalledProcessError as e: return k, "ERROR", "doesn't compile: " + (e.stderr or "")[-300:], 0
    finally: shutil.rmtree(d)
if __name__ == "__main__":
    av = sys.argv[1:]; OUT = os.path.dirname(os.path.abspath(__file__)) + "/build"; n = 4
    if "--out" in av: i = av.index("--out"); OUT = os.path.abspath(av[i + 1]); del av[i:i + 2]
    if "-j" in av: i = av.index("-j"); n = min(4, int(av[i + 1])); del av[i:i + 2]
    subprocess.run(["make", "-C", os.path.dirname(os.path.abspath(__file__)), "OUT=" + OUT, OUT + "/hosttest"], check=True, stdout=subprocess.DEVNULL)   # an old test program misses the newest scenarios (2026-12-24: 22 false survivors)
    snap = tempfile.mkdtemp(prefix="snap_", dir=OUT)         # one state of the sources for the whole run, whoever edits them meanwhile
    for a in ("fw/core", "fw/esp/main", "fw/selftest", "web/dashboard"): shutil.copytree(os.path.dirname(build.FW) + "/" + a, snap + "/" + a, ignore=shutil.ignore_patterns("build*", "__pycache__", "stub_esp"))
    shutil.copy(build.FW + "/esp/sdkconfig.defaults", snap + "/fw/esp/"); build.FW = snap + "/fw"; build.MAIN = build.FW + "/esp/main"; E = build.MAIN + "/"; BASE = snap + "/base"
    t0 = time.time(); pick = [k for k in range(len(L)) if not av or any(x in L[k][1] + " " + L[k][2] for x in av)]; KNOWN = {}
    for v in sorted({v for k in pick for v in L[k][5]}):
        so = build.build(v, BASE); o = subprocess.run([f"{OUT}/hosttest", f"-j{n}", so], capture_output=True, text=True).stdout; KNOWN[v] = re.findall(rf"^FAIL {v} (\S+):", o, re.M); tail = o.strip().splitlines()[-1]
        if re.search(r"\b0 scenarios", tail): sys.exit(f"{v}: no scenario ran, so nothing could be caught")
        print(f"real code, {tail}" + (f" (findings, can't catch anything here: {', '.join(KNOWN[v])})" if KNOWN[v] else ""), flush=True)
    c = {}
    with cf.ThreadPoolExecutor(n) as ex:
        for k, r, by, s in ex.map(one, pick): c[r] = c.get(r, 0) + 1; print(f"{r:8} {L[k][0]} {L[k][1]:10} {L[k][2]:52} {by[:170]}", flush=True)
    shutil.rmtree(snap); print(f"{len(pick)} edits: " + ", ".join(f"{v} {k.lower()}" for k, v in c.items()) + f"; {time.time() - t0:.0f} s"); sys.exit(1 if c.get("SURVIVED") or c.get("ERROR") else 0)
