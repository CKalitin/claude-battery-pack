/* Whole-pack simulator, see pack_sim.h. Readable on purpose: this is the model reviewers check the safety code against.
 * Sources for each constant are in comments; SIM-TBD = guess to replace with bench data. */
#include "pc_temp.h"
#include "pack_sim.h"
#include <math.h>
#include <string.h>

/* ---- constants ---- */
#define GROUP_AH        210.0   /* 2P EVE LF105 (interface §1) */
#define GROUP_R_OHM     0.0005  /* SIM-TBD: 2P group DC resistance incl. busbar share */
#define PRE_R_OHM       10.2    /* AC05 10 ohm + FETs (power-train.md §9) */
#define COIL_PICKUP_V   8.0     /* GV14 B coil, pick-up max (GV14 datasheet p. 2) */
#define COIL_OPERATE_MS 20      /* operate time max */
#define COIL_RELEASE_MS 12      /* release time max */
#define RLY_OPERATE_MS  10      /* SIM-TBD: TE V23134 */
#define BQ_SCAN_MS      189     /* PACK once per 3 loops (TRM 4.1.1) */
#define CUV_MV          2780    /* OTP row 21 */
#define CUV_DELAY_MS    2000
#define CUV_RECOVER_MV  3040
#define COV_MV          3640    /* row 22 */
#define COV_DELAY_MS    250
#define COV_RECOVER_MV  3340
#define OTC_C 53.0
#define OTD_C 60.0
#define UTC_C 1.0
#define UTD_C (-20.0)
#define SHUTDOWN_MV     2600    /* row 27, 5 s (row 28) */
#define CHARGER_A       20.0    /* NPB-360-12TB */
#define CHARGER_CV_V    14.2
#define CHARGER_R_OHM   0.02    /* SIM-TBD: charger output + leads + pack, for the CV taper */

/* LFP rest voltage vs SOC (SIM-TBD: generic LFP shape; replace with the EVE LF105 OCV table when read) */
static const double OCV_SOC[] = {0.00, 0.05, 0.10, 0.20, 0.30, 0.50, 0.70, 0.90, 0.95, 1.00};
static const double OCV_V[]   = {2.50, 3.00, 3.20, 3.25, 3.28, 3.30, 3.32, 3.34, 3.38, 3.55};

static double ocv(double soc) {
    if (soc <= 0) return OCV_V[0];
    for (int i = 1; i < (int)(sizeof OCV_SOC / sizeof *OCV_SOC); i++)
        if (soc <= OCV_SOC[i]) return OCV_V[i - 1] + (OCV_V[i] - OCV_V[i - 1]) * (soc - OCV_SOC[i - 1]) / (OCV_SOC[i] - OCV_SOC[i - 1]);
    return OCV_V[9];
}
static int conducts(int fault, int cmd) { return fault == FET_SHORT ? 1 : fault == FET_OPEN ? 0 : cmd; }

double sim_cell_v(const pack_sim_t *s, int i) { return ocv(s->cell_soc[i]) - s->current_a * GROUP_R_OHM; }

void sim_init(pack_sim_t *s) {
    memset(s, 0, sizeof *s);
    for (int i = 0; i < 4; i++) { s->cell_soc[i] = 0.5; s->cell_temp_c[i] = 25; }
    s->board_temp_c = 25; s->load_cap_f = 0.0047; s->load_bleed_ohm = 2000; s->otp_reg12 = 0xFD; s->reg2_on = 1; s->k1101_fitted = 1;
    s->ddsg_high = 1; s->dchg_high = 1; s->alert_low = 0;
    s->pack_v = 4 * ocv(0.5);
}

/* BQ protections as configured in OTP (bq76952.md 7.3), simplified: one fault bit set per condition, DDSG/DCHG follow */
static void bq_step(pack_sim_t *s, int ms) {
    int vmin = 9999, vmax = 0; double tmax = -99, tmin = 99;
    for (int i = 0; i < 4; i++) {
        int mv = (int)lround(sim_cell_v(s, i) * 1000); if (mv < vmin) vmin = mv; if (mv > vmax) vmax = mv;
        double t = s->cell_temp_c[i]; if (i < 3) { if (t > tmax) tmax = t; if (t < tmin) tmin = t; }   /* BQ sees NTC 1-3 */
    }
    s->cuv_ms = vmin < CUV_MV ? s->cuv_ms + ms : 0; s->cov_ms = vmax > COV_MV ? s->cov_ms + ms : 0;
    uint32_t f = s->bq_fault_bits;
    if (s->cuv_ms >= CUV_DELAY_MS) f |= 1; else if (vmin >= CUV_RECOVER_MV) f &= ~1u;
    if (s->cov_ms >= COV_DELAY_MS) f |= 2; else if (vmax <= COV_RECOVER_MV) f &= ~2u;
    if (tmax > OTC_C) f |= 4; else if (tmax < OTC_C - 3) f &= ~4u;
    if (tmax > OTD_C) f |= 8; else if (tmax < OTD_C - 5) f &= ~8u;
    if (tmin < UTC_C) f |= 16; else if (tmin > UTC_C + 4) f &= ~16u;
    if (tmin < UTD_C) f |= 32; else if (tmin > UTD_C + 5) f &= ~32u;
    s->bq_fault_bits = f;
    if (s->shutdown) return;
    s->ddsg_high = !(f & (1 | 8 | 32));          /* DSG FET protections: CUV, OTD, UTD (row 20) */
    s->dchg_high = !(f & (2 | 4 | 16));          /* CHG FET protections: COV, OTC, UTC (row 19) */
    s->alert_low = f != 0;
    s->shutdown_ms = vmin < SHUTDOWN_MV ? s->shutdown_ms + ms : 0;   /* SHUTDOWN at 2.60 V for 5 s */
    if (s->shutdown_ms >= 5000) s->shutdown = 1;
}

void sim_step(pack_sim_t *s, int ms) {
    for (int k = 0; k < ms; k++) {
        s->now_ms++;
        if (s->shutdown) { s->out = 0; s->reg2_on = 0; s->ddsg_high = 0; s->dchg_high = 0; }   /* SHUTDOWN: REG1/REG2 off, DDSG/DCHG low, ESP32 unpowered */
        if ((s->out & OUT_PUMP_RUN) && s->now_ms > s->pump_until_ms) s->out &= (uint8_t)~OUT_PUMP_RUN;   /* an RMT burst stops by itself (45 ms); each step integrates (now-1, now], so ">" gives the full burst (gate-delay review: ">=" lost 1 ms) */
        bq_step(s, 1);
        /* GV14: hardware AND of the two low-side FETs, both buffers need REG2 (U802 on the BQ side) */
        int upper = conducts(s->q801, !!(s->out & OUT_GV14_EN));
        int lower = conducts(s->q802, s->reg2_on && ((s->out & OUT_DDSG_HI) || (!s->gpo_mode && s->ddsg_high)));
        int energised = upper && lower && !s->gv14_coil_open && s->pack_v >= COIL_PICKUP_V;
        if (energised) { s->gv14_coil_ms++; s->gv14_release_ms = 0; if (s->gv14_coil_ms >= COIL_OPERATE_MS && !s->gv14_closed) { s->gv14_closed = 1; s->gv14_closes++; } }
        else { s->gv14_coil_ms = 0; if (s->gv14_closed && !s->gv14_welded && ++s->gv14_release_ms >= COIL_RELEASE_MS) s->gv14_closed = 0; }
        /* charger relay */
        int rup = conducts(s->qr1, !!(s->out & OUT_CHG_RLY_EN));
        int rlo = conducts(s->qr2, s->reg2_on && ((s->out & OUT_DCHG_HI) || (!s->gpo_mode && s->dchg_high)));
        s->rly_closed = rup && rlo && !s->rly_coil_open;
        /* precharge: Q901 (PRE_EN1) and Q902 (pump: conducts while toggling, or on a static level if the coupling is shorted) */
        int q1 = conducts(s->q901, !!(s->out & OUT_Q901));
        int q2 = conducts(s->q902, ((s->out & OUT_PUMP_RUN) && s->now_ms > s->pump_start_ms + (uint32_t)s->pump_delay_ms) || (s->pump_dc_coupled && (s->out & OUT_PUMP_STATIC)));
        /* bus */
        double cap = s->load_fuse_open ? 1e-6 : s->load_cap_f;        /* open fuse: only the tap wiring is left */
        double i_pre = (q1 && q2 && (!s->gv14_closed || s->inv_fuse_open)) ? (s->pack_v - s->load_v) / PRE_R_OHM : 0;
        if (i_pre > 0) s->r911_mj += (int)lround(i_pre * i_pre * PRE_R_OHM);   /* W x 1 ms = mJ */
        if (s->gv14_closed && !s->inv_fuse_open) s->load_v = s->pack_v;
        else {                                   /* exact RC step (stable for any C): source through PRE_R when precharging, bleed always */
            int pre = q1 && q2;
            const double d2 = s->loadp_bleed ? 100e3 : 1e12;          /* the bus bleed is behind F202: an open fuse leaves only D2 on the node */
            const double rb = s->load_fuse_open ? d2 : s->load_bleed_ohm * d2 / (s->load_bleed_ohm + d2);
            double rpar = pre ? PRE_R_OHM * rb / (PRE_R_OHM + rb) : rb;
            double vss = pre ? s->pack_v * rb / (PRE_R_OHM + rb) : 0;
            s->load_v = vss + (s->load_v - vss) * exp(-0.001 / (cap * rpar));
            s->load_v -= s->bus_idle_a * 0.001 / cap; if (s->load_v < 0) s->load_v = 0;   /* constant-current load on the bus */
        }
        /* pack current */
        double i = 0;
        if (s->gv14_closed) { i += s->load_a; if (s->rly_closed && s->ac_present) { double oc = 0; for (int c = 0; c < 4; c++) oc += ocv(s->cell_soc[c]); double ich = (CHARGER_CV_V - oc) / CHARGER_R_OHM; i -= ich < 0 ? 0 : ich > CHARGER_A ? CHARGER_A : ich; } }   /* CC/CV: current tapers as the OCV nears 14.2 V */
        i += i_pre;
        s->current_a = i;
        for (int c = 0; c < 4; c++) { s->cell_soc[c] -= i / 3600.0 / 1000.0 / GROUP_AH; if (s->cell_soc[c] < 0) s->cell_soc[c] = 0; if (s->cell_soc[c] > 1) s->cell_soc[c] = 1; }
        double v = 0; for (int c = 0; c < 4; c++) v += sim_cell_v(s, c); s->pack_v = v;
        if (s->now_ms % BQ_SCAN_MS == 0) s->bq_pack_scan_v = s->load_v;
    }
}

/* ---- HAL ---- */
#include "../esp/main/otp_table.h"

static bool h_otp_read(void *c, uint16_t a, uint16_t *v) {
    pack_sim_t *s = c; if (s->bq_silent || s->shutdown) return false;
    for (size_t i = 0; i < sizeof OTP / sizeof *OTP; i++) if (OTP[i].a == a) { *v = a == 0x9236 ? (uint16_t)s->otp_reg12 : OTP[i].v; return true; }
    *v = 0; return true;
}
static uint16_t h_otp_expect(void *c, size_t i, uint16_t *a) { (void)c; if (i >= sizeof OTP / sizeof *OTP) { *a = 0; return 0; } *a = OTP[i].a; return OTP[i].v; }
static int ntc_mv(double t_c) {                 /* ESP channels: 10 k NTC B 3435 on the 33 k divider from 3V3 */
    double r = 10000 * exp(3435 * (1 / (t_c + 273.15) - 1 / 298.15)); return (int)lround(3300 * r / (r + 33000));
}
static int ntc_bq(double t_c) {                  /* BQ channels as the HAL stores them: the BQ's 0.1 K reading - 2231, whose true temperature is t_c */
    const int want = (int)lround(t_c * 10); int lo = 2000, hi = 4200;   /* pc_dc_from_bq_dk rises with dk: bisect */
    while (lo < hi) { const int m = (lo + hi) / 2; const int d = pc_dc_from_bq_dk(m); if (d != PC_T_BAD && d >= want) hi = m; else lo = m + 1; }
    return lo - 2231;
}
static bool h_sample(void *c, st_sample_t *o) {
    pack_sim_t *s = c; memset(o, 0, sizeof *o); if (s->bq_silent || s->shutdown) return false;
    o->pack_mv = (int)lround(s->pack_v * 1000); o->load_mv = (int)lround(s->bq_pack_scan_v * 1000);
    for (int i = 0; i < 4; i++) o->cell_mv[i] = (int)lround(sim_cell_v(s, i) * 1000);
    for (int i = 0; i < 6; i++) o->ntc_mv[i] = s->ntc_open[i] ? (i < 3 ? 50 : 3300) : i < 3 ? ntc_bq(s->cell_temp_c[i]) : ntc_mv(i < 5 ? s->cell_temp_c[3] : s->board_temp_c);   /* 0-2 BQ, 3-4 ESP cell NTCs, 5 TH1301; an open BQ NTC reads very cold (stored < 100), an open ESP one 3.3 V */
    o->imd_ppm_from_r0 = 2147483647; o->rail_3v3_ok = true; o->on_charger = s->ac_present; o->ac_hum_60hz = s->ac_present;
    return true;
}
static uint8_t read_inputs(pack_sim_t *s, int x2_low) {
    uint8_t r = IN_LED_FLT_N;
    if (!x2_low) r |= IN_SNS_GV14;
    int rup = conducts(s->qr1, !!(s->out & OUT_CHG_RLY_EN)), rlo = conducts(s->qr2, s->reg2_on && ((s->out & OUT_DCHG_HI) || (!s->gpo_mode && s->dchg_high)));
    if (!(rup && rlo && !s->rly_coil_open)) r |= IN_SNS_RLY;
    if (!s->inv_on) r |= IN_INV_STATE;   /* bit set = INV_STATE pin low = remote off, as st_inputs_from_pins on hardware (review 2026-12-16) */
    if (s->out & OUT_GV14_EN) r |= IN_GV14_EN_RB;
    return r;
}
static int x2_low_now(pack_sim_t *s) {          /* X2 is pulled low whenever both FETs conduct through an intact coil, at once (no operate delay for the node) */
    int upper = conducts(s->q801, !!(s->out & OUT_GV14_EN)), lower = conducts(s->q802, s->reg2_on && ((s->out & OUT_DDSG_HI) || (!s->gpo_mode && s->ddsg_high)));
    return s->gv14_coil_open || (upper && lower);     /* open coil: nothing pulls X2 up to B+, so it reads low (selftest-spec G0 "finds open coil") */
}
static int h_pulse(void *c, uint8_t outs, int us, int at) {
    pack_sim_t *s = c; (void)at; s->pulses++; if (us > s->max_pulse_us) s->max_pulse_us = us;
    if (s->bq_silent && (outs & (OUT_DDSG_HI | OUT_DCHG_HI))) return -1;
    /* HAL contract (selftest.h): lower gates not in outs are held off for the pulse */
    int save_d = s->ddsg_high, save_c = s->dchg_high; uint8_t save_o = s->out;
    s->ddsg_high = 0; s->dchg_high = 0; s->out = outs;
    uint8_t r = read_inputs(s, x2_low_now(s));
    s->ddsg_high = save_d; s->dchg_high = save_c; s->out = save_o; s->gpo_mode = 1;   /* the HAL leaves both pins as low GPOs until gpo_restore */
    return r;                                   /* 50 us: far below the 20 ms operate time, the coil does not move */
}
static bool h_restore(void *c) { pack_sim_t *s = c; if (s->bq_silent) return false; s->gpo_mode = 0; return true; }
static void h_set(void *c, uint8_t outs, bool on) { pack_sim_t *s = c; if (on && (outs & OUT_PUMP_RUN)) { if (!(s->out & OUT_PUMP_RUN)) s->pump_start_ms = s->now_ms; s->pump_until_ms = s->now_ms + 45; } if (on) s->out |= outs; else s->out &= (uint8_t)~outs; }
static uint8_t h_inputs(void *c) { pack_sim_t *s = c; return read_inputs(s, x2_low_now(s)); }   /* a weld is invisible at X2: only current and LOAD+ show it */
static void h_delay(void *c, int ms) { sim_step(c, ms); }
static bool h_reg2(void *c, bool on) { pack_sim_t *s = c; if (s->bq_silent) return false; s->reg2_on = on; return true; }
static bool h_button(void *c) { return ((pack_sim_t *)c)->button; }
static bool h_inv(void *c, bool on) { pack_sim_t *s = c; if (s->k1101_fitted) s->inv_on = on; return true; }
static void h_led(void *c, bool en, bool frames) { (void)c; (void)en; (void)frames; }
static bool h_shunt(void *c, int *ma, bool *oc) { pack_sim_t *s = c; if (s->shunt_silent) return false; *ma = (int)lround(s->current_a * 1000); *oc = fabs(s->current_a) > 600; return true; }
static void h_shutdown(void *c) { pack_sim_t *s = c; sim_step(s, 1000); s->shutdown = 1; }

st_hal_t sim_hal(pack_sim_t *s) {
    st_hal_t h = {s, h_otp_read, h_otp_expect, h_sample, h_pulse, h_restore, h_set, h_inputs, h_delay, h_reg2, h_button, h_inv, h_led, h_shunt, h_shutdown, NULL};
    return h;
}
