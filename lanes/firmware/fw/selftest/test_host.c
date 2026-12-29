/* Host test: a simulated board with injectable faults. make && ./test_host. It checks the code against the spec's table, not the hardware. */
#include "selftest.h"
#include "shunt_proto.h"
#include "st_log.h"
#include "st_rate.h"
#include "st_boot_aux.h"
#include "st_button.h"
#include "st_web.h"
#include <stdio.h>
#include <string.h>
#include <limits.h>
typedef struct { int dly_out, cfgu, frozen, q801, q802, qr1, qr2, coil, rcoil, q901, q902, accouple, otp_reg12, otp_bad, reg2, restore_bad, load_mv, inv_stuck, brownouts, held, cell0, cal, hum, charger, weld, x2stuck, bridge; uint8_t out; int set_calls, pulses, restores, reg2_back_bad, reg2_off_bad, reg2_ms, reg2_pulse_ms, led_flt, ma, oc, miss, ledcouple, rb_bad, gv14_on, led_on, frames, blacks, nopull, now, armed, slow, cond, late, late_low, scan_at, scan_mv, hold_load, kept, shut; int ntc_dk[6]; int stack_e, full, blank_on, hi; } B;   /* hi: DDSG and DCHG high; stack_e: error of the BQ's stack reading; full: LOAD+ once charged (0 = 13.0 V); blank_on: once LOAD+ is charged cell 2 reads 0 (1) or 100 mV (2) */   /* 0 ok, 1 open, 2 short */
static int on(int f, int cmd) { return f == 2 ? 1 : f == 1 ? 0 : cmd; }
static int x2_high(const B *b, int up, int lo) { if (b->x2stuck) return 0; int l = (b->reg2 || b->bridge) ? on(b->q802, lo) : (b->q802 == 2); if (b->coil) return !!0; return !(on(b->q801, up) && l); }
static int r_high(const B *b, int up, int lo) { int l = b->reg2 ? on(b->qr2, lo) : (b->qr2 == 2); if (b->rcoil) return 0; return !(on(b->qr1, up) && l); }
static bool otp_read(void *c, uint16_t a, uint16_t *v) { B *b = c; *v = a == 0x9236 ? (uint16_t)b->otp_reg12 : b->otp_bad && a == 0x9202 ? 1 : 7; return true; }
static uint16_t otp_expect(void *c, size_t i, uint16_t *a) { (void)c; static const uint16_t A[] = {0x9236, 0x9200, 0x9202}; if (i >= 3) { *a = 0; return 0; } *a = A[i]; return A[i] == 0x9236 ? 0xFD : 7; }
static int load(B *b) {                                                     /* true LOAD+: charges after `slow` ms of conduction and then stays charged (capacitors) */
    int q1 = on(b->q901, b->out & OUT_Q901), q2 = b->q902 == 2 ? 1 : b->q902 == 1 ? 0 : (b->out & OUT_PUMP_RUN) || (b->accouple && (b->out & OUT_PUMP_STATIC)) || (b->ledcouple && b->frames);
    if (q1 && q2 && b->cond >= b->slow) b->kept = 1;
    return b->kept ? b->full ? b->full : 13000 : b->load_mv;
}
static bool sample(void *c, st_sample_t *s) { B *b = c; memset(s, 0, sizeof *s); if (b->cfgu) b->frozen++; s->pack_mv = 13200 + b->stack_e; s->load_mv = b->weld ? b->full ? b->full : 13200 : b->scan_mv; for (int i = 0; i < 4; i++) s->cell_mv[i] = 3300; if (b->blank_on && b->kept) s->cell_mv[1] = b->blank_on == 2 ? 100 : 0; s->cell_mv[0] = b->cell0 ? b->cell0 : 3300; for (int i = 0; i < 6; i++) s->ntc_mv[i] = i < 3 ? 750 + b->ntc_dk[i] : 767 + b->ntc_dk[i];   /* about 25 °C: BQ 0.1 K - 2231, ESP mV on the 33 k divider; ntc_dk shifts one (B2 spread) */ s->reset_brownouts = b->brownouts; s->rail_3v3_ok = true; s->imd_ppm_from_r0 = b->cal ? b->cal : INT_MAX; s->ac_hum_60hz = !b->hum; s->on_charger = b->charger; return true; }
static bool cfgmode(void *c) { return ((B *)c)->cfgu; }
static int pulse(void *c, uint8_t o, int us, int at) { B *b = c; (void)us; (void)at; b->pulses++; if (!b->reg2) b->reg2_pulse_ms = b->now - b->reg2_ms; if (b->late && b->pulses == b->late) return b->late_low ? -256 : -1;   /* any value < 0 is "no usable sample" (selftest.h): with every input bit set, or none */ uint8_t r = IN_LED_FLT_N; if (x2_high(b, o & OUT_GV14_EN, o & OUT_DDSG_HI)) r |= IN_SNS_GV14; if (r_high(b, o & OUT_CHG_RLY_EN, o & OUT_DCHG_HI)) r |= IN_SNS_RLY; return r; }
static uint8_t inputs(void *c) { B *b = c; uint8_t r = b->led_flt ? 0 : IN_LED_FLT_N; if (b->gv14_on && !b->nopull ? 0 : x2_high(b, 0, b->hi)) r |= IN_SNS_GV14; if (b->rb_bad ? !b->gv14_on : b->gv14_on) r |= IN_GV14_EN_RB; if (r_high(b, 0, b->hi)) r |= IN_SNS_RLY; if (!(b->out & 128) && !b->inv_stuck) r |= IN_INV_STATE;   /* bit set = remote off, as on hardware */ return r; }
static bool restore(void *c) { B *b = c; b->restores++; if (b->restore_bad != 1) b->cfgu = 0; return !(b->restore_bad == 1 || b->restore_bad == b->restores + 1); }   /* 1 = always bad; n = only the (n-1)th call */
static void setf(void *c, uint8_t o, bool s) { B *b = c; b->set_calls++; if (s && (o & OUT_PUMP_RUN)) b->armed = b->now + 45; if (s) b->out |= o; else b->out &= (uint8_t)~o; }
static void dly(void *c, int m) { B *b = c; int p0 = b->now / 189; b->now += m; b->dly_out = b->out; if (b->now / 189 != p0) b->scan_mv = load(b);   /* PACK is measured once per 189 ms */ if (on(b->q901, b->out & OUT_Q901) && (b->out & OUT_PUMP_RUN)) b->cond += m; (void)load(b); if (b->armed && b->now >= b->armed) { b->out &= (uint8_t)~OUT_PUMP_RUN; b->armed = 0; } }   /* an un-re-armed burst ends after 45 ms */
static bool reg2f(void *c, bool s) { B *b = c; if (s ? b->reg2_back_bad : b->reg2_off_bad) return false; if (!s) b->reg2_ms = b->now; b->reg2 = s; return true; }
static bool held(void *c) { return ((B *)c)->held; }
static void ledf(void *c, bool e, bool f) { B *b = c; b->led_on = e; b->frames = e && f; }
static bool shuntf(void *c, int *m, bool *o) { B *b = c; *m = b->ma; *o = b->oc; return !b->miss; }
static bool inv(void *c, bool s) { B *b = c; if (s) b->out |= 128; else b->out &= 127; return true; }
static void shutf(void *c) { ((B *)c)->shut++; }
static st_hal_t H(B *b) { st_hal_t h = {b, otp_read, otp_expect, sample, pulse, restore, setf, inputs, dly, reg2f, held, inv, ledf, shuntf, shutf, cfgmode}; return h; }
static B good(void) { B b; memset(&b, 0, sizeof b); b.otp_reg12 = 0xFD; b.reg2 = 1; b.load_mv = 0; b.hold_load = 1; return b; }
static int fails = 0, n = 0;
static void expect(const char *name, B b, st_code_t code, int close_ok, int must_not_pulse) {
    st_report_t r; st_hal_t h = H(&b); st_boot(&h, &r); bool c = st_close_allowed(&h, &r); n++;
    int ok = r.fault == code && c == close_ok && !(must_not_pulse && b.pulses);
    if (!ok) { fails++; printf("FAIL %-28s got %s close %d pulses %d, want %s close %d\n", name, st_code_name(r.fault), c, b.pulses, st_code_name(code), close_ok); }
}
static log_entry_t MEM[LOG_N]; static int log_wr_fail;
static bool lrd(void *c, int i, log_entry_t *e) { (void)c; *e = MEM[i]; return true; }
static bool lwr(void *c, int i, const log_entry_t *e) { (void)c; if (log_wr_fail) return false; MEM[i] = *e; return true; }
static void log_tests(void) {
    memset(MEM, 0, sizeof MEM); st_log_t l = {0, lrd, lwr, 0, 0, false}; log_entry_t o[LOG_N]; const int32_t v[4] = {1, -2, 3, -4}; int bad = 0;
    bad += st_log_add(&l, 1, 5, v); st_log_open(&l); bad += st_log_list(&l, o) != 0; n += 7;                       /* not opened: no write */
    for (uint32_t i = 0; i < 40; i++) bad += !st_log_add(&l, i, (uint16_t)i, v);
    bad += st_log_list(&l, o) != 32 || o[0].code != 8 || o[31].code != 39 || o[31].v[1] != -2;                     /* wraps, newest 32 kept */
    st_log_t r = {0, lrd, lwr, 0, 0, false}; st_log_open(&r); bad += r.seq != 40 || r.next != 8;                    /* after a restart it carries on */
    bad += !st_log_add(&r, 99, 77, v); int k = st_log_list(&r, o); bad += k != 32 || o[31].code != 77 || o[0].code != 9;
    MEM[r.next == 0 ? LOG_N - 1 : r.next - 1].v[0] ^= 4; k = st_log_list(&r, o); bad += k != 31 || o[30].code != 39;       /* torn entry ignored */
    st_log_t q = {0, lrd, lwr, 0, 0, false}; st_log_open(&q); bad += q.seq != 40;
    log_wr_fail = 1; int nx = q.next; bad += st_log_add(&q, 1, 1, v) || q.next != nx || q.seq != 40; log_wr_fail = 0;   /* failed write does not move */
    if (bad) { fails++; printf("FAIL log: %d\n", bad); }
}
#define T(name, code, close, np, ...) do { B b = good(); __VA_ARGS__; expect(name, b, code, close, np); } while (0)
static int bq_old, bq_new, bq_at, bq_n, bq_bad;   /* a BQ that writes a new value between two byte reads: old before read number bq_at, new from it on */
static bool rd_byte(uint8_t a, uint8_t *v) { const int k = bq_n++, x = bq_at < 0 ? k * 256 : k < bq_at ? bq_old : bq_new; if (k == bq_bad) return false; *v = (uint8_t)((a & 1) ? (x >> 8) & 0xFF : x & 0xFF); return true; }
/* BQ with TS2: normal -> RST_SHUT high 1 s, looked at every 250 ms -> off, or soft shutdown while TS2 is low; a rising edge there wakes it (0.25 s). ESP-side FET shorted: coil = DDSG */
typedef struct { int edges, on_ms, late_ms, end; } shut_res_t;             /* on_ms: coil on in all; late_ms: coil on after it had been off once; end: 0 normal, 1 soft shutdown, 2 off */
static shut_res_t shut_run(int ts2_ms, bool spi, bool shorted, bool stuck_coil, bool e_x2) {   /* ts2_ms: how long the button stays down */
    enum { NORMAL, SOFT, OFF, WAKE } q = NORMAL; shut_res_t r = {0, 0, 0, 0}; st_shut_t s = {0}; int high = 0, hold = 0, wake = 0, next = 0, off_at = 0; bool was_off = false;
    for (int t = 0; t < 180000 && q != OFF; t += 10) {
        const bool ts2 = t < ts2_ms, coil = stuck_coil || (shorted && q == NORMAL);
        if (coil) { r.on_ms += 10; if (was_off) r.late_ms += 10; } else was_off = true;
        if (!hold && t >= next) { next = t + 1000; const bool want = e_x2 || t >= off_at; if (t >= off_at) off_at += 60000;   /* E_X2: every pass; auto-off: every 60 s */
            if (st_shut_edge(&s, want, spi && q == NORMAL, coil, ts2, 0xFFFFF000u + (uint32_t)t)) { r.edges++; hold = 1200; high = 0; if (q == SOFT) { q = WAKE; wake = 250; } } }
        if (hold) { hold -= 10; high += 10; if (!hold) next = t + 1000; } else high = 0;
        if (q == WAKE && (wake -= 10) <= 0) q = NORMAL; else if (q == NORMAL && high >= 1000 && t % 250 == 0) q = SOFT;
        if (q == SOFT && !ts2) q = OFF;
    }
    r.end = q == OFF ? 2 : q == SOFT; return r;
}
static int rd_mv; static int rd_calls; static int rd_bad;
static int rd2(void *c, int range) { (void)c; rd_calls++; if (rd_bad == range) return -1; return range == 1 ? (rd_mv > 1600 ? 1600 : rd_mv) : rd_mv; }
static void aux_tests(int *n, int *fails) {
    int bad = 0; const uint64_t S = 1000000ull; st_br_t b; memset(&b, 0xA5, sizeof b);
    *n += 14;
    bad += st_br_boot(&b, false, false, 5 * S) != 0;                        /* garbage memory */
    bad += st_br_boot(&b, false, true, 10 * S) != 1; bad += st_br_boot(&b, false, true, 20 * S) != 2; bad += st_br_boot(&b, false, true, 30 * S) != 3;
    bad += st_br_boot(&b, false, true, 31 * S) != 3;                        /* never above what it can store; the oldest is dropped */
    bad += st_br_boot(&b, false, false, 89 * S) != 2;                       /* 20 is out (69 s), 30 and 31 in */
    bad += st_br_boot(&b, false, false, 91 * S) != 0;                       /* exactly 60 s old is out; 31 s stamp is 60 s */
    bad += st_br_boot(&b, false, true, 100 * S) != 1; b.t[0] ^= 1; bad += st_br_boot(&b, false, false, 101 * S) != 0;   /* corrupted record is empty */
    { st_br_t z; memset(&z, 0, sizeof z); st_br_boot(&z, false, true, 100 * S); z.magic ^= 1; bad += st_br_boot(&z, false, false, 101 * S) != 0; }   /* wrong magic, sum still right: empty too */
    bad += st_br_boot(&b, false, true, 200 * S) != 1; bad += st_br_boot(&b, true, false, 201 * S) != 0;                 /* power-on clears it */
    bad += st_br_boot(&b, false, true, 300 * S) != 1; bad += st_br_boot(&b, false, true, 5 * S) != 1;                   /* clock restarted: the 300 s stamp is in the future, dropped */
    { st_br_t z; memset(&z, 0, sizeof z); bad += st_br_boot(&z, false, true, 0) != 1; bad += st_br_boot(&z, false, false, 1) != 1; }   /* a stamp at t = 0 still counts */
    rd_bad = 0; rd_mv = 900; rd_calls = 0; *n += 6; bad += st_adc_two(rd2, 0) != 900 || rd_calls != 1;
    rd_mv = 1499; rd_calls = 0; bad += st_adc_two(rd2, 0) != 1499 || rd_calls != 1; rd_mv = 1930; rd_calls = 0; bad += st_adc_two(rd2, 0) != 1930 || rd_calls != 2;      /* the old 0 dB path saturated here */
    rd_mv = 1500; rd_calls = 0; bad += st_adc_two(rd2, 0) != 1500 || rd_calls != 2;
    rd_bad = 1; bad += st_adc_two(rd2, 0) != -1; rd_bad = 2; rd_mv = 1800; bad += st_adc_two(rd2, 0) != -1;
    if (bad) { (*fails)++; printf("FAIL aux: %d\n", bad); }
}
int main(void) {
    T("healthy", E_NONE, 1, 0, (void)b);
    T("Q802 shorted", E_GV14, 0, 0, b.q802 = 2); T("Q801 shorted", E_X2, 0, 0, b.q801 = 2);
    T("Q801 open", E_GV14, 0, 0, b.q801 = 1); T("Q802 open", E_GV14, 0, 0, b.q802 = 1);
    T("GV14 coil open", E_GV14, 0, 0, b.coil = 1); T("relay FET short upper", E_RLY, 0, 0, b.qr1 = 2); T("relay FET short lower", E_RLY, 0, 0, b.qr2 = 2);
    T("relay FET open", E_RLY, 0, 0, b.qr1 = 1); T("relay coil open", E_RLY, 0, 0, b.rcoil = 1);
    T("REG2 missing", E_REG2, 0, 0, b.reg2 = 0);
    T("OTP old list (REG2 off)", E_OTP_REG2, 0, 1, b.otp_reg12 = 0x0D); T("OTP other value", E_OTP, 0, 1, b.otp_reg12 = 0x55); T("OTP table mismatch", E_OTP, 0, 1, b.otp_bad = 1);
    T("3 brown-outs in 60 s", E_BOOT, 0, 1, b.brownouts = 3); T("cell out of range", E_RANGE, 0, 1, b.cell0 = 2000);
    T("GPO restore mismatch", E_GPO, 0, 0, b.restore_bad = 1);
    T("GPO restore bad, GV14 path only", E_GPO, 0, 0, b.restore_bad = 2); T("GPO restore bad, relay path only", E_GPO, 0, 0, b.restore_bad = 3); T("GPO restore bad, I1r only", E_GPO, 0, 0, b.restore_bad = 4);
    T("Q902 shorted", E_PRE, 0, 0, b.q902 = 2); T("Q901 shorted", E_PRE, 0, 0, b.q901 = 2); T("precharge path open", E_PRE, 0, 0, b.q901 = 1); T("AC coupling broken", E_PUMP, 0, 0, b.accouple = 1);
    T("REG2 will not come back", E_I1R, 0, 0, b.reg2_back_bad = 1); T("REG2 can neither be switched off nor on", E_I1R, 0, 0, b.reg2_off_bad = b.reg2_back_bad = 1);
    { B q = good(); q.reg2_off_bad = 1; st_report_t x; st_hal_t k = H(&q); st_boot(&k, &x); n++; if (x.r[ST_I1r] != ST_NOT_TESTED || x.latched || !q.reg2 || st_close_allowed(&k, &x)) { fails++; puts("FAIL REG2 off refused: I1r must stay untested, without a latch, and refuse the close"); } }
    { B q = good(); st_report_t x; st_hal_t k = H(&q); st_boot(&k, &x); n++; if (q.reg2_pulse_ms < 90 || !q.reg2) { fails++; printf("FAIL I1r pulse %d ms after REG2 off (90 wanted), REG2 on again: %d\n", q.reg2_pulse_ms, q.reg2); } }
    T("inverter stuck", E_INV, 0, 0, b.inv_stuck = 1); T("IMD out of band", E_IMD, 0, 0, b.cal = 50000); T("IMD hum missing on charger", E_IMD, 0, 0, b.charger = 1; b.hum = 1);
    T("IMD uncalibrated", E_NONE, 1, 0, (void)b); T("IMD in band", E_NONE, 1, 0, b.cal = 1000);
    T("LOAD+ high: untested precharge", E_NONE, 0, 0, b.load_mv = 5000); T("same, button held (B31)", E_NONE, 1, 0, b.load_mv = 5000; b.held = 1);
    T("Q902 short, button held: still no", E_PRE, 0, 0, b.q902 = 2; b.held = 1);
    T("REG2-to-5V bridge (I1r)", E_I1R, 0, 0, b.bridge = 1);   /* bridge keeps U802 powered with REG2 off */
    { B q = good(); q.q902 = 2; st_report_t x; st_hal_t k = H(&q); st_boot(&k, &x); n++; if (x.r[ST_P1] != ST_FAIL || x.r[ST_P2] != ST_NOT_TESTED) { fails++; puts("FAIL Q902 short must stop at P1"); } }
    { B q = good(); q.coil = 1; st_report_t x; st_hal_t k = H(&q); st_boot(&k, &x); n++; if (x.r[ST_G0] != ST_FAIL || x.r[ST_G4] != ST_FAIL) { fails++; puts("FAIL coil open must show at G0 and G4"); } }
    T("precharge slow, needs re-arm", E_NONE, 1, 0, b.slow = 300); T("precharge slower than 0.5 s", E_PRE, 0, 0, b.slow = 700);
    T("G1 sample unusable", E_GV14, 0, 0, b.late = 1); T("G2 sample unusable", E_GV14, 0, 0, b.late = 2); T("G3 sample unusable (expects a low)", E_GV14, 0, 0, b.late = 3); T("C3 sample unusable", E_RLY, 0, 0, b.late = 6); T("I1r: the pins could not be taken", E_I1R, 0, 0, b.late = 7); T("I1r sample unusable", E_I1R, 0, 0, b.late = 8); T("G3 sample unusable, no bit set", E_GV14, 0, 0, b.late = 3; b.late_low = 1); T("C3 sample unusable, no bit set", E_RLY, 0, 0, b.late = 6; b.late_low = 1);
    T("LED eFuse fault", E_LED, 0, 0, b.led_flt = 1); T("LED data couples into the pump (P4L)", E_PUMP, 0, 0, b.ledcouple = 1);
    { B q = good(); st_report_t x; st_hal_t k = H(&q); st_boot(&k, &x); n++; if (q.led_on || q.frames || q.out) { fails++; puts("FAIL something left on after boot"); } }
    /* monitor: field overrides, then one or more 1 Hz passes */
#define M(name, code, times, cmd, ...) do { B b2 = good(); st_report_t r2; st_hal_t h2 = H(&b2); st_boot(&h2, &r2); b2.out = OUT_GV14_EN | OUT_CHG_RLY_EN; __VA_ARGS__; st_cmd_t k2 = cmd; st_code_t last = E_NONE; (void)last; for (int i_ = 0; i_ < (times); i_++) last = st_monitor(&h2, &r2, k2); n++; \
        if (last != (code) || (code != E_NONE) != r2.latched || (code != E_NONE && (b2.out || st_close_allowed(&h2, &r2)))) { fails++; printf("FAIL monitor %s: got %s\n", name, st_code_name(last)); } } while (0)
    const st_cmd_t idle = {false, false, false, false, false, 1000}, on_ = {true, false, false, false, false, 1000}, fresh = {true, false, false, false, false, 50}, chg = {false, false, true, false, false, 1000}, late60 = {false, false, false, false, false, 61000};
    M("idle healthy", E_NONE, 5, idle, b2.out = 0); M("on healthy", E_NONE, 5, on_, b2.gv14_on = 1); M("LOAD+ held up after the grace, no current: not a weld (pcb: no bleed, 2026-12-03)", E_NONE, 1, late60, b2.weld = 1); M("LOAD still charged, inside the grace", E_NONE, 3, idle, b2.weld = 1);
    M("X2 low while off, no evidence of closed contacts (open coil): no shutdown", E_GV14, 1, idle, b2.x2stuck = 1); M("X2 low while off and current flows: E_X2", E_X2, 1, idle, b2.x2stuck = 1; b2.ma = 5000); M("X2 low while off and LOAD+ at B+ after the grace: E_X2", E_X2, 1, late60, b2.x2stuck = 1; b2.weld = 1);
    M("... B+ is the sum of the cells, stack reading +0.5 V", E_X2, 1, late60, b2.x2stuck = 1; b2.weld = 1; b2.full = 12300; b2.stack_e = 500); M("... stack reading -0.5 V, LOAD+ 1.1 V under B+: no evidence", E_GV14, 1, late60, b2.x2stuck = 1; b2.weld = 1; b2.full = 12100; b2.stack_e = -500); M("... a cell without a reading: the stack reading decides", E_X2, 1, late60, b2.x2stuck = 1; b2.weld = 1; b2.kept = b2.blank_on = 1); M("... a cell that falsely reads 0.1 V, LOAD+ 3.2 V under B+: no evidence", E_GV14, 1, late60, b2.x2stuck = 1; b2.weld = 1; b2.full = 10000; b2.kept = 1; b2.blank_on = 2); M("coil never pulls", E_GV14, 1, on_, b2.gv14_on = 1; b2.nopull = 1); M("just commanded, not settled", E_NONE, 1, fresh, (void)b2);
    M("EN pin readback wrong", E_GV14, 1, on_, b2.gv14_on = 1; b2.rb_bad = 1); M("EN readback wrong, off", E_GV14, 1, idle, b2.rb_bad = 1);
    M("current with all open", E_WELD, 1, idle, b2.ma = 5000); M("reverse current with all open", E_WELD, 1, idle, b2.ma = -5000); M("noise is not a weld", E_NONE, 3, idle, b2.ma = 1500); M("charging is fine", E_NONE, 3, chg, b2.ma = -30000);
    M("overcurrent flag", E_OC, 1, on_, b2.gv14_on = 1; b2.oc = 1); M("2 missed shunt frames", E_NONE, 2, idle, b2.miss = 1); M("3 missed shunt frames", E_SHUNT, 3, idle, b2.miss = 1);
    { st_cmd_t k3 = on_; k3.bq_alert = true; M("BQ alert", E_BQ, 1, k3, b2.gv14_on = 1); k3 = on_; k3.spi_bad = true; M("SPI bad", E_SPI, 1, k3, b2.gv14_on = 1); }
    /* BQ link watchdog: 3 misses in a row open everything; 2 do not; a good read resets the count; stays open afterwards */
    { B q = good(); st_report_t x; st_hal_t k = H(&q); st_boot(&k, &x); q.out = OUT_GV14_EN | OUT_CHG_RLY_EN; n += 6;
      if (st_link(&k, &x, false) != E_NONE || st_link(&k, &x, false) != E_NONE || !q.out || x.latched) { fails++; puts("FAIL link: 2 misses must not open"); }
      if (st_link(&k, &x, true) != E_NONE || x.link_misses) { fails++; puts("FAIL link: a good read must reset"); }
      if (st_link(&k, &x, false) != E_NONE || st_link(&k, &x, false) != E_NONE || !q.out) { fails++; puts("FAIL link: count not reset"); }
      if (st_link(&k, &x, false) != E_SPI) { fails++; puts("FAIL link: third miss must fault"); }
      if (q.out) { fails++; puts("FAIL link: both relays must open"); }
      st_link(&k, &x, true); if (!x.latched || st_close_allowed(&k, &x)) { fails++; puts("FAIL link: must stay latched when the BQ returns"); } }
    { B q = good(); st_report_t x; st_hal_t k = H(&q); st_boot(&k, &x); q.miss = 1; st_monitor(&k, &x, idle); st_monitor(&k, &x, idle); q.miss = 0; st_monitor(&k, &x, idle); q.miss = 1; st_monitor(&k, &x, idle); n++; if (st_monitor(&k, &x, idle) != E_NONE) { fails++; puts("FAIL misses must reset on a good frame"); } }
    B b = good(); st_report_t r; st_hal_t h = H(&b); st_boot(&h, &r); b.rb_bad = 1; st_monitor(&h, &r, idle); b = good(); h = H(&b); st_monitor(&h, &r, idle);
    n++; if (st_clear(&r, false) || !r.latched || !st_clear(&r, true) || r.latched || st_close_allowed(&h, &r)) { fails++; puts("FAIL clear: cleared board must not close before a new boot test"); }
    { st_report_t q; memset(&q, 0, sizeof q); q.latched = true; q.fault = E_BQ; n++; if (st_clear(&q, true) == false) { fails++; puts("FAIL clear: E_BQ must clear on a long press"); }
      memset(&q, 0, sizeof q); q.latched = true; q.fault = E_X2; n++; if (st_clear(&q, true) || q.fault != E_X2) { fails++; puts("FAIL clear: E_X2 must never clear while running (review M2)"); }
      B bx = good(); st_hal_t hx = H(&bx); st_report_t rx; st_boot(&hx, &rx); rx.latched = true; rx.fault = E_SPI; bx.x2stuck = 1; bx.ma = 5000;
      n++; if (st_monitor(&hx, &rx, idle) != E_X2 || rx.fault != E_X2 || !st_needs_bq_shutdown(rx.fault)) { fails++; puts("FAIL latch: E_X2 must override an earlier latch (review M1)"); } }
    {   /* a failed check blocks the close by itself, even with no latch (today every failure also latches), and the button doesn't override it */
      const st_id_t f[] = {ST_M1, ST_M2, ST_P1, ST_P2, ST_P3};
      for (int i = 0; i < 5; i++) { B q = good(); q.held = 1; st_report_t x; st_hal_t k = H(&q); st_boot(&k, &x); const bool was = st_close_allowed(&k, &x); x.r[f[i]] = ST_FAIL; n++; if (!was || x.latched || st_close_allowed(&k, &x)) { fails++; puts("FAIL a failed check without a latch allowed close"); } } }
    st_report_t z; memset(&z, 0, sizeof z); n++; if (st_close_allowed(&h, &z)) { fails++; puts("FAIL zero report allowed close"); }
    { n += 3; int bad = !sh_frame_ok(SH_READ); for (int i = 0; i < 7; i++) bad += !sh_frame_ok(SH_INIT[i]); if (bad) { fails++; puts("FAIL shunt: the repo's own frames must satisfy the CRC rule"); }
      uint8_t f[8] = {0x41, 0, 0, 0x10, 0x27, 0, 0, 0}; int32_t ma = -1; f[7] = sh_crc8(f, 7); if (!sh_parse(f, &ma) || ma != 10000) { fails++; puts("FAIL shunt parse 10 A"); }
      { uint8_t g[8]; memcpy(g, f, 8); g[0] = 0x4E; g[7] = sh_crc8(g, 7); if (sh_parse(g, &ma)) { fails++; puts("FAIL shunt accepts a reply to another command"); } }
      f[4] ^= 1; if (sh_parse(f, &ma)) { fails++; puts("FAIL shunt accepts a bad CRC"); } }
    { n++; uint8_t z8[8] = {0}, o8[8]; memset(o8, 0xFF, 8); int32_t m2; if (sh_parse(z8, &m2) || sh_parse(o8, &m2)) { fails++; puts("FAIL dead bus must not read as a current"); } }
    aux_tests(&n, &fails); log_tests();
    { st_rate_t q = {0}; int bad = 0; n += 6; for (int i = 0; i < 10; i++) { st_rate_tick(&q, 100, 1); }
      bad += st_rate_bad(&q);          /* exactly 1 %: allowed */
      st_rate_tick(&q, 100, 2); bad += !st_rate_bad(&q);                                                                             /* 11 of 1000 */
      for (int i = 0; i < 10; i++) { st_rate_tick(&q, 100, 0); }
      bad += st_rate_bad(&q);                                                 /* old errors leave the window */
      st_rate_tick(&q, 100, 100); for (int i = 0; i < 9; i++) { st_rate_tick(&q, 100, 0); }
      bad += !st_rate_bad(&q); st_rate_tick(&q, 100, 0); bad += st_rate_bad(&q);
      for (int i = 0; i < 10; i++) { st_rate_tick(&q, 0, 0); }
      bad += !st_rate_bad(&q);                                                  /* silence */
      { st_rate_t z = {0}; n++; for (int i = 0; i < 25000; i++) { st_rate_tick(&z, 0, 0); if (i >= 9 && !st_rate_bad(&z)) { bad++; break; } } }   /* silence stays a fault for hours */
      if (bad) { fails++; printf("FAIL rate: %d\n", bad); } }
    for (int e = -500; e <= 500; e += 500) for (int full = 12100; full <= 12300; full += 200) for (int bl = 0; bl < 2; bl++) {   /* P3: LOAD+ against the sum of the cells, whatever the stack reading says; no pass with a cell that has no reading */
        B q = good(); q.stack_e = e; q.full = full; q.blank_on = bl; st_report_t x; st_hal_t k = H(&q); st_boot(&k, &x); n++;
        if ((x.r[ST_P3] == ST_PASS) != (full == 12300 && !bl) || (x.fault == E_NONE) != (full == 12300 && !bl)) { fails++; printf("FAIL P3: stack reading %+d mV, LOAD+ %d mV, blank %d: %d fault %d\n", e, full, bl, x.r[ST_P3], x.fault); } }
    for (int full = 10000; full <= 12300; full += 2300) { B q = good(); q.full = full; q.blank_on = 2; st_report_t x; st_hal_t k = H(&q); st_boot(&k, &x); n++;   /* a cell that falsely reads 0.1 V: the stack reading decides */
        if ((x.r[ST_P3] == ST_PASS) != (full == 12300)) { fails++; printf("FAIL P3: a cell reads 0.1 V, LOAD+ %d mV: %d\n", full, x.r[ST_P3]); } }
    /* 2026-12-02: spec 4 retry, spec 5 re-qualification and E_X2 shutdown, spec 6 LED state and summary line, pin polarity */
    { B q = good(); q.load_mv = 5000; st_report_t x; st_hal_t k = H(&q); st_boot(&k, &x); n += 5; int bad = 0;
      bad += st_close_allowed(&k, &x);                                                    /* untested pair, no button */
      bad += st_retry_precharge(&k, &x);                                                  /* still high: no P step runs */
      bad += x.r[ST_P1] != ST_NOT_TESTED;
      q.load_mv = 0; bad += !st_retry_precharge(&k, &x) || x.r[ST_P3] != ST_PASS || !st_close_allowed(&k, &x) || x.override_used;   /* bled down: tested, closes without the button */
      bad += st_retry_precharge(&k, &x);                                                  /* already tested: never re-run */
      if (bad) { fails++; printf("FAIL retry: %d\n", bad); } }
    { B q = good(); q.load_mv = 5000; q.q902 = 2; st_report_t x; st_hal_t k = H(&q); st_boot(&k, &x); q.load_mv = 0; n++; st_retry_precharge(&k, &x);
      if (x.r[ST_P1] != ST_FAIL || x.fault != E_PRE || !x.latched || st_close_allowed(&k, &x) || q.out) { fails++; puts("FAIL retry must find Q902 short"); } }
    { B q = good(); q.load_mv = 5000; st_report_t x; st_hal_t k = H(&q); st_boot(&k, &x); st_link(&k, &x, false); st_link(&k, &x, false); st_link(&k, &x, false); q.load_mv = 0; int p0 = q.set_calls; n++;
      if (st_retry_precharge(&k, &x) || q.set_calls != p0 || x.r[ST_P1] != ST_NOT_TESTED) { fails++; puts("FAIL retry while a run-time fault is latched"); } }
    { B q = good(); st_report_t x; st_hal_t k = H(&q); k.led = NULL; st_boot(&k, &x); int p0 = q.set_calls; n++;   /* no LED board: P4L stays untested, the P results alone must stop a re-run */
      if (x.r[ST_P3] != ST_PASS || st_retry_precharge(&k, &x) || q.set_calls != p0) { fails++; puts("FAIL retry after a tested pair (no LED)"); }
      n++; if (x.r[ST_L1] != ST_NOT_TESTED || x.r[ST_P4L] != ST_NOT_TESTED || x.latched || !st_close_allowed(&k, &x)) { fails++; puts("FAIL no LED driver: L1 untested, close still allowed"); } }
    { B q = good(); q.inv_stuck = 1; st_report_t x; st_hal_t k = H(&q); k.inv_command = NULL; st_boot(&k, &x); n++;   /* K1101 not fitted (PCB-19): no V1, no latch, close still allowed */
      if (x.r[ST_V1] != ST_NOT_TESTED || x.latched || !st_close_allowed(&k, &x)) { fails++; puts("FAIL K1101 absent must leave V1 untested and close allowed"); } }
    { B q = good(); q.q801 = 2; st_report_t x; st_hal_t k = H(&q); st_boot(&k, &x); int p0 = q.pulses; n++; if (st_retry_precharge(&k, &x) || q.pulses != p0) { fails++; puts("FAIL retry after a boot failure"); } }
    { B q = good(); st_report_t x; st_hal_t k = H(&q); st_boot(&k, &x); st_cmd_t a = idle; a.bq_alert = true; st_monitor(&k, &x, a); n += 4; int bad = 0;
      q.cell0 = 2900; bad += st_clear_checked(&k, &x, true) || !x.latched;                  /* UV not recovered */
      q.cell0 = 3000; bad += st_clear_checked(&k, &x, false) || !x.latched;                 /* needs the long press */
      bad += !st_clear_checked(&k, &x, true) || x.latched || st_close_allowed(&k, &x);     /* re-qualified; a new boot test is still needed */
      { B q2 = good(); st_report_t y; st_hal_t k2 = H(&q2); st_boot(&k2, &y); y.latched = true; y.fault = E_GV14; q2.cell0 = 2000; bad += !st_clear_checked(&k2, &y, true); }   /* the cell rule is E_BQ only (E_X2 never clears: review M2) */
      if (bad) { fails++; printf("FAIL requalify: %d\n", bad); } }
    { n++; int bad = 0; for (int c = 0; c < E_COUNT; c++) bad += st_needs_bq_shutdown((st_code_t)c) != (c == E_X2); if (bad) { fails++; puts("FAIL shutdown only on E_X2"); } }
    { n += 4; int id = 0, bad = 0; char s1[512];
      { B q = good(); q.cal = 1000; q.charger = 1; st_report_t x; st_hal_t k = H(&q); st_boot(&k, &x); bad += st_indicate(&x, &id) != ST_LED_GREEN || id != -1; st_summary(&x, s1, sizeof s1); bad += strncmp(s1, "selftest PASS fault=E_NONE", 26) != 0 || strstr(s1, "not_tested") != NULL; }
      { B q = good(); st_report_t x; st_hal_t k = H(&q); st_boot(&k, &x); bad += st_indicate(&x, &id) != ST_LED_AMBER || id != ST_M1; st_summary(&x, s1, sizeof s1); bad += strstr(s1, "INCOMPLETE") == NULL || strstr(s1, " at=") != NULL || strstr(s1, "not_tested=M1,M2") == NULL; }   /* on battery, uncalibrated: never green */
      { B q = good(); q.q802 = 2; st_report_t x; st_hal_t k = H(&q); st_boot(&k, &x); bad += st_indicate(&x, &id) != ST_LED_RED || id != ST_G1; st_summary(&x, s1, sizeof s1); bad += strstr(s1, "FAIL fault=E_GV14 at=G1") == NULL; }
      { B q = good(); st_report_t x; st_hal_t k = H(&q); st_boot(&k, &x); st_link(&k, &x, false); st_link(&k, &x, false); st_link(&k, &x, false); bad += st_indicate(&x, &id) != ST_LED_RED || id != -1; char t[8]; size_t m = st_summary(&x, t, sizeof t); bad += m < sizeof t || t[sizeof t - 1] != 0; }
      if (bad) { fails++; printf("FAIL indicate/summary: %d\n", bad); } }
    { n += 2; int bad = 0;   /* X2 high = SNS pin low (BSS138), set = INV_STATE low, FLT high = ok */
      bad += st_inputs_from_pins(false, false, true, false, false) != (IN_SNS_GV14 | IN_SNS_RLY | IN_LED_FLT_N | IN_INV_STATE);
      bad += st_inputs_from_pins(true, true, false, true, true) != IN_GV14_EN_RB;
      if (bad) { fails++; printf("FAIL pin polarity: %d\n", bad); } }
    { char big[2048]; B q = good(); q.q802 = 2; st_report_t x; st_hal_t k = H(&q); st_boot(&k, &x); size_t m = st_json(&x, big, sizeof big); char t[16]; size_t m2 = st_json(&x, t, sizeof t); n += 2;
      if (m >= sizeof big || !strstr(big, "\"fault\":\"E_GV14\"") || !strstr(big, "\"G1\":[\"fail\"") || !strstr(big, "\"P1\":[\"not_tested\"") || !strstr(big, "\"latched\":true")) { fails++; puts("FAIL json content"); }
      if (m2 != m || t[sizeof t - 1] != 0) { fails++; puts("FAIL json truncation"); } }
    char buf[2048]; b = good(); h = H(&b); st_boot(&h, &r); size_t k = st_json(&r, buf, sizeof buf); n++; if (k >= sizeof buf || buf[k - 1] != '}') { fails++; puts("FAIL json"); }

    { int bad = 0; st_btn_t b; n += 12;   /* button: debounce, classes on release, boot press ignored, bounce never splits a press */
      #define RUN(p, from, to, ev) for (uint32_t t = (from); t < (to); t += 10) { st_btn_ev_t e_ = st_btn_step(&b, (p), t); if (e_ != BTN_NONE) ev = e_; }
      st_btn_ev_t ev = BTN_NONE; st_btn_init(&b, false, 0); RUN(true, 0, 20, ev) RUN(false, 20, 200, ev) bad += ev != BTN_NONE;                         /* 20 ms blip: below debounce */
      ev = BTN_NONE; st_btn_init(&b, false, 0); RUN(true, 0, 200, ev) bad += ev != BTN_NONE; RUN(false, 200, 400, ev) bad += ev != BTN_SHORT;         /* 200 ms */
      ev = BTN_NONE; st_btn_init(&b, false, 0); RUN(true, 0, 1490, ev) RUN(false, 1490, 1600, ev) bad += ev != BTN_SHORT;                             /* 1.49 s: short */
      ev = BTN_NONE; st_btn_init(&b, false, 0); RUN(true, 0, 2000, ev) RUN(false, 2000, 2200, ev) bad += ev != BTN_NONE;                              /* gap */
      ev = BTN_NONE; st_btn_init(&b, false, 0); RUN(true, 0, 3000, ev) RUN(false, 3000, 3200, ev) bad += ev != BTN_LONG;                              /* 3.0 s: long */
      ev = BTN_NONE; st_btn_init(&b, false, 0); RUN(true, 0, 9990, ev) RUN(false, 9990, 10200, ev) bad += ev != BTN_LONG;
      ev = BTN_NONE; st_btn_init(&b, false, 0); RUN(true, 0, 12000, ev) bad += ev != BTN_NONE; RUN(false, 12000, 12200, ev) bad += ev != BTN_OFF;   /* off only on release */
      ev = BTN_NONE; st_btn_init(&b, false, 0); RUN(true, 0, 31000, ev) RUN(false, 31000, 31200, ev) bad += ev != BTN_NONE;                           /* stuck: ignored */
      ev = BTN_NONE; st_btn_init(&b, true, 0); RUN(true, 0, 12000, ev) RUN(false, 12000, 12200, ev) bad += ev != BTN_NONE;                            /* wake press held at boot */
      RUN(true, 12200, 12400, ev) RUN(false, 12400, 12600, ev) bad += ev != BTN_SHORT;                                                                 /* ... the next press counts */
      ev = BTN_NONE; st_btn_init(&b, false, 0); RUN(true, 0, 3000, ev) for (uint32_t t = 3000; t < 3100; t += 10) { st_btn_ev_t e_ = st_btn_step(&b, (t / 10) % 2, t); if (e_) ev = e_; } RUN(true, 3100, 4000, ev) bad += ev != BTN_NONE;   /* release bounce shorter than debounce */
      RUN(false, 4000, 4200, ev) bad += ev != BTN_LONG;
      ev = BTN_NONE; st_btn_init(&b, false, 0xFFFFFF00u); RUN(true, 0xFFFFFF00u, 0xFFFFFF00u + 200, ev) bad += ev != BTN_NONE; for (uint32_t t = 0xFFFFFF00u + 200; t != 0xFFFFFF00u + 400; t += 10) { st_btn_ev_t e_ = st_btn_step(&b, false, t); if (e_) ev = e_; } bad += ev != BTN_SHORT;   /* clock wraps */
      #undef RUN
      if (bad) { fails++; printf("FAIL button: %d\n", bad); } }
    { int bad = 0; n += 9; st_off_t o = {0};   /* FW-2 B: off = open first, then SHUTDOWN only with the core idle */
      bad += st_off_step(&o, false, true, 0) != OFF_NONE;                                   /* no press: nothing, even while closed */
      bad += st_off_step(&o, true, false, 100) != OFF_NOW;                                  /* already open: off at once */
      bad += st_off_step(&o, false, false, 200) != OFF_NONE;                                /* one press, one off */
      bad += st_off_step(&o, true, true, 1000) != OFF_WAIT;                                 /* closed: wait for the open */
      bad += st_off_step(&o, false, true, 1000 + BTN_OFF_WAIT_MS - 10) != OFF_WAIT;         /* still opening (break wait) */
      bad += st_off_step(&o, false, false, 1000 + BTN_OFF_WAIT_MS - 5) != OFF_NOW;          /* opened: off */
      bad += st_off_step(&o, true, true, 50000) != OFF_WAIT;
      bad += st_off_step(&o, false, true, 50000 + BTN_OFF_WAIT_MS) != OFF_DROPPED;          /* never opened: dropped, no SHUTDOWN */
      bad += st_off_step(&o, false, false, 70000) != OFF_NONE;                              /* a later open does not shut down by itself */
      { st_off_t a = {0}; st_off_arm(&a, 5); bad += !a.pending || st_off_step(&a, false, true, 100) != OFF_WAIT || st_off_step(&a, true, true, 5 + BTN_OFF_WAIT_MS) != OFF_DROPPED; n++; }   /* armed in the fast loop: a second off does not restart the 12 s */
      { st_off_t w = {0}; bad += st_off_step(&w, true, true, 0xFFFFF000u) != OFF_WAIT || st_off_step(&w, false, false, 0x10u) != OFF_NOW; n++; }   /* ms wrap */
      if (bad) { fails++; printf("FAIL off sequence: %d\n", bad); } }
    { int bad = 0; n += 4; st_report_t x; memset(&x, 0, sizeof x); log_entry_t e; memset(&e, 0, sizeof e); e.code = E_WELD;
      bad += st_btn_fault(&x, NULL) != E_NONE; bad += st_btn_fault(&x, &e) != E_WELD; x.latched = true; x.fault = E_X2; bad += st_btn_fault(&x, &e) != E_X2; e.code = 999; x.latched = false; bad += st_btn_fault(&x, &e) != E_NONE;
      if (bad) { fails++; printf("FAIL button fault shown: %d\n", bad); } }
    { int bad = 0; n += 7; const uint8_t open_ = IN_SNS_GV14 | IN_SNS_RLY | IN_LED_FLT_N; st_cmd_t c0; memset(&c0, 0, sizeof c0);   /* /selftest guard */
      bad += st_selftest_allowed(open_, c0) != ST_REQ_OK;
      st_cmd_t c = c0; c.gv14 = true; bad += st_selftest_allowed(open_, c) != ST_REQ_COMMANDED; c = c0; c.pre = true; bad += st_selftest_allowed(open_, c) != ST_REQ_COMMANDED; c = c0; c.chg_rly = true; bad += st_selftest_allowed(open_, c) != ST_REQ_COMMANDED;
      bad += st_selftest_allowed(open_ & ~IN_SNS_GV14, c0) != ST_REQ_COIL_LOW; bad += st_selftest_allowed(open_ | IN_GV14_EN_RB, c0) != ST_REQ_EN_HIGH; bad += st_selftest_allowed(open_ & ~IN_SNS_RLY, c0) != ST_REQ_RELAY_LOW;
      if (bad) { fails++; printf("FAIL selftest guard: %d\n", bad); } }
    { int bad = 0; n += 6; char big[4096], t[24]; B q = good(); q.q802 = 2; st_report_t x; st_hal_t k = H(&q); st_boot(&k, &x); st_web_info_t w = {12, 3, E_GV14, true, true, true, 5};   /* /status */
      size_t m = st_status_json(&x, &w, big, sizeof big); bad += m >= sizeof big || big[m - 1] != '}' || big[m - 2] != '}';
      bad += !strstr(big, "{\"state\":\"fault\",\"first\":\"G1\",\"uptime_s\":12,\"runs\":3,\"shown\":\"E_GV14\",\"ap_default_password\":true,\"ntc_spread_k\":2.7,\"cal\":{\"mask\":5,\"rejected\":true,\"load_cal\":false},\"report\":{\"fault\":\"E_GV14\"");
      bad += !strstr(big, "\"G1\":[\"fail\"") || !strstr(big, "\"P1\":[\"not_tested\"");
      bad += st_status_json(&x, &w, t, sizeof t) != m || t[sizeof t - 1] != 0;
      q = good(); k = H(&q); st_boot(&k, &x); w.shown_active = false; w.ap_default_pw = false; st_status_json(&x, &w, big, sizeof big); bad += !strstr(big, "\"state\":\"incomplete\",\"first\":\"M1\"") || !strstr(big, "\"shown\":\"\",\"ap_default_password\":false");
      { for (int i = 0; i < ST_COUNT; i++) x.r[i] = ST_PASS; } x.latched = false; st_status_json(&x, &w, big, sizeof big); bad += !strstr(big, "\"state\":\"pass\",\"first\":\"\"");
      if (bad) { fails++; printf("FAIL status json: %d\n", bad); } }
    { int bad = 0; n += 4; char big[4096], t[10]; log_entry_t e[LOG_N]; memset(e, 0, sizeof e);   /* /log */
      bad += st_log_json(e, 0, big, sizeof big) != 2 || strcmp(big, "[]");
      e[0].seq = 7; e[0].time_s = 61; e[0].code = E_X2; e[0].v[0] = -5; e[0].v[3] = 2147483647; e[1].seq = 8; e[1].code = 300;
      size_t m = st_log_json(e, 2, big, sizeof big); bad += strcmp(big, "[{\"seq\":7,\"t_s\":61,\"code\":\"E_X2\",\"v\":[-5,0,0,2147483647]},{\"seq\":8,\"t_s\":0,\"code\":\"?\",\"v\":[0,0,0,0]}]") != 0;
      bad += st_log_json(e, 2, t, sizeof t) != m || t[sizeof t - 1] != 0;
      for (int i = 0; i < LOG_N; i++) { e[i].seq = 4000000000u; e[i].time_s = 4000000000u; e[i].code = E_PUMP; for (int j = 0; j < 4; j++) e[i].v[j] = -2147483647 - 1; }
      bad += st_log_json(e, LOG_N, big, sizeof big) >= sizeof big;   /* the ESP buffer (4096) holds a full worst-case log */
      if (bad) { fails++; printf("FAIL log json: %d\n", bad); } }
    { int bad = 0; n += 6; B q = good(); st_hal_t k = H(&q); st_report_t x;            /* B2 cell-NTC spread (selftest-spec B2 note, pcb 2026-12-17) */
      st_boot(&k, &x); bad += x.r[ST_B2] != ST_PASS || x.ntc_spread_dc < 0 || x.ntc_spread_dc > 50;
      if (bad) printf("  even: spread %d\n", x.ntc_spread_dc);
      q = good(); q.ntc_dk[0] = 90; k = H(&q); st_boot(&k, &x); if (x.r[ST_B2] != ST_PASS || x.ntc_spread_dc <= ST_NTC_SPREAD_WARN_DC) printf("  15K: B2 %d spread %d\n", x.r[ST_B2], x.ntc_spread_dc); bad += x.r[ST_B2] != ST_PASS || x.ntc_spread_dc <= ST_NTC_SPREAD_WARN_DC;   /* about 12-15 K after the 1 kΩ correction: warns, passes */
      q = good(); q.ntc_dk[1] = 250; k = H(&q); st_boot(&k, &x); if (x.r[ST_B2] != ST_FAIL || x.fault != E_RANGE) printf("  25K: B2 %d spread %d fault %d\n", x.r[ST_B2], x.ntc_spread_dc, x.fault); bad += x.r[ST_B2] != ST_FAIL || x.fault != E_RANGE;                       /* 25 K: B2 fails */
      q = good(); q.ntc_dk[0] = 1495 - 750; k = H(&q); st_boot(&k, &x); bad += x.r[ST_B2] != ST_FAIL;                                       /* shorted BQ NTC (~99 °C, inside the window): B2 fails */
      q = good(); q.ntc_dk[3] = 3100 - 767; k = H(&q); st_boot(&k, &x); bad += x.r[ST_B2] != ST_FAIL;                                       /* open ESP NTC (3.1 V): B2 fails */
      q = good(); q.ntc_dk[5] = -400; k = H(&q); st_boot(&k, &x); bad += x.r[ST_B2] != ST_PASS;                                            /* TH1301 far off: not in the spread */
      if (bad) { fails++; printf("FAIL B2 NTC spread: %d (last: B2 %d spread %d)\n", bad, x.r[ST_B2], x.ntc_spread_dc); } }
    { const struct { const char *what; int ts2; bool spi, shorted, stuck, x2; int edges, late, end; } C[] = {   /* safety hunt H2-6, 2026-12-24 */
        {"E_X2, button free: one edge, off", 0, true, true, false, true, 1, 0, 2}, {"E_X2, button lead shorted: one edge, then left alone", 1 << 30, true, true, false, true, 1, 0, 1},
        {"E_X2, wake press held 5 s: off once released", 5000, true, true, false, true, 1, 0, 2}, {"E_X2, no SPI, lead shorted", 1 << 30, false, true, false, true, 1, 0, 1},
        {"E_X2, coil already off, lead shorted: no edge", 1 << 30, true, false, false, true, 0, 0, 0}, {"E_X2, coil already off, released after 5 s: then one edge", 5000, true, false, false, true, 1, 0, 2},
        {"auto-off, lead shorted, coil on: one edge", 1 << 30, true, true, false, false, 1, 0, 1}, {"auto-off, lead shorted, coil off: no edge", 1 << 30, true, false, false, false, 0, 0, 0}, {"off, button free", 0, true, false, false, false, 1, 0, 2}, {"off with a dead SPI, button free", 0, false, false, false, false, 1, 0, 2}};
      for (unsigned i = 0; i < sizeof C / sizeof *C; i++) { n++; const shut_res_t g = shut_run(C[i].ts2, C[i].spi, C[i].shorted, C[i].stuck, C[i].x2);
        if (g.edges != C[i].edges || g.late_ms != C[i].late || g.end != C[i].end) { fails++; printf("FAIL shutdown, %s: %d edges in 180 s, coil on %d ms (%d ms after it had been off), end %d\n", C[i].what, g.edges, g.on_ms, g.late_ms, g.end); } }
      n++; int k = 0; st_shut_t s = {0}; for (int t = 0; t < 60000; t += 1000) k += st_shut_edge(&s, true, true, true, true, (uint32_t)t); if (k != 20) { fails++; printf("FAIL shutdown: the coil stays on: %d edges in 60 s, expected 20 (every pass, 2.2 s apart at least)\n", k); }   /* today's retry */
      n += 3; memset(&s, 0, sizeof s); if (!st_shut_edge(&s, true, true, false, false, 0) || st_shut_edge(&s, true, true, false, false, 60000)) { fails++; printf("FAIL shutdown: one edge per request\n"); }
      st_shut_edge(&s, false, false, false, false, 61000); if (st_shut_edge(&s, true, false, false, false, 62000)) { fails++; printf("FAIL shutdown: silent since our edge, coil off: another edge\n"); }
      st_shut_edge(&s, false, true, false, false, 63000); if (!st_shut_edge(&s, true, true, false, false, 64000)) { fails++; printf("FAIL shutdown: a new request with the BQ answering again needs an edge\n"); } }
    {   /* E_X2 (FW round 6, L.2): st_x2_step on a coil with the ESP side shorted. reg2_off_bad: the write fails; bridge: it gets through and the coil stays on */
      int bad = 0; n += 9; const uint32_t T0 = 0xFFFFFF00u; st_shut_t s = {0}; B q = good(); q.q801 = 2; q.hi = 1; st_hal_t k = H(&q);
      bad += st_x2_step(&s, &k, true, T0) || q.reg2 || s.sent;                                                       /* released: no pulse */
      q.reg2 = 1; bad += st_x2_step(&s, &k, true, T0 + 1000) || q.reg2;                                               /* REG2 back after a BQ reset: off again */
      { const int c = q.reg2_ms; q.now += 50; bad += st_x2_step(&s, &k, true, T0 + 1100) || q.reg2_ms != c; }         /* coil off: nothing sent */
      q = good(); q.q801 = 2; q.hi = q.bridge = 1; int e = 0; for (uint32_t t = 0; t < 60000; t += 100) e += st_x2_step(&s, &k, true, T0 + t); bad += e != 1;   /* no help, the BQ answers: one pulse, no more */
      q.reg2_off_bad = 1; memset(&s, 0, sizeof s); q.now = 0; e = 0; int first = -1, gap = 1 << 30, last = 0; for (int t = 0; t < 60000; t += 100) if (st_x2_step(&s, &k, false, T0 + (uint32_t)t)) { if (first < 0) first = t; else if (t - last < gap) gap = t - last; last = t; e++; }
      bad += first != 0 || gap != ST_SHUT_GAP_MS || e != 28 || q.now != 0;                                            /* silent: at once, without the wait, and every 2.2 s */
      q.hi = 0; bad += st_x2_step(&s, &k, false, T0 + 70000) || !s.sent; bad += st_shut_edge(&s, true, false, false, false, T0 + 70100);   /* coil off, BQ still silent: the button gives no second edge */
      bad += st_x2_step(&s, &k, true, T0 + 71000) || s.sent;                                                         /* it answers again: a new request */
      if (bad) { fails++; printf("FAIL E_X2 steps: %d\n", bad); } }
    {   /* X2 low without a command, no current: REG2 off tells a coil that is on (Q801 shorted) from an open one, in the same pass (2026-12-29) */
      int bad = 0; n += 14; st_report_t x; st_cmd_t c; memset(&c, 0, sizeof c); B q = good(); st_hal_t k = H(&q); st_boot(&k, &x); q.q801 = 2; q.hi = 1;
      c.ms_since_cmd = 100; bad += st_monitor(&k, &x, c) != E_NONE || !q.reg2; c.ms_since_cmd = 5000;                  /* not settled: nothing */
      q.out = 0xFF; { const int t = q.now; bad += st_monitor(&k, &x, c) != E_X2 || q.reg2 || q.dly_out || q.out || q.now - t != ST_REG2_DROP_MS; } bad += st_monitor(&k, &x, c) != E_NONE || x.fault != E_X2; bad += st_clear(&x, true);
      q = good(); st_boot(&k, &x); q.coil = 1; for (int i = 0; i < 5; i++) bad += st_monitor(&k, &x, c) != E_GV14; bad += q.reg2 || x.fault != E_GV14;   /* open coil */
      q.coil = 0; bad += st_monitor(&k, &x, c) != E_NONE || x.fault != E_GV14; bad += !st_clear(&x, true); bad += !st_reg2_back(&k, &x) || !q.reg2; q.kept = q.scan_mv = 0; st_boot(&k, &x); bad += x.latched || !st_close_allowed(&k, &x);   /* the lead is back later: cleared, tested, fine */
      q = good(); st_boot(&k, &x); q.q801 = 2; q.hi = 1; q.reg2_off_bad = 1; bad += st_monitor(&k, &x, c) != E_GV14;   /* the off didn't get through */
      q = good(); st_boot(&k, &x); q.hi = q.gv14_on = 1; c.gv14 = true; bad += st_monitor(&k, &x, c) != E_NONE || !q.reg2;   /* commanded on: REG2 is left alone */
      /* REG2 off, the ESP32 restarted and forgot why. DDSG held low, G0 and G1 pass, G2 finds the short: no gpo_restore, or the contactor closes */
      q = good(); q.q801 = 2; { const int rs = q.restores; q.reg2 = 0; memset(&x, 0, sizeof x); bad += st_reg2_back(&k, &x) || x.fault != E_X2 || !x.latched || q.reg2 || q.restores != rs; q.reg2 = 1; st_boot(&k, &x); bad += x.fault != E_X2 || x.r[ST_G2] != ST_FAIL || q.restores != rs || x.r[ST_C0] != ST_NOT_TESTED; }
      q = good(); q.reg2 = 0; q.late = 1; q.pulses = 0; bad += !st_reg2_back(&k, &x) || q.reg2;                             /* DDSG not known low: REG2 stays off */
      q = good(); q.coil = 1; memset(&x, 0, sizeof x); { const int rs = q.restores; bad += !st_reg2_back(&k, &x) || x.latched || q.restores != rs + 1 || q.reg2; q = good(); q.late = 2; bad += !st_reg2_back(&k, &x) || x.latched || q.reg2 || !q.restores; st_boot(&k, &x); bad += !x.latched; }   /* open coil: X2 was low already, no verdict here */
      if (bad) { fails++; printf("FAIL X2 probe: %d\n", bad); } }
    {   /* charger relay coil on without a command, contactor open (L.1): REG2 off, E_RLY latched. Never with GV14_EN on, and not inside the settle time */
      int bad = 0; n += 6; st_report_t x; st_cmd_t c; B q = good(); st_hal_t k = H(&q); st_boot(&k, &x); q.qr1 = 2; q.hi = 1;
      memset(&c, 0, sizeof c); c.ms_since_cmd = 100; bad += st_monitor(&k, &x, c) != E_NONE || !q.reg2; c.ms_since_cmd = 5000; c.gv14 = true; q.gv14_on = 1; bad += st_monitor(&k, &x, c) != E_NONE || !q.reg2;
      c.gv14 = false; q.gv14_on = 0; c.chg_rly = true; bad += st_monitor(&k, &x, c) != E_NONE || !q.reg2; c.chg_rly = false;
      bad += st_monitor(&k, &x, c) != E_RLY || q.reg2 || !x.latched || x.fault != E_RLY; bad += st_monitor(&k, &x, c) != E_NONE; q.reg2 = 1; c.bq_alert = true; bad += st_monitor(&k, &x, c) != E_BQ || q.reg2;   /* also behind another fault */
      if (bad) { fails++; printf("FAIL stuck charger relay: %d\n", bad); } }
    { int bad = 0; n += 6; int32_t ma = 5; uint8_t f[SH_LEN]; sh_echo_t e = {0};   /* our own command as the answer (safety hunt M2, 2026-12-24) */
      memcpy(f, SH_READ, SH_LEN); bad += !sh_parse(f, &ma) || ma != 0;                                         /* one frame can't be told from a real 0 mA */
      int t = 0; for (; t <= 1000 && !sh_echo(&e, f, 0xFFFFFFC0u + (uint32_t)t); t += 10) { } if (t != SH_STALE_MS) { bad++; printf("  the echo every 10 ms: refused after %d ms (over 1000 = never)\n", t); }
      bad += !sh_echo(&e, f, 0xFFFFFFC0u + 5000);                                                               /* and it stays refused */
      f[1] = 1; f[7] = sh_crc8(f, 7); bad += !sh_parse(f, &ma) || sh_echo(&e, f, 6000); memcpy(f, SH_READ, SH_LEN); bad += sh_echo(&e, f, 6010) || sh_echo(&e, f, 6200);   /* one real frame clears it, the time starts again */
      memset(&e, 0, sizeof e); int hit = 0; for (int i = 0; i < 2000; i++) { memset(f, 0, sizeof f); f[0] = 0x41; f[1] = (uint8_t)(i / 3 % 16); f[7] = sh_crc8(f, 7); hit += sh_echo(&e, f, (uint32_t)i * 10); } bad += hit;   /* a dead quiet real shunt at exactly 0 mA whose counter moves every 30 ms: never refused */
      if (bad) { fails++; printf("FAIL shunt echo: %d\n", bad); } }
    { int bad = 0; n += 4; st_report_t x; st_cmd_t c; memset(&c, 0, sizeof c); c.gv14 = true; c.ms_since_cmd = 1000;   /* BQ left in CONFIG_UPDATE: valid CRC, frozen values (safety hunt M3, 2026-12-24) */
      B q = good(); st_hal_t k = H(&q); st_boot(&k, &x); q.gv14_on = 1; if (x.latched || st_monitor(&k, &x, c) != E_NONE) { bad++; printf("  healthy, closed: %s\n", st_code_name(x.fault)); }
      q.cfgu = 1; const st_code_t m = st_monitor(&k, &x, c); if (m != E_SPI || !x.latched || q.out) { bad++; printf("  closed, then CONFIG_UPDATE: %s, latched %d\n", st_code_name(m), x.latched); }
      q = good(); q.cfgu = 1; k = H(&q); st_boot(&k, &x); if (q.frozen || x.latched || !st_close_allowed(&k, &x)) { bad++; printf("  started in CONFIG_UPDATE: %d samples taken in it, fault %s\n", q.frozen, st_code_name(x.fault)); }
      q = good(); q.cfgu = 1; q.restore_bad = 1; k = H(&q); st_boot(&k, &x); if (x.fault != E_GPO || q.pulses || q.frozen || st_close_allowed(&k, &x)) { bad++; printf("  can't leave CONFIG_UPDATE: fault %s, %d pulses, %d samples\n", st_code_name(x.fault), q.pulses, q.frozen); }
      if (bad) { fails++; printf("FAIL CONFIG_UPDATE: %d\n", bad); } }
    { int bad = 0; const int P[][2] = {{0x0500, 0x04FF}, {0x04FF, 0x0500}, {3328, 3327}, {3327, 3328}, {-1, 0}, {0, -256}, {3300, 3301}};   /* a value that changes between its two byte reads: old or new, never a mix (safety hunt L2, 2026-12-24) */
      for (unsigned i = 0; i < sizeof P / sizeof *P; i++) for (int at = 0; at < 7; at++) { n++; int v = 99999; bq_old = P[i][0]; bq_new = P[i][1]; bq_at = at; bq_n = 0; bq_bad = -1;
        if (!st_read16(rd_byte, 0x34, &v) || (v != bq_old && v != bq_new)) { bad++; printf("  %d -> %d, change before byte read %d: got %d\n", bq_old, bq_new, at, v); } }
      int v = 7; n += 5; bq_at = 0; bq_new = 3300; for (bq_bad = 0; bq_bad < 3; bq_bad++) { bq_n = 0; bad += st_read16(rd_byte, 0x34, &v); } bq_bad = -1;   /* any failed byte read: no value */
      bq_n = 0; bad += !st_read16(rd_byte, 0x34, &v) || bq_n != 3;                                             /* three byte reads when nothing changes */
      bq_at = -1; bq_n = 0; bad += st_read16(rd_byte, 0x34, &v) || bq_n > 10;                                    /* never still: no value, and it ends */
      if (bad) { fails++; printf("FAIL torn 16-bit read: %d\n", bad); } }
    { int bad = 0; n += 6; const int64_t day = 86400000000LL;   /* no output change for weeks: the settled checks must stay on (safety hunt M1, 2026-12-24) */
      const double d[] = {1, 24.8, 24.9, 30, 49.6, 4000};
      for (int i = 0; i < 6; i++) { const int ms = st_ms_since(5000000 + (int64_t)(d[i] * (double)day), 5000000); st_report_t x; memset(&x, 0, sizeof x); B q = good(); q.x2stuck = 1; q.ma = 30000; st_hal_t k = H(&q); st_cmd_t c; memset(&c, 0, sizeof c); c.ms_since_cmd = ms;
        const st_code_t a = st_monitor(&k, &x, c); memset(&x, 0, sizeof x); q = good(); q.ma = 30000; k = H(&q); const st_code_t w = st_monitor(&k, &x, c);
        if (ms < 86400000 || a != E_X2 || w != E_WELD) { bad++; printf("  %.1f days: ms_since_cmd %d, coil on + 30 A: %s, all open + 30 A: %s\n", d[i], ms, st_code_name(a), st_code_name(w)); } }
      n++; bad += st_ms_since(1234567, 0) != 1234 || st_ms_since(2147483646999LL, 0) != INT_MAX - 1 || st_ms_since(2147483648000LL, 0) != INT_MAX;
      if (bad) { fails++; printf("FAIL time since the last command: %d\n", bad); } }
    printf("%d checks, %d failures\n", n, fails); return fails != 0;
}
