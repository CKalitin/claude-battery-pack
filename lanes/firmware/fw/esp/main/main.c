/* Boot: run the self-test, print and log the result, then monitor at 1 Hz with everything commanded off. The default build never commands GV14_EN, the charge relay or precharge; CONFIG_BMS_CORE_BENCH does. Not run on hardware.
   2026-12-02: lid button (10 ms poll, st_button.c) and Wi-Fi/HTTP (web.c). The HTTP task only reads copies and leaves requests (self-test; close, open, clear: core/pc_webctl); everything runs here, after the guards. */
#include "selftest.h"
#include "st_boot_aux.h"
#include "st_log.h"
#include "st_rate.h"
#include "st_button.h"
#include "st_web.h"
#include "st_ota.h"
#include "pc_led.h"
#include "st_cal.h"
bool cal_nvs_load(cal_blob_t *c); void hal_load_offset(int mv);
#include "sdkconfig.h"
_Static_assert(CONFIG_BMS_SHUNT_SIGN == 1 || CONFIG_BMS_SHUNT_SIGN == -1, "BMS_SHUNT_SIGN must be +1 or -1: 0 blinds every current trip (cal review 2 M3)");
static cal_blob_t s_cal;                                                   /* bench calibration (st_cal.h), loaded once at boot */
#include "esp_ota_ops.h"
#include <stdio.h>
#include <string.h>
#include "esp_random.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "freertos/task.h"
st_hal_t hal_esp(void);
st_log_t log_nvs(void);
void hal_spi_counts(uint32_t *t, uint32_t *b);
bool hal_bq_alert(void);
uint32_t hal_bq_alert_count(void);
uint32_t hal_bq_quiet_ms(bool clear);
bool hal_bq_alarm_read(uint16_t *alarm, uint8_t ss[3]);
bool hal_bq_alarm_clear(uint16_t bits);
bool hal_bq_alarm_mask(void); void hal_wdt_start(void); void hal_wdt_feed(void); void hal_wdt_rest(void); void hal_wdt_pause(bool p); bool hal_bq_balance(uint8_t m4); bool hal_bq_balance_read(uint8_t *m4);
static bool bq_latch_clear(void) { uint16_t a = 0; uint8_t ss[3]; if (hal_bq_alarm_read(&a, ss)) hal_bq_alarm_clear(a); return true; }   /* every clear also clears Alarm Status 0x62 (spec guard 2); a lasting fault re-latches at once */
bool hal_button(void);
void web_start(void);
bool hal_led_show(const uint8_t *grb); bool hal_led_sending(void);
bool web_up(void);
bool web_served(void);
bool web_default_password(void);
bool web_control_on(void);

static SemaphoreHandle_t s_mx;                                              /* guards everything below, shared with the httpd task */
static st_report_t s_pub; static st_log_t s_lg; static st_web_info_t s_info, s_mine;   /* s_mine: main task only, copied to s_info under the lock */
static st_cmd_t s_cmd; static uint8_t s_in; static bool s_req;
static bool s_ota_pending;                                                 /* new image not yet verified: no close (OTA review B3) */
static volatile bool s_ota_busy; static bool s_hard, s_job;                /* s_job: the main loop is driving outputs for a self-test or precharge retry (OTA review 2 M1) */
static bool s_close_start;                                                 /* a close was marked and s_core_pub may not show it yet; under s_mx (web-control.md review 2 m3) */
static uint32_t s_jobs;                                                    /* how many jobs have started, and flash erases done (main task only): a change of state for the website's codes, and time nobody watched the button (pc_ctl.c) */
#include "pc_ctl.h"
#include "pc_last.h"
static pc_last_t s_last;                                                   /* what is logged, and the last fault nobody dealt with (core/pc_last); main task only */
static ctl_t s_ctl;                                                        /* main task only */
#if CONFIG_BMS_CORE_BENCH
static wc_t s_wc;                                                          /* website control exchange (spec/web-control.md), under s_mx */
static void web_cancel(void) { wc_cancel(&s_wc); }                         /* call with s_mx held */
#else
static void web_cancel(void) { }
#endif
/* taken before anything is cleared or driven. */
static bool job_claim(void) { xSemaphoreTake(s_mx, portMAX_DELAY); const bool ok = !s_ota_busy; if (ok) { s_job = true; s_jobs++; web_cancel(); } xSemaphoreGive(s_mx); return ok; }   /* never starts while an upload runs; an upload never commits while it runs */
static void job_release(void) { xSemaphoreTake(s_mx, portMAX_DELAY); s_job = false; xSemaphoreGive(s_mx); }                       /* upload running: no close, no self-test (review B1); s_hard: E_X2 or BQ DSG fault, under s_mx */
static uint32_t now_ms(void) { return (uint32_t)(esp_timer_get_time() / 1000); }
static bool s_bq_dsg, s_bq_chg, s_bq_any = true;                                      /* latest Safety Status class. bq_any starts true until the first read (review m2) */
static uint32_t s_alert_read;                                                          /* ALERT count at the last Safety Status read */
/* Safety Status, classed: once a second and on ALERT (app_main), and in the very pass in which the charger relay drops without a command (FW-11: then a BQ charge stop
   and a broken relay are told apart at once, about 1 ms on SPI ⚠️ calculated). A discharge-side fault's alarm is cleared only after the log */
static st_bq_class_t bq_status(uint16_t *al, uint8_t ss[3], bool *read_ok) {
    s_alert_read = hal_bq_alert_count(); *read_ok = hal_bq_alarm_read(al, ss);
    const st_bq_class_t q = *read_ok ? st_bq_class(ss[0], ss[1], ss[2]) : ST_BQ_DSG_FAULT;
    s_bq_dsg = q == ST_BQ_DSG_FAULT; s_bq_chg = q == ST_BQ_CHG_STOP; s_bq_any = !*read_ok || ss[0] || ss[1] || ss[2];
    if (q != ST_BQ_DSG_FAULT) hal_bq_alarm_clear(*al);
    return q;
}
#if CONFIG_BMS_CORE_BENCH
/* Runtime safety core, BENCH ONLY (Kconfig BMS_CORE_BENCH, default off). Not run on hardware yet (2026-12-03). Spec: ../../spec/runtime-safety.md.
   One pc_step every 10 ms from the main task; the self-test monitor (1 Hz) is told what the core commands, so it judges the coil node against it. */
#include "pack_core.h"
#include "pc_temp.h"
#include "pc_live.h"
#include "pc_bal.h"
#include "pc_res.h"
#include "pc_ledger.h"
#include "pc_idle.h"
#include "pc_lock.h"
#include "keep_nvs.h"
#include "pc_hours.h"
void ledger_nvs_load(pc_ledger_t *l); bool ledger_nvs_save(pc_ledger_t *l, uint32_t now_ms);
#include "hist_esp.h"
#include "pc_soc.h"
#ifdef CONFIG_BMS_LOADP_BLEED
#define LOADP_BLEED true
#else
#define LOADP_BLEED false
#endif
#ifdef CONFIG_BMS_K1101_FITTED
#define K1101 true
#else
#define K1101 false
#endif
int hal_ac_mv(void); bool hal_pump_ms(int ms);
static pc_t s_core; static uint8_t s_core_outs; static int64_t s_core_t_cmd;           /* last outputs and when they changed (st_monitor's ms_since_cmd) */
static bool s_pumping;
static pc_soc_t s_soc, s_soc_pub;   /* charge estimate (pc_soc.h). The core reads it only for table 12 and the top step */
static pc_t s_core_pub; static pc_in_t s_core_in_pub; static uint8_t s_core_outs_pub;   /* copies for /api/live, under s_mx */                                               /* latest Safety Status class, from the loop below */
#define AC_PRESENT_MV 12000                                                             /* 12 V at J6-3 = 0.84 V at the pin (ad-dividers.md §1) ⚠️ decay after AC loss not measured */
static pc_idle_t s_idle; static pc_idle_out_t s_idle_o, s_idle_pub; static bool s_idle_fire, s_btn_any; static bool s_web_any;   /* auto-off (core/pc_idle, FW-4) */
static pc_ledger_t s_led; static pc_ledger_blob_t s_led_pub;                         /* energy record (core/pc_ledger), _pub under s_mx */
static pc_res_t s_res, s_res_pub;                                                  /* per-group resistance (core/pc_res), _pub under s_mx */
static st_code_t s_last_pub;                                                        /* the last fault nobody dealt with (s_last.code), display only; under s_mx */
static void last_write(void) {                                                       /* every output is off. A slow write counts as activity, like the energy record's */
    if (!s_last.done || xSemaphoreTake(s_mx, 0) != pdTRUE) return;
    const uint32_t t = now_ms(); pc_last_write(&s_last, &s_lg, t / 1000); xSemaphoreGive(s_mx); if (now_ms() - t > 30) s_jobs++;
}
static pc_lock_t s_lock, s_lock_pub; static __NOINIT_ATTR pc_lock_rtc_t s_feeding;    /* the GV14 opened against charge current (core/pc_lock): main task only, _pub under s_mx. s_feeding outlives a reset that keeps the power on ⚠️ bench */
static bool lock_save(const pc_lock_blob_t *b) { const uint32_t t = now_ms(); const bool ok = keep_save("lock", b, sizeof *b); if (now_ms() - t > 30) s_jobs++; return ok; }   /* a slow write counts as activity */
static void lock_write(bool off) {                                                   /* outputs off: it has held in RAM since the opening. off: switching off now, so also in the first 400 ms, and without the minute between two tries */
    if (s_lock.wait && !off) return;
    if (s_lock.ev) { s_lock.ev = false; xSemaphoreTake(s_mx, portMAX_DELAY); st_log_add(&s_lg, now_ms() / 1000, E_GV_CHG, s_lock.b.v); xSemaphoreGive(s_mx); hal_wdt_rest(); printf("contactor opened while charging, or was measured: %ld %ld %ld 0x%lx\n", (long)s_lock.b.v[0], (long)s_lock.b.v[1], (long)s_lock.b.v[2], (unsigned long)s_lock.b.v[3]); }
    if (off ? s_lock.dirty : pc_lock_due(&s_lock, now_ms())) {
        pc_lock_saved(&s_lock, lock_save(pc_lock_seal(&s_lock.b)), now_ms());
        if (!s_lock.dirty && s_lock.b.on == PC_LOCK_NO && (s_lock.b.v[3] & PC_LOCK_OK)) printf("contactor: charger relay shown open, stored: it may close again\n");   /* bench check 35 (b) waits for this line */
    }
}
static int s_step = PC_STEP_MIN_A;                                                   /* first use (round 6 C): only here, so every start is back at 40 A */
static void step_log(int to, int from, int restart) { const int32_t v[4] = {to, from, restart, 0}; xSemaphoreTake(s_mx, portMAX_DELAY); st_log_add(&s_lg, now_ms() / 1000, E_STEP, v); xSemaphoreGive(s_mx); hal_wdt_rest(); printf("current step %d A, was %d A%s\n", to, from, restart ? " (restarted)" : ""); }   /* outputs off */
static void step_boot(void) {                                                        /* the log knows the step before this start: note that it is back to 40 A */
    static log_entry_t e[LOG_N]; int i = s_lg.ready ? st_log_list(&s_lg, e) - 1 : -1; while (i >= 0 && e[i].code != E_STEP) i--;
    if (i >= 0 && e[i].v[0] != PC_STEP_MIN_A) step_log(PC_STEP_MIN_A, (int)e[i].v[0], 1);
}
static int soc_pct(void) { const int p = pc_soc_pct10(&s_soc); return p < 0 ? -1 : p / 10; }
static __NOINIT_ATTR pc_hours_rtc_t s_hours; static bool s_hours_off; static uint32_t s_hours_t;   /* 8 h charge time (core/pc_hours). _off: NVS doesn't say "in use" (a switch-off, or the write failed) */
static void hours_save(uint32_t ms) { const pc_hours_blob_t b = pc_hours_blob(ms); const uint32_t t = now_ms(); s_hours_off = !keep_save("hours", &b, sizeof b) || ms != PC_HOURS_IN_USE; s_hours_t = now_ms(); if (s_hours_t - t > 30) s_jobs++; }   /* outputs off */
static bool hours_boot(void) { pc_hours_blob_t b; const keep_t k = keep_load("hours", &b, sizeof b); s_core.chg_ms = pc_hours_load(k == KEEP_OK ? &b : NULL, k == KEEP_NEVER, &s_hours); const bool lost = pc_hours_lost(k == KEEP_OK ? &b : NULL, k == KEEP_NEVER, &s_hours); hours_save(PC_HOURS_IN_USE); return lost; }
static uint8_t s_bal_seen, s_bal_pub;                                             /* cells the BQ reports balancing (bit i = cell i+1); _pub under s_mx */
/* B31 (close although the precharge circuit was not tested) reads the live button level in st_close_allowed. A close gets no button override
   (Chris, FW-2, D3), and a lid button held down during a website close must not become one: the gate sees no button here. */
/* bring-up step 21b, bench check 16a: LOAD+ as the open-fuse gate judged it after each pulse. Noted in the tick, printed by the loop once the precharge is over: the console must never hold up a tick then */
static struct { pc_state_t was; int v[PC_GATE_MAX_PULSES], n, bp; bool skip; } s_gate;
static void gate_note(int load_mv, int bp) {
    const pc_state_t st = s_core.state;
    if (s_gate.was == PC_READY && (st == PC_PRE_GATE || st == PC_PRECHARGE)) { s_gate.n = 0; s_gate.skip = st == PC_PRECHARGE; if (s_gate.skip) { s_gate.v[0] = load_mv; s_gate.bp = bp; } }
    if (s_gate.was == PC_PRE_WAIT && st != PC_PRE_WAIT && s_gate.n < PC_GATE_MAX_PULSES) { s_gate.v[s_gate.n++] = load_mv; s_gate.bp = bp; }
    s_gate.was = st;
}
static void gate_print(void) {
    if ((!s_gate.n && !s_gate.skip) || (s_gate.was != PC_READY && s_gate.was != PC_CLOSED && s_gate.was != PC_FAULT)) return;
    char b[16 * PC_GATE_MAX_PULSES]; int k = 0; b[0] = 0; for (int i = 0; i < s_gate.n; i++) k += snprintf(b + k, sizeof b - (size_t)k, " %d", s_gate.v[i]);
    if (s_gate.skip) printf("open-fuse gate skipped, LOAD+ %d mV (B+ %d mV)\n", s_gate.v[0], s_gate.bp); else printf("open-fuse gate: LOAD+ after each pulse%s mV (B+ %d mV)\n", b, s_gate.bp);
    s_gate.n = 0; s_gate.skip = false;
}
/* bench check 35 (c): the charger relay commanded off with the GV14 closed. ms until its node reads released, and until the shunt shows 2 A or less. In 10 ms passes; display only, printed by the loop */
static struct { bool run, say, full; uint32_t t; int ma, node, amps; } s_rel;   /* full: watched to its end, not cut short by an opening or the relay coming back */
static void rel_note(const pc_in_t *x, uint8_t was, uint8_t now) {   /* x: read before this pass's outputs were written */
    if (s_rel.run) {
        const int dt = (int)(x->now_ms - s_rel.t);
        if (s_rel.node < 0 && !x->rly_driven) s_rel.node = dt;
        if (s_rel.amps < 0 && x->shunt_ok && -x->current_ma <= PC_EXT_MA) s_rel.amps = dt;
        if (!(was & OUT_GV14_EN) || (was & OUT_CHG_RLY_EN) || dt >= 1000 || (s_rel.node >= 0 && s_rel.amps >= 0)) { s_rel.run = false; s_rel.say = true; s_rel.full = dt >= 1000 || (s_rel.node >= 0 && s_rel.amps >= 0); }
    }
    if ((was & OUT_CHG_RLY_EN) && !(now & OUT_CHG_RLY_EN) && (now & OUT_GV14_EN) && x->shunt_ok && s_core.state == PC_CLOSED) { s_rel.run = true; s_rel.say = false; s_rel.t = x->now_ms; s_rel.ma = -x->current_ma; s_rel.node = s_rel.amps = -1; }
}
/* the last result that counts, for the web page (the console can't be reached in the closed pack): kept until the next one, stored with the outputs off. Display only */
static struct { pc_rly_off_t r; bool have, now, dirty, tried; uint32_t t; } s_roff;   /* written by the main task under s_mx */
static void roff_boot(void) { pc_rly_off_t b; const keep_t k = keep_load("rlyoff", &b, sizeof b); if (k == KEEP_OK && b.ma > PC_EXT_MA && b.ma < 1000000 && b.node >= -1 && b.node < 2000 && b.amps >= -1 && b.amps < 2000) { s_roff.r = b; s_roff.have = true; } }
static void roff_save(bool off) {                                    /* outputs off. One try at rest, one more at the switch-off */
    if (!s_roff.dirty || (s_roff.tried && !off)) return;
    const uint32_t t = now_ms(); s_roff.tried = true; if (keep_save("rlyoff", &s_roff.r, sizeof s_roff.r)) s_roff.dirty = false;
    if (now_ms() - t > 30) s_jobs++;
}
static void rel_print(void) { if (!s_rel.say) return; s_rel.say = false;
    if (s_rel.full && s_rel.ma > PC_EXT_MA) { xSemaphoreTake(s_mx, portMAX_DELAY); s_roff.r = (pc_rly_off_t){s_rel.ma, s_rel.node, s_rel.amps}; s_roff.t = s_rel.t; s_roff.have = s_roff.now = s_roff.dirty = true; s_roff.tried = false; xSemaphoreGive(s_mx); }
    printf("charger relay off at %d mA of charge current, contactor closed: node released after %d ms, 2 A or less after %d ms (-1: not seen)%s\n", s_rel.ma, s_rel.node, s_rel.amps, s_rel.ma <= PC_EXT_MA ? ". The current was under 2 A before, so the second number says nothing" : ""); }
static bool core_active(void) { return s_core.state != PC_READY && s_core.state != PC_FAULT; }
static void core_tick(const st_hal_t *h, st_report_t *r, bool close, bool off) {   /* close: already through ctl_close_allowed (core/pc_ctl.c) */
    st_sample_t sm; memset(&sm, 0, sizeof sm); const bool ok = h->sample(h->ctx, &sm); int ma = 0; bool oc = false; const bool sh = h->shunt(h->ctx, &ma, &oc);
    const uint8_t in = h->inputs(h->ctx); const int ac = hal_ac_mv();
    pc_in_t x = {.now_ms = now_ms(), .locked = s_lock.b.on == PC_LOCK_ON, .unsure = s_lock.b.on == PC_LOCK_CHECK, .sample_ok = ok, .stack_mv = sm.pack_mv, .load_mv = sm.load_mv, .shunt_ok = sh, .current_ma = cal_shunt_ma(&s_cal, ma) * CONFIG_BMS_SHUNT_SIGN,   /* cal: offset, gain, sign (× the Kconfig sign) */
                 .x2_low = !(in & IN_SNS_GV14), .bq_dsg_fault = s_bq_dsg, .bq_any = s_bq_any, .bq_chg_stop = s_bq_chg, .soc_pct = soc_pct(), .step_a = s_step,
                 .selftest_ok = !r->latched, .close_press = close, .off_press = off, .ac_sense = ac >= AC_PRESENT_MV,
                 .rly_driven = !(in & IN_SNS_RLY), .k1101_fitted = K1101, .loadp_bleed = LOADP_BLEED};
    for (int i = 0; i < 4; i++) x.cell_mv[i] = sm.cell_mv[i];
    for (int i = 0; i < 3; i++) x.cell_dc[i] = sm.ntc_mv[i] < 0 ? PC_T_BAD : pc_dc_from_bq_dk(sm.ntc_mv[i] + 2231);   /* hal stores BQ 0.1 K as dk - 2231 (ntc_mv_of_bq) */
    const int rail = cal_get(&s_cal, CAL_RAIL_3V3_MV, NULL);                        /* measured 3V3 (cal), 3300 until measured */
    for (int i = 3; i < 5; i++) x.cell_dc[i] = sm.ntc_mv[i] < 0 ? PC_T_BAD : pc_dc_from_esp_mv_rail(sm.ntc_mv[i], rail);
    x.board_dc = sm.ntc_mv[5] < 0 ? PC_T_BAD : pc_dc_from_esp_mv_rail(sm.ntc_mv[5], rail);   /* ntc_off (TH1301 to box air) is NOT applied here: it would shift the board's own 70 °C protection; display only */
    if (r->latched && core_active()) x.selftest_ok = false;                             /* any self-test latch opens the core too (E_BOOT) */
    if (s_core.chg_on && !x.rly_driven && !s_bq_chg) {
        uint16_t al = 0; uint8_t ss[3] = {0}; bool read; bq_status(&al, ss, &read);
        x.bq_dsg_fault = s_bq_dsg; x.bq_any = s_bq_any; x.bq_chg_stop = s_bq_chg;   /* no cause at all: our own interrupt dropped the relay on an empty ALERT. pc_apply below switches it on again; if it stays off, E_RLY 50 ms after the drop */
    }
    const bool alert = hal_bq_alert() || hal_bq_alert_count() != s_alert_read;            /* wiring review M3: an ALERT not yet classified */
    if (alert) x.bq_any = true;                                                         /* blocks a close or a charge start */
    pc_out_t o = pc_step(&s_core, &x);
    if (alert) o.outs &= (uint8_t)~(OUT_Q901 | OUT_CHG_RLY_EN);                          /* don't undo the ISR's drop before the loop reads why */
    pc_apply(h, o);
    const bool pre = s_core.state == PC_PRE_GATE || s_core.state == PC_PRE_WAIT || s_core.state == PC_PRECHARGE || s_core.state == PC_CLOSING;
    if (s_pumping && !pre) h->set(h->ctx, OUT_PUMP_RUN, false);                         /* review m3: the running burst (up to 45 ms) stops when precharge ends */
    s_pumping = pre;
    gate_note(x.load_mv, st_bplus_mv(x.cell_mv));
    if (o.pump_kick) { if (o.pump_ms) hal_pump_ms(o.pump_ms); else h->set(h->ctx, OUT_PUMP_RUN, true); }
    const uint8_t own = o.outs & (OUT_GV14_EN | OUT_Q901 | OUT_CHG_RLY_EN); const bool changed = own != s_core_outs;
    {   const pc_lock_in_t li = {.now_ms = x.now_ms, .was_on = s_core_outs & OUT_GV14_EN, .on = own & OUT_GV14_EN, .rly_on = s_core_outs & OUT_CHG_RLY_EN, .pre = s_core.state == PC_PRECHARGE, .ac_mv = ac, .driven = x.rly_driven, .shunt_ok = sh, .ma = x.current_ma, .sample_ok = ok, .load_mv = x.load_mv, .bplus_mv = st_bref_mv(x.cell_mv, x.stack_mv),
                                 .by = s_core.state == PC_FAULT ? (int)(s_core.fault == E_BOOT && r->latched ? r->fault : s_core.fault) : s_core.by == PC_BY_UV ? PC_LOCK_BY_UV : s_core.by == PC_BY_OC ? PC_LOCK_BY_OC : PC_LOCK_BY_ORDER};
        pc_lock_step(&s_lock, &li, &s_feeding); }
    pc_hours_note(&s_hours, s_core.chg_ms);
    rel_note(&x, s_core_outs, own);
    if (changed) { s_core_outs = own; s_core_t_cmd = esp_timer_get_time(); }
    {   /* balancing (spec/balancing.md, core/pc_bal): decided once a second; any output change stops it at once and holds it off for that second */
        static uint8_t want; static uint32_t next_ms;                              /* want = the mask last written successfully */
        if (changed) { if (hal_bq_balance(0)) want = 0; next_ms = x.now_ms + 1000; }   /* on a failed 0, want stays set, so next second writes 0 again (review M1) */
        else if ((int32_t)(x.now_ms - next_ms) >= 0) {
            next_ms = x.now_ms + 1000;
            uint8_t seen = 0; s_bal_seen = hal_bq_balance_read(&seen) ? seen : PC_BAL_UNKNOWN;   /* read first: last second's write has had its up-to-1 s to act (review M2) */
            const pc_bal_in_t b = {.ok = ok, .cell_mv = x.cell_mv, .cell_dc = x.cell_dc, .n_dc = 5, .board_dc = x.board_dc, .current_ma = x.current_ma,
                                   .fault = s_core.state == PC_FAULT || !sh || alert || x.bq_any || r->latched || (s_core.state != PC_READY && s_core.state != PC_CLOSED)};   /* not during precharge, closing or opening */
            const uint8_t m = pc_bal_pick(&b, want);
            if ((m || want || (s_bal_seen && s_bal_seen != PC_BAL_UNKNOWN)) && hal_bq_balance(m)) want = m;   /* re-sent every second while on (restarts the BQ's 20 s timer); 0 until it takes */
        }
    }
    {   const bool web = __atomic_exchange_n(&s_web_any, false, __ATOMIC_RELAXED);   /* set by the httpd task (bms_live) */
        const pc_idle_in_t ii = {.now_ms = x.now_ms, .closed = s_core.state == PC_CLOSED, .hold = pc_weld_wait(&s_core, &x) || s_core.weld_on || (s_core.state == PC_FAULT && (s_core.fault == E_WELD || s_core.fault == E_X2)) || s_job,   /* review 3 M1: other faults may sleep (a forgotten pack must not run down to the BQ cutoff) */
                                   .ac = x.ac_sense, .activity = s_btn_any, .web = web, .shunt_ok = sh, .current_ma = x.current_ma};
        const pc_idle_out_t io = pc_idle_step(&s_idle, &ii); if (io.ask) s_idle_fire = true; if (!io.off) s_idle_fire = false; s_idle_o = io; s_btn_any = false; }   /* ask: once when due, again every 60 s; a stale request is dropped once used again (review 1 M2, M3) */
    pc_last_tick(&s_last, x.now_ms, s_core.state == PC_CLOSED);
    pc_ledger_step(&s_led, x.now_ms, ok && sh, x.stack_mv, x.current_ma);
    const bool rest = s_core.state == PC_READY && !own && !s_ctl.busy && s_ctl.up && !hal_led_sending();      /* only now may flash be written, it stalls both cores: outputs off, button up and at rest, no LED frame on its way (2 ticks of 100 while the display is on) */
    const bool saved = rest && pc_ledger_due(&s_led, x.now_ms);
    if (saved) { const uint32_t t = now_ms(); ledger_nvs_save(&s_led, x.now_ms); if (now_ms() - t > 30) s_jobs++; }   /* NVS erased a sector (up to 500 ms): counts as activity, a touch in it was not seen */
    if (x.now_ms / 1000 != s_res.t / 1000 || !s_res.have) pc_res_step(&s_res, x.now_ms, ok && sh, x.current_ma, x.cell_mv);   /* one pair per second, as the BQ scan */
    { int mn = x.cell_mv[0]; for (int i = 1; i < 4; i++) if (x.cell_mv[i] < mn) mn = x.cell_mv[i];
      pc_soc_step(&s_soc, x.now_ms, x.shunt_ok, x.current_ma, s_core.full_stops, x.sample_ok, mn); }
    {   pc_sample_t hs = {.ms = x.now_ms, .i_ok = sh, .c_ok = ok, .ma = x.current_ma, .soc10 = pc_soc_pct10(&s_soc)};   /* history (spec/history.md): never waits */
        for (int i = 0; i < 4; i++) hs.cell_mv[i] = x.cell_mv[i];
        for (int i = 0; i < 5; i++) hs.cell_dc[i] = x.cell_dc[i];
        hist_esp_tick(&hs); if (rest && !saved && !s_ota_busy) { if (s_last.done) last_write(); else if (hist_esp_write()) s_jobs++; } }   /* never with the energy record. An erase counts as activity too */
    if (xSemaphoreTake(s_mx, 0) == pdTRUE) { s_core_pub = s_core; s_close_start = false; s_soc_pub = s_soc; s_core_in_pub = x; s_core_outs_pub = own; s_bal_pub = s_bal_seen; s_res_pub = s_res; s_led_pub = s_led.b; s_last_pub = s_last.code; s_idle_pub = s_idle_o; s_lock_pub = s_lock; xSemaphoreGive(s_mx); }   /* display only: never wait on /log or an NVS write (review m6) */
}
/* website control (spec/web-control.md). Main task: ctl_tick and ctl_clears (core/pc_ctl.c). HTTP task: bms_ctl_* below, only through s_wc under s_mx. */
static struct { const char *what, *src; uint32_t t_ms; } s_note[4]; static int s_note_n;   /* accepted closes and opens, printed by the 1 Hz part: a print can stall 50 ms, too long for precharge */
static void note(const char *what, const char *src) { if (s_note_n < 4) { s_note[s_note_n].what = what; s_note[s_note_n].src = src; s_note[s_note_n++].t_ms = now_ms(); } }
static void ctl_core(void *c, bool close, bool off, bool web) { ctl_t *t = c; if (web) { s_btn_any = true; s_idle_fire = false; } if (close && s_hours_off && !core_active()) hours_save(PC_HOURS_IN_USE);   /* never closed with a clean switch-off still in flash: a power loss would go unseen */ core_tick(t->h, t->r, close, off); }   /* a website command counts as use, like a press */
static void web_live_flags(void) { s_wc.v.ota_busy |= s_ota_busy; s_wc.v.job |= s_job || s_req; }   /* s_mx held: newer than the last tick's view */
int bms_ctl_arm(const char *cmd, const char *seen, uint32_t a, uint32_t b, char code[17], const char **why) {   /* 0 = armed */
    const uint64_t rnd = (uint64_t)esp_random() << 32 | esp_random();               /* true random while Wi-Fi is on */
    xSemaphoreTake(s_mx, portMAX_DELAY); web_live_flags(); const wc_ref_t r = wc_arm_v(&s_wc, wc_cmd_parse(cmd), seen, a, b, rnd, now_ms()); xSemaphoreGive(s_mx);
    *why = wc_ref_name(r); if (r == WC_OK) wc_code_str(rnd, code);
    return r != WC_OK;
}
int bms_ctl_confirm(const char *cmd, const char *code, const char **why) {           /* 0 = done, 1 = refused, 2 = taken but the result is not known */
    uint64_t c = 0; if (!wc_code_parse(code, &c)) { *why = wc_ref_name(WC_R_BAD); return 1; }
    xSemaphoreTake(s_mx, portMAX_DELAY); web_live_flags(); const wc_ref_t r = wc_confirm(&s_wc, wc_cmd_parse(cmd), c, now_ms()); xSemaphoreGive(s_mx);
    if (r != WC_OK) { *why = wc_ref_name(r); return 1; }
    for (;;) {                                                                       /* one httpd task: no other request is handled meanwhile */
        vTaskDelay(pdMS_TO_TICKS(10) ? pdMS_TO_TICKS(10) : 1);
        xSemaphoreTake(s_mx, portMAX_DELAY); const wc_res_t q = wc_poll(&s_wc, now_ms(), why); xSemaphoreGive(s_mx);
        if (q != WC_WAIT) return q == WC_ACCEPTED ? 0 : q == WC_REFUSED ? 1 : 2;
    }
}
size_t bms_live(char *o, size_t n) {                                                   /* httpd task: GET /api/live (web/api.md) */
    static pc_t p; static pc_in_t in; pc_live_extra_t x = {0}; static st_report_t r; static pc_soc_t soc;
    __atomic_store_n(&s_web_any, true, __ATOMIC_RELAXED);                                                  /* the dashboard is open: counts as use while the contactor is open (pc_idle) */
    xSemaphoreTake(s_mx, portMAX_DELAY); soc = s_soc_pub; x.soc = &soc; p = s_core_pub; in = s_core_in_pub; x.outs = s_core_outs_pub; r = s_pub; x.cal_rejected = s_info.cal_rejected; x.bal_mask = s_bal_pub; static pc_res_t res; res = s_res_pub; x.res = &res; static pc_ledger_blob_t lb; lb = s_led_pub; x.ledger = &lb; static pc_lock_t lk; lk = s_lock_pub; x.lock = &lk; static pc_rly_off_t ro; ro = s_roff.r; x.rly_off = s_roff.have ? &ro : NULL; x.rly_off_ago_s = s_roff.now ? (long)((now_ms() - s_roff.t) / 1000) : -1; const st_code_t last = s_last_pub; x.idle_left_s = s_idle_pub.off || !s_idle_pub.left_s ? -1 : (long)s_idle_pub.left_s; x.idle_warn = s_idle_pub.warn; x.ntc_spread_dc = r.ntc_spread_dc;
    web_live_flags(); x.ctl = web_control_on(); const wc_ref_t wcl = wc_check(&s_wc.v, WC_CLOSE), wclr = wc_check(&s_wc.v, WC_CLEAR); x.can_open = wc_check(&s_wc.v, WC_OPEN) == WC_OK; x.can_step = wc_check(&s_wc.v, WC_STEP) == WC_OK; x.can_again = wc_check(&s_wc.v, WC_AGAIN) == WC_OK; x.can_unlock = wc_check(&s_wc.v, WC_UNLOCK) == WC_OK; xSemaphoreGive(s_mx);
    x.can_close = wcl == WC_OK; x.can_clear = wclr == WC_OK; x.ctl_why = x.can_close || x.can_open || x.can_clear ? NULL : wc_ref_name(wclr == WC_R_NO_FAULT ? wcl : wclr);
    x.st_latched = r.latched; x.st_fault = r.fault; x.last_fault = last; bool untested = false;           /* "pass" only when every check passed (review m7); else fail or incomplete */
    for (int i = 0; i < ST_COUNT; i++) { if (r.r[i] == ST_FAIL && !x.st_first) x.st_first = st_name((st_id_t)i); if (r.r[i] == ST_NOT_TESTED) untested = true; }
    x.st_pass = !r.latched && !x.st_first && !untested;
    x.air_off_dc = cal_get(&s_cal, CAL_BOARD_NTC_OFFSET_DC, &x.air_cal); x.cal_mask = s_cal.set_mask;   /* s_cal is written only at boot, before web_start */
    return pc_live_json(&p, &in, &x, o, n);
}
#else
int bms_ctl_arm(const char *cmd, const char *seen, uint32_t a, uint32_t b, char code[17], const char **why) { *why = "this build cannot drive the contactor"; return 1; }
int bms_ctl_confirm(const char *cmd, const char *code, const char **why) { *why = "this build cannot drive the contactor"; return 1; }
size_t bms_live(char *o, size_t n) { return (size_t)snprintf(o, n, "{\"error\":\"core off: build with CONFIG_BMS_CORE_BENCH\"}"); }
#endif

static bool io_lock(void *c, bool wait) { return xSemaphoreTake(s_mx, wait ? portMAX_DELAY : 0) == pdTRUE; }
static void io_unlock(void *c) { xSemaphoreGive(s_mx); }
static bool io_close_begin(void *c) { if (s_ota_busy) return false; s_close_start = true; return true; }   /* s_mx held by ctl_tick */
static bool io_claim(void *c) { return job_claim(); }
static void io_release(void *c) { job_release(); }
static void io_alarm(void *c) { bq_latch_clear(); }
#if CONFIG_BMS_CORE_BENCH
static bool io_act(void *c, wc_cmd_t q, uint32_t a, uint32_t b, const char **why) {   /* checked by ctl_clears just before: outputs off, but for "again" */
    if (q == WC_STEP) { const int was = s_step; s_step = (int)(b / 1000); step_log(s_step, was, 0); *why = "current step changed. Every start of the pack goes back to 40 A"; return true; }
    if (q == WC_AGAIN) { s_core.chg_ms = 0; pc_hours_note(&s_hours, 0); *why = "charging may go on, for up to 8 h"; return true; }
    return q == WC_UNLOCK && pc_lock_clear(&s_lock, a, b, lock_save, why);
}
#endif
static void io_say(void *c, const char *src, bool ok, const char *why) { printf("%s: clear%s: %s\n", src, ok ? "" : " refused", why); }
static const ctl_io_t CTL_IO = {.ctx = &s_ctl, .lock = io_lock, .unlock = io_unlock, .close_begin = io_close_begin, .claim = io_claim, .release = io_release, .alarm_clear = io_alarm, .say = io_say,
#if CONFIG_BMS_CORE_BENCH
                                .core = ctl_core, .act = io_act,
#endif
};
static ctl_in_t ctl_in(st_btn_ev_t e, bool down, bool held, bool idle_off, bool off_pending) {
    ctl_in_t i = {.now_ms = now_ms(), .ev = e, .btn_down = down || held, .held = held, .idle_off = idle_off, .off_pending = off_pending, .ota_unverified = s_ota_pending, .ota_busy = s_ota_busy, .job = s_job, .jobs = s_jobs};
#if CONFIG_BMS_CORE_BENCH
    i.step_a = s_step; i.again = s_core.chg_ms >= PC_CHG_MAX_MS; i.soc_pct = soc_pct(); i.t_min_dc = s_core_in_pub.sample_ok ? s_core_in_pub.cell_dc[0] : PC_T_BAD; for (int k = 1; k < 5; k++) if (s_core_in_pub.cell_dc[k] < i.t_min_dc) i.t_min_dc = s_core_in_pub.cell_dc[k];
    i.locked = s_lock.b.on == PC_LOCK_ON; i.measure = pc_lock_measure(&s_lock); i.sample_ok = s_core_in_pub.sample_ok; for (int k = 0; k < 4; k++) i.cell_mv[k] = s_core_in_pub.cell_mv[k];   /* written by this task only */
#endif
    return i;
}

size_t bms_status(char *o, size_t n) {
    xSemaphoreTake(s_mx, portMAX_DELAY); st_web_core_t c = {0};
#if CONFIG_BMS_CORE_BENCH
    c = (st_web_core_t){.on = true, .faulted = s_core_pub.state == PC_FAULT, .fault = s_core_pub.fault};   /* a pack whose core stands in FAULT must not read "pass" */
#endif
    const size_t k = st_status_core_json(&s_pub, &s_info, &c, o, n); xSemaphoreGive(s_mx); return k;
}
size_t bms_log(char *o, size_t n) { static log_entry_t e[LOG_N]; xSemaphoreTake(s_mx, portMAX_DELAY); int c = s_lg.ready ? st_log_list(&s_lg, e) : 0; size_t k = st_log_json(e, c, o, n); xSemaphoreGive(s_mx); return k; }
/* /api/ota (spec/ota.md). begin: guard, then mark busy (blocks close and self-test). commit: the same guard again, just before the
   boot partition is switched and the chip restarts (review B1). end: clear busy after a failed or aborted upload. */
int bms_ota(int step, bool authed, uint32_t len, const char **why) {
    if (step == 2) { s_ota_busy = false; *why = "ok"; return 0; }
    xSemaphoreTake(s_mx, portMAX_DELAY);
    ota_ctx_t c = {.authed = authed, .core_ready = true, .close_starting = s_close_start, .outputs_off = st_selftest_allowed(s_in, s_cmd) == ST_REQ_OK, .hard_fault = s_hard,
                   .chg_relay_on = s_cmd.chg_rly, .job_running = s_req || s_job || (step == 0 && s_ota_busy) || s_ota_pending, .min_cell_mv = s_pub.min_cell_mv, .image_bytes = len};
#if CONFIG_BMS_CORE_BENCH
    c.core_ready = s_core_pub.state == PC_READY || s_core_pub.state == PC_FAULT;
#endif
    const ota_refuse_t r = ota_guard(&c); if (r == OTA_OK && step == 0) { s_ota_busy = true; web_cancel(); }
    xSemaphoreGive(s_mx); *why = ota_refuse_name(r); return r;
}
int bms_request_selftest(const char **why) {                                /* a first check here gives the client its answer; main re-checks before running (the state can change in between) */
    xSemaphoreTake(s_mx, portMAX_DELAY); st_req_t q = st_selftest_allowed(s_in, s_cmd); if (q == ST_REQ_OK) { s_req = true; web_cancel(); } xSemaphoreGive(s_mx); *why = st_req_name(q); return q != ST_REQ_OK;
}

static void log_fault(st_code_t c, const int32_t v[4]) {
    const uint32_t t = now_ms();                                                /* up to 3 in one pass, each up to 500 ms if NVS erases; the watchdog has 1 s. Every output is already off */
    xSemaphoreTake(s_mx, portMAX_DELAY); st_log_add(&s_lg, (uint32_t)(esp_timer_get_time() / 1000000), (uint16_t)c, v);
    xSemaphoreGive(s_mx); pc_last_fault(&s_last, c); if (now_ms() - t > 30) hal_wdt_rest();   /* NVS erased a sector: feed, and give the idle task (also watched) its turn, before the next one */
}
/* The BQ's own host watchdog (HWDF, only on a board with bq76952.md 7.4): after a start it may still hold both outputs open. Every read here feeds it. Wait until the bit is gone, at most 3 s
   (pcb's number ⚠️: the TRM gives no time), then clear the latches: bit 15 of Alarm Status stays set until the host clears it. Still set: the main loop latches E_BQ */
#define HWDF 0x02u
static void bq_start(void) {
    uint16_t al = 0; uint8_t ss[3] = {0}; bool ok, was = false; hal_bq_alarm_mask(); const uint32_t t = now_ms();
    while (ok = hal_bq_alarm_read(&al, ss), (ok ? (ss[2] & HWDF) != 0 : was) && now_ms() - t < 3000) { was = true; vTaskDelay(1); }
    if (ok) hal_bq_alarm_clear(al);
    if (was) printf("BQ host watchdog had opened the outputs (no word from this chip for 2 s): %s after %lu ms, ALERT %s\n", ok && !(ss[2] & HWDF) ? "gone" : "NOT GONE", (unsigned long)(now_ms() - t), hal_bq_alert() ? "low" : "high");
}
static void boot_test(const st_hal_t *h, st_report_t *r) {   /* everything off first (inside st_boot), then the full test; latched result logged */
    static char buf[2048];
    st_boot(h, r); st_summary(r, buf, sizeof buf); printf("%s\n", buf); st_json(r, buf, sizeof buf); printf("%s\nclose allowed: %d\n", buf, st_close_allowed(h, r));   /* spec 6: one summary line, then the JSON */
    if (st_needs_bq_shutdown(r->fault)) h->reg2(h->ctx, false);                 /* E_X2: before the log, st_x2_step does the rest */
    if (pc_last_st(&s_last, r, E_NONE) != E_NONE) { const int32_t v[4] = {r->value[ST_G3], r->value[ST_P3], r->value[ST_B2], r->value[ST_B1a]}; log_fault(r->fault, v); }
    s_mine.runs++;
}

#if CONFIG_BMS_BRINGUP
void bringup_main(void);
#endif
static uint8_t s_fr[LED_N * 3]; static bool s_fr_due;                                 /* front display: the frame to send next (main task only) */
static st_shut_t s_shut;                                                               /* RST_SHUT: every edge goes through st_shut_edge (switching off) or st_x2_step (E_X2) */
static bool shut_edge(st_hal_t *h, bool want, bool bq_ok) { return st_shut_edge(&s_shut, want, bq_ok, !(h->inputs(h->ctx) & IN_SNS_GV14), hal_button(), now_ms()); }
#if CONFIG_BMS_HANG_TEST
/* TEST IMAGE only (esp/mkbuild.sh hang, hangint, hangpre; spec/runtime-safety.md §11): this task stops for good, the watchdogs must do the rest */
static void hang_test(void) {
    static portMUX_TYPE mx = portMUX_INITIALIZER_UNLOCKED; static uint32_t t; const bool pre = CONFIG_BMS_HANG_TEST == 3;
    if (s_core.state != (pre ? PC_PRECHARGE : PC_CLOSED)) { t = now_ms(); return; }
    if (now_ms() - t < (pre ? 50u : 2000u)) return;
    if (CONFIG_BMS_HANG_TEST == 2) portENTER_CRITICAL(&mx);
    for (;;) { }
}
#endif
void app_main(void) {
#if CONFIG_BMS_BRINGUP
    bringup_main();                                                            /* bring-up console build: never returns, no Wi-Fi, no core (fw/spec/bringup-fw.md) */
#endif
    vTaskPrioritySet(NULL, 6);                                                 /* R3: above the web server (5), whose work would otherwise hold up the 10 ms tick. Every pass of the loop below blocks at least once (vTaskDelay), so the lower tasks still run */
    static st_report_t r; static char buf[2048]; static st_rate_t rate; st_hal_t h = hal_esp(); s_mx = xSemaphoreCreateMutex(); s_lg = log_nvs(); s_mine.cal_rejected = !cal_nvs_load(&s_cal); hal_load_offset(cal_get(&s_cal, CAL_LOAD_OFFSET_MV, NULL)); s_mine.cal_mask = s_cal.set_mask;
#if CONFIG_BMS_HANG_TEST
    printf("TEST IMAGE, NOT FOR USE: hangs by itself (test %d)\n", CONFIG_BMS_HANG_TEST);
#endif
    printf("settings: contactor core %s, K1101 %s, LOAD+ bleed %s, shunt sign %+d, Wi-Fi password %s, website password %s\n",   /* bring-up step 21a. Never the passwords themselves */
#if CONFIG_BMS_CORE_BENCH
           "ON", K1101 ? "fitted" : "not fitted", LOADP_BLEED ? "fitted" : "not fitted",
#else
           "off", h.inv_command ? "fitted" : "not fitted", "not fitted",
#endif
           CONFIG_BMS_SHUNT_SIGN, web_default_password() ? "PLACEHOLDER" : "set", web_control_on() ? "set" : "PLACEHOLDER");
    bq_start();                                                                /* before the test: mask set, stale power-up latches cleared (pcb review M2) */
    hal_wdt_start();                                                           /* R4: this task now resets the chip if it stalls 1 s (panic: safe_off.c drops every output first, then the reset) */
    boot_test(&h, &r); hal_wdt_feed();
#if CONFIG_BMS_CORE_BENCH
    pc_init(&s_core); pc_bus_charged(&s_core, now_ms()); hist_esp_init(); roff_boot(); pc_soc_init(&s_soc); pc_last_load(&s_last, &s_lg); ledger_nvs_load(&s_led); { pc_lock_blob_t b; const keep_t k = keep_load("lock", &b, sizeof b); pc_lock_init(&s_lock, k == KEEP_OK ? &b : NULL, sizeof b, k == KEEP_NEVER); pc_lock_restart(&s_lock, &s_feeding, hours_boot()); if (s_lock.b.on) printf("contactor: %s\n", s_lock.b.on == PC_LOCK_ON ? PC_TXT_LOCK : "to be checked before the next close, it may have opened while charging"); } step_boot(); pc_idle_init(&s_idle, (uint32_t)CONFIG_BMS_IDLE_OFF_MIN * 60000u, (uint32_t)CONFIG_BMS_IDLE_OPEN_MIN * 60000u, now_ms()); s_idle.band_ma = CONFIG_BMS_IDLE_BAND_MA;                          /* P3 charged LOAD+: not a weld (core guard 6) */
#endif
    if (st_needs_bq_shutdown(r.fault)) { printf("boot: coil energised uncommanded (E_X2): REG2 off, BQ SHUTDOWN if that is not enough\n"); if (st_x2_step(&s_shut, &h, true, now_ms())) h.bq_shutdown(h.ctx); }   /* G0b: logged inside boot_test first; the loop goes on */
    s_ctl.h = &h; s_ctl.r = &r;
#if CONFIG_BMS_CORE_BENCH
    s_ctl.core = &s_core; s_ctl.wc = &s_wc;
#endif
    int64_t t0 = esp_timer_get_time();                                         /* last precharge or contactor command: the E_WELD grace counts from here */
    int64_t t_retry = t0; uint32_t show_until = 0;
    st_btn_t btn; st_btn_init(&btn, hal_button(), now_ms()); st_off_t off = {0};                   /* the press that woke the BQ is still down: ignored until released */
    s_mine.ap_default_pw = web_default_password();
    xSemaphoreTake(s_mx, portMAX_DELAY); s_pub = r; s_info = s_mine; xSemaphoreGive(s_mx);
    (void)hal_bq_quiet_ms(true); bool quiet1 = true; uint32_t quiet = 0;     /* what follows is timed for the BQ's 2 s host watchdog (bq76952.md 7.4) */
    hal_wdt_pause(true); web_start(); hal_wdt_pause(false);                  /* Wi-Fi init and PHY calibration can take over 1 s; nothing is commanded yet (core idle, outputs off) (WDT review M3) */
    /* spec/ota.md: a new image boots PENDING_VERIFY and must prove itself */
    { const esp_partition_t *run = esp_ota_get_running_partition(); esp_ota_img_states_t os;
      if (run && esp_ota_get_state_partition(run, &os) == ESP_OK && os == ESP_OTA_IMG_PENDING_VERIFY) { s_ota_pending = true; printf("ota: new image, verifying (self-test, Wi-Fi)\n"); } }                                                               /* after the boot test: radio current stays out of the test, and nothing can request a test before the first one ends */
    bool x2 = false;                                                           /* E_X2 stands, in either latch */
    for (;;) {
        bool early = false; st_btn_ev_t ev = BTN_NONE;
        for (int i = 0; i < 100 && !early; i++) {                              /* 10 ms button poll; 100 ms BQ ping and ALERT poll between the 1 Hz checks; reads are CRC checked */
            hal_wdt_feed(); vTaskDelay(pdMS_TO_TICKS(10) ? pdMS_TO_TICKS(10) : 1);
            const bool down = hal_button(); st_btn_ev_t e = st_btn_step(&btn, down, now_ms()); if (e == BTN_OFF) st_off_arm(&off, now_ms());   /* review M1: arm at once, before core_tick can take a close */
            if (e != BTN_NONE && ev != BTN_OFF) ev = e;                       /* an off is never overwritten by a later press in the same second */
#if CONFIG_BMS_CORE_BENCH
            if (e != BTN_NONE) { s_btn_any = true; s_idle_fire = false; }      /* any press restarts the idle timer and cancels a not-yet-armed auto-off (review 3) */
            bool idle_off = false;
            if (s_idle_fire && !down && !off.pending && !s_ota_pending && !s_ota_busy) { s_idle_fire = false; { idle_off = true; st_off_arm(&off, now_ms()); printf("auto-off: idle time reached, switching the pack off (FW-2 B order)\n"); } }
            const ctl_in_t ci = ctl_in(e, down, btn.stable, idle_off, off.pending);
            const bool was_fault = s_core.state == PC_FAULT; const ctl_out_t co = ctl_tick(&s_ctl, &ci, &CTL_IO);               /* the button and the website into one core tick (core/pc_ctl.c, host-tested) */
#if CONFIG_BMS_HANG_TEST
            hang_test();
#endif
            if (co.closing) note("close", co.src);
            if (co.off) note("open", co.src);
            if (!was_fault && s_core.state == PC_FAULT) early = true;          /* a new fault: log it, and for E_X2 start the SHUTDOWN, now and not up to 1 s later */
            if (co.web >= WC_CLEAR || (s_lock.ev && !s_lock.wait && !core_active())) early = true;                              /* runs in this pass, below */
#else
            { const ctl_in_t ci = ctl_in(e, down, btn.stable, false, off.pending); ctl_button(&s_ctl, &ci); }   /* for the long press only */
#endif
            if (i % 10 == 9 && x2 && !(h.inputs(h.ctx) & IN_SNS_GV14)) early = true;   /* the coil is on without a command (again): st_x2_step below, now and not up to 1 s later */
            if (s_fr_due && hal_led_show(s_fr)) s_fr_due = false;              /* front display: never waits; tried again every tick until the rail is up and the last frame is out */
            if (i % 10 == 9) { uint16_t a = 0, v_ = 0; h.otp_expect(h.ctx, 0, &a); if (st_link(&h, &r, h.otp_read(h.ctx, a, &v_)) != E_NONE || hal_bq_alert()) early = true; }
        }
        if (s_ota_pending) {
            const ota_verify_t v = ota_verify(true, web_up(), web_served(), now_ms());
            /* Close is blocked while pending (core_tick above), so the core stays READY or FAULT: nothing is closed when this reboots.
               Without CONFIG_BMS_CORE_BENCH nothing here can close at all (outputs held off by the self-test build). Belt and braces: drop them anyway. */
            if (v == OTA_V_VALID) { const esp_err_t e = esp_ota_mark_app_valid_cancel_rollback(); if (e == ESP_OK) { s_ota_pending = false; printf("ota: image marked valid\n"); } else printf("ota: mark valid failed: %s\n", esp_err_to_name(e)); }
            else if (v == OTA_V_ROLLBACK) { static bool tried; if (!tried) { tried = true; printf("ota: no request served in 5 min (wifi %d): rolling back\n", web_up());
                h.set(h.ctx, OUT_GV14_EN | OUT_CHG_RLY_EN | OUT_Q901 | OUT_PUMP_RUN, false); const esp_err_t e = esp_ota_mark_app_invalid_rollback_and_reboot(); printf("ota: rollback failed: %s, staying on this image\n", esp_err_to_name(e)); } }
        }
        hal_bq_alarm_mask();                                                    /* re-assert 0xC000 every loop: a BQ reset reloads 0xF800 (pcb review M2) */
        uint32_t tt = 0, bb = 0; hal_spi_counts(&tt, &bb); st_rate_tick(&rate, tt, bb);
        /* BQ ALERT (spec review MAJOR 1, 2026-12-03): the ISR has already dropped CHG_RLY_EN and PRE_EN1 (never GV14_EN). Decide here from Safety Status:
           a DSG-side fault (DDSG already opened the GV14 in hardware) latches E_BQ and drops everything; a CHG-side bit only (COV, OCC, OTC, UTC, COVL) is a
           normal charge stop: relay off, no latch, BQ latch cleared. An unreadable status counts as a DSG fault (fail open). */
        bool dsg_fault = false, al_ok = true; uint16_t al = 0; uint8_t ss[3] = {0};
        {   /* Safety Status read EVERY loop, not only on ALERT: a standing CHG-side bit masks the edge of a DSG fault in the same group (UTC then UTD, OTC then OTD, COV then CUV; TRM 6.6; fixes review M3) */
            const st_bq_class_t q = bq_status(&al, ss, &al_ok);
            if (q == ST_BQ_DSG_FAULT) dsg_fault = true;
            else if (q == ST_BQ_CHG_STOP) {
#if CONFIG_BMS_CORE_BENCH
                if (!core_active())                                             /* review m1: with the core running, bq_chg_stop reaches charge() instead */
#endif
                h.set(h.ctx, OUT_CHG_RLY_EN | OUT_Q901 | OUT_PUMP_RUN, false); }   /* was every loop: harmless with nothing driving, wrong with the core */
            /* charge stop. A standing bit does not re-latch (latches on the rising edge, TRM 6.6): hence the read every loop */
        }
#if CONFIG_BMS_CORE_BENCH
        if (s_core_t_cmd > t0) t0 = s_core_t_cmd;                               /* the core's last output change restarts the settle and weld grace */
        const st_cmd_t k = {.gv14 = s_core_outs & OUT_GV14_EN, .pre = s_core_outs & OUT_Q901, .chg_rly = s_core_outs & OUT_CHG_RLY_EN, .bq_alert = dsg_fault, .spi_bad = st_rate_bad(&rate), .ms_since_cmd = st_ms_since(esp_timer_get_time(), t0)};
#else
        const st_cmd_t k = {.bq_alert = dsg_fault, .spi_bad = st_rate_bad(&rate), .ms_since_cmd = st_ms_since(esp_timer_get_time(), t0)};
#endif
        const st_code_t mon = st_monitor(&h, &r, k);
#if CONFIG_BMS_CORE_BENCH
        x2 = st_needs_bq_shutdown(r.fault) || (s_core.state == PC_FAULT && st_needs_bq_shutdown(s_core.fault));   /* wiring review M2: the core's own E_X2 (OPENING) too */
#else
        x2 = st_needs_bq_shutdown(r.fault);
#endif
        if (x2 && !(h.inputs(h.ctx) & IN_SNS_GV14)) h.reg2(h.ctx, false);   /* E_X2: at once, the log can take 500 ms. Doesn't cut our own supply */
        for (st_code_t c; (c = pc_last_st(&s_last, &r, mon)) != E_NONE;) {      /* each code once until a clear: the latch, then the monitor's own. log_fault marks it, so at most two rounds */
            int ma = 0; bool oc = false; h.shunt(h.ctx, &ma, &oc);
            int32_t v[4] = {ma, oc, r.shunt_misses, 0};                        /* raw shunt mA in the log (before calibration), so a bad cal can be seen afterwards */
            if (c == E_BQ) { if (al_ok) { v[0] = al; v[1] = ss[0]; v[2] = ss[1]; v[3] = ss[2]; } else { v[0] = -1; v[1] = v[2] = v[3] = -1; } }   /* -1 = alarm read failed */
            log_fault(c, v); printf("fault %s%s\n", st_code_name(c), c == E_BQ && al_ok && (ss[2] & HWDF) ? ": host watchdog, the BQ heard nothing for 2 s" : "");
        }
        static uint8_t ss_was[3];                                              /* another BQ fault while E_BQ stands: console only */
        if (pc_last_bq(ss_was, ss, dsg_fault, al_ok)) printf("BQ safety status %02x %02x %02x\n", ss[0], ss[1], ss[2]);
        if (mon == E_BQ && al_ok && (s_last.seen & PC_LAST_BIT(E_BQ))) hal_bq_alarm_clear(al);   /* BQ latch cleared after the log, every pass while E_BQ stands; firmware latch E_BQ stays until re-qualified */
#if CONFIG_BMS_CORE_BENCH
        gate_print(); rel_print();
        { const uint32_t q = hal_bq_quiet_ms(false); if (quiet1 || (q > quiet && q >= 500)) { printf("BQ: longest time without a frame %s%lu ms (host watchdog: 2000)\n", quiet1 ? "over the Wi-Fi start " : "", (unsigned long)q); quiet = q; quiet1 = false; } }
        const st_code_t cc = pc_last_core(&s_last, &r, s_core.state == PC_FAULT, s_core.fault);
        if (cc != E_NONE) { const int32_t v[4] = {cc, cc == E_SPI && !strcmp(s_core.why, PC_TXT_SUM) ? s_core.gap_mv : 0, 0, 0}; log_fault(cc, v); printf("core fault %s: %s\n", st_code_name(cc), s_core.why); }
#endif
#if CONFIG_BMS_CORE_BENCH
        if (!core_active()) { lock_write(false); roff_save(false); if (s_hours_off && now_ms() - s_hours_t > 3000) hours_save(PC_HOURS_IN_USE); }   /* still on 3 s after a switch-off: in use again (a close doesn't wait for this, ctl_core) */
#endif
        if (!x2) shut_edge(&h, false, al_ok); else if (st_x2_step(&s_shut, &h, al_ok, now_ms())) h.bq_shutdown(h.ctx);   /* SHUTDOWN only after the log (spec 5): it can take our own supply */
#if CONFIG_BMS_CORE_BENCH
        if (core_active()) t_retry = esp_timer_get_time();                     /* the self-test precharge retry never runs while the core is using the contactor */
#endif
        bool retried = false;
        if (esp_timer_get_time() - t_retry >= 60000000) { t_retry = esp_timer_get_time(); retried = ctl_retry(&h, &r, &CTL_IO); }
        if (retried) { t0 = esp_timer_get_time();
#if CONFIG_BMS_CORE_BENCH
            pc_bus_charged(&s_core, now_ms());
#endif
            st_summary(&r, buf, sizeof buf); printf("precharge retry: %s\n", buf); }   /* spec 4: about once a minute while P1..P3 are untested */
        const uint8_t in = h.inputs(h.ctx);
        xSemaphoreTake(s_mx, portMAX_DELAY); s_cmd = k; s_in = in; s_hard = x2 || dsg_fault; bool req = s_req && !s_ota_busy; s_req = false; xSemaphoreGive(s_mx);
        if (ev == BTN_SHORT
#if CONFIG_BMS_CORE_BENCH
            && (s_core.state == PC_FAULT || r.latched)                         /* FW-2 B: a short press shows the last fault only in a fault; otherwise it closes or opens */
#endif
            ) {                                                                /* spec 6: show the last fault for 5 s. ⚠️ LED code set still open (spec 7): console and /status only */
            static log_entry_t e[LOG_N]; xSemaphoreTake(s_mx, portMAX_DELAY); int n = s_lg.ready ? st_log_list(&s_lg, e) : 0; xSemaphoreGive(s_mx);
            s_mine.shown = st_btn_fault(&r, n ? &e[n - 1] : NULL);
#if CONFIG_BMS_CORE_BENCH
            s_mine.shown = pc_last_show(&r, s_core.state == PC_FAULT, s_core.fault);   /* here only in a fault; the same as the front display */
#endif
            show_until = (now_ms() + BTN_SHOW_MS) | 1; printf("button: last fault %s\n", st_code_name(s_mine.shown));
        }
#if CONFIG_BMS_CORE_BENCH
        if (req && core_active()) { printf("/selftest refused: contactor in use (%s)\n", pc_state_name(s_core.state)); req = false; }
#endif
        bool rerun = req && !r.latched;                                       /* /selftest never clears a latch or re-runs over one (spec §7; fixes review M2) */
        if (req && r.latched) printf("/selftest refused: fault %s latched, clear it first\n", st_code_name(r.fault));
        const ctl_in_t cl = ctl_in(ev, hal_button(), btn.stable, false, off.pending);   /* spec 1.5: a latched fault needs a long press or the website's two steps; E_BQ only once every cell is >= 3.00 V. The log keeps it */
        const bool cleared = ctl_clears(&s_ctl, &cl, in, k, &CTL_IO);   /* true: the job is already claimed, so the self-test below can't be skipped */
        if (cleared) { xSemaphoreTake(s_mx, portMAX_DELAY); pc_last_dealt(&s_last, &s_lg); xSemaphoreGive(s_mx); }
#if CONFIG_BMS_CORE_BENCH
        if (s_note_n && (!core_active() || s_core.state == PC_CLOSED)) { for (int i = 0; i < s_note_n; i++) printf("contactor: %s requested (%s) at %lu ms\n", s_note[i].what, s_note[i].src, (unsigned long)s_note[i].t_ms); s_note_n = 0; }
#endif
        bool ran = false;
        if (!cleared && rerun) {                                               /* /selftest: only with the contactor open, checked again here */
            const st_req_t q = st_selftest_allowed(in, k); rerun = q == ST_REQ_OK && job_claim();
            if (!rerun) printf("selftest refused: %s\n", q == ST_REQ_OK ? "firmware update running" : st_req_name(q));
        }
        if (cleared || rerun) { hal_bq_balance(0); const bool safe = st_reg2_back(&h, &r);   /* st_monitor had switched it off; the test proves it. DDSG is held low first: after an ESP32 restart nobody knows any more that Q801 is shorted. Not at a start */
            if (safe) boot_test(&h, &r);   /* no bleed during the test's cell checks (balancing review m5) */
            job_release(); ran = true; t0 = t_retry = esp_timer_get_time();   /* P3 charges LOAD+: the E_WELD grace restarts */
#if CONFIG_BMS_CORE_BENCH
            pc_bus_charged(&s_core, now_ms());
#endif
        }
#if CONFIG_BMS_CORE_BENCH
        const bool busy = core_active();                                       /* the off press already went to the core (core_tick): it is opening */
#else
        const bool busy = false;
#endif
        const st_off_act_t oa = st_off_step(&off, ev == BTN_OFF, busy, now_ms());   /* FW-2 B: one 10 s hold = open first, then off */
        if (oa == OFF_WAIT && ev == BTN_OFF) printf("button: off, opening the contactor first\n");
        if (oa == OFF_DROPPED) printf("button: off dropped, the contactor did not open in %d s; the pack stays on\n", BTN_OFF_WAIT_MS / 1000);
        if (oa == OFF_NOW) { printf("button: off (BQ SHUTDOWN)\n"); h.set(h.ctx, 0xFF, false);
#if CONFIG_BMS_CORE_BENCH
            if (s_led.dirty) ledger_nvs_save(&s_led, now_ms());                 /* outputs just dropped: keep the energy record */
            hal_wdt_rest(); lock_write(true); roff_save(true); if (!s_lock.dirty) hours_save(s_core.chg_ms); s_step = PC_STEP_MIN_A; last_write();                                       /* the usual way to switch off: without this, the next start would name the old fault again. Fed: one NVS erase takes up to 500 ms */
            hist_esp_off();
#endif
            if (shut_edge(&h, true, al_ok)) h.bq_shutdown(h.ctx); else printf("off: no SHUTDOWN edge (button reads pressed, or the BQ is silent since the last one)\n"); }   /* FW-2 B: hold 10 s = pack off. ⚠️ bench I6: SHUTDOWN drops REG1, so the ESP32 goes down with it */
        s_mine.uptime_s = (uint32_t)(esp_timer_get_time() / 1000000); if ((int32_t)(show_until - now_ms()) <= 0) show_until = 0; s_mine.shown_active = show_until;   /* back to 0 once over: the difference turns positive again 24.86 days later */
        {   /* front display (plan phase 7, core/pc_led): wakes 30 s on a press, a state change or a new fault; capped at 1 A by led_limit */
            static bool rail = true; static uint32_t woke; static int prev_fault = -1, prev_state = -1, soc10 = -1;
            int fc = r.latched ? (int)r.fault : 0, stn = 0;
#if CONFIG_BMS_CORE_BENCH
            fc = (int)pc_last_show(&r, s_core.state == PC_FAULT, s_core.fault); if (!fc && s_lock.b.on == PC_LOCK_ON) fc = E_GV_CHG;   /* the note at the front, whenever nothing else is wrong */
            stn = (int)s_core.state; soc10 = pc_soc_pct10(&s_soc);
#endif
            if (ev != BTN_NONE || fc != prev_fault || stn != prev_state || prev_fault < 0) woke = now_ms();
            if (ran || retried) rail = true;                       /* rail = may be on. A self-test drives it itself, also at boot: the next LED_OFF switches it off whatever a failed test left */
            if (now_ms() - woke > 2u * LED_AWAKE_MS) woke = now_ms() - 2u * LED_AWAKE_MS;   /* keep the gap small: no false wake when ms wraps after 49.7 days */
            prev_fault = fc; prev_state = stn;
            const led_in_t li = {.now_ms = now_ms(), .woke_ms = woke, .shown_active = s_mine.shown_active && s_mine.shown != E_NONE, .shown_code = (int)s_mine.shown, .fault_code = fc, .soc_pct10 = soc10};
            int code = 0; const led_mode_t md = led_pick(&li, &code);
            if (md == LED_OFF) { s_fr_due = false; if (rail && h.led) h.led(h.ctx, false, false); rail = false; }
            else {                                                     /* only drawn here; the 10 ms loop above switches the rail on and sends it */
                const int pct = soc10 < 0 ? -1 : (soc10 + 5) / 10;
                if (md == LED_SHOW_FAULT) led_fault_frame(s_fr, code, pct, 120); else led_soc_frame(s_fr, pct, 60);   /* levels ⚠️ until the diffuser is seen */
                s_fr_due = rail = true;
            }
        }
        xSemaphoreTake(s_mx, portMAX_DELAY); s_pub = r; s_info = s_mine; xSemaphoreGive(s_mx);
    }
}
