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
bool cal_nvs_load(cal_blob_t *c);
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
bool hal_bq_alarm_read(uint16_t *alarm, uint8_t ss[3]);
bool hal_bq_alarm_clear(uint16_t bits);
bool hal_bq_alarm_mask(void); void hal_wdt_start(void); void hal_wdt_feed(void); void hal_wdt_pause(bool p); bool hal_bq_balance(uint8_t m4); bool hal_bq_balance_read(uint8_t *m4);
static bool bq_latch_clear(void) { uint16_t a = 0; uint8_t ss[3]; if (hal_bq_alarm_read(&a, ss)) hal_bq_alarm_clear(a); return true; }   /* every clear also clears Alarm Status 0x62 (spec guard 2); a lasting fault re-latches at once */
bool hal_button(void);
void web_start(void);
void hal_led_frame(const uint8_t *grb);
bool web_up(void);
bool web_served(void);
bool web_default_password(void);
bool web_control_on(void);

static SemaphoreHandle_t s_mx;                                              /* guards everything below, shared with the httpd task */
static st_report_t s_pub; static st_log_t s_lg; static st_web_info_t s_info, s_mine;   /* s_mine: main task only, copied to s_info under the lock */
static st_cmd_t s_cmd; static uint8_t s_in; static bool s_req;
static bool s_ota_pending;                                                 /* new image not yet verified: no close (OTA review B3) */
static volatile bool s_ota_busy; static bool s_hard, s_job;                /* s_job: the main loop is driving outputs for a self-test or precharge retry (OTA review 2 M1) */
static uint32_t s_jobs;                                                    /* how many jobs have started (main task only): a change of state for the website's codes */
#if CONFIG_BMS_CORE_BENCH
#include "pc_webctl.h"
static wc_t s_wc;                                                          /* website control exchange (spec/web-control.md), under s_mx */
static void web_cancel(void) { wc_cancel(&s_wc); }                         /* call with s_mx held */
#else
static void web_cancel(void) { }
#endif
static bool job_claim(void) { xSemaphoreTake(s_mx, portMAX_DELAY); const bool ok = !s_ota_busy; if (ok) { s_job = true; s_jobs++; web_cancel(); } xSemaphoreGive(s_mx); return ok; }   /* never starts while an upload runs; an upload never commits while it runs */
static void job_release(void) { xSemaphoreTake(s_mx, portMAX_DELAY); s_job = false; xSemaphoreGive(s_mx); }                       /* upload running: no close, no self-test (review B1); s_hard: E_X2 or BQ DSG fault, under s_mx */
static uint32_t now_ms(void) { return (uint32_t)(esp_timer_get_time() / 1000); }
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
void ledger_nvs_load(pc_ledger_t *l); bool ledger_nvs_save(pc_ledger_t *l, uint32_t now_ms);
#include "pc_hist.h"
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
static bool s_bq_dsg, s_bq_chg, s_bq_any = true;                                      /* bq_any starts true until the first Safety Status read (review m2) */
static uint32_t s_alert_read;                                                          /* ALERT count at the last Safety Status read */
static bool s_pumping;
static pc_hist_t s_hist; static SemaphoreHandle_t s_hx; static uint32_t s_hist_last_s = UINT32_MAX;   /* /api/history, own lock: the safety tick never waits on it */
static pc_soc_t s_soc, s_soc_pub;   /* display-only charge estimate: the core never reads it (pc_soc.h) */
static pc_t s_core_pub; static pc_in_t s_core_in_pub; static uint8_t s_core_outs_pub;   /* copies for /api/live, under s_mx */                                               /* latest Safety Status class, from the loop below */
#define AC_PRESENT_MV 12000                                                             /* 12 V at J6-3 = 0.84 V at the pin (ad-dividers.md §1) ⚠️ decay after AC loss not measured */
static pc_idle_t s_idle; static pc_idle_out_t s_idle_o, s_idle_pub; static bool s_idle_fire, s_btn_any; static bool s_web_any;   /* auto-off (core/pc_idle, FW-4) */
static pc_ledger_t s_led; static pc_ledger_blob_t s_led_pub;                         /* energy record (core/pc_ledger), _pub under s_mx */
static pc_res_t s_res, s_res_pub;                                                  /* per-group resistance (core/pc_res), _pub under s_mx */
static uint8_t s_bal_seen, s_bal_pub;                                             /* cells the BQ reports balancing (bit i = cell i+1); _pub under s_mx */
/* B31 (close although the precharge circuit was not tested) reads the live button level in st_close_allowed. A close gets no button override
   (Chris, FW-2, D3), and a lid button held down during a website close must not become one: the gate sees no button here. */
static bool close_allowed(const st_hal_t *h, st_report_t *r) { st_hal_t nb = *h; nb.button_held = NULL; return st_close_allowed(&nb, r); }
static bool core_active(void) { return s_core.state != PC_READY && s_core.state != PC_FAULT; }
static void core_tick(const st_hal_t *h, st_report_t *r, bool close, bool off) {
    st_sample_t sm; memset(&sm, 0, sizeof sm); const bool ok = h->sample(h->ctx, &sm); int ma = 0; bool oc = false; const bool sh = h->shunt(h->ctx, &ma, &oc);
    const uint8_t in = h->inputs(h->ctx); const int ac = hal_ac_mv();
    pc_in_t x = {.now_ms = now_ms(), .sample_ok = ok, .stack_mv = sm.pack_mv, .load_mv = sm.load_mv, .shunt_ok = sh, .current_ma = cal_shunt_ma(&s_cal, ma) * CONFIG_BMS_SHUNT_SIGN,   /* cal: offset, gain, sign (× the Kconfig sign) */
                 .x2_low = !(in & IN_SNS_GV14), .bq_dsg_fault = s_bq_dsg, .bq_any = s_bq_any, .bq_chg_stop = s_bq_chg, .soc_pct = -1 /* no SOC estimator yet: 0.75C limit */,
                 .selftest_ok = !r->latched, .close_press = close && close_allowed(h, r), .off_press = off, .ac_sense = ac >= AC_PRESENT_MV,
                 .rly_driven = !(in & IN_SNS_RLY), .k1101_fitted = K1101, .loadp_bleed = LOADP_BLEED};
    for (int i = 0; i < 4; i++) x.cell_mv[i] = sm.cell_mv[i];
    for (int i = 0; i < 3; i++) x.cell_dc[i] = sm.ntc_mv[i] < 0 ? PC_T_BAD : pc_dc_from_bq_dk(sm.ntc_mv[i] + 2231);   /* hal stores BQ 0.1 K as dk - 2231 (ntc_mv_of_bq) */
    const int rail = cal_get(&s_cal, CAL_RAIL_3V3_MV, NULL);                        /* measured 3V3 (cal), 3300 until measured */
    for (int i = 3; i < 5; i++) x.cell_dc[i] = sm.ntc_mv[i] < 0 ? PC_T_BAD : pc_dc_from_esp_mv_rail(sm.ntc_mv[i], rail);
    x.board_dc = sm.ntc_mv[5] < 0 ? PC_T_BAD : pc_dc_from_esp_mv_rail(sm.ntc_mv[5], rail);   /* ntc_off (TH1301 to box air) is NOT applied here: it would shift the board's own 70 °C protection; display only */
    if (r->latched && core_active()) x.selftest_ok = false;                             /* any self-test latch opens the core too (E_BOOT) */
    const bool alert = hal_bq_alert() || hal_bq_alert_count() != s_alert_read;            /* wiring review M3: an ALERT not yet classified */
    if (alert) x.bq_any = true;                                                         /* blocks a close or a charge start */
    pc_out_t o = pc_step(&s_core, &x);
    if (alert) o.outs &= (uint8_t)~(OUT_Q901 | OUT_CHG_RLY_EN);                          /* don't undo the ISR's drop before the loop reads why */
    pc_apply(h, o);
    const bool pre = s_core.state == PC_PRE_GATE || s_core.state == PC_PRE_WAIT || s_core.state == PC_PRECHARGE || s_core.state == PC_CLOSING;
    if (s_pumping && !pre) h->set(h->ctx, OUT_PUMP_RUN, false);                         /* review m3: a queued burst stops when precharge ends */
    s_pumping = pre;
    if (o.pump_kick) { if (o.pump_ms) hal_pump_ms(o.pump_ms); else h->set(h->ctx, OUT_PUMP_RUN, true); }
    const uint8_t own = o.outs & (OUT_GV14_EN | OUT_Q901 | OUT_CHG_RLY_EN); const bool changed = own != s_core_outs;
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
        const pc_idle_in_t ii = {.now_ms = x.now_ms, .closed = s_core.state == PC_CLOSED, .hold = s_core.weld_on || (s_core.state == PC_FAULT && (s_core.fault == E_WELD || s_core.fault == E_X2)) || s_job,   /* review 3 M1: other faults may sleep (a forgotten pack must not run down to the BQ cutoff) */
                                   .ac = x.ac_sense, .activity = s_btn_any, .web = web, .shunt_ok = sh, .current_ma = x.current_ma};
        const pc_idle_out_t io = pc_idle_step(&s_idle, &ii); if (io.ask) s_idle_fire = true; if (!io.off) s_idle_fire = false; s_idle_o = io; s_btn_any = false; }   /* ask: once when due, again every 60 s; a stale request is dropped once used again (review 1 M2, M3) */
    pc_ledger_step(&s_led, x.now_ms, ok && sh, x.stack_mv, x.current_ma);
    if (s_core.state == PC_READY && !own && pc_ledger_due(&s_led, x.now_ms)) ledger_nvs_save(&s_led, x.now_ms);   /* outputs off only: a flash write stalls both cores */
    if (x.now_ms / 1000 != s_res.t / 1000 || !s_res.have) pc_res_step(&s_res, x.now_ms, ok && sh, x.current_ma, x.cell_mv);   /* one pair per second, as the BQ scan */
    { int mn = x.cell_mv[0]; for (int i = 1; i < 4; i++) if (x.cell_mv[i] < mn) mn = x.cell_mv[i];
      pc_soc_step(&s_soc, x.now_ms, x.shunt_ok, x.current_ma, s_core.full_stops, x.sample_ok, mn); }
    if (ok && sh && now_ms() / 1000 != s_hist_last_s && s_hx && xSemaphoreTake(s_hx, 0) == pdTRUE) {   /* one sample a second; skipped while /api/history streams */
        int mn = x.cell_mv[0], mx = x.cell_mv[0], tm = PC_HIST_NONE; for (int i = 1; i < 4; i++) { if (x.cell_mv[i] < mn) mn = x.cell_mv[i]; if (x.cell_mv[i] > mx) mx = x.cell_mv[i]; }
        for (int i = 0; i < 5; i++) if (x.cell_dc[i] != PC_T_BAD && (tm == PC_HIST_NONE || x.cell_dc[i] > tm)) tm = x.cell_dc[i];
        s_hist_last_s = now_ms() / 1000; pc_hist_add(&s_hist, s_hist_last_s, x.stack_mv, x.current_ma, mn, mx, tm); xSemaphoreGive(s_hx);
    }
    if (xSemaphoreTake(s_mx, 0) == pdTRUE) { s_core_pub = s_core; s_soc_pub = s_soc; s_core_in_pub = x; s_core_outs_pub = own; s_bal_pub = s_bal_seen; s_res_pub = s_res; s_led_pub = s_led.b; s_idle_pub = s_idle_o; xSemaphoreGive(s_mx); }   /* display only: never wait on /log or an NVS write (review m6) */
}
/* website control (spec/web-control.md). Main task: the view and the taken command. HTTP task: bms_ctl_* below, only through s_wc under s_mx. */
static wc_view_t s_wv;                                                               /* main task only */
static struct { bool set, ok; const char *why; } s_wres;                            /* main task only: a result waiting for the lock */
static struct { const char *what, *src; uint32_t t_ms; } s_note[4]; static int s_note_n;   /* accepted closes and opens, printed by the 1 Hz part: a print can stall 50 ms, too long for precharge */
static void note(const char *what, const char *src) { if (s_note_n < 4) { s_note[s_note_n].what = what; s_note[s_note_n].src = src; s_note[s_note_n++].t_ms = now_ms(); } }
static void web_view(const st_hal_t *h, st_report_t *r, bool off_pending, bool button_event) {
    int mn = 0; if (s_core_in_pub.sample_ok) { mn = s_core_in_pub.cell_mv[0]; for (int i = 1; i < 4; i++) if (s_core_in_pub.cell_mv[i] < mn) mn = s_core_in_pub.cell_mv[i]; }   /* written by this task only */
    const wc_view_t n = {.cls = wc_class(s_core.state), .core_fault = s_core.state == PC_FAULT ? s_core.fault : E_NONE, .st_fault = r->latched ? r->fault : E_NONE, .st_latched = r->latched,
                         .ota_busy = s_ota_busy, .ota_unverified = s_ota_pending, .off_pending = off_pending, .job = s_job, .jobs = s_jobs, .close_ok = close_allowed(h, r), .min_cell_mv = mn};
    wc_update(&s_wv, n, button_event);
}
static wc_cmd_t web_tick(void) {                                                     /* every 10 ms, just before core_tick: never waits for the lock */
    if (xSemaphoreTake(s_mx, 0) != pdTRUE) return WC_NONE;
    if (s_wres.set) { wc_done(&s_wc, s_wres.ok, s_wres.why); s_wres.set = false; }
    const wc_cmd_t c = wc_step(&s_wc, &s_wv, now_ms()); xSemaphoreGive(s_mx); return c;
}
static void web_result(bool ok, const char *why) { s_wres.set = true; s_wres.ok = ok; s_wres.why = why; }
static void web_result_now(bool ok, const char *why) { xSemaphoreTake(s_mx, portMAX_DELAY); wc_done(&s_wc, ok, why); xSemaphoreGive(s_mx); }   /* 1 Hz part only */
static void web_live_flags(void) { s_wc.v.ota_busy |= s_ota_busy; s_wc.v.job |= s_job || s_req; }   /* s_mx held: newer than the last tick's view */
int bms_ctl_arm(const char *cmd, const char *seen, char code[17], const char **why) {   /* 0 = armed */
    const uint64_t rnd = (uint64_t)esp_random() << 32 | esp_random();               /* true random while Wi-Fi is on */
    xSemaphoreTake(s_mx, portMAX_DELAY); web_live_flags(); const wc_ref_t r = wc_arm(&s_wc, wc_cmd_parse(cmd), seen, rnd, now_ms()); xSemaphoreGive(s_mx);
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
bool bms_history(uint32_t span_s, pc_emit_t emit, void *ctx) {                     /* httpd task: GET /api/history */
    if (!s_hx || xSemaphoreTake(s_hx, pdMS_TO_TICKS(500)) != pdTRUE) return false;
    pc_hist_json(&s_hist, now_ms() / 1000, span_s, emit, ctx); xSemaphoreGive(s_hx); return true;
}
size_t bms_live(char *o, size_t n) {                                                   /* httpd task: GET /api/live (web/api.md) */
    static pc_t p; static pc_in_t in; pc_live_extra_t x = {0}; static st_report_t r; static pc_soc_t soc;
    __atomic_store_n(&s_web_any, true, __ATOMIC_RELAXED);                                                  /* the dashboard is open: counts as use while the contactor is open (pc_idle) */
    xSemaphoreTake(s_mx, portMAX_DELAY); soc = s_soc_pub; x.soc = &soc; p = s_core_pub; in = s_core_in_pub; x.outs = s_core_outs_pub; r = s_pub; x.cal_rejected = s_info.cal_rejected; x.bal_mask = s_bal_pub; static pc_res_t res; res = s_res_pub; x.res = &res; static pc_ledger_blob_t lb; lb = s_led_pub; x.ledger = &lb; x.idle_left_s = s_idle_pub.off || !s_idle_pub.left_s ? -1 : (long)s_idle_pub.left_s; x.idle_warn = s_idle_pub.warn; x.ntc_spread_dc = r.ntc_spread_dc;
    web_live_flags(); x.ctl = web_control_on(); const wc_ref_t wcl = wc_check(&s_wc.v, WC_CLOSE), wclr = wc_check(&s_wc.v, WC_CLEAR); x.can_open = wc_check(&s_wc.v, WC_OPEN) == WC_OK; xSemaphoreGive(s_mx);
    x.can_close = wcl == WC_OK; x.can_clear = wclr == WC_OK; x.ctl_why = x.can_close || x.can_open || x.can_clear ? NULL : wc_ref_name(wclr == WC_R_NO_FAULT ? wcl : wclr);
    x.st_latched = r.latched; x.st_fault = r.fault; bool untested = false;           /* "pass" only when every check passed (review m7); else fail or incomplete */
    for (int i = 0; i < ST_COUNT; i++) { if (r.r[i] == ST_FAIL && !x.st_first) x.st_first = st_name((st_id_t)i); if (r.r[i] == ST_NOT_TESTED) untested = true; }
    x.st_pass = !r.latched && !x.st_first && !untested;
    x.air_off_dc = cal_get(&s_cal, CAL_BOARD_NTC_OFFSET_DC, &x.air_cal); x.cal_mask = s_cal.set_mask;   /* s_cal is written only at boot, before web_start */
    return pc_live_json(&p, &in, &x, o, n);
}
#else
int bms_ctl_arm(const char *cmd, const char *seen, char code[17], const char **why) { *why = "this build cannot drive the contactor"; return 1; }
int bms_ctl_confirm(const char *cmd, const char *code, const char **why) { *why = "this build cannot drive the contactor"; return 1; }
size_t bms_live(char *o, size_t n) { return (size_t)snprintf(o, n, "{\"error\":\"core off: build with CONFIG_BMS_CORE_BENCH\"}"); }
bool bms_history(uint32_t span_s, void (*emit)(void *, const char *, size_t), void *ctx) { static const char e[] = "{\"period_s\":10,\"t\":[],\"v\":[],\"i\":[],\"cell_min_mv\":[],\"cell_max_mv\":[],\"temp_max\":[]}"; (void)span_s; emit(ctx, e, sizeof e - 1); return true; }
#endif

size_t bms_status(char *o, size_t n) { xSemaphoreTake(s_mx, portMAX_DELAY); size_t k = st_status_json(&s_pub, &s_info, o, n); xSemaphoreGive(s_mx); return k; }
size_t bms_log(char *o, size_t n) { static log_entry_t e[LOG_N]; xSemaphoreTake(s_mx, portMAX_DELAY); int c = s_lg.ready ? st_log_list(&s_lg, e) : 0; size_t k = st_log_json(e, c, o, n); xSemaphoreGive(s_mx); return k; }
/* /api/ota (spec/ota.md). begin: guard, then mark busy (blocks close and self-test). commit: the same guard again, just before the
   boot partition is switched and the chip restarts (review B1). end: clear busy after a failed or aborted upload. */
int bms_ota(int step, bool authed, uint32_t len, const char **why) {
    if (step == 2) { s_ota_busy = false; *why = "ok"; return 0; }
    xSemaphoreTake(s_mx, portMAX_DELAY);
    ota_ctx_t c = {.authed = authed, .core_ready = true, .outputs_off = st_selftest_allowed(s_in, s_cmd) == ST_REQ_OK, .hard_fault = s_hard,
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

static void boot_test(const st_hal_t *h, st_report_t *r, st_code_t *logged) {   /* everything off first (inside st_boot), then the full test; latched result logged */
    static char buf[2048];
    st_boot(h, r); st_summary(r, buf, sizeof buf); printf("%s\n", buf); st_json(r, buf, sizeof buf); printf("%s\nclose allowed: %d\n", buf, st_close_allowed(h, r));   /* spec 6: one summary line, then the JSON */
    *logged = E_NONE;
    if (r->latched) { const int32_t v[4] = {r->value[ST_G3], r->value[ST_P3], r->value[ST_B2], r->value[ST_B1a]}; xSemaphoreTake(s_mx, portMAX_DELAY); st_log_add(&s_lg, (uint32_t)(esp_timer_get_time() / 1000000), (uint16_t)r->fault, v); xSemaphoreGive(s_mx); *logged = r->fault; }
    s_mine.runs++;
}

/* Clear a latched fault (runtime-safety.md §7): the one path for the lid button's long press and the website. true = cleared, and the caller must run the self-test:
   until it passes every result is "not tested", so nothing can close. Called with the contactor open, from the 1 Hz part only. */
static bool clear_fault(const st_hal_t *h, st_report_t *r, uint8_t in, st_cmd_t k, const char **why) {
    bool core = false;
#if CONFIG_BMS_CORE_BENCH
    core = s_core.state == PC_FAULT;
    if (core && s_core.fault == E_X2) { *why = wc_ref_name(WC_R_X2); return false; }
#endif
    if (!r->latched && !core) { *why = "no fault is latched"; return false; }
    if (s_ota_busy) { *why = "a firmware update is running"; return false; }
    const st_req_t q = st_selftest_allowed(in, k); if (q != ST_REQ_OK) { *why = st_req_name(q); return false; }   /* the self-test must be able to run next */
#if CONFIG_BMS_CORE_BENCH
    if (core && s_core.fault == E_BQ) { st_sample_t s; memset(&s, 0, sizeof s); const bool ok = h->sample(h->ctx, &s); if (!wc_requal(ok, s.cell_mv)) { *why = wc_ref_name(WC_R_CELLS); return false; } }
#endif
    bq_latch_clear();
    if (!st_clear_checked(h, r, true)) { *why = r->fault == E_X2 ? "E_X2 clears only by a power cycle" : "a cell is below 3.00 V, or there is no sample"; return false; }
#if CONFIG_BMS_CORE_BENCH
    pc_clear(&s_core);                                                      /* false only when the core has no fault: E_X2 was refused above */
#endif
    *why = "fault cleared, self-test running"; return true;
}

#if CONFIG_BMS_BRINGUP
void bringup_main(void);
#endif
void app_main(void) {
#if CONFIG_BMS_BRINGUP
    bringup_main();                                                            /* bring-up console build: never returns, no Wi-Fi, no core (fw/spec/bringup-fw.md) */
#endif
    static st_report_t r; static char buf[2048]; static st_rate_t rate; st_hal_t h = hal_esp(); s_mx = xSemaphoreCreateMutex(); s_lg = log_nvs(); s_mine.cal_rejected = !cal_nvs_load(&s_cal); s_mine.cal_mask = s_cal.set_mask;
    { uint16_t al = 0; uint8_t ss[3]; hal_bq_alarm_mask(); if (hal_bq_alarm_read(&al, ss)) hal_bq_alarm_clear(al); }   /* before the test: mask set, stale power-up latches cleared (pcb review M2) */
    hal_wdt_start();                                                           /* R4: this task now resets the chip if it stalls 1 s (panic → reset → every output pulled low) */
    st_code_t logged; boot_test(&h, &r, &logged); hal_wdt_feed();
#if CONFIG_BMS_CORE_BENCH
    pc_init(&s_core); pc_bus_charged(&s_core, now_ms()); pc_hist_init(&s_hist); pc_soc_init(&s_soc); ledger_nvs_load(&s_led); pc_idle_init(&s_idle, (uint32_t)CONFIG_BMS_IDLE_OFF_MIN * 60000u, (uint32_t)CONFIG_BMS_IDLE_OPEN_MIN * 60000u, now_ms()); s_idle.band_ma = CONFIG_BMS_IDLE_BAND_MA; s_hx = xSemaphoreCreateMutex();                          /* P3 charged LOAD+: not a weld (core guard 6) */
#endif
    if (st_needs_bq_shutdown(r.fault)) { printf("boot: coil energised uncommanded (E_X2): BQ SHUTDOWN after the log\n"); h.bq_shutdown(h.ctx); }   /* G0b: logged inside boot_test first; the loop retries */
    int64_t t0 = esp_timer_get_time();                                         /* last precharge or contactor command: the E_WELD grace counts from here */
    int64_t t_retry = t0; uint32_t show_until = 0;
    st_btn_t btn; st_btn_init(&btn, hal_button(), now_ms()); st_off_t off = {0};                   /* the press that woke the BQ is still down: ignored until released */
    s_mine.ap_default_pw = web_default_password();
    xSemaphoreTake(s_mx, portMAX_DELAY); s_pub = r; s_info = s_mine; xSemaphoreGive(s_mx);
    hal_wdt_pause(true); web_start(); hal_wdt_pause(false);                  /* Wi-Fi init and PHY calibration can take over 1 s; nothing is commanded yet (core idle, outputs off) (WDT review M3) */
    /* spec/ota.md: a new image boots PENDING_VERIFY and must prove itself */
    { const esp_partition_t *run = esp_ota_get_running_partition(); esp_ota_img_states_t os;
      if (run && esp_ota_get_state_partition(run, &os) == ESP_OK && os == ESP_OTA_IMG_PENDING_VERIFY) { s_ota_pending = true; printf("ota: new image, verifying (self-test, Wi-Fi)\n"); } }                                                               /* after the boot test: radio current stays out of the test, and nothing can request a test before the first one ends */
    for (;;) {
        bool early = false; st_btn_ev_t ev = BTN_NONE;
#if CONFIG_BMS_CORE_BENCH
        bool wclr = false; uint32_t wclr_t = 0, wclr_epoch = 0;             /* a website clear taken in this pass */
#endif
        for (int i = 0; i < 100 && !early; i++) {                              /* 10 ms button poll; 100 ms BQ ping and ALERT poll between the 1 Hz checks; reads are CRC checked */
            hal_wdt_feed(); vTaskDelay(pdMS_TO_TICKS(10) ? pdMS_TO_TICKS(10) : 1);
            st_btn_ev_t e = st_btn_step(&btn, hal_button(), now_ms()); if (e == BTN_OFF) st_off_arm(&off, now_ms());   /* review M1: arm at once, before core_tick can take a close */
            if (e != BTN_NONE && ev != BTN_OFF) ev = e;                       /* an off is never overwritten by a later press in the same second */
#if CONFIG_BMS_CORE_BENCH
            if (e != BTN_NONE) { s_btn_any = true; s_idle_fire = false; }      /* any press restarts the idle timer and cancels a not-yet-armed auto-off (review 3) */
            bool idle_off = false;
            if (s_idle_fire && !off.pending && !s_ota_pending && !s_ota_busy) { s_idle_fire = false; { idle_off = true; st_off_arm(&off, now_ms()); printf("auto-off: idle time reached, switching the pack off (FW-2 B order)\n"); } }
            web_view(&h, &r, off.pending, e != BTN_NONE);
            const wc_cmd_t wc = web_tick();                                    /* a close, open or clear from the website, taken now or never (spec/web-control.md) */
            if (wc != WC_NONE) { s_btn_any = true; s_idle_fire = false; }      /* counts as use, like a press */
            const wc_req_t rq = wc_requests(wc, e, idle_off, s_core.state, off.pending, s_ota_pending, s_ota_busy);   /* no close while an off is pending (FW-2 B) */
            const char *const src = wc == WC_CLOSE || wc == WC_OPEN ? "web" : idle_off ? "auto-off" : "button";
            core_tick(&h, &r, rq.close, rq.off);
            const bool closing = rq.close && core_active();
            if (closing) note("close", src);
            if (rq.off) note("open", src);
            if (wc == WC_CLOSE) web_result(closing, closing ? "closing: precharge started" : s_core.why);   /* s_core.why: the guard's own reason */
            if (wc == WC_OPEN) web_result(rq.off, rq.off ? "opening" : wc_ref_name(WC_R_NOT_CLOSED));
            if (wc == WC_CLEAR) { wclr = true; wclr_t = now_ms(); wclr_epoch = s_wv.epoch; early = true; }   /* runs in this pass, below */
#endif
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
        static uint32_t alerts_seen; const bool edge = hal_bq_alert_count() != alerts_seen; alerts_seen = hal_bq_alert_count();
#if CONFIG_BMS_CORE_BENCH
        s_alert_read = alerts_seen;
#endif
        bool dsg_fault = false, al_ok = true; uint16_t al = 0; uint8_t ss[3] = {0};
        (void)edge; {                                                          /* Safety Status read EVERY loop, not only on ALERT: a standing CHG-side bit masks the edge of a DSG fault in the same group (UTC then UTD, OTC then OTD, COV then CUV; TRM 6.6; fixes review M3) */
            al_ok = hal_bq_alarm_read(&al, ss);
            const st_bq_class_t q = al_ok ? st_bq_class(ss[0], ss[1], ss[2]) : ST_BQ_DSG_FAULT;
            if (q == ST_BQ_DSG_FAULT) dsg_fault = true;
            else if (q == ST_BQ_CHG_STOP) {
#if CONFIG_BMS_CORE_BENCH
                if (!core_active())                                             /* review m1: with the core running, bq_chg_stop reaches charge() instead */
#endif
                h.set(h.ctx, OUT_CHG_RLY_EN | OUT_Q901 | OUT_PUMP_RUN, false);
                hal_bq_alarm_clear(al); }   /* was every loop: harmless with nothing driving, wrong with the core */
            else hal_bq_alarm_clear(al);
#if CONFIG_BMS_CORE_BENCH
            s_bq_dsg = q == ST_BQ_DSG_FAULT; s_bq_chg = q == ST_BQ_CHG_STOP; s_bq_any = !al_ok || ss[0] || ss[1] || ss[2];
#endif   /* charge stop. A standing bit does not re-latch (latches on the rising edge, TRM 6.6): hence the read every loop */
        }
#if CONFIG_BMS_CORE_BENCH
        if (s_core_t_cmd > t0) t0 = s_core_t_cmd;                               /* the core's last output change restarts the settle and weld grace */
        const st_cmd_t k = {.gv14 = s_core_outs & OUT_GV14_EN, .pre = s_core_outs & OUT_Q901, .chg_rly = s_core_outs & OUT_CHG_RLY_EN, .bq_alert = dsg_fault, .spi_bad = st_rate_bad(&rate), .ms_since_cmd = (int)((esp_timer_get_time() - t0) / 1000)};
#else
        const st_cmd_t k = {.bq_alert = dsg_fault, .spi_bad = st_rate_bad(&rate), .ms_since_cmd = (int)((esp_timer_get_time() - t0) / 1000)};
#endif
        const st_code_t c = st_monitor(&h, &r, k);
        if (c != E_NONE && c != logged) {
            int ma = 0; bool oc = false; h.shunt(h.ctx, &ma, &oc);
            int32_t v[4] = {ma, oc, r.shunt_misses, 0};                        /* raw shunt mA in the log (before calibration), so a bad cal can be seen afterwards */
            if (c == E_BQ) { if (al_ok) { v[0] = al; v[1] = ss[0]; v[2] = ss[1]; v[3] = ss[2]; } else { v[0] = -1; v[1] = v[2] = v[3] = -1; } }   /* -1 = alarm read failed */
            xSemaphoreTake(s_mx, portMAX_DELAY); st_log_add(&s_lg, (uint32_t)(esp_timer_get_time() / 1000000), (uint16_t)c, v); xSemaphoreGive(s_mx); logged = c; printf("fault %s\n", st_code_name(c));
            if (c == E_BQ && al_ok) hal_bq_alarm_clear(al);                    /* BQ latch cleared after the log; firmware latch E_BQ stays until re-qualified */
        }
#if CONFIG_BMS_CORE_BENCH
        if (s_core.state == PC_FAULT && s_core.fault != logged) { const int32_t v[4] = {s_core.fault, 0, 0, 0}; xSemaphoreTake(s_mx, portMAX_DELAY); st_log_add(&s_lg, (uint32_t)(esp_timer_get_time() / 1000000), (uint16_t)s_core.fault, v); xSemaphoreGive(s_mx); logged = s_core.fault; printf("core fault %s: %s\n", st_code_name(s_core.fault), s_core.why); }
        const bool x2 = st_needs_bq_shutdown(r.fault) || (s_core.state == PC_FAULT && st_needs_bq_shutdown(s_core.fault));   /* wiring review M2: the core's own E_X2 (OPENING) shuts down too, logged first */
#else
        const bool x2 = st_needs_bq_shutdown(r.fault);
#endif
        if (x2 && h.bq_shutdown) h.bq_shutdown(h.ctx);   /* logged first (spec 5); RETRIED every loop while E_X2 stands (spec review MAJOR 5: bench I6 may show one try isn't enough) */
#if CONFIG_BMS_CORE_BENCH
        if (core_active()) t_retry = esp_timer_get_time();                     /* the self-test precharge retry never runs while the core is using the contactor */
#endif
        bool retried = false;
        if (esp_timer_get_time() - t_retry >= 60000000 && (t_retry = esp_timer_get_time(), job_claim())) { retried = st_retry_precharge(&h, &r); job_release(); }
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
            s_mine.shown = st_btn_fault(&r, n ? &e[n - 1] : NULL); show_until = (now_ms() + BTN_SHOW_MS) | 1; printf("button: last fault %s\n", st_code_name(s_mine.shown));
        }
#if CONFIG_BMS_CORE_BENCH
        if (req && core_active()) { printf("/selftest refused: contactor in use (%s)\n", pc_state_name(s_core.state)); req = false; }
#endif
        bool rerun = req && !r.latched;                                       /* /selftest never clears a latch or re-runs over one (spec §7; fixes review M2) */
        if (req && r.latched) printf("/selftest refused: fault %s latched, clear it first\n", st_code_name(r.fault));
        if (ev == BTN_LONG) {                                                  /* spec 1.5: a latched fault needs a long press; E_BQ only once every cell is >= 3.00 V. The log keeps it */
            const char *why = ""; const bool ok = clear_fault(&h, &r, in, k, &why); if (ok) rerun = true;
            printf("button: clear%s: %s\n", ok ? "" : " refused", why);
        }
#if CONFIG_BMS_CORE_BENCH
        if (wclr) {                                                            /* website clear: everything is checked again here, and a press in this pass wins */
            web_view(&h, &r, off.pending, ev != BTN_NONE);
            const wc_ref_t w = wc_still(&s_wv, wclr_epoch, WC_CLEAR, wclr_t, now_ms()); const char *why = wc_ref_name(w);
            const bool ok = w == WC_OK && clear_fault(&h, &r, in, k, &why); if (ok) rerun = true;
            web_result_now(ok, why); printf("web: clear%s: %s\n", ok ? "" : " refused", why);
        }
        if (s_note_n && (!core_active() || s_core.state == PC_CLOSED)) { for (int i = 0; i < s_note_n; i++) printf("contactor: %s requested (%s) at %lu ms\n", s_note[i].what, s_note[i].src, (unsigned long)s_note[i].t_ms); s_note_n = 0; }
#endif
        bool ran = false;
        if (rerun) {                                                           /* /selftest or a cleared fault: only with the contactor open, checked again here */
            st_req_t q = st_selftest_allowed(in, k);
            if (q == ST_REQ_OK && !job_claim()) printf("selftest refused: firmware update running\n");
            else if (q == ST_REQ_OK) { hal_bq_balance(0); boot_test(&h, &r, &logged);   /* no bleed during the test's cell checks (balancing review m5) */ job_release(); ran = true; t0 = t_retry = esp_timer_get_time();
#if CONFIG_BMS_CORE_BENCH
                pc_bus_charged(&s_core, now_ms());
#endif
            }   /* P3 charges LOAD+: the E_WELD grace restarts */
            else printf("selftest refused: %s\n", st_req_name(q));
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
#endif
            if (h.bq_shutdown) h.bq_shutdown(h.ctx); }   /* FW-2 B: hold 10 s = pack off. ⚠️ bench I6: SHUTDOWN drops REG1, so the ESP32 goes down with it */
        s_mine.uptime_s = (uint32_t)(esp_timer_get_time() / 1000000); s_mine.shown_active = show_until && (int32_t)(show_until - now_ms()) > 0;
        {   /* front display (plan phase 7, core/pc_led): wakes 30 s on a press, a state change or a new fault; capped at 1 A by led_limit */
            static uint8_t fr[LED_N * 3]; static bool rail; static uint32_t woke; static int prev_fault = -1, prev_state = -1, soc10 = -1;
            int fc = r.latched ? (int)r.fault : 0, stn = 0;
#if CONFIG_BMS_CORE_BENCH
            if (!fc && s_core.state == PC_FAULT) fc = (int)s_core.fault;
            stn = (int)s_core.state; soc10 = pc_soc_pct10(&s_soc);
#endif
            if (ev != BTN_NONE || fc != prev_fault || stn != prev_state || prev_fault < 0) woke = now_ms();
            if (ran || retried) rail = false;                      /* a self-test or precharge retry drives the LED rail itself and ends with it off (LED review M1) */
            if (now_ms() - woke > 2u * LED_AWAKE_MS) woke = now_ms() - 2u * LED_AWAKE_MS;   /* keep the gap small: no false wake when ms wraps after 49.7 days */
            prev_fault = fc; prev_state = stn;
            const led_in_t li = {.now_ms = now_ms(), .woke_ms = woke, .shown_active = s_mine.shown_active && s_mine.shown != E_NONE, .shown_code = (int)s_mine.shown, .fault_code = fc, .soc_pct10 = soc10};
            int code = 0; const led_mode_t md = led_pick(&li, &code);
            if (md == LED_OFF) { if (rail) h.led(h.ctx, false, false); rail = false; }
            else {
                if (!rail) { h.led(h.ctx, true, false); rail = true; }      /* rail on sends one black frame first */
                if (md == LED_SHOW_FAULT) led_fault_frame(fr, code, 120); else led_soc_frame(fr, (soc10 + 5) / 10, 60);   /* levels ⚠️ until the diffuser is seen */
                hal_led_frame(fr);
            }
        }
        xSemaphoreTake(s_mx, portMAX_DELAY); s_pub = r; s_info = s_mine; xSemaphoreGive(s_mx);
    }
}
