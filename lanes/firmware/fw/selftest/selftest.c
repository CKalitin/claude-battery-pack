#include "selftest.h"
#include "pc_temp.h"
#include "st_boot_aux.h"
#include <stdio.h>
#include <string.h>
#include <limits.h>
#define PULSE_US 50                                                         /* spec 1.3 */
#define READ_US 30
#define LOAD_IDLE_MV 1000                                                   /* spec 4 */
#define REG12_ADDR 0x9236
#define IDLE_MA 2000                                                        /* TBD bench: shunt noise is about 0.4 A (tesla-shunt.md) */
#define SETTLE_MS 200                                                       /* GV14 pick-up 75 ms, with margin: TBD bench */
#define SHUNT_MISS 3
#define WELD_GRACE_MS 60000                                                 /* TBD bench: LOAD+ stays charged after precharge or the contactor opens until its capacitors bleed */
#define REG2_OFF_MS 100                                                     /* I1r: REG2 empties 2.2 uF into about 2.5 k (TRM 6.3.2), typical, no limit given: about 14 ms to 0.5 V. Six times that, so nothing has to be measured (MB-56); a delay may be one tick (10 ms) short */
#define FRESH_MS 300                                                        /* the BQ measures PACK once per 3 loops = 189 ms (TRM 4.1.1): wait one whole period plus a margin before believing LOAD+ */
static const char *NAMES[] = {
#define X(n) #n,
    ST_CHECKS(X)
#undef X
};
static const char *CODES[] = {"E_NONE","E_BOOT","E_OTP_REG2","E_OTP","E_RANGE","E_REG2","E_GV14","E_RLY","E_GPO","E_PRE","E_LED","E_INV","E_I1R","E_IMD","E_X2","E_WELD","E_BQ","E_SPI","E_PUMP","E_SHUNT","E_OC","E_PRE_OPEN","E_CLOSE","E_DROP","E_TEMP","E_CHG","E_GV_CHG","E_STEP"};
const char *st_name(st_id_t id) { return id < ST_COUNT ? NAMES[id] : "?"; }
const char *st_code_name(st_code_t c) { return c < E_COUNT ? CODES[c] : "?"; }

static void latch(st_report_t *r, st_code_t c) { if (!r->latched || c == E_X2) r->fault = c; r->latched = true; }   /* first wins, except E_X2: it alone asks for SHUTDOWN, so no earlier latch may hide it (fixes review M1) */
static bool put(st_report_t *r, st_id_t id, bool ok, int v, st_code_t c) {
    r->r[id] = ok ? ST_PASS : ST_FAIL; r->value[id] = v;
    if (!ok && c != E_NONE) latch(r, c);
    return ok;
}
static bool between(int v, int lo, int hi) { return v >= lo && v <= hi; }

/* G and C steps: node high unless both FETs of its path conduct */
static void path(const st_hal_t *h, st_report_t *r, st_id_t base, uint8_t upper, uint8_t lower, uint8_t sense, st_code_t code) {
    bool hi0 = h->inputs(h->ctx) & sense;
    put(r, base, hi0, hi0, code);                                           /* 0: high with both off */
    int pa = h->pulse(h->ctx, upper, PULSE_US, READ_US); bool a = pa >= 0 && (pa & sense);
    put(r, base + 1, a, pa, code);                                           /* 1: ESP FET only, still high */
    if (base == ST_G0 && !hi0 && a) return;                                  /* G0b: coil was energised uncommanded and released with DDSG forced off. Stop HERE, without
                                                                                gpo_restore: DDSG stays a low GPO, so the coil stays off until BQ SHUTDOWN (spec review MAJOR 4) */
    int pb = h->pulse(h->ctx, lower, PULSE_US, READ_US); bool b = pb >= 0 && (pb & sense);
    put(r, base + 2, b, pb, code);                                           /* 2: BQ FET only, still high */
    if (base == ST_G0 && hi0 && a && pb >= 0 && !b) { r->fault = E_X2; r->latched = true; return; }   /* DDSG alone drives the coil: Q801 is shorted, and it was hidden because DDSG was held low (st_reg2_back) or REG2 was off. No gpo_restore, as above: it would close the contactor */
    h->delay_ms(h->ctx, 100);                                               /* coil rest, spec 4 */
    int pc = h->pulse(h->ctx, upper | lower, PULSE_US, READ_US); bool c = pc < 0 || (pc & sense);
    r->r[base + 3] = !c ? ST_PASS : ST_FAIL; r->value[base + 3] = pc;        /* 3: both, low. Its code is decided with B1b */
    h->delay_ms(h->ctx, 1);
    bool d = h->inputs(h->ctx) & sense;
    put(r, base + 4, d, d, code);                                           /* 4: high again */
    if (!h->gpo_restore(h->ctx)) latch(r, E_GPO);                           /* spec 1.4 */
}

/* drive for ms, re-arming the pump; the caller turns things off */
static void hold(const st_hal_t *h, uint8_t outs, int ms, bool led_frames) {
    for (int t = 0; t < ms; t += 10) { if (t % ST_PUMP_REARM_MS == 0) { h->set(h->ctx, outs, true); if (led_frames) h->led(h->ctx, true, true); } h->delay_ms(h->ctx, 10); }
}
static bool low_while(const st_hal_t *h, uint8_t outs, int *mv, bool led_frames) {                    /* LOAD+ must still read low, from a fresh scan, while outs are driven */
    st_sample_t s; hold(h, outs, FRESH_MS, led_frames); bool ok = h->sample(h->ctx, &s); *mv = ok ? s.load_mv : -1; h->set(h->ctx, outs, false); return ok && s.load_mv < LOAD_IDLE_MV;
}
static void p4_led(const st_hal_t *h, st_report_t *r) {                      /* LED data (GPIO43) beside the pump pin (GPIO44): LOAD+ must stay low. Runs before P3 charges LOAD+ */
    st_sample_t s; int mv; if (r->r[ST_P4] != ST_PASS) return;
    if (!h->sample(h->ctx, &s) || s.load_mv >= LOAD_IDLE_MV) return;
    bool ok = low_while(h, OUT_Q901, &mv, true); h->led(h->ctx, false, false); put(r, ST_P4L, ok, mv, E_PUMP);
}
static void precharge(const st_hal_t *h, st_report_t *r) {
    st_sample_t s; int mv;
    h->delay_ms(h->ctx, FRESH_MS);
    if (!h->sample(h->ctx, &s) || s.load_mv >= LOAD_IDLE_MV) return;        /* LOAD+ too high: P1..P3 stay NOT_TESTED */
    bool ok = low_while(h, OUT_Q901, &mv, false);
    if (!put(r, ST_P1, ok, mv, E_PRE)) return;                              /* Q902 shorted: stop */
    ok = low_while(h, OUT_PUMP_RUN, &mv, false);
    if (!put(r, ST_P2, ok, mv, E_PRE)) return;                              /* Q901 shorted */
    ok = low_while(h, OUT_Q901 | OUT_PUMP_STATIC, &mv, false);
    if (!put(r, ST_P4, ok, mv, E_PUMP)) return;                             /* AC coupling broken */
    if (h->led) { p4_led(h, r); if (r->latched) return; }
    hold(h, OUT_Q901 | OUT_PUMP_RUN, 500, false);                           /* spec limit 0.5 s; then read once the next scan has seen it. LOAD+ holds on its capacitors */
    h->set(h->ctx, OUT_PUMP_RUN | OUT_Q901, false); h->delay_ms(h->ctx, FRESH_MS);
    ok = h->sample(h->ctx, &s) && st_bplus_mv(s.cell_mv) > 0 && s.load_mv >= st_bref_mv(s.cell_mv, s.pack_mv) - 1000; put(r, ST_P3, ok, s.load_mv, E_PRE);
}

void st_boot(const st_hal_t *h, st_report_t *r) {
    memset(r, 0, sizeof *r); r->ntc_spread_dc = -1;
    h->set(h->ctx, 0xFF, false);                                            /* everything off first */
    if (h->cfg_mode && h->cfg_mode(h->ctx)) {                               /* left in CONFIG_UPDATE (the ESP restarted in the middle of a pulse, or an exit failed): leave it, then wait for fresh values */
        if (!h->gpo_restore(h->ctx)) { latch(r, E_GPO); return; }
        h->delay_ms(h->ctx, FRESH_MS);
    }
    st_sample_t s; bool got = h->sample(h->ctx, &s);
    if (!put(r, ST_B0, got && s.rail_3v3_ok && s.reset_brownouts < 3, got ? s.reset_brownouts : -1, E_BOOT)) return;
    /* B1a: wrong-OTP trap, before any pulse */
    uint16_t v = 0; bool link = h->otp_read(h->ctx, REG12_ADDR, &v);
    if (!put(r, ST_B1a, link && v == 0xFD, v, (link && v == 0x0D) ? E_OTP_REG2 : E_OTP)) return;
    bool ok = true; int bad = -1;
    for (size_t i = 0; ; i++) { uint16_t a = 0, e = h->otp_expect(h->ctx, i, &a), got2 = 0; if (!a) { ok = ok && i > 0; break; } if (!h->otp_read(h->ctx, a, &got2) || got2 != e) { ok = false; bad = (int)i; break; } }
    if (!put(r, ST_B1, ok, bad, E_OTP)) return;
    ok = between(s.pack_mv, 9000, 15000);                                   /* TBD: limits */
    for (int i = 0; i < 4; i++) ok = ok && between(s.cell_mv[i], 2500, 3650);
    for (int i = 0; i < 6; i++) ok = ok && between(s.ntc_mv[i], 100, 3200);
    {   int lo = 32767, hi = -32768;                                        /* cell-NTC spread: BQ TS1, TS3, DFETOFF (0.1 K - 2231) and ESP NTC4, NTC5 (mV); TH1301 left out */
        for (int i = 0; i < 5; i++) { if (!between(s.ntc_mv[i], 100, 3200)) continue;
            const int t = i < 3 ? pc_dc_from_bq_dk(s.ntc_mv[i] + 2231) : pc_dc_from_esp_mv(s.ntc_mv[i]); if (t == PC_T_BAD) { ok = false; continue; }   /* in the window but no temperature: a shorted BQ NTC reads ~99 °C, an open ESP one ~3.1 V (B2 review M1) */
            lo = t < lo ? t : lo; hi = t > hi ? t : hi; }
        r->ntc_spread_dc = hi >= lo ? hi - lo : -1;
        if (r->ntc_spread_dc > ST_NTC_SPREAD_FAIL_DC) ok = false; }
    if (!put(r, ST_B2, ok, s.pack_mv, E_RANGE)) return;
    path(h, r, ST_G0, OUT_GV14_EN, OUT_DDSG_HI, IN_SNS_GV14, E_GV14);
    /* G0b (2026-12-03, firmware; runtime-safety.md §5): X2 low with nothing commanded (G0 fail) but high once the BQ FET is forced off (G1 pass) means the coil was
       ENERGISED through the ESP32 side (Q801/U801/GPIO41 short) with DDSG high: the contactor is closed without precharge and only BQ SHUTDOWN opens it.
       An open coil reads low at G0 and G1 alike, so it stays E_GV14 (no shutdown). E_X2 overrides the first-wins latch because it alone asks for SHUTDOWN */
    if (r->r[ST_G0] == ST_FAIL && r->r[ST_G1] == ST_PASS) { r->fault = E_X2; r->latched = true; return; }   /* nothing else runs: the caller logs, then SHUTDOWN */
    if (r->fault == E_X2) return;                                           /* found at G2 */
    path(h, r, ST_C0, OUT_CHG_RLY_EN, OUT_DCHG_HI, IN_SNS_RLY, E_RLY);
    /* B1b: both G3 and C3 failing means REG2 (U802, U1002 unpowered); one failing is that path */
    bool g3 = r->r[ST_G3] == ST_PASS, c3 = r->r[ST_C3] == ST_PASS;
    put(r, ST_B1b, g3 || c3, g3 + 2 * c3, E_REG2);
    if (g3 != c3) latch(r, g3 ? E_RLY : E_GV14);
    if (r->latched) return;
    if (h->led) {                                                            /* L1: FLT must be high 10 ms after enable. The rail itself has no readback on rev B: "off" is not testable */
        h->led(h->ctx, true, false); h->delay_ms(h->ctx, 10); bool f = h->inputs(h->ctx) & IN_LED_FLT_N; h->led(h->ctx, false, false);
        put(r, ST_L1, f, f, E_LED); if (r->latched) return;
    }
    precharge(h, r); if (r->latched) return;
    if (h->inv_command) { bool on = h->inv_command(h->ctx, true); h->delay_ms(h->ctx, 50); bool st = h->inputs(h->ctx) & IN_INV_STATE; bool off = h->inv_command(h->ctx, false); h->delay_ms(h->ctx, 50); bool st2 = h->inputs(h->ctx) & IN_INV_STATE; put(r, ST_V1, on && off && !st && st2, st + 2 * st2, E_INV); }   /* inverter on (RESET): pin high, bit clear; off (SET): pin low, bit set (fixed 2026-12-16, review) */
    if (r->latched) return;
    /* I1r: once per power cycle, before any close: with REG2 off, pulsing BOTH FET drives must leave X2 high. GV14_EN alone could never show a REG2-to-5V bridge */
    {   /* the BQ pins become GPOs, held low, BEFORE REG2 goes off (a pulse of DDSG alone, no coil current): that takes CONFIG_UPDATE, and leaving it may switch REG2 on again (the TRM doesn't say) */
        const bool pins = h->pulse(h->ctx, OUT_DDSG_HI, PULSE_US, READ_US) >= 0, off = pins && h->reg2(h->ctx, false);
        if (off) h->delay_ms(h->ctx, REG2_OFF_MS);
        const int px = off ? h->pulse(h->ctx, OUT_GV14_EN | OUT_DDSG_HI, PULSE_US, READ_US) : -1; const bool x = px >= 0 && (px & IN_SNS_GV14), back = h->reg2(h->ctx, true);   /* both sides: with REG2 off U802 is unpowered, so X2 must stay high. REG2 on again whatever failed */
        if (!h->gpo_restore(h->ctx)) latch(r, E_GPO);
        if (off || !pins || !back) put(r, ST_I1r, x && back, x + 2 * back, E_I1R);   /* only the off command failed: not tested, which refuses the close */
    }
    st_sample_t m; if (h->sample(h->ctx, &m)) {
        if (m.on_charger) put(r, ST_M1, m.ac_hum_60hz, m.ac_hum_60hz, E_IMD);                              /* on battery: no signal, stays NOT_TESTED */
        if (m.imd_ppm_from_r0 != INT_MAX) put(r, ST_M2, between(m.imd_ppm_from_r0, -20000, 20000), m.imd_ppm_from_r0, E_IMD);
    }
}

static bool required_ok(const st_report_t *r, bool with_precharge) {
    static const st_id_t must[] = {ST_B0, ST_B1a, ST_B1, ST_B2, ST_G0, ST_G1, ST_G2, ST_G3, ST_G4, ST_C0, ST_C1, ST_C2, ST_C3, ST_C4, ST_B1b, ST_I1r};
    for (size_t i = 0; i < sizeof must / sizeof *must; i++) if (r->r[must[i]] != ST_PASS) return false;
    if (with_precharge) { const st_id_t p[] = {ST_P1, ST_P2, ST_P4, ST_P3}; for (int i = 0; i < 4; i++) if (r->r[p[i]] != ST_PASS) return false; }
    return r->r[ST_M2] != ST_FAIL && r->r[ST_M1] != ST_FAIL;
}
/* A monitor pass or E_X2 may have switched REG2 off, and an ESP32 restart forgets why. DDSG is high on a healthy BQ: with Q801 shorted, REG2 on would close the contactor.
   So DDSG becomes a low GPO first, then REG2 on, then a pulse of DDSG alone: X2 low = Q801 is shorted. Then REG2 off again and no gpo_restore. DDSG not known low: REG2 stays off, the self-test says why */
bool st_reg2_back(const st_hal_t *h, st_report_t *r) {
    h->set(h->ctx, 0xFF, false);
    if (h->pulse(h->ctx, OUT_DDSG_HI, PULSE_US, READ_US) < 0) return true;
    h->reg2(h->ctx, true); h->delay_ms(h->ctx, 20);
    const bool was = h->inputs(h->ctx) & IN_SNS_GV14; const int p = h->pulse(h->ctx, OUT_DDSG_HI, PULSE_US, READ_US);
    if (was && p >= 0 && !(p & IN_SNS_GV14)) { h->reg2(h->ctx, false); r->fault = E_X2; r->latched = true; return false; }
    if (!was || p < 0) h->reg2(h->ctx, false);                              /* no verdict (open coil, or a command that didn't get through): off, or gpo_restore could close the contactor. The self-test fails, the next clear tries again */
    h->gpo_restore(h->ctx); return true;
}
bool st_close_allowed(const st_hal_t *h, st_report_t *r) {
    if (r->latched || !required_ok(r, false)) return false;
    if (required_ok(r, true)) return true;
    for (st_id_t p = ST_P1; p <= ST_P3; p++) if (r->r[p] == ST_FAIL) return false;                         /* the override covers "not tested" only, never a failure (B31) */
    r->override_used = h->button_held && h->button_held(h->ctx);
    return r->override_used;
}
st_code_t st_monitor(const st_hal_t *h, st_report_t *r, st_cmd_t k) {
    st_sample_t s; memset(&s, 0, sizeof s); bool got = h->sample(h->ctx, &s); uint8_t in = h->inputs(h->ctx); bool x2_low = !(in & IN_SNS_GV14), settled = k.ms_since_cmd >= SETTLE_MS;
    st_code_t c = E_NONE; int ma = 0; bool oc = false, sh = h->shunt && h->shunt(h->ctx, &ma, &oc);
    { int mn = s.cell_mv[0]; for (int i = 1; i < 4; i++) if (s.cell_mv[i] < mn) mn = s.cell_mv[i]; r->min_cell_mv = got ? mn : 0; }   /* a failed read clears it (review 2 minor) */
    const bool rly_stuck = !k.gv14 && !k.chg_rly && !(in & IN_SNS_RLY);
    r->shunt_misses = sh || !h->shunt ? 0 : r->shunt_misses + 1;
    /* E_X2 first (2026-12-03, firmware; sim review M1): it is the only code that asks for BQ SHUTDOWN, the one actuator left when the coil is on uncommanded.
       Below E_BQ/E_SPI a stuck ALERT or a bad SPI rate hid it for ever. X2 is a GPIO, valid without the BQ link */
    /* X2 is the coil-DRIVE node, not contact state (pcb review M1, 2026-12-03): an open coil also reads low. SHUTDOWN only when the contactor is shown closed
       (current flowing, or LOAD+ at B+ after the weld grace); otherwise an open coil or lead: E_GV14, no shutdown. With no load and inside the 60 s grace a truly
       energised coil is reported E_GV14 and becomes E_X2 as soon as current flows (boot G0b catches it at power-up) */
    bool closed_evidence = (sh && (ma > IDLE_MA || ma < -IDLE_MA)) || (got && k.ms_since_cmd >= WELD_GRACE_MS && s.load_mv >= st_bref_mv(s.cell_mv, s.pack_mv) - 1000);
    /* Q801 shorted or an open coil? REG2 off settles it at once (2026-12-29, pcb's question): only a coil that is really on lets X2 go high again. Before, a load under 2 A kept the contactor closed for up to the 60 s of the grace.
       Judged by X2 alone, acknowledged or not. E_X2, because a clear switches REG2 on again. A lead that touches again later stays E_GV14 */
    if (x2_low && !k.gv14 && settled) {
        c = closed_evidence ? E_X2 : E_GV14;                                /* R1: off but the coil node is low */
        h->set(h->ctx, 0xFF, false);
        if (!(h->inputs(h->ctx) & IN_SNS_GV14)) { h->reg2(h->ctx, false); h->delay_ms(h->ctx, ST_REG2_DROP_MS); if (h->inputs(h->ctx) & IN_SNS_GV14) c = E_X2; }
    }
    else if (k.bq_alert) c = E_BQ; else if (k.spi_bad || !got || (h->cfg_mode && h->cfg_mode(h->ctx))) c = E_SPI;   /* CONFIG_UPDATE: answers, but measures nothing */
    else if (sh && oc) c = E_OC;
    else if (settled && k.gv14 && !x2_low) c = E_GV14;                      /* R1: commanded on, coil node still high */
    else if (settled && !!(in & IN_GV14_EN_RB) != k.gv14) c = E_GV14;       /* R1: pin readback disagrees with the command */
    /* LOAD+ >= B+ - 2 V after the grace was E_WELD here until 2026-12-03: pcb says the pack has no defined LOAD+ bleed, so a charged bus can sit for minutes. Current only (S1, next line) */
    else if (settled && sh && !k.gv14 && !k.chg_rly && !k.pre && (ma > IDLE_MA || ma < -IDLE_MA)) c = E_WELD;   /* S1: current with everything commanded open */
    else if (r->shunt_misses >= SHUNT_MISS) c = E_SHUNT;
    else if (settled && rly_stuck) c = E_RLY;                               /* charger relay coil on without a command, contactor open: the charger may still feed the output */
    if (c != E_NONE) { h->set(h->ctx, 0xFF, false); latch(r, c); }
    if (settled && rly_stuck) h->reg2(h->ctx, false);                       /* a shorted relay FET: REG2 also feeds U1002, the relay's low side. Only with GV14_EN already low. Every one of these codes latches, so the self-test proves REG2 on again before any close; every pass, a reset BQ brings REG2 back */
    return c;
}
#define LINK_MISS 3
st_code_t st_link(const st_hal_t *h, st_report_t *r, bool ok) {
    r->link_misses = ok ? 0 : r->link_misses + 1;
    if (r->link_misses < LINK_MISS) return E_NONE;
    h->set(h->ctx, 0xFF, false); latch(r, E_SPI); return E_SPI;
}
bool st_clear(st_report_t *r, bool long_press) { if (!long_press || r->fault == E_X2) return false; memset(r, 0, sizeof *r); r->ntc_spread_dc = -1; return true; }  /* caller must run st_boot again; results are "not tested" until then */
size_t st_json(const st_report_t *r, char *o, size_t n) {
    static const char *rn[] = {"not_tested", "pass", "fail"}; size_t k = 0;
    k += (size_t)snprintf(o + k, n > k ? n - k : 0, "{\"fault\":\"%s\",\"latched\":%s,\"override\":%s", st_code_name(r->fault), r->latched ? "true" : "false", r->override_used ? "true" : "false");
    for (int i = 0; i < ST_COUNT; i++) k += (size_t)snprintf(n > k ? o + k : NULL, n > k ? n - k : 0, ",\"%s\":[\"%s\",%d]", NAMES[i], rn[r->r[i]], r->value[i]);
    k += (size_t)snprintf(n > k ? o + k : NULL, n > k ? n - k : 0, "}"); return k;
}
#define REQUAL_MV 3000                                                      /* spec 5: E_BQ stays latched until every cell is back at 3.00 V or more */
bool st_clear_checked(const st_hal_t *h, st_report_t *r, bool long_press) {
    if (!long_press) return false;
    if (r->fault == E_BQ) { st_sample_t s; if (!h->sample(h->ctx, &s)) return false; for (int i = 0; i < 4; i++) if (s.cell_mv[i] < REQUAL_MV) return false; }
    return st_clear(r, true);
}
bool st_retry_needed(const st_report_t *r) {                                  /* only the case spec 4 names: boot passed except an untested precharge pair */
    if (r->latched || !required_ok(r, false)) return false;
    for (st_id_t p = ST_P1; p <= ST_P3; p++) if (r->r[p] != ST_NOT_TESTED) return false;
    if (r->r[ST_P4L] != ST_NOT_TESTED) return false;
    return true;
}
bool st_retry_precharge(const st_hal_t *h, st_report_t *r) {
    if (!st_retry_needed(r)) return false;
    precharge(h, r); return r->r[ST_P1] != ST_NOT_TESTED;
}
bool st_needs_bq_shutdown(st_code_t c) { return c == E_X2; }
st_led_t st_indicate(const st_report_t *r, int *id) {
    for (int i = 0; i < ST_COUNT; i++) if (r->r[i] == ST_FAIL) { *id = i; return ST_LED_RED; }
    if (r->latched) { *id = -1; return ST_LED_RED; }                         /* a run-time fault has no failed boot step */
    for (int i = 0; i < ST_COUNT; i++) if (r->r[i] == ST_NOT_TESTED) { *id = i; return ST_LED_AMBER; }
    *id = -1; return ST_LED_GREEN;
}
size_t st_summary(const st_report_t *r, char *o, size_t n) {
    int id; st_led_t c = st_indicate(r, &id); size_t k = 0; int u = 0;
    static const char *cn[] = {"PASS", "INCOMPLETE", "FAIL"};
    k += (size_t)snprintf(o, n, "selftest %s fault=%s", cn[c], st_code_name(r->fault));
    if (c == ST_LED_RED && id >= 0) k += (size_t)snprintf(n > k ? o + k : NULL, n > k ? n - k : 0, " at=%s", NAMES[id]);
    for (int i = 0; i < ST_COUNT; i++) if (r->r[i] == ST_NOT_TESTED) k += (size_t)snprintf(n > k ? o + k : NULL, n > k ? n - k : 0, "%s%s", u++ ? "," : " not_tested=", NAMES[i]);
    if (r->override_used) k += (size_t)snprintf(n > k ? o + k : NULL, n > k ? n - k : 0, " override");
    return k;
}
