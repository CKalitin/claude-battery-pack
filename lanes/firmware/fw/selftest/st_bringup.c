#include <string.h>
#include <stdlib.h>
#include "st_bringup.h"
#include "selftest.h"
void bu_init(bu_t *b) { memset(b, 0, sizeof *b); }
uint32_t bu_cap_ms(bu_out_t o) {
    switch (o) { case BU_PRE: return BU_CAP_PRE_MS; case BU_GV14: return BU_CAP_GV14_MS; case BU_RLY: return BU_CAP_RLY_MS; case BU_LED: return BU_CAP_LED_MS; default: return 0; }
}
int bu_inv_n(int n) { return n < 1 ? 1 : n > 1000 ? 1000 : n; }
static bool eq(const char *a, const char *b) { return strcmp(a, b) == 0; }
bool bu_parse(const char *line, bu_line_t *l) {
    char w[3][32] = {{0}}; int k = 0; memset(l, 0, sizeof *l);
    for (const char *p = line; *p && k < 3;) {                            /* up to three words; anything longer is not a command */
        while (*p == ' ' || *p == '\t' || *p == '\r' || *p == '\n') p++;
        if (!*p) break;
        size_t n = 0; while (p[n] && p[n] != ' ' && p[n] != '\t' && p[n] != '\r' && p[n] != '\n') n++;
        if (n >= sizeof w[0]) return false;
        memcpy(w[k++], p, n); p += n;
        while (*p == ' ' || *p == '\t' || *p == '\r' || *p == '\n') p++;
        if (*p && k == 3) return false;
    }
    const char *a = w[0], *b = w[1], *c = w[2]; const bool one = !*b, two = *b && !*c;
    if (one && eq(a, "in")) l->c = BU_C_IN; else if (one && eq(a, "adc")) l->c = BU_C_ADC; else if (one && eq(a, "ntc")) l->c = BU_C_NTC;
    else if (two && eq(a, "ntc")) {                                       /* ntc <room temperature in 0.1 C> */
        char *end = NULL; const long v = strtol(b, &end, 10); if (*end || v < 50 || v > 400) { memset(l, 0, sizeof *l); return false; } l->c = BU_C_NTC; l->val = v; }
    else if (one && eq(a, "test")) l->c = BU_C_TEST; else if (one && eq(a, "ac")) l->c = BU_C_AC; else if (one && eq(a, "shunt")) l->c = BU_C_SHUNT;
    else if (one && eq(a, "imd")) l->c = BU_C_IMD; else if (one && eq(a, "off")) l->c = BU_C_OFF; else if (one && eq(a, "stop")) l->c = BU_C_STOP; else if (one && eq(a, "shut")) l->c = BU_C_SHUT;
    else if (two && eq(a, "cal") && eq(b, "show")) l->c = BU_C_CAL_SHOW;
    else if (two && eq(a, "cal") && strchr(b, '=')) {                     /* cal <name>=<integer> | cal <name>=clear (NVS calibration store, st_cal.h) */
        const char *e = strchr(b, '='); const size_t n = (size_t)(e - b); char *end = NULL;
        if (n == 0 || n >= sizeof l->name) return false;
        memcpy(l->name, b, n); l->name[n] = 0;
        if (eq(e + 1, "clear")) l->c = BU_C_CAL_CLEAR;
        else { const long v = strtol(e + 1, &end, 10); if (!e[1] || *end || v < -2000000000L || v > 2000000000L) { memset(l, 0, sizeof *l); return false; } l->val = v; l->c = BU_C_CAL_SET; }
    }
    else if (one && eq(a, "pre")) { l->c = BU_C_PRE; l->out = BU_PRE; }
    else if (two && eq(a, "pre") && eq(b, "static")) { l->c = BU_C_PRE; l->out = BU_PRE; l->n = 1; }   /* step 14: Q901 with the pump held static: LOAD+ must stay < 0.1 V */
    else if (two && eq(a, "bq") && eq(b, "id")) l->c = BU_C_BQ_ID; else if (two && eq(a, "bq") && eq(b, "ram")) l->c = BU_C_BQ_RAM;
    else if (two && eq(a, "bq") && eq(b, "st")) l->c = BU_C_BQ_ST; else if (two && eq(a, "bq") && eq(b, "reg2wrong")) l->c = BU_C_REG2WRONG; else if (two && eq(a, "bq") && eq(b, "cfgupdate")) l->c = BU_C_CFGUP; else if (two && eq(a, "bq") && eq(b, "hwd")) l->c = BU_C_HWD;
    else if (two && eq(a, "otp") && eq(b, "check")) l->c = BU_C_OTP_CHECK;
    else if (*c && eq(a, "otp") && eq(b, "write")) { l->c = BU_C_OTP_WRITE; l->otp_confirm = eq(c, "9236"); }
    else if (two && eq(a, "reg2") && eq(b, "on")) l->c = BU_C_REG2_ON; else if (two && eq(a, "reg2") && eq(b, "off")) l->c = BU_C_REG2_OFF;
    else if (two && eq(a, "led") && eq(b, "on")) { l->c = BU_C_LED_ON; l->out = BU_LED; } else if (two && eq(a, "led") && eq(b, "off")) l->c = BU_C_LED_OFF;
    else if (two && eq(a, "out") && eq(b, "gv14")) { l->c = BU_C_OUT; l->out = BU_GV14; } else if (two && eq(a, "out") && eq(b, "rly")) { l->c = BU_C_OUT; l->out = BU_RLY; }
    else if (two && eq(a, "shut") && (eq(b, "time") || eq(b, "reg2off"))) { l->c = BU_C_SHUT_TIME; l->n = eq(b, "reg2off"); }
    else if (eq(a, "shunt") && eq(b, "rate")) { char *e; const long v = *c ? strtol(c, &e, 10) : 10; l->c = BU_C_SHUNT_RATE; l->n = *c && (*e || v < 1 || v > 60) ? 0 : (int)v; }
    else if (two && eq(a, "rd")) { char *e; long v = strtol(b, &e, 16); if (*e || v < 0 || v > 0xFFFF) return false; l->c = BU_C_RD; l->n = (int)v; }
    else if (two && eq(a, "inv")) { char *e; long n = strtol(b, &e, 10); if (*e) return false; l->c = BU_C_INV; l->n = bu_inv_n(n > 100000 ? 100000 : n < -1 ? -1 : (int)n); }
    else if (eq(a, "crash")) {
        static const char *const H[CR_N] = {"abort", "loop", "cs0", "cs1", "core", "restart", "ota"};
        l->out = eq(c, "gv14") ? BU_GV14 : eq(c, "rly") ? BU_RLY : eq(c, "pre") ? BU_PRE : BU_NONE;
        for (l->n = 0; l->n < CR_N && !eq(b, H[l->n]); l->n++) { }
        if (l->out == BU_NONE || l->n == CR_N) return false;
        l->c = BU_C_CRASH;
    }
    return l->c != BU_C_BAD;
}
bu_res_t bu_safe(const bu_in_t *in) {
    if (!in->sample_ok) return BU_REF_NOSAMPLE;
    if (in->alert) return BU_REF_ALERT;
    if (in->stack_mv > BU_STACK_FIT_MV) return BU_REF_CELLS;
    for (int i = 0; i < 4; i++) if (in->cell_mv[i] > BU_CELL_FIT_MV) return BU_REF_CELLS;
    return BU_OK;
}
bu_res_t bu_gate(const bu_t *b, const bu_in_t *in) { const bu_res_t s = bu_safe(in); return s != BU_OK ? s : b->chk_bad ? BU_REF_CUT : b->sim_ok ? BU_OK : BU_REF_STIFF; }
void bu_sim_mark(bu_t *b, const int r[2]) { b->sim_ok = !b->chk_bad && r[0] >= BU_SIM_RISE_MV && r[1] >= BU_SIM_RISE_MV; }
bool bu_cov_known(int v) { return v == BU_COV_OTP || v == BU_COV_BLANK; }
void bu_sim_clear(bu_t *b) { b->sim_ok = false; b->id_ok = false; b->ram_ok = false; b->full_ok = false; }   /* a BQ reset also loses the RAM trial and the SPI setup */
bool bu_link(bu_t *b, bool sample_ok, bool bs_ok, int bs) {
    if (bs_ok && (bs & 0x08) && !(bs & 0x01)) { b->chk_bad = false; b->reg2 = BU_REG2_NONE; }   /* a reset loads the thresholds and REG12 again. Not inside CONFIG_UPDATE: there an old POR still stands after RAM was written */
    const bool had = b->sim_ok || b->id_ok || b->ram_ok || b->full_ok; if (sample_ok && bs_ok && !(bs & 0x08)) return false;
    bu_sim_clear(b); return had;
}
bool bu_cfg_held(bu_t *b, bool bs_ok, int bs) { const bool held = bs_ok && (bs & 0x01) && !(bs & 0x08); if (!held) bu_sim_clear(b); return held; }
bool bu_awake(bool bs_ok, int bs) { return bs_ok && !(bs & 0x800D); }   /* SLEEP bit 15, POR bit 3, SLEEP_EN bit 2, CFGUPDATE bit 0 */
void bu_bus_read(bu_in_t *in, bool bs_ok, int bs) { in->bus_fresh = in->sample_ok && bs_ok && !(bs & 0x8009); }   /* SLEEP bit 15, POR bit 3, CFGUPDATE bit 0 */
bool bu_bus_ok(const bu_in_t *in) { const int bp = st_bplus_mv(in->cell_mv); return in->sample_ok && in->bus_fresh && st_sum_ok(bp, in->stack_mv) && bp >= BU_BUS_MIN_MV && in->load_mv >= bp - BU_BUS_GAP_MV && in->load_mv <= bp + BU_BUS_OVER_MV; }   /* a cell without a reading (-1) or a wrong one: refused */
bool bu_pre_empty(const bu_in_t *in) { return in->sample_ok && in->bus_fresh && in->load_mv < BU_PRE_MAX_MV; }
bu_res_t bu_out_req(bu_t *b, bu_out_t o, const bu_in_t *in, uint32_t now) {
    if (o <= BU_NONE || o >= BU_OUT_N) return BU_REF_BAD;
    const bu_res_t s = bu_gate(b, in); if (s != BU_OK) return s;
    if (b->on != BU_NONE) return BU_REF_BUSY;                             /* rule 3: one output at a time */
    if (b->no_wd) return BU_REF_WD;
    if (o == BU_GV14 && !bu_bus_ok(in)) return BU_REF_BUS;                /* here, not in the console: no command can go around it */
    if (o == BU_PRE && b->pre_used && now - b->pre_off_t < BU_COOL_PRE_MS) return BU_REF_COOL;
    b->on = o; b->on_t = now; return BU_OK;
}
void bu_off(bu_t *b, uint32_t now) {
    if (b->on == BU_PRE) { b->pre_used = true; b->pre_off_t = now; }
    b->on = BU_NONE;
}
bu_out_t bu_tick(bu_t *b, const bu_in_t *in, uint32_t now) {
    if (b->on == BU_NONE) return BU_NONE;
    if (bu_gate(b, in) != BU_OK || now - b->on_t >= bu_cap_ms(b->on)) bu_off(b, now);   /* cap reached, or cells/ALERT/no sample: everything low */
    return b->on;
}
void bu_mark_id(bu_t *b, int device_no) { b->id_ok = device_no == BU_DEVICE_NO; }
void bu_mark_ram(bu_t *b, bool ok) { b->ram_ok = ok; }
void bu_mark_sec(bu_t *b, int sec) { b->full_ok = sec == 1; }
bu_res_t bu_otp_req(const bu_t *b, const bu_in_t *in, bool otp_build, bool confirmed, int bplus_mv, int check0) {
    if (!otp_build) return BU_REF_BUILD;
    if (!b->id_ok) return BU_REF_NO_ID;
    if (!b->full_ok) return BU_REF_SEC;
    if (b->chk_bad) return BU_REF_CUT;
    if (!b->ram_ok) return BU_REF_NO_RAM;
    if (!confirmed) return BU_REF_CONFIRM;
    if (b->on != BU_NONE) return BU_REF_BUSY;
    if (!in->sample_ok) return BU_REF_NOSAMPLE;                            /* ALERT is not checked: with cells off the BQ reports CUV */
    if (bplus_mv < BU_OTP_BP_LO_MV || bplus_mv > BU_OTP_BP_HI_MV) return BU_REF_BPLUS;
    if (!b->sim_ok) return BU_REF_STIFF;                                   /* pcb: step 9 now runs on the 4 × 1 kΩ simulator, same rise check */
    if (check0 != 0x80) return BU_REF_CHECK;
    return BU_OK;
}
bool bu_hwd_ok(bool hwd, int en, int s, int reg) { return en == (hwd ? 0x02 : 0x00) && s == (hwd ? 2 : 60) && reg == 0x00; }
const char *bu_res_name(bu_res_t r) {
    static const char *const N[BU_RES_N] = {"ok", "no BQ sample", "ALERT is low", "cells fitted (simulator only)", "another output is on",
        "precharge cooling (10 s)", "bad output", "not the OTP build", "device number not read as 0x7695 this power-up",
        "no full RAM trial this power-up", "type: otp write 9236", "B+ not 10-12 V", "OTP_WR_CHECK byte 0 not 0x80", "simulator not proven (cells 3 and 4 did not rise with cell 1 balanced; cells fitted?)", "BQ not in FULLACCESS",
        "LOAD+ is not up to B+ (bench: 1 kOhm from B+ to LOAD+)", "no time-limit backstop (esp_timer): reset the ESP32",
        "a simulator check was cut short or the COV threshold is not back: switch the BQ off and on, then `bq id`", "REG2 could not be set as you last asked", "LOAD+ is 1 V or more (take the 1 kOhm lead out, let the bank drain)",
        "the host-watchdog settings in the BQ's RAM are not those of this build: switch the BQ off and on, then `bq id`, `bq ram`"};
    return r < BU_RES_N ? N[r] : "?";
}
/* bringup.md (pcb, draft 2026-11-30) windows. Units: mV unless named. */
const bu_win_t BU_WIN[] = {
    {7, "device number", BU_DEVICE_NO, BU_DEVICE_NO, true},
    {12, "TH1301 mV", 740, 800, false}, {12, "NTC4 mV", 750, 790, false}, {12, "NTC5 mV", 750, 790, false},
    {12, "BQ TS1 0.1C", 206, 246, false}, {12, "BQ TS3 0.1C", 206, 246, false}, {12, "BQ DFETOFF 0.1C", 206, 246, false},
    {14, "LOAD+ below B+ at 500 ms mV", 0, 1000, true}, {14, "LOAD+ pump static mV", 0, 100, true},
    {16, "AC_SENSE ADC mV at 14.6 V", 969, 1071, false},   /* 1.02 V ± 5 % (pcb 2026-12-16: 2 × 1 % R ≈ 2 %, ADC 2-3 %, supply 0.5 %) */
    {16, "AC_SENSE ADC mV at 7.3 V", 485, 536, false},     /* 0.51 V ± 5 %: a second point so a wrong resistor or attenuation can't pass on one reading (pcb) */
    {16, "AC_SENSE ADC mV at 0 V", 0, 50, false},
};
const int BU_WIN_N = (int)(sizeof BU_WIN / sizeof *BU_WIN);
const bu_win_t *bu_win(int step, const char *what) { for (int i = 0; i < BU_WIN_N; i++) if (BU_WIN[i].step == step && !strcmp(BU_WIN[i].what, what)) return &BU_WIN[i]; return NULL; }
bool bu_pass(const bu_win_t *w, int v) { return w && v >= w->lo && v <= w->hi; }
