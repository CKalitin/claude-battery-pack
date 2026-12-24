/* Bring-up console (CONFIG_BMS_BRINGUP; spec ../../spec/bringup-fw.md; steps from pcb's bringup.md). NOT RUN ON HARDWARE.
   Every output, REG2 and OTP command asks ../selftest/st_bringup.c first; bu_tick runs every 10 ms and is the only thing that keeps an output on.
   No Wi-Fi in this build. A FAIL in a "stop" step (7, 14) halts every gated command until reset. */
#include "st_cal.h"
#include "pc_temp.h"
bool cal_nvs_load(cal_blob_t *c); bool cal_nvs_save(const cal_blob_t *c);
static cal_blob_t s_cal;
#include "sdkconfig.h"
#if CONFIG_BMS_BRINGUP
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "driver/usb_serial_jtag.h"
#include "esp_system.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "pack_core.h"
#include "selftest.h"
#include "st_bringup.h"
st_hal_t hal_esp(void);
bool hal_bq_alarm_read(uint16_t *alarm, uint8_t ss[3]);
bool hal_pump_ms(int ms); bool hal_bq_alert(void); bool hal_bq_alarm_clear(uint16_t bits);
bool hal_bu_blind_spi(void); bool hal_bu_sub_read(uint16_t sub, uint8_t *d, int n); bool hal_bu_sub_write2(uint16_t sub, uint16_t v); bool hal_bu_cfg(bool enter); bool hal_bu_key(uint16_t k);
bool hal_bu_dm_write(uint16_t a, uint16_t v, uint8_t n); bool hal_bu_dm_read(uint16_t a, uint16_t *v); size_t hal_bu_rows(void); void hal_bu_row(size_t i, uint16_t *a, uint16_t *v, uint8_t *n);
bool hal_bu_i16(uint8_t a, int *v); void hal_bu_out(int which, bool on); void hal_bu_all_low(void); void hal_bu_pre_static(void); int hal_bu_adc(int ch); uint8_t hal_bu_inputs(void);
#ifndef CONFIG_BMS_BRINGUP_OTP
#define CONFIG_BMS_BRINGUP_OTP 0
#endif
static uint32_t now_ms(void) { return (uint32_t)(esp_timer_get_time() / 1000); }
static st_hal_t s_h; static bu_t s_b; static bu_in_t s_in; static int s_halt;   /* s_halt = step that stopped the run, 0 = none */
static int s_stack_mv, s_load_mv;
static int s_pre_gap = 1 << 30, s_pre_max = 0; static bool s_pre_static;   /* s_pre_max: highest LOAD+ seen in a static run */   /* s_pre_gap: smallest B+ - LOAD+ seen during the burst (review M5) */
static esp_timer_handle_t s_wd;                              /* backstop (review minor): an esp_timer drops every output 50 ms past its cap even if this loop hangs */
static void wd_fire(void *a) { (void)a; hal_bu_all_low(); }   /* esp_timer task: may land in the middle of the loop's own pump calls, see pump_stop in hal_esp.c */
static bool wd_init(void) { const esp_timer_create_args_t c = {.callback = wd_fire, .name = "bu_wd"}; return esp_timer_create(&c, &s_wd) == ESP_OK && s_wd; }
static bool wd_arm(uint32_t cap_ms) { esp_timer_stop(s_wd); return esp_timer_start_once(s_wd, (uint64_t)(cap_ms + 50) * 1000) == ESP_OK; }
_Static_assert(BU_BUS_GAP_MV == PC_PRE_DONE_GAP_MV && BU_BUS_OVER_MV == PC_LOAD_OVER_MV && BU_BUS_MIN_MV == PC_MIN_STACK_MV, "out gv14 uses the core's limits");
static void sample(void) {                                   /* cells, stack (B+), LOAD+, ALERT: every 100 ms and before each gated command */
    st_sample_t s; s_in.sample_ok = s_h.sample(s_h.ctx, &s);
    if (s_in.sample_ok) { for (int i = 0; i < 4; i++) s_in.cell_mv[i] = s.cell_mv[i]; s_in.stack_mv = s_stack_mv = s.pack_mv; s_in.load_mv = s_load_mv = s.load_mv; }
    s_in.bus_fresh = false;
    s_in.alert = hal_bq_alert();                               /* ALERT pin low */
    int bs = 0; const bool bo = s_in.sample_ok && hal_bu_i16(0x12, &bs);
    if (bu_link(&s_b, s_in.sample_ok, bo, bs)) printf("%s: simulator check, device number and RAM trial again\n", bo ? "BQ reset seen (POR)" : "BQ reading lost");
}
static bool cfg_exit(void) {                                 /* the only way out of CONFIG_UPDATE here: leaving clears POR, so a reset must be noticed first */
    int bs = 0; const bool bo = hal_bu_i16(0x12, &bs), held = bu_cfg_held(&s_b, bo, bs), out = hal_bu_cfg(false);
    if (!held) printf("BQ reset or lost during CONFIG_UPDATE: simulator check, device number and RAM trial again\n");
    return held && out;
}
static bu_res_t out_req(bu_out_t o) {                        /* every output of this console asks here. GV14: LOAD+ and B+ from a PACK scan that started after the command */
    if (o == BU_GV14) { vTaskDelay(pdMS_TO_TICKS(PC_GATE_WAIT_MS)); sample(); int bs = 0; const bool bo = hal_bu_i16(0x12, &bs); bu_bus_read(&s_in, bo, bs); }
    bu_res_t r = bu_out_req(&s_b, o, &s_in, now_ms());
    if (r == BU_REF_BUS) printf("LOAD+ %d mV, B+ %d mV%s; needed: B+ - %d to B+ + %d mV, B+ at least %d mV\n", s_in.load_mv, s_in.stack_mv, s_in.bus_fresh ? "" : " (old readings: BQ asleep or in CONFIG_UPDATE)", BU_BUS_GAP_MV, BU_BUS_OVER_MV, BU_BUS_MIN_MV);
    if (r == BU_OK && !wd_arm(bu_cap_ms(o))) { bu_off(&s_b, now_ms()); r = BU_REF_WD; }
    return r;
}
static void rise_check(bool otp) {                             /* pcb 2026-12-16 (review M3): balance cell 1, cells 2-4 must each rise >= 0.5 V within 2 s behind the
                                                               4 × 1 kΩ simulator (real cells < 10 mV). Run before the RAM trial (BQ default COV 4.35 V, TRM 0x9278 = 86 × 50.6 mV);
                                                               after it, a COV trip during the check proves a ~1 kΩ source. Latched until a BQ reset (POR). */
    /* POR is cleared first, by leaving CONFIG_UPDATE (TRM 12.2.16), so that a reset during the check shows. ⚠️ leaving re-applies REG12: REG2 is back at its stored setting */
    int bs = 0; bool bo = hal_bu_cfg(true) && hal_bu_i16(0x12, &bs); bu_link(&s_b, true, bo, bs); hal_bu_cfg(false);
    /* a blank BQ sleeps here (Power Config 0x2982 bit 8; no sense resistor, so about 0 mA) and then measures only every 5 s: SLEEP_DISABLE, after the exit above because that may load the default
       again ⚠️, then up to about 1 s to new data (TRM 7.3). This runs after every BQ reset, since a reset clears the proof. sample() sees a reset during the wait */
    bo = hal_bu_key(0x009A); for (int k = 0; k < BU_WAKE_MS / 100; k++) { vTaskDelay(pdMS_TO_TICKS(100)); sample(); }
    bs = 0; bo = hal_bu_i16(0x12, &bs) && bo;
    if (!bu_awake(bo, bs)) { printf("simulator check refused: BQ %s (0x12 = 0x%04X), so its readings may be old\n", !bo ? "does not answer" : bs & 0x08 ? "was reset" : bs & 0x01 ? "is in CONFIG_UPDATE" : "still allows SLEEP", bs & 0xFFFF); return; }
    static const uint8_t C[3] = {0x16, 0x18, 0x32}; int a[3], r[3] = {-1, -1, -1}; bool cov = false, base = true;
    for (int i = 0; i < 3; i++) base = hal_bu_i16(C[i], &a[i]) && base;
    uint16_t al = 0, thr = 0; uint8_t ss[3] = {0xFF, 0xFF, 0xFF}, seen[3] = {0}; bool rd = hal_bq_alarm_read(&al, ss);
    const bool clean0 = rd && !ss[0] && !ss[1] && !ss[2] && !hal_bq_alert();
    if (!clean0 && !otp) { printf("simulator check refused: safety A 0x%02X B 0x%02X C 0x%02X, ALERT %s before it began\n", ss[0], ss[1], ss[2], hal_bq_alert() ? "low" : "high"); return; }   /* the OTP path allows a standing alarm, see bu_otp_req */
    const bool cov_usable = rd && !(ss[0] & 0x08) && hal_bu_dm_read(0x9278, &thr) && (int)(thr & 0xFF) * 506 / 10 > BU_CELL_FIT_MV;
        /* re-review M1: a COV trip proves a ~1 kΩ source only if COV was clear before balancing and its threshold is above the cells-fitted limit
           (after OTP, COV is 72 × 50.6 = 3643 mV: resting real cells could trip it on their own). Otherwise only the rise counts. */
    if (base && hal_bu_sub_write2(0x0083, 0x0001)) {          /* CB_ACTIVE_CELLS: cell 1 (TRM p.85: up to ~1 s to act) */
        for (int k = 0; k < 20; k++) {
            vTaskDelay(pdMS_TO_TICKS(100)); bool all = true;
            for (int i = 0; i < 3; i++) { int v; if (hal_bu_i16(C[i], &v)) r[i] = v - a[i]; if (r[i] < BU_SIM_RISE_MV) all = false; }
            rd = hal_bq_alarm_read(&al, ss) && rd; for (int i = 0; i < 3; i++) seen[i] |= ss[i];
            if (cov_usable && (ss[0] & 0x08)) cov = true;   /* Safety Status A bit 3 = COV (TRM table 5-2) */
            if (all || cov) break;
        }
    }
    hal_bu_sub_write2(0x0083, 0x0000);                       /* balancing off whatever happened */
    for (int k = 0; k < BU_COV_WAIT_MS / 100; k++) {          /* until the cells are back and every bit is gone: after OTP the check's own rise trips COV (3643 mV) */
        vTaskDelay(pdMS_TO_TICKS(100)); rd = hal_bq_alarm_read(&al, ss) && rd; for (int i = 0; i < 3; i++) seen[i] |= ss[i];
        sample(); bu_in_t x = s_in; x.alert = false; if (k >= 9 && !ss[0] && !ss[1] && !ss[2] && bu_safe(&x) == BU_OK) break;   /* at least 1 s: balancing takes that long to stop */
    }
    bo = hal_bu_i16(0x12, &bs);
    if (bo && !(bs & 0x08) && rd) bu_sim_mark(&s_b, r, cov);  /* a reset or a lost reading during the check proves nothing */
    if (hal_bq_alert() && bu_cov_own(clean0, s_b.sim_ok, seen, ss, al, &s_in)) {
        hal_bq_alarm_clear(al); if (!hal_bq_alarm_read(&al, ss) || ss[0] || ss[1] || ss[2]) bu_sim_clear(&s_b);   /* a new fault between the reading and the clear would no longer pull ALERT */
        else printf("  COV came from this check: ALERT cleared\n");
    } else if (seen[0] || seen[1] || seen[2]) printf("  safety bits during the check: A 0x%02X B 0x%02X C 0x%02X, not cleared\n", seen[0], seen[1], seen[2]);
    printf("simulator check: cells 2-4 rose %d %d %d mV%s: %s\n", r[0], r[1], r[2], cov ? " (COV tripped)" : "", s_b.sim_ok ? "simulator, latched until a BQ reset" : "NOT proven: refused");
}
static bool gate(void) {                                     /* rule 4 with a fresh drop; prints the reason */
    if (s_halt) { printf("refused: halted after a FAIL in step %d; reset to continue\n", s_halt); return false; }
    sample(); if (!s_b.sim_ok && bu_safe(&s_in) == BU_OK) rise_check(false);
    sample(); const bu_res_t r = bu_gate(&s_b, &s_in);
    printf("cells %d %d %d %d mV, stack %d mV: %s\n", s_in.cell_mv[0], s_in.cell_mv[1], s_in.cell_mv[2], s_in.cell_mv[3], s_in.stack_mv, bu_res_name(r));
    return r == BU_OK;
}
static void judge(int step, const char *what, int v) {
    const bu_win_t *w = bu_win(step, what); if (!w) { printf("  %s = %d\n", what, v); return; }
    const bool ok = bu_pass(w, v); printf("  %s = %d  [%d..%d] %s\n", what, v, w->lo, w->hi, ok ? "PASS" : "FAIL");
    if (!ok && w->stop) { s_halt = step; hal_bu_all_low(); bu_off(&s_b, now_ms()); printf("STOP: step %d failed; every gated command is refused until reset\n", step); }
}
static bool ram_rows(bool print) {                           /* inside CONFIG_UPDATE: write every §7.3 row in order (Vcell Mode first), then read each back */
    bool all = true;
    all = hal_bu_dm_write(0x9236, 0xED, 1) && all;                      /* review M4: bringup.md step 8 / bq76952.md §7.3: REG12 Config 0xED first, then 0xFD (the table row) */
    for (size_t i = 0; i < hal_bu_rows(); i++) { uint16_t a, v, r = 0; uint8_t n; hal_bu_row(i, &a, &v, &n); const bool w = hal_bu_dm_write(a, v, n); all = all && w; (void)r; }
    for (size_t i = 0; i < hal_bu_rows(); i++) {
        uint16_t a, v, r = 0; uint8_t n; hal_bu_row(i, &a, &v, &n); const bool ok = hal_bu_dm_read(a, &r) && r == v; all = all && ok;
        if (print || !ok) printf("  0x%04X wrote 0x%0*X read 0x%0*X %s\n", a, n * 2, v, n * 2, r, ok ? "ok" : "MISMATCH");
    }
    return all;
}
#if CONFIG_BMS_RESET_TEST
#include "driver/gpio.h"
#include "pins.h"
static portMUX_TYPE s_crash_mx = portMUX_INITIALIZER_UNLOCKED;
static void crash_cpu1(void *a) { (void)a; portENTER_CRITICAL(&s_crash_mx); gpio_set_level(P_SH_NSS, 0); for (;;) { } }
/* The output is on into its test load; SH_NSS (J202 pin 6, idle high, shunt unplugged) falls at the moment of the crash: the scope's trigger. */
static void crash(int how) {
    if (how == CR_CS1) { xTaskCreatePinnedToCore(crash_cpu1, "crash", 2048, NULL, 20, NULL, 1); for (;;) vTaskDelay(1); }   /* CPU 1 stuck with interrupts off, CPU 0 alive */
    if (how == CR_CS0) portENTER_CRITICAL(&s_crash_mx);                      /* interrupts off up to level 3: the interrupt watchdog's first stage (level 4) still gets through */
    if (how == CR_CORE) XTOS_SET_INTLEVEL(XCHAL_NUM_INTLEVELS);              /* level 4 off too: only the watchdog's second stage is left, a reset by hardware */
    gpio_set_level(P_SH_NSS, 0);
    if (how == CR_ABORT) abort();
    if (how == CR_OTA) vTaskDelay(pdMS_TO_TICKS(500));                       /* as web.c after an update: 0.5 s for the answer, then the restart */
    if (how == CR_OTA || how == CR_RESTART) esp_restart();
    for (;;) { }                                                             /* loop: the task watchdog (1 s) */
}
#endif
static bool quick(bu_cmd_t c) { return c == BU_C_STOP || c == BU_C_LED_OFF || c == BU_C_IN || c == BU_C_ADC || c == BU_C_RD || c == BU_C_BQ_ST || c == BU_C_AC || c == BU_C_IMD || c == BU_C_CAL_SHOW; }
static void cmd(const bu_line_t *l) {
    const uint32_t t = now_ms();
    if (s_b.on != BU_NONE && !quick(l->c)) { printf("refused: an output is on (cap %lu ms); `stop` first. Only in, adc, rd, bq st, ac, imd run meanwhile\n", (unsigned long)bu_cap_ms(s_b.on)); return; }   /* review M1: nothing that blocks may run while a cap is being enforced */
    switch (l->c) {
    case BU_C_IN: { const uint8_t i = hal_bu_inputs(); printf("SNS_GV14 %d SNS_RLY %d LED_FLT_N %d INV_STATE %d GV14_EN_RB %d button %d\n", !!(i & IN_SNS_GV14), !!(i & IN_SNS_RLY),
                     !!(i & IN_LED_FLT_N), !!(i & IN_INV_STATE), !!(i & IN_GV14_EN_RB), s_h.button_held(s_h.ctx)); break; }
    case BU_C_ADC: sample(); printf("IMD %d NTC4 %d NTC5 %d TH1301 %d AC %d mV; stack %d LOAD+ %d mV (BQ, %s)\n", hal_bu_adc(0), hal_bu_adc(5), hal_bu_adc(6), hal_bu_adc(7), hal_bu_adc(8),
                       s_stack_mv, s_load_mv, s_in.sample_ok ? "ok" : "no sample");
                   { const int rail = cal_get(&s_cal, CAL_RAIL_3V3_MV, NULL); bool m; const int off = cal_get(&s_cal, CAL_BOARD_NTC_OFFSET_DC, &m);   /* for the cal checklist (bringup-fw.md) */
                     const int t[3] = {pc_dc_from_esp_mv_rail(hal_bu_adc(5), rail), pc_dc_from_esp_mv_rail(hal_bu_adc(6), rail), pc_dc_from_esp_mv_rail(hal_bu_adc(7), rail)};
                     printf("  NTC4 %d NTC5 %d TH1301 %d (0.1 C, rail %d mV, -32768 = bad); box air %d%s\n", t[0], t[1], t[2], rail, t[2] == PC_T_BAD || !m ? PC_T_BAD : t[2] + off, m ? "" : " (ntc_off not measured)"); }
                   break;
    case BU_C_RD: { uint16_t v = 0; const bool ok = hal_bu_dm_read((uint16_t)l->n, &v); printf("0x%04X = 0x%04X %s\n", l->n, v, ok ? "" : "(read failed)"); break; }
    case BU_C_BQ_ID: { bu_sim_clear(&s_b);                      /* first: the setup below leaves CONFIG_UPDATE and so wipes POR, the evidence of a BQ reset (safety hunt A) */
                       uint8_t d[2] = {0}; const bool sw = hal_bu_blind_spi(), ok = hal_bu_sub_read(0x0001, d, 2); const int dn = ok ? d[0] | d[1] << 8 : -1;
                       printf("blind SPI setup %s; DEVICE_NUMBER %s\n", sw ? "sent" : "failed", ok ? "read" : "not read"); bu_mark_id(&s_b, dn); judge(7, "device number", dn);
                       int bs = 0, sec = -1;                                      /* Battery Status SEC1:0: 1 FULLACCESS, 2 UNSEALED, 3 SEALED, 0 not loaded */
                       if (hal_bu_i16(0x12, &bs)) sec = (bs >> 8) & 3;
                       if (sec != 1 && sec >= 0) { hal_bu_key(0x0414); hal_bu_key(0x3672); vTaskDelay(pdMS_TO_TICKS(10)); hal_bu_key(0xFFFF); hal_bu_key(0xFFFF); vTaskDelay(pdMS_TO_TICKS(10));   /* TRM defaults 0x9257-0x925D: unseal, then full access (pcb) */
                                                   if (hal_bu_i16(0x12, &bs)) sec = (bs >> 8) & 3;
                                                   printf("default keys sent\n"); }
                       bu_mark_sec(&s_b, sec); printf("security %d (%s)\n", sec, sec == 1 ? "FULLACCESS" : "NOT FULLACCESS: data memory and OTP refused"); break; }
    case BU_C_BQ_RAM: { if (!s_b.full_ok) { printf("refused: run `bq id` first (FULLACCESS needed)\n"); break; } if (!gate()) break; if (!hal_bu_cfg(true)) { printf("SET_CFGUPDATE failed\n"); break; }
                        bool all = ram_rows(true); all = cfg_exit() && all; bu_mark_ram(&s_b, all);
                        printf("RAM trial: %s. Now check bringup.md step 8 with the meter (REG2, DDSG/DCHG, NTC open, tap low)\n", all ? "every row read back" : "FAILED (no OTP this power-up)"); break; }
    case BU_C_BQ_ST: { uint16_t al = 0; uint8_t ss[3] = {0}; const bool ok = hal_bq_alarm_read(&al, ss); int fet = -1; hal_bu_i16(0x7F, &fet);
                       printf("%s alarm 0x%04X safety A 0x%02X B 0x%02X C 0x%02X FET status 0x%02X\n", ok ? "" : "(read failed)", al, ss[0], ss[1], ss[2], fet & 0xFF); break; }
    case BU_C_OTP_CHECK: case BU_C_OTP_WRITE: {
        const bool wr = l->c == BU_C_OTP_WRITE; if (s_halt) { printf("refused: halted\n"); break; }
        sample(); if (!s_b.sim_ok) rise_check(true);
        int c0 = -1;
        bu_res_t r = bu_otp_req(&s_b, &s_in, CONFIG_BMS_BRINGUP_OTP, wr ? l->otp_confirm : true, s_stack_mv, 0x80);   /* every gate except the check byte, before CONFIG_UPDATE */
        printf("B+ %d mV: %s\n", s_stack_mv, bu_res_name(r));
        if (r != BU_OK) break;
        sample(); r = bu_otp_req(&s_b, &s_in, CONFIG_BMS_BRINGUP_OTP, wr ? l->otp_confirm : true, s_stack_mv, 0x80);   /* re-review m2: fresh B+ right before CONFIG_UPDATE */
        if (r != BU_OK) { printf("B+ %d mV: %s\n", s_stack_mv, bu_res_name(r)); break; }
        if (!hal_bu_cfg(true)) break;
        if (!ram_rows(false)) { printf("rows did not read back: no OTP\n"); cfg_exit(); break; }
        uint8_t d[1] = {0}; if (hal_bu_sub_read(0x00A0, d, 1)) c0 = d[0];
        /* B+ is the reading taken just before CONFIG_UPDATE: the BQ stops measuring inside it (TRM §7.6) */
        { int bs = 0; const bool bo = hal_bu_i16(0x12, &bs); bu_cfg_held(&s_b, bo, bs); }   /* a reset since the checks: refused below */
        r = bu_otp_req(&s_b, &s_in, CONFIG_BMS_BRINGUP_OTP, wr ? l->otp_confirm : true, s_stack_mv, c0); printf("OTP_WR_CHECK byte 0 = 0x%02X: %s\n", c0 & 0xFF, bu_res_name(r));
        if (wr && r == BU_OK) { uint8_t res[1] = {0}; const bool ok = hal_bu_sub_read(0x00A1, res, 1); printf("OTP_WRITE: %s (0x%02X)\n", ok && (res[0] & 0x80) ? "OK" : "FAILED", res[0]); }
        cfg_exit(); if (wr) printf("power off >= 5 s, then bringup.md step 10\n"); break; }
    case BU_C_REG2WRONG: { if (!s_b.full_ok) { printf("refused: run `bq id` first (FULLACCESS needed)\n"); break; } if (!gate()) break; { const bu_res_t q = out_req(BU_PRE); if (q != BU_OK) { printf("refused: %s (the boot test runs a precharge pulse)\n", bu_res_name(q)); break; } bu_off(&s_b, now_ms()); s_b.pre_used = false; }   /* re-review m1: check cooling before touching RAM */
                           if (!hal_bu_cfg(true)) break;   /* gate() also checks the halt */
                           const bool w = hal_bu_dm_write(0x9236, 0x0D, 1); if (!cfg_exit()) break;
                           printf("REG12 Config 0x0D in RAM: %s; boot test (expect E_OTP_REG2, no pulse, no close):\n", w ? "written" : "FAILED"); }
        __attribute__((fallthrough));                        /* run the boot test */
    case BU_C_TEST: { static st_report_t r; static char j[2048];
                      if (l->c == BU_C_TEST && !gate()) break;                 /* review M2: halt, cells and ALERT as for any gated command (reg2wrong gated above) */
                      const bu_res_t q = out_req(BU_PRE); if (q != BU_OK) { printf("boot test refused: %s (it runs a precharge pulse)\n", bu_res_name(q)); break; }
                      bu_off(&s_b, now_ms()); hal_bu_all_low(); esp_timer_stop(s_wd);   /* or the backstop lands in the self-test's own pulses */ st_boot(&s_h, &r); bu_off(&s_b, now_ms());   /* the self-test's own P-steps count as a precharge: 10 s cooling from its end */ bu_sim_clear(&s_b);   /* the self-test leaves CONFIG_UPDATE several times: a BQ reset in it would go unseen */ st_json(&r, j, sizeof j); printf("%s\n", j); break; }
    case BU_C_REG2_ON: case BU_C_REG2_OFF: if (gate()) printf("REG2 %s: %s\n", l->c == BU_C_REG2_ON ? "on" : "off", s_h.reg2(s_h.ctx, l->c == BU_C_REG2_ON) ? "sent" : "FAILED"); break;
    case BU_C_OUT: case BU_C_PRE: case BU_C_LED_ON: {
        if (!gate()) break;
        const bu_res_t r = out_req(l->out);
        printf("%s: %s (cap %lu ms)\n", l->out == BU_PRE ? "Q901 + pump" : l->out == BU_GV14 ? "GV14_EN" : l->out == BU_RLY ? "CHG_RLY_EN" : "LED_EN", bu_res_name(r), (unsigned long)bu_cap_ms(l->out));
        if (r == BU_OK) { s_pre_static = l->c == BU_C_PRE && l->n == 1;
                          if (s_pre_static) hal_bu_pre_static(); else hal_bu_out(l->out, true); }
        break; }
    case BU_C_CRASH:
#if CONFIG_BMS_RESET_TEST
        if (!gate()) break;
        { const bu_res_t r = out_req(l->out); printf("crash test: %s\n", bu_res_name(r)); if (r != BU_OK) break; }
        hal_bu_out(l->out, true); vTaskDelay(pdMS_TO_TICKS(100)); crash(l->n);
#else
        printf("not in this build (esp/mkbuild.sh rt)\n");
#endif
        break;
    case BU_C_LED_OFF: case BU_C_STOP: bu_off(&s_b, t); hal_bu_all_low(); printf("all outputs low\n"); break;
    case BU_C_NTC: { int v[3] = {0, 0, 0}; static const uint8_t TS[3] = {0x70, 0x74, 0x6C}; static const char *const N[3] = {"BQ TS1 0.1C", "BQ TS3 0.1C", "BQ DFETOFF 0.1C"};
                     judge(12, "TH1301 mV", hal_bu_adc(7)); judge(12, "NTC4 mV", hal_bu_adc(5)); judge(12, "NTC5 mV", hal_bu_adc(6));
                     for (int i = 0; i < 3; i++) { if (hal_bu_i16(TS[i], &v[i])) judge(12, N[i], v[i] - 2731); else printf("  %s: read failed\n", N[i]); } break; }   /* BQ temperatures are 0.1 K */
    case BU_C_AC: { const int mv = hal_bu_adc(8); printf("AC_SENSE ADC %d mV; judge against the supply you set:\n", mv);
                    judge(16, "AC_SENSE ADC mV at 14.6 V", mv); judge(16, "AC_SENSE ADC mV at 7.3 V", mv); judge(16, "AC_SENSE ADC mV at 0 V", mv); break; }
    case BU_C_INV: { if (!s_h.inv_command) { printf("K1101 not fitted in this build (CONFIG_BMS_K1101_FITTED)\n"); break; } if (!gate()) break; if (s_b.no_wd) { printf("refused: %s\n", bu_res_name(BU_REF_WD)); break; } int bad = 0;
                     s_h.inv_command(s_h.ctx, true); vTaskDelay(pdMS_TO_TICKS(50));   /* pcb: one RESET first, the relay may arrive flipped by shipping */
                     for (int i = 0; i < l->n; i++) { const bool on = !(i & 1);   /* on = RESET = inverter on = INV_STATE high; off = SET = remote off = INV_STATE low; IN_INV_STATE bit set = pin low */ s_h.inv_command(s_h.ctx, on); vTaskDelay(pdMS_TO_TICKS(20)); if (!!(hal_bu_inputs() & IN_INV_STATE) != !on) bad++; }
                     s_h.inv_command(s_h.ctx, false); printf("inverter remote: %d pulses, %d mismatches %s\n", l->n, bad, bad ? "FAIL" : "PASS"); break; }   /* ⚠️ INV_STATE polarity: pcb */
    case BU_C_SHUNT: for (int i = 0; i < 20; i++) { int ma = 0; bool oc = false; const bool ok = s_h.shunt(s_h.ctx, &ma, &oc); printf("  %s raw %d mA, calibrated %ld mA, OC %d\n", ok ? "frame" : "no frame", ma, (long)cal_shunt_ma(&s_cal, ma), oc);   /* raw is what cal shunt_off/shunt_gain are worked out from */ vTaskDelay(pdMS_TO_TICKS(50)); } break;
    case BU_C_CAL_SHOW: { bool m; for (int i = 0; i < CAL_N; i++) { const int32_t v = cal_get(&s_cal, (cal_id_t)i, &m); printf("%-11s %ld %s%s\n", CAL_FIELDS[i].name, (long)v, CAL_FIELDS[i].unit, m ? "" : " (default, not measured)"); } break; }
    case BU_C_CAL_SET: case BU_C_CAL_CLEAR: {                                /* not quick: an NVS write stalls the flash, so never while an output is on */
        cal_blob_t t = s_cal; const bool ok = l->c == BU_C_CAL_SET ? cal_set(&t, l->name, (int32_t)l->val) : cal_clear(&t, l->name);
        if (!ok) { printf("cal: refused (unknown name or out of range; cal show lists them)\n"); break; }
        if (!cal_nvs_save(&t)) { printf("cal: NVS write failed, nothing changed\n"); break; }
        s_cal = t; printf("cal: %s saved\n", l->name); break; }
    case BU_C_IMD: printf("IMD ADC %d mV (r0 not stored: no alarm in this build)\n", hal_bu_adc(0)); break;
    case BU_C_SHUT: {                                         /* bench check 28: soft shutdown with TS2 held low. RST_SHUT 1.2 s (bq_shutdown feeds the watchdog), then what is left */
        bu_off(&s_b, t); hal_bu_all_low(); bu_sim_clear(&s_b); vTaskDelay(pdMS_TO_TICKS(50)); s_h.bq_shutdown(s_h.ctx);
        for (int i = 0; i < 2; i++) { vTaskDelay(pdMS_TO_TICKS(i ? 1000 : 100)); int bs = 0; const bool a = hal_bu_i16(0x12, &bs);
                                      printf("RST_SHUT released %s ago: BQ %s (0x12 = 0x%04X), SNS_GV14 %d\n", i ? "1.1 s" : "0.1 s", a ? "answers" : "silent", bs & 0xFFFF, !!(hal_bu_inputs() & IN_SNS_GV14)); }
        break; }
    case BU_C_OFF: printf("BQ SHUTDOWN: the board goes dark (bringup.md step 21: measure B+ current)\n"); hal_bu_all_low(); vTaskDelay(pdMS_TO_TICKS(50)); s_h.bq_shutdown(s_h.ctx); break;
    default: break;
    }
}

static void step_pre(uint32_t t0, uint32_t t) {               /* while Q901 runs: re-arm the pump every 20 ms (the burst is 45 ms, so two late passes leave no gap); at the cap judge LOAD+ (step 14) */
    if (s_pre_static) { if (s_in.sample_ok && s_load_mv > s_pre_max) s_pre_max = s_load_mv; return; }   /* static pump: no re-arm */
    static uint32_t last; if (t - last >= PC_PUMP_REARM_MS) { last = t; hal_pump_ms(45); }
    if (s_in.sample_ok && s_stack_mv - s_load_mv < s_pre_gap) s_pre_gap = s_stack_mv - s_load_mv;
    (void)t0;                                                /* ⚠️ LOAD+ is the BQ PACK-pin reading (189 ms refresh): the step-14 verdict uses the last 100 ms sample */
}
void bringup_main(void) {
    cal_nvs_load(&s_cal);
    s_h = hal_esp(); hal_bu_all_low(); bu_init(&s_b); s_b.no_wd = !wd_init();
    usb_serial_jtag_driver_config_t uc = USB_SERIAL_JTAG_DRIVER_CONFIG_DEFAULT(); usb_serial_jtag_driver_install(&uc);
    printf("\nbringup console (fw/spec/bringup-fw.md), reset reason %d, OTP build %d. Commands: in adc rd bq-id bq-ram bq-st otp-check otp-write ntc test reg2 out pre led ac inv shunt imd off shut stop\n",
           (int)esp_reset_reason(), CONFIG_BMS_BRINGUP_OTP);
    char line[64]; int k = 0; uint32_t t_s = 0; bu_out_t was = BU_NONE;
    for (;;) {
        uint8_t c; while (usb_serial_jtag_read_bytes(&c, 1, 0) == 1) {
            if (c == '\r' || c == '\n') { line[k] = 0; if (k) { bu_line_t l; if (bu_parse(line, &l)) cmd(&l); else printf("? %s\n", line); } k = 0; }
            else if (k < (int)sizeof line - 1) line[k++] = (char)c;
        }
        const uint32_t t = now_ms();
        if (t - t_s >= (s_b.on == BU_PRE ? 20u : 100u)) { t_s = t; sample(); }   /* faster during precharge so the LOAD+ rise is caught */
        const uint32_t on_t = s_b.on_t; const bu_out_t on = bu_tick(&s_b, &s_in, t);   /* the only thing that keeps an output on */
        if (on == BU_PRE) step_pre(on_t, t);
        if (was != BU_NONE && on == BU_NONE) {
            hal_bu_all_low(); printf("%s off (%s)\n", was == BU_PRE ? "Q901 + pump" : "output", t - on_t >= bu_cap_ms(was) ? "cap" : "cells, ALERT or no sample");
            if (was == BU_PRE && t - on_t >= bu_cap_ms(was)) { if (s_pre_static) judge(14, "LOAD+ pump static mV", s_pre_max); else judge(14, "LOAD+ below B+ at 500 ms mV", s_pre_gap); }   /* reached B+ - 1 V at any 100 ms sample inside the 500 ms (BQ PACK pin: 189 ms refresh) */
            if (was == BU_PRE) { s_pre_gap = 1 << 30; s_pre_max = 0; s_pre_static = false; }
        }
        was = on; vTaskDelay(1);
    }
}
#endif
