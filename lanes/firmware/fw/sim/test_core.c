/* Phase 3 core against the pack simulator: close sequence, open, and the faults of increment 1. make core */
#include "../selftest/st_cal.h"
#include <stdio.h>
#include <math.h>
#include <string.h>
#include <stdlib.h>
#include "pack_sim.h"
#include "../core/pack_core.h"
#include "../selftest/st_boot_aux.h"

static int n, fails;
#define CHECK(name, cond) do { n++; if (!(cond)) { fails++; printf("FAIL %s (%s:%d)\n", name, __FILE__, __LINE__); } } while (0)
#define WHY(g) printf("   -> %s %s \"%s\" I %.0f A, cell %.3f V, load %.2f pack %.2f\n", pc_state_name((g).p.state), st_code_name((g).p.fault), (g).p.why, (g).s.current_a, sim_cell_v(&(g).s, 0), (g).s.load_v, (g).s.pack_v)

typedef struct { pack_sim_t s; pc_t p; st_report_t r; st_hal_t h; bool selftest_ok; uint32_t gv14_hi_ms, max_q901_ms, q901_ms, overlap_ms; int kicks, inv_offs, loop_ms; bool inv_cuts_load; } rig_t;

static void rig_init(rig_t *g) { sim_init(&g->s); g->s.pump_delay_ms = PC_PUMP_DELAY_MS; pc_init(&g->p); g->inv_offs = 0; g->inv_cuts_load = false; g->loop_ms = 0; g->overlap_ms = g->gv14_hi_ms = g->q901_ms = g->max_q901_ms = 0; g->kicks = 0; }
static pc_out_t rig_loop(rig_t *g, bool close, bool off);
static void rig_boot(rig_t *g) { g->h = sim_hal(&g->s); if (!g->s.k1101_fitted) g->h.inv_command = NULL;   /* as main.c: no K1101, no V1 */ sim_step(&g->s, 300); st_boot(&g->h, &g->r); g->selftest_ok = st_close_allowed(&g->h, &g->r); g->h.gpo_restore(g->h.ctx); pc_bus_charged(&g->p, g->s.now_ms);
    /* boot P3 leaves LOAD+ charged; an unproven bus is not closed onto until it bleeds under B+ - 2 V (weld-rule review): the bench has a bleed (pcb, 1 k) */
    for (int t = 0; t < 60000 && g->s.load_v > g->s.pack_v - 2.5; t += 10) rig_loop(g, false, false); }

/* one 10 ms loop: read, step the core, drive outputs, advance physics */
static pc_out_t rig_loop(rig_t *g, bool close, bool off) {
    st_sample_t sm = {0}; bool ok = g->h.sample(g->h.ctx, &sm); int ma = 0; bool oc = false; bool sh = g->h.shunt(g->h.ctx, &ma, &oc);
    uint8_t in = g->h.inputs(g->h.ctx);
    pc_in_t x = {.now_ms = g->s.now_ms, .sample_ok = ok, .stack_mv = sm.pack_mv, .load_mv = sm.load_mv, .shunt_ok = sh, .current_ma = ma,
                 .x2_low = !(in & IN_SNS_GV14), .bq_dsg_fault = g->s.bq_fault_bits & 0x29 /* CUV, OTD, UTD in the sim's bits */ ? true : false,
                 .selftest_ok = g->selftest_ok, .close_press = close, .off_press = off, .step_a = 175, .soc_pct = (int)(g->s.cell_soc[0] * 100), .k1101_fitted = g->s.k1101_fitted, .loadp_bleed = g->s.loadp_bleed != 0,
                 .ac_sense = g->s.ac_present || g->s.rly_closed /* pcb M4: with the relay closed AC_SENSE reads the battery */, .rly_driven = !(in & IN_SNS_RLY), .bq_chg_stop = (g->s.bq_fault_bits & 0x16) != 0, .bq_any = g->s.bq_fault_bits != 0,
                 .board_dc = (int)(g->s.board_temp_c * 10)};
    for (int i = 0; i < 4; i++) x.cell_mv[i] = sm.cell_mv[i];
    for (int i = 0; i < 5; i++) x.cell_dc[i] = (int)(g->s.cell_temp_c[i < 4 ? i : 3] * 10);
    pc_out_t o = pc_step(&g->p, &x);
    pc_apply(&g->h, o);                                                   /* the same writer the ESP32 uses */
    if (o.pump_kick) { g->h.set(g->h.ctx, OUT_PUMP_RUN, true); g->kicks++; if (o.pump_ms) g->s.pump_until_ms = g->s.now_ms + o.pump_ms; }
    if (o.inv_off) { g->inv_offs++; if (g->inv_cuts_load) g->s.load_a = 0; }
    if (o.outs & OUT_GV14_EN) g->gv14_hi_ms += 10;
    if ((o.outs & OUT_GV14_EN) && (o.outs & OUT_Q901)) g->overlap_ms += 10;
    if (o.outs & OUT_Q901) { g->q901_ms += 10; if (g->q901_ms > g->max_q901_ms) g->max_q901_ms = g->q901_ms; } else g->q901_ms = 0;
    sim_step(&g->s, g->loop_ms ? g->loop_ms : 10);
    return o;
}
static void run(rig_t *g, int ms) { for (int t = 0; t < ms; t += 10) rig_loop(g, false, false); }
static void press(rig_t *g) { rig_loop(g, true, false); }

/* 50 A inverter fuse blown: LOAD+ (tapped after it) sees only the inverter's 4.7 mF, its draw and a leak. leak: ohm on that side; ph: offset against the 189 ms PACK scan */
static void blown(rig_t *g, double leak, int ph) { rig_init(g); rig_boot(g); g->s.inv_fuse_open = 1; g->s.load_bleed_ohm = leak; g->s.load_v = 0; run(g, 400 + ph); }
static int until_fault(rig_t *g, int max_ms) { int t = 0; for (; t < max_ms && g->p.state != PC_FAULT; t += 10) rig_loop(g, false, false); return t; }
static bool stays_open(rig_t *g, int ms) { const int c = g->s.gv14_closes; bool ok = true; for (int t = 0; t < ms; t += 10) { rig_loop(g, false, false); ok &= !(g->s.out & (OUT_GV14_EN | OUT_Q901)) && !g->s.gv14_closed; } return ok && g->s.gv14_closes == c; }
static void inverter_fuse(void) {
    const double draw[] = {0.3, 3};
    for (int a = 0; a < 2; a++) for (int fuse = 0; fuse < 2; fuse++) {   /* already drawing during precharge: refused, with the fuse blown or intact (R1d) */
        rig_t g; blown(&g, 10e6, 0); g.s.inv_fuse_open = fuse; g.s.bus_idle_a = draw[a]; press(&g); until_fault(&g, 10000);
        CHECK("inverter drawing 0.3 or 3 A during precharge: refused, contactor never driven", g.p.state == PC_FAULT && (g.p.fault == E_PRE_OPEN || g.p.fault == E_PRE) && g.gv14_hi_ms == 0); }
    for (int a = 0; a < 2; a++) { int lo = 1 << 30, hi = 0;
        for (int ph = 0; ph < 190; ph += 20) {
            rig_t g; blown(&g, 10e6, ph); press(&g); run(&g, 3000); CHECK("fuse blown, no draw: the pack closes, nothing shows it", g.p.state == PC_CLOSED);
            g.s.bus_idle_a = draw[a]; const int t = until_fault(&g, 10000); if (t < lo) lo = t; if (t > hi) hi = t;
            CHECK("fuse blown, the inverter starts to draw: E_DROP (X1b) names the fuse and what to do", g.p.fault == E_DROP && strstr(g.p.why, "(X1b)") && strstr(g.p.why, "inverter fuse blown") && strstr(g.p.why, "LOAD+ wire or F202 open") && strstr(g.p.why, "Before clearing or switching on again, unplug the DC load"));
            if (ph || a) continue;   /* it never closes again by itself, not even once everything is in order: clear, then a new request */
            CHECK("after X1b, fuse still blown: open for 11 min", stays_open(&g, 660000) && g.p.state == PC_FAULT);
            g.s.inv_fuse_open = 0; g.s.bus_idle_a = 0; CHECK("fuse replaced, no draw: still open 1 min later", stays_open(&g, 60000) && g.p.state == PC_FAULT && g.p.fault == E_DROP);
            press(&g); CHECK("a close request without a clear does nothing", stays_open(&g, 5000) && g.p.state == PC_FAULT);
            CHECK("cleared", pc_clear(&g.p)); CHECK("after the clear: still open 1 min later", stays_open(&g, 60000) && g.p.state == PC_READY);
            press(&g); run(&g, 3000); CHECK("only a new request closes", g.p.state == PC_CLOSED && g.s.gv14_closed); }
        printf("   inverter fuse blown, %.1f A from after the close: opens %d to %d ms after the draw starts\n", draw[a], lo, hi);
        CHECK("within 0.7 s", lo >= PC_GATE_WAIT_MS && hi <= 700); }
    { rig_t g; blown(&g, 10e6, 0); press(&g); for (int t = 0; t < 5000 && g.p.state != PC_CLOSING; t += 10) rig_loop(&g, false, false); g.s.bus_idle_a = 0.3; until_fault(&g, 5000);
      CHECK("fuse blown, the draw starts while closing: E_CLOSE names the fuse", g.p.fault == E_CLOSE && strstr(g.p.why, "inverter fuse blown") && !strstr(g.p.why, "F202") && strstr(g.p.why, "Before clearing or switching on again, unplug the DC load")); }
    /* no draw: only a leak pulls LOAD+ down. Staying closed is a known limit (runtime-safety.md X1b), not a pass or a failure of the pack */
    { rig_t g; blown(&g, 100e3, 0); press(&g); run(&g, 3000); const int t = until_fault(&g, 120000); printf("   inverter fuse blown, no draw, 100 kohm (D2) leak: opens %.0f s later\n", t / 1000.0); CHECK("100 kohm: E_DROP in under a minute", g.p.fault == E_DROP && t < 60000); }
    { rig_t g; blown(&g, 10e6, 0); press(&g); run(&g, 3000); const int t = until_fault(&g, 600000); printf("   inverter fuse blown, no draw, 10 Mohm leak: %s after %.0f s\n", pc_state_name(g.p.state), t / 1000.0); CHECK("10 Mohm: the known limit, still closed after 10 min", g.p.state == PC_CLOSED); }
}

/* C1 burst budget over opens, restarts and limit changes (main-battery's heat study, 2026-12-24): only the core, exact currents, 10 ms steps */
typedef struct { pc_t c; pc_in_t x; uint32_t t; } bb_t;
static double bb_run(bb_t *b, int ma, double s) {                             /* returns the seconds until the core leaves CLOSED, or s */
    b->x.current_ma = ma; const bool was = b->c.state == PC_CLOSED;
    for (int i = 0; i < (int)(s * 100 + 0.5); i++) { b->t += 10; b->x.now_ms = b->t; const pc_out_t o = pc_step(&b->c, &b->x); b->x.x2_low = !!(o.outs & OUT_GV14_EN); if (was && b->c.state != PC_CLOSED) return (i + 1) / 100.0; }
    return s; }
static void bb_boot(bb_t *b, int soc, int dc) { memset(b, 0, sizeof *b); b->t = 100000; pc_in_t *x = &b->x; x->sample_ok = x->shunt_ok = x->selftest_ok = true; for (int i = 0; i < 4; i++) x->cell_mv[i] = 3300; x->stack_mv = 13200; for (int i = 0; i < 5; i++) x->cell_dc[i] = dc; x->board_dc = 250; x->soc_pct = soc; x->step_a = 175; pc_init(&b->c); }
static bool bb_close(bb_t *b) { b->x.load_mv = 0; b->x.close_press = true; bb_run(b, 0, 0.01); b->x.close_press = false;
    for (int i = 0; i < 400 && b->c.state != PC_CLOSED; i++) { if (b->c.state == PC_PRE_WAIT) b->x.load_mv = 5000; if (b->c.state == PC_PRECHARGE) b->x.load_mv = 13200; bb_run(b, 0, 0.01); } return b->c.state == PC_CLOSED; }
static bool bb_is(bb_t *b, pc_state_t s) { return b->c.state == s && b->c.fault == E_NONE; }
static void burst_budget(void) {   /* 25 °C, 8 % charge: table 12 allows 126 A, the burst map 157 A. In the top step only: 157 A is over all the others */
    bb_t b; double t1, t2, t3;
    bb_boot(&b, 8, 250); CHECK("budget: closes right after a start", bb_close(&b)); t1 = bb_run(&b, 157000, 40); printf("   C1 right after a start, 157 A: opens after %.2f s\n", t1); CHECK("after a start the budget counts as used: a burst is refused, but for what the 1.4 s of closing give back", t1 < 1);
    bb_boot(&b, 50, 250); bb_close(&b); CHECK("175 A steady right after a start: carried for 10 min", bb_run(&b, 175000, 600) == 600 && bb_is(&b, PC_CLOSED));
    bb_boot(&b, 8, 250); bb_run(&b, 0, 130); bb_close(&b); t1 = bb_run(&b, 157000, 40); bb_run(&b, 0, 5); CHECK("reclose 5 s after a C1 trip", bb_is(&b, PC_READY) && bb_close(&b)); t2 = bb_run(&b, 157000, 40);
    bb_run(&b, 0, 17); bb_close(&b); t3 = bb_run(&b, 157000, 40); printf("   157 A: %.2f s, then 5 s open: %.2f s, then 17 s open: %.2f s\n", t1, t2, t3);
    CHECK("full burst: 30 s", t1 > 29.5 && t1 < 30.3); CHECK("5 s open give back 5 of 16.6 s (9 s, and the time of the close itself)", t2 > 9 && t2 < 13); CHECK("17 s open: the full 30 s again", t3 > 29.5 && t3 < 30.3);
    bb_boot(&b, 8, 250); bb_run(&b, 0, 130); bb_close(&b); double hot = 0, all = 0; for (int k = 0; k < 30; k++) { hot += bb_run(&b, 157000, 30); bb_run(&b, 0, 5); all += 35; if (b.c.state == PC_READY) bb_close(&b); }
    printf("   off and on every 5 s for %.0f min: %.0f s at 157 A\n", all / 60, hot); CHECK("off and on again gives no fresh burst", hot < 30 + 30 * 13);
    bb_boot(&b, 8, 250); bb_run(&b, 0, 130); bb_close(&b); bb_run(&b, 157000, 25); b.x.off_press = true; bb_run(&b, 0, 0.01); b.x.off_press = false; bb_run(&b, 0, 2); bb_close(&b); t1 = bb_run(&b, 157000, 40); CHECK("the button's off and on gives no fresh burst either", t1 > 9 && t1 < 13);
    bb_boot(&b, 8, 250); bb_run(&b, 0, 130); bb_close(&b); bb_run(&b, 157000, 25); b.x.cell_dc[0] = 700; bb_run(&b, 0, 5); b.x.cell_dc[0] = 250; CHECK("a fault, then cleared", b.c.state == PC_FAULT && pc_clear(&b.c)); bb_close(&b); t1 = bb_run(&b, 157000, 40); CHECK("nor does clearing a fault", t1 > 5 && t1 < 13);
    /* short enough for the 1 s and the 2 s timers: only the budget sees them */
    for (int k = 0; k < 2; k++) { int m = 0; bb_boot(&b, 50, k ? -5 : 5); bb_run(&b, 0, 130); bb_close(&b); while (m < 40 && b.c.state == PC_CLOSED) { bb_run(&b, 500000, 0.9); bb_run(&b, 0, 3.8); m++; } printf("   500 A for 0.9 s, then 3.8 s of rest, at %.1f °C: opens in pulse %d\n", k ? -0.5 : 0.5, m); CHECK("below 0 °C the heat budget counts with 210 A, not 300", k ? m >= 3 && m <= 6 : m >= 15 && m <= 30); }
    /* main-battery's heat model (2026-12-24): recovery at ic² x time, so a load near the limit gives almost nothing back */
    bb_boot(&b, 8, 250); bb_run(&b, 0, 130); bb_close(&b); bb_run(&b, 157000, 29.9); bb_run(&b, 125000, 58); t1 = bb_run(&b, 157000, 40); bb_run(&b, 0, 1); CHECK("157 A 30 s, 125 A 58 s: a second burst is refused almost at once", bb_is(&b, PC_READY) && t1 < 2.5);
    bb_boot(&b, 8, 250); bb_run(&b, 0, 130); bb_close(&b); int full = 0; for (int k = 0; k < 41; k++) { full += bb_run(&b, 157000, 29.9) == 29.9; bb_run(&b, 0, 17); } CHECK("157 A 30 s, 0 A 17 s, 41 times: every burst allowed", full == 41 && bb_is(&b, PC_CLOSED));
    for (int k = 0; k < 2; k++) { bb_boot(&b, 8, 250); bb_run(&b, 0, 130); bb_close(&b); bb_run(&b, 157000, 29.9); bb_run(&b, 120000, k ? 179 : 100); t1 = bb_run(&b, 157000, 40); printf("   C1 after 157 A 30 s and 120 A for %d s: %.1f s at 157 A\n", k ? 179 : 100, t1); CHECK("120 A: the full burst is back after about 179 s, not after 100", k ? t1 > 29.5 : t1 > 16 && t1 < 18); }
    /* SOC unknown or cold: no burst allowed, budget 0. What is left from a start or a burst must not open a pack that is within its limit */
    const int amps[] = {0, 40000, 157000}; for (int k = 0; k < 3; k++) { bb_boot(&b, -1, 250); bb_close(&b); CHECK("start with SOC unknown: 0, 40 and 157 A for 2 min: stays closed", bb_run(&b, amps[k], 120) == 120 && bb_is(&b, PC_CLOSED)); }
    for (int k = 0; k < 2; k++) { bb_boot(&b, 8, 250); bb_run(&b, 0, 130); bb_close(&b); bb_run(&b, 157000, 29); if (k) b.x.soc_pct = -1; else for (int i = 0; i < 5; i++) b.x.cell_dc[i] = -50;
      CHECK("budget nearly used, then cold or no SOC, 50 A: stays closed", bb_run(&b, 50000, 120) == 120 && bb_is(&b, PC_CLOSED)); b.x.soc_pct = 10; t1 = bb_run(&b, 158000, 5); CHECK("over the limit: opens", t1 < 5); }
    /* recovery: never faster than real time, never without a current reading, and it ends */
    bb_boot(&b, 8, 250); b.x.shunt_ok = false; bb_run(&b, 0, 600); b.x.shunt_ok = true; bb_close(&b); CHECK("no shunt reading while open: nothing recovers", bb_run(&b, 157000, 40) < 1);
    bb_boot(&b, 8, 250); bb_run(&b, 0, 0.1); b.t += 3600000; bb_close(&b); CHECK("an hour without a step: not counted as an hour of rest", bb_run(&b, 157000, 40) < 1.5);
    bb_boot(&b, 8, 250); bb_run(&b, 0, 130); bb_close(&b); b.t += 5000; bb_run(&b, 157000, 0.01); CHECK("nor as 5 s of burst", bb_run(&b, 157000, 40) > 28);
    bb_boot(&b, 8, 250); b.t = 0xFFFFFFFFu - 30000; bb_run(&b, 0, 130); bb_close(&b); t1 = bb_run(&b, 157000, 40); CHECK("the ms counter wraps meanwhile", t1 > 29.5 && t1 < 30.3);
    int w = 0; bb_boot(&b, -1, 250); while (b.c.burst_as2 > 0 && w < 100000) { bb_run(&b, 0, 0.1); w++; } printf("   lowest limit (157 A), open, from a start: recovered after %.1f s\n", w / 10.0); CHECK("no lasting lock-out", w > 700 && w < 730);
    bb_boot(&b, 50, 250); bb_run(&b, 0, 60); bb_close(&b); bb_run(&b, 500000, 1.5); CHECK("500 A: waits for less than 400 A", b.c.state == PC_INV_OFF); bb_run(&b, 500000, 8); const double u = b.c.burst_as2; CHECK("the wait above 400 A counts", u > 1.9e6 && u < 2.3e6);
    { bb_boot(&b, -1, 250); bb_run(&b, 0, 80); bb_close(&b); t1 = bb_run(&b, 158000, 5); printf("   SOC unknown, budget free, 158 A: opens after %.0f ms\n", t1 * 1000); }
}

/* FW-10: a timer that restarted on every good sample could be held off for good. Now bad time counts fully and good time winds back a quarter of its length.
   Patterns on the bare core, 10 ms steps: `bad` ms bad, then `good` ms good. Returns the ms from the first bad sample to the trip, or -1 */
enum { W_UV, W_HV, W_HOT, W_NTC, W_COLD, W_BOARD, W_O1, W_EXT, W_C2, W_N };
static const char *WN[W_N] = {"cell under 2.90 V (U1)", "cell at 3.65 V (B1)", "cell at 60 °C (T1)", "cell NTC invalid", "cell at -20 °C (T2)", "board at 70 °C", "cell over 3.60 V, charging (O1)", "charge current, relay off", "charge over 25 A (C2)"};
static const int WT[W_N] = {PC_UV_MS, PC_HV_MS, PC_TEMP_MS, PC_TEMP_MS, PC_TEMP_MS, PC_TEMP_MS, 1000, PC_EXT_MS, PC_C2_MS};
static void w_set(pc_in_t *x, int w, bool bad) {
    x->cell_mv[1] = !bad ? 3300 : w == W_UV ? 2899 : w == W_HV ? 3650 : w == W_O1 ? 3601 : 3300; x->stack_mv = 9900 + x->cell_mv[1]; x->load_mv = x->stack_mv;
    x->cell_dc[2] = !bad ? 250 : w == W_HOT ? 600 : w == W_NTC ? PC_T_BAD : w == W_COLD ? -200 : 250; x->board_dc = bad && w == W_BOARD ? 700 : 250;
    x->current_ma = bad && w == W_EXT ? -2001 : bad && w == W_C2 ? -25001 : w == W_O1 || w == W_C2 ? -10000 : 0; }
static void w_start(pc_t *p, pc_in_t *x, int w) {
    pc_init(p); memset(x, 0, sizeof *x); x->sample_ok = x->shunt_ok = x->selftest_ok = x->x2_low = true; x->soc_pct = 50; x->step_a = 175; for (int i = 0; i < 4; i++) x->cell_mv[i] = 3300; for (int i = 0; i < 5; i++) x->cell_dc[i] = 250;
    w_set(x, w, false); p->state = PC_CLOSED; p->t_state = 1000; x->ac_sense = w == W_O1 || w == W_C2;
    for (x->now_ms = 1000; x->now_ms < 4000; x->now_ms += 10) { const pc_out_t o = pc_step(p, x); x->rly_driven = !!(o.outs & OUT_CHG_RLY_EN); } }
static bool w_done(const pc_t *p, int w) { return w == W_O1 ? p->chg_full : w == W_C2 ? p->chg_latched : p->state != PC_CLOSED; }
static int w_trip(int w, int bad, int good, int max_ms) {
    pc_t p; pc_in_t x; w_start(&p, &x, w); if ((w == W_O1 || w == W_C2) != p.chg_on) return -2;
    for (int t = 0; t < max_ms; t += 10, x.now_ms += 10) { w_set(&x, w, t % (bad + good) < bad); const pc_out_t o = pc_step(&p, &x); x.rly_driven = !!(o.outs & OUT_CHG_RLY_EN); if (w_done(&p, w)) return t; }
    return -1; }
#define PRE_IN(st, ld) {.now_ms = 500, .sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200 + (st), .load_mv = (ld), .shunt_ok = true, .selftest_ok = true, .x2_low = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = -1}
static bool in_play(const rig_t *g) { return g->p.state >= PC_PRE_GATE && g->p.state <= PC_CLOSING; }
static void partly_charged(void) {   /* X1 (safety hunt): LOAD+ partly charged at the close request */
    const double C[] = {0.0005, 0.0047}; int latched = 0, stuck = 0, told = 0, held_up = 0, closed = 0;
    for (int c = 0; c < 2; c++) for (int dly = 2; dly <= PC_PUMP_DELAY_MS; dly += 3) for (int mv = 500; mv <= 12500; mv += 500) {
        rig_t g; rig_init(&g); rig_boot(&g); g.s.pump_delay_ms = dly; g.s.load_cap_f = C[c]; g.s.load_bleed_ohm = 1e9; run(&g, 400); g.s.load_v = mv / 1000.0; run(&g, 400); g.s.load_v = mv / 1000.0; press(&g); while (in_play(&g)) rig_loop(&g, false, false);
        latched += g.p.state == PC_FAULT; closed += g.p.state == PC_CLOSED; if (g.p.state == PC_READY) { char v[48]; snprintf(v, sizeof v, "at %d.%d V, partly", mv / 1000, mv % 1000 / 100); held_up += g.p.no_close && !!strstr(g.p.no_close, "held up"); told += g.p.no_close && strstr(g.p.no_close, v) && !g.p.bus_good; g.s.load_v = 1; run(&g, 400); press(&g); while (in_play(&g)) rig_loop(&g, false, false); stuck += g.p.state != PC_CLOSED || g.p.no_close; } }
    printf("   X1: healthy bus partly charged: %d closed, %d refused with the voltage, %d latched\n", closed, told, latched);
    CHECK("X1: healthy bus from 0.5 to 12.5 V at the request: never latches", !latched && told && closed > 50); CHECK("X1: ... every refusal closes once LOAD+ has fallen", !stuck && closed + told + held_up == 100);
    int t[2] = {0}; for (int d2 = 0; d2 < 2; d2++) { rig_t g; rig_init(&g); g.s.loadp_bleed = d2; rig_boot(&g); g.s.load_fuse_open = 1; g.s.load_v = 0; run(&g, 2000); press(&g); while (in_play(&g)) { rig_loop(&g, false, false); t[d2] += 10; } CHECK("X1: F202 really open: E_PRE_OPEN all the same", g.p.fault == E_PRE_OPEN && g.s.gv14_closes == 0); }
    printf("   F202 open: E_PRE_OPEN %d ms after the press without D2, %d ms with it\n", t[0], t[1]); CHECK("X1: ... as fast as before (first pulse without D2, 8 pulses with it)", t[0] <= 420 && t[1] <= 3300);
    /* F202 open, no D2, the isolated node partly charged, bus proven by the last close: whatever is pressed, never closed */
    { pc_t p; pc_init(&p); p.bus_good = true; pc_in_t x = PRE_IN(0, 8460); x.close_press = true; int gv = 0; for (int k = 0; k < 30000; k++, x.now_ms += 10) { const pc_out_t o = pc_step(&p, &x); gv += !!(o.outs & OUT_GV14_EN); if (o.outs & OUT_Q901) x.load_mv = 13200; else if (x.load_mv > 0) x.load_mv -= 10; x.x2_low = !!(o.outs & OUT_GV14_EN); }
      CHECK("X1: an isolated node held up behind an open F202, pressed again and again: never closes", !gv); }
    { pc_t p; pc_init(&p); p.state = PC_PRE_WAIT; p.gate_n = 2; p.part_mv = 5000; pc_in_t x = PRE_IN(0, 12000); pc_step(&p, &x); CHECK("X1: only the first pulse is excused: it fell under 3.0 V and then jumped, E_PRE_OPEN", p.fault == E_PRE_OPEN); }
}
/* First use (round 6 C): the current step and EVE's table 12 */
static void t12(int dc, int soc, int amps, const char *n) { const int a = pc_cont_limit_a(dc, soc); if (a != amps) printf("   table 12 at %d, %d %%: %d A, not %d\n", dc, soc, a, amps); CHECK(n, a == amps); }
static void steps(void) {
    static const int TT[] = {-200, -100, 0, 250, 600, 650}, SS[] = {5, 10, 20, 30}, CC[6][4] = {{6, 12, 25, 50}, {19, 38, 50, 50}, {28, 56, 100, 100}, {38, 75, 100, 100}, {38, 75, 100, 100}, {0, 0, 0, 0}};
    for (int i = 0; i < 6; i++) for (int j = 0; j < 4; j++) t12(TT[i], SS[j], CC[i][j] * 210 / 100, "table 12: every point of EVE's");
    t12(-150, 50, 105, "between rows"); t12(-50, 50, 157, "-5 °C: 0.75C"); t12(125, 5, 69, "12.5 °C, 5 %: 0.33C"); t12(250, 15, 183, "between columns"); t12(-50, 15, 128, "between both"); t12(625, 50, 105, "hot side");
    t12(-400, 50, 105, "under -20 °C: the last row (T2 opens)"); t12(700, 50, 0, "over 65 °C"); t12(250, 0, 79, "under 5 %: the 5 % row"); t12(250, -1, 210, "charge unknown: temperature alone"); t12(-100, -1, 105, "... cold"); t12(250, 100, 210, "full"); t12(PC_T_BAD, 50, 105, "no reading (T1/T2 opens)");
    { bool ok = true; for (int s = -1; s <= 100; s++) for (int t = -250; t <= 700; t++) { const int a = pc_cont_limit_a(t, s); ok &= a >= 0 && a <= 210 && (t >= 600 || a <= pc_cont_limit_a(t + 1, s)) && (t < 250 || a >= pc_cont_limit_a(t + 1, s)) && (s < 0 || s == 100 || a <= pc_cont_limit_a(t, s + 1)); } CHECK("rises up to 25 °C, falls over 60, rises with the charge, everywhere", ok); }
    /* docs/power-train.md: what each current needs */
    const struct { int a, cold, hot, s25, s0; } R[] = {{120, -80, 620, 8, 11}, {140, -60, 610, 9, 13}, {150, -50, 610, 10, 14}, {157, -50, 610, 10, 15}, {175, -30, 600, 14, 17}};
    for (int i = 0; i < 5; i++) CHECK("the table in docs/power-train.md", pc_cont_limit_a(R[i].cold, 50) >= R[i].a && pc_cont_limit_a(R[i].cold - 10, 50) < R[i].a && pc_cont_limit_a(R[i].hot, 50) >= R[i].a && pc_cont_limit_a(R[i].hot + 10, 50) < R[i].a && pc_cont_limit_a(250, R[i].s25) >= R[i].a && pc_cont_limit_a(250, R[i].s25 - 1) < R[i].a && pc_cont_limit_a(0, R[i].s0) >= R[i].a && pc_cont_limit_a(0, R[i].s0 - 1) < R[i].a);
    CHECK("steps", pc_step_next(0) == 80 && pc_step_next(40) == 80 && pc_step_next(80) == 120 && pc_step_next(120) == 150 && pc_step_next(150) == 175 && pc_step_next(175) == 175);
    { bool ok = true; for (int a = -400; a < 400; a++) ok &= pc_step_a(a) == (a == 80 || a == 120 || a == 150 || a == 175 ? a : 40); CHECK("no other number is a step: 40 A", ok); }
    bb_t b; const int st[] = {0, 40, 80, 120, 150, 175, -1, 300, 41}; const int is[] = {40, 40, 80, 120, 150, 175, 40, 40, 40};
    for (int i = 0; i < 9; i++) for (int k = 0; k < 2; k++) { bb_boot(&b, k ? 50 : -1, 250); b.x.step_a = st[i]; bb_run(&b, 0, 80); bb_close(&b); const int top = is[i] == 175 && !k ? 157 : is[i];
        CHECK("at the step: stays closed", bb_run(&b, top * 1000, 60) == 60 && bb_is(&b, PC_CLOSED)); const double t = bb_run(&b, top * 1000 + 1000, 10); CHECK("1 A over the step: opens after 2 s, no latch", (top == 175 ? t > 0.95 && t < 1.05 : top == 157 ? t < 0.05 : t > 1.95 && t < 2.05) && b.c.fault == E_NONE && b.c.by == PC_BY_OC); }
    for (int i = 40; i <= 175; i++) if (pc_step_a(i) == i) { bb_boot(&b, 50, 250); b.x.step_a = i; bb_run(&b, 0, 80); bb_close(&b); const double t = bb_run(&b, 300000, 40); CHECK("300 A in any step: open within 1.1 s", t < 1.1); }
    { bb_boot(&b, 50, 250); b.x.step_a = 40; bb_run(&b, 0, 80); bb_close(&b); bool o = true; for (int k = 0; k < 50; k++) { o &= bb_run(&b, 60000, 1) == 1; o &= bb_run(&b, 0, 5) == 5; } CHECK("60 A for 1 s every 6 s in the 40 A step: stays closed", o); double t = 0; for (int k = 0; k < 20 && b.c.state == PC_CLOSED; k++) { t += bb_run(&b, 60000, 1); if (b.c.state == PC_CLOSED) t += bb_run(&b, 0, 1); } CHECK("1 s on, 1 s off: opens (a gap doesn't reset it)", b.c.state != PC_CLOSED && t < 6); }
    { bb_boot(&b, 8, 250); b.x.step_a = 150; bb_run(&b, 0, 130); bb_close(&b); const double t = bb_run(&b, 157000, 40); CHECK("157 A held in the 150 A step: 2 s, not 30", t < 2.05); bb_boot(&b, 8, 250); bb_run(&b, 0, 130); bb_close(&b); const double u = bb_run(&b, 157000, 40); CHECK("... in the top step about 30 s", u > 29.5 && u < 30.3); }
    { bb_boot(&b, 50, 250); b.x.step_a = 120; bb_run(&b, 0, 80); bb_close(&b); bb_run(&b, 110000, 5); b.x.cell_dc[3] = -199; const double t = bb_run(&b, 110000, 600); CHECK("one cold sensor lowers the limit to 105 A: 110 A opens later on", t > 20 && t < 600); bb_boot(&b, 50, 250); bb_run(&b, 0, 80); bb_close(&b); b.x.cell_dc[4] = 599; CHECK("59.9 °C at 175 A: stays", bb_run(&b, 175000, 60) == 60); }
    { bb_boot(&b, 50, 250); b.x.step_a = 150; bb_run(&b, 0, 80); bb_close(&b); const double t = bb_run(&b, 158000, 5); CHECK("158 A opens at once in the 150 A step, as before the steps, although the charge is known", t < 0.05); bb_boot(&b, 50, 250); bb_run(&b, 0, 80); bb_close(&b); CHECK("... and stays in the 175 A step", bb_run(&b, 158000, 5) == 5); }
    { bb_boot(&b, -1, 250); b.x.step_a = 40; bb_run(&b, 0, 80); bb_close(&b); bb_run(&b, 41000, 1.9); b.x.off_press = true; bb_run(&b, 0, 1); b.x.off_press = false; bb_run(&b, 0, 1); bb_close(&b); const double t = bb_run(&b, 41000, 5); CHECK("a new close starts the 2 s again", t > 1.9 && t < 2.1); }
    { const char *w; pc_in_t x = {.cell_dc = {250, 250, 250, 250, 250}, .soc_pct = 50, .step_a = 40}; bool ok = pc_limit_a(&x, &w) == 40 && !strcmp(w, "step"); x.step_a = 175; ok &= pc_limit_a(&x, &w) == 175 && !strcmp(w, "step"); x.soc_pct = -1; ok &= pc_limit_a(&x, &w) == 157 && !strcmp(w, "pack"); x.cell_dc[2] = -150; ok &= pc_limit_a(&x, &w) == 105 && !strcmp(w, "cold"); x.cell_dc[2] = 640; ok &= pc_limit_a(&x, &w) == 42 && !strcmp(w, "hot"); x.cell_dc[2] = 250; x.soc_pct = 8; ok &= pc_limit_a(&x, &w) == 126 && !strcmp(w, "charge"); x.step_a = 120; ok &= pc_limit_a(&x, &w) == 120 && !strcmp(w, "step"); CHECK("the limit and its reason, for the page", ok); }
}
/* Round 6 O: the largest cells-minus-stack gap since the last close. Display and log only */
static void gap(void) {
    pc_t p; pc_in_t x; w_start(&p, &x, W_HV); CHECK("gap: none but 0 while they agree", p.gap_on && p.gap_mv == 0);
#define G(st, n) do { x.stack_mv = 13200 - (st); for (int k_ = 0; k_ < (n); k_++) { x.now_ms += 10; pc_step(&p, &x); } } while (0)
    G(310, 1); const uint32_t t = x.now_ms; G(20, 200); CHECK("gap: one sample is kept, with its time", p.gap_mv == 310 && p.t_gap == t); G(-400, 1); G(0, 5); CHECK("gap: the larger one the other way, sign kept", p.gap_mv == -400); G(400, 1); CHECK("gap: an equal one later doesn't move it", p.gap_mv == -400);
    x.cell_mv[1] = -1; x.sample_ok = false; { pc_t q = p; pc_in_t y = x; y.now_ms += 10; pc_step(&q, &y); CHECK("gap: a lost sample doesn't count", q.gap_mv == -400); y.sample_ok = true; q = p; pc_step(&q, &y); CHECK("gap: nor one with an unread cell", q.gap_mv == -400); }
    x.sample_ok = true; x.cell_mv[1] = 3300; G(700, 90); CHECK("gap: over the limit, still closed", p.state == PC_CLOSED && p.gap_mv == 700); G(650, 20); CHECK("gap: E_SPI, the peak stays for the log", p.state == PC_FAULT && p.fault == E_SPI && p.gap_mv == 700); G(2000, 5); CHECK("gap: nothing counts while open", p.gap_mv == 700);
    p.state = PC_CLOSING; p.fault = E_NONE; p.t_state = x.now_ms; p.w_hv = 0; p.sum_on = false; x.load_mv = 13200; G(-100, 70); CHECK("gap: a new close starts at zero", p.state == PC_CLOSED && p.gap_mv == -100);
    w_start(&p, &x, W_HV); G(300, 1); p.state = PC_CLOSING; p.t_state = x.now_ms - 500; G(800, 1); p.t_sum = x.now_ms - 1000; G(810, 1); CHECK("gap: a trip while closing carries its own reading", p.fault == E_SPI && p.gap_mv == 810);
}
/* Round 6 D: 8 h of charging without getting full */
static void hours(void) {
    pc_t p; pc_in_t x; w_start(&p, &x, W_C2); CHECK("8 h: charging", p.chg_on && p.chg_ms > 0 && p.chg_ms < 4000);
#define H(n) do { for (int k_ = 0; k_ < (n); k_++) { x.now_ms += 10; const pc_out_t o_ = pc_step(&p, &x); x.rly_driven = !!(o_.outs & OUT_CHG_RLY_EN); } } while (0)
    H(1); const uint32_t c0 = p.chg_ms; H(1000); CHECK("8 h: counts real time with the relay commanded on", p.chg_ms == c0 + 10000); x.now_ms += 700; H(1); CHECK("... a long pass too", p.chg_ms == c0 + 10710);
    CHECK("8 h is 28800 s", PC_CHG_MAX_MS == 28800000u); p.chg_ms = PC_CHG_MAX_MS - 15; H(1); CHECK("8 h: still on at the last pass", p.chg_on); H(1); CHECK("8 h: stops, contactor stays closed, no fault, and says so", p.chg_ms == PC_CHG_MAX_MS && !p.chg_on && p.state == PC_CLOSED && p.fault == E_NONE && !strcmp(p.chg_why, PC_TXT_HOURS));
    x.current_ma = 0; x.ac_sense = false; H(100000); x.ac_sense = true; H(100000); CHECK("8 h: neither time nor a pulled plug starts it again", !p.chg_on && p.chg_ms == PC_CHG_MAX_MS);
    { pc_t q = p; q.state = PC_FAULT; q.fault = E_TEMP; pc_clear(&q); CHECK("8 h: nor clearing a fault", q.chg_ms == PC_CHG_MAX_MS); }
    p.chg_ms = 0; H(100); CHECK("8 h: the press starts it again", p.chg_on); H(500); x.ac_sense = false; x.stack_mv = 13200; x.current_ma = 0; const uint32_t c1 = p.chg_ms; H(6100); CHECK("unplugged: the relay goes off after a minute without current", !p.chg_on); const uint32_t c2 = p.chg_ms; CHECK("... that minute counted", c1 < 6000 && c2 > 59000); H(1000); CHECK("... then the count stands, it doesn't reset", p.chg_ms == c2);
    w_start(&p, &x, W_C2); p.chg_ms = 20000000; for (int i = 0; i < 4; i++) x.cell_mv[i] = 3540; x.stack_mv = x.load_mv = 14160; x.current_ma = -2000; H(6100); CHECK("8 h: a full charge resets it", p.full_stops == 1 && p.chg_ms == 0 && !p.chg_on);
    w_start(&p, &x, W_C2); p.chg_ms = 20000000; x.cell_mv[0] = 3610; x.stack_mv = x.load_mv = 13510; x.current_ma = -10000; H(200); CHECK("8 h: one cell at 3.60 V (O1) is not a full charge", p.chg_full && p.chg_ms > 20000000);
}
static void lock_core(void) {   /* round 6 N: the contactor's lock, and who opened it (core/pc_lock takes its evidence from there) */
    { pc_t p; pc_init(&p); p.bus_good = true; pc_in_t x = PRE_IN(0, 13200); x.locked = x.close_press = true; bool moved = false; for (int k = 0; k < 500; k++, x.now_ms += 10) { const pc_out_t o = pc_step(&p, &x); moved |= o.outs != 0 || p.state != PC_READY; }
      CHECK("lock: no close, nothing driven, no fault, and it says why", !moved && p.no_close && !strcmp(p.no_close, PC_TXT_LOCK)); x.locked = false; pc_step(&p, &x); CHECK("lock: gone, the next press starts a close", p.state != PC_READY); }
    { int gv[2] = {0, 0}, q9[2] = {0, 0}; pc_state_t st[2]; for (int u = 0; u < 2; u++) { pc_t p; pc_init(&p); p.bus_good = true; pc_in_t x = PRE_IN(0, 3000); x.unsure = u; x.close_press = true; for (int k = 0; k < 150 && !gv[u]; k++, x.now_ms += 10) { const pc_out_t o = pc_step(&p, &x); x.close_press = false; gv[u] += !!(o.outs & OUT_GV14_EN); q9[u] += !!(o.outs & OUT_Q901); if (p.state == PC_PRE_WAIT) x.load_mv = 4000; if (p.state == PC_PRECHARGE) x.load_mv = 13200; } st[u] = p.state; }
      CHECK("relay not shown open: the precharge runs, the GV14 stays off", gv[0] == 1 && !gv[1] && q9[1] > 40 && st[1] != PC_CLOSING); }
    { pc_t p; pc_init(&p); p.bus_good = true; pc_in_t x = PRE_IN(0, 3001); x.unsure = x.close_press = true; pc_step(&p, &x); CHECK("relay not shown open, LOAD+ up: refused, no lock, and says what to do", p.state == PC_READY && p.no_close && !strcmp(p.no_close, PC_TXT_UNSURE)); }
    { pc_t p; pc_init(&p); p.bus_good = true; p.state = PC_PRECHARGE; pc_in_t x = PRE_IN(0, 13200); x.unsure = true; pc_out_t o = {0}; for (int k = 0; k < 50; k++, x.now_ms += 10) o = pc_step(&p, &x); CHECK("... still in the precharge at 0.5 s", p.state == PC_PRECHARGE && (o.outs & OUT_Q901)); x.unsure = false; o = pc_step(&p, &x); CHECK("shown: it goes on in the same precharge", p.state == PC_CLOSING && (o.outs & OUT_GV14_EN)); }
    int left = 0, latched = 0, on = 0; for (int s = PC_PRE_GATE; s <= PC_PRECHARGE; s++) { pc_t p; pc_init(&p); p.state = (pc_state_t)s; pc_in_t x = PRE_IN(0, 13200); p.t_state = x.now_ms; x.locked = true; const pc_out_t o = pc_step(&p, &x); left += p.state != PC_READY && p.state != PC_OPENING && p.state != PC_INV_OFF; latched += p.state == PC_FAULT; on += !!(o.outs & (OUT_Q901 | OUT_CHG_RLY_EN)); }
    CHECK("lock during a close: back out of it, no latch", !left && !latched && !on);
    { pc_t p; pc_in_t x; w_start(&p, &x, W_HV); x.off_press = true; pc_step(&p, &x); CHECK("opened in order: by = order", p.state != PC_CLOSED && p.by == PC_BY_ORDER); }
    { pc_t p; pc_in_t x; w_start(&p, &x, W_HV); for (int i = 0; i < 4; i++) x.cell_mv[i] = 2850; x.stack_mv = x.load_mv = 11400; for (int k = 0; k < 700 && p.state == PC_CLOSED; k++) { x.now_ms += 10; pc_step(&p, &x); } CHECK("opened by U1: by = UV", p.state != PC_CLOSED && p.by == PC_BY_UV); }
    { pc_t p; pc_in_t x; w_start(&p, &x, W_HV); x.current_ma = 320000; for (int k = 0; k < 700 && p.state == PC_CLOSED; k++) { x.now_ms += 10; pc_step(&p, &x); } CHECK("opened by C1: by = OC", p.state != PC_CLOSED && p.by == PC_BY_OC); }
}
static void windback(void) {
    static const int SHARE[] = {250, 360, 500, 600, 800, 990}; char nm[160];
    printf("   ms from the first bad sample to the trip, 1 s pattern with 25/36/50/60/80/99 %% bad, then steady:\n");
    for (int w = 0; w < W_N; w++) { printf("     %-32s", WN[w]); for (int s = 0; s < 6; s++) { const int t = w_trip(w, SHARE[s], 1000 - SHARE[s], 200000); printf(" %6d", t); snprintf(nm, sizeof nm, "%s: %d %% bad in every second trips", WN[w], SHARE[s] / 10); CHECK(nm, t >= WT[w] - 10); }
        const int t = w_trip(w, 1000, 0, 20000); printf(" %6d\n", t); snprintf(nm, sizeof nm, "%s: steady: at its time, not before, not after", WN[w]); CHECK(nm, t == WT[w] - 10 || t == WT[w]);
        const int one = w_trip(w, WT[w] - 20, 10, 60000); snprintf(nm, sizeof nm, "%s: one good sample just before each trip (FW-10) doesn't hold it off", WN[w]); CHECK(nm, one > 0 && one <= WT[w] + 20);
        const int alt = w_trip(w, 10, 10, 60000); snprintf(nm, sizeof nm, "%s: every second sample bad", WN[w]); CHECK(nm, alt > 0 && alt < 3 * WT[w]);
        snprintf(nm, sizeof nm, "%s: under a fifth bad never trips, 2 min", WN[w]); CHECK(nm, w_trip(w, 190, 810, 120000) == -1); }
    int t = w_trip(W_UV, 4000, 1000, 60000); printf("   U1, 4 s under 2.90 V, 1 s rest: %.2f s\n", t / 1000.0); CHECK("... trips at about 6.3 s", t >= 6200 && t <= 6300);
    t = w_trip(W_UV, 4000, 7000, 60000); printf("   U1, 4 s of every 11 s: %.2f s\n", t / 1000.0); CHECK("... trips at about 14 s", t > 13000 && t < 15000);
    CHECK("U1, a 1 s dip every 10 s: never, 10 min", w_trip(W_UV, 1000, 9000, 600000) == -1);
    {   /* the board's sensor flickers while charging: charging has just started again when the time is full (only after a late pass). The relay goes first; a good sample in its 20 ms changes nothing */
      pc_t p; pc_in_t x; w_start(&p, &x, W_O1); bool relay = false; for (int k = 0; k < 280; k++) { x.now_ms += k == 279 ? 400 : 10; w_set(&x, W_BOARD, k < 190 || k == 279); x.current_ma = -10000; if (k == 279) relay = p.chg_on; const pc_out_t o = pc_step(&p, &x); x.rly_driven = !!(o.outs & OUT_CHG_RLY_EN); }
      CHECK("T1 while the relay is on: relay off, GV14 still on", relay && !x.rly_driven && p.state == PC_CLOSED); w_set(&x, W_BOARD, false); int k = 0; for (; k < 5 && p.state == PC_CLOSED; k++) { x.now_ms += 10; pc_step(&p, &x); } CHECK("... then a good sample: opens 20 ms later all the same, with its reason", k == 2 && p.fault == E_TEMP && strstr(p.why, "70 °C")); }
    { pc_t p; pc_init(&p); p.state = PC_CLOSING; p.t_state = 0; p.t_prev = 640; p.w_uv = p.w_hot = p.w_ext = p.w_oc = p.w_hv = 9999; p.hot_why = "old"; pc_in_t x = PRE_IN(0, 13200); x.now_ms = 650; pc_step(&p, &x);
      CHECK("entry to CLOSED: every timer but B1's starts at 0", p.state == PC_CLOSED && !p.w_uv && !p.w_hot && !p.w_ext && !p.w_oc && !p.hot_why && p.w_hv == 9989);
      p.w_ov = 9999; x.ac_sense = true; for (int k = 0; k < 100 && !p.chg_on; k++) { x.now_ms += 10; pc_step(&p, &x); } CHECK("charge start: O1's timer starts at 0", p.chg_on && !p.w_ov); }
    { pc_t p; pc_init(&p); p.state = PC_CLOSING; p.t_state = 0; p.t_prev = 90; pc_in_t x = PRE_IN(0, 13200); x.now_ms = 100; x.cell_mv[2] = 3660; pc_step(&p, &x); const uint32_t a = p.w_hv; x.now_ms = 110; x.cell_mv[2] = 3649; pc_step(&p, &x); CHECK("B1's timer runs in CLOSING, at 3.65 V only", a == 10 * PC_WIND_BACK && p.w_hv == a - 10); }
    /* a new close starts afresh, and so does B1 when the coil is first driven */
    { pc_t p; pc_in_t x; w_start(&p, &x, W_UV); w_set(&x, W_UV, true); for (int k = 0; k < 450; k++, x.now_ms += 10) pc_step(&p, &x); CHECK("4.5 s under 2.90 V: closed", p.state == PC_CLOSED);
      p.state = PC_CLOSING; p.t_state = x.now_ms - PC_OPERATE_MS - PC_CONFIRM_MS; pc_step(&p, &x); CHECK("closes again", p.state == PC_CLOSED); int k = 0; for (; k < 600 && p.state == PC_CLOSED; k++) { x.now_ms += 10; pc_step(&p, &x); } CHECK("a new close: the full 5 s", k >= 499 && k <= 501); }
    { pc_t p; pc_in_t x; w_start(&p, &x, W_HV); pc_init(&p); p.state = PC_CLOSED; p.t_state = x.now_ms = 0u - 1000; pc_step(&p, &x); w_set(&x, W_HV, true); int k = 0; for (; k < 600 && p.state == PC_CLOSED; k++) { x.now_ms += 10; pc_step(&p, &x); } CHECK("the ms counter passes 0 meanwhile: no step lost", k == PC_HV_MS / 10); }
    /* sensor noise around a limit: a value truly under it, noise of the size of the distance: no trip; the same noise with the value on the limit: trips */
    for (int on = 0; on < 2; on++) { pc_t p; pc_in_t x; w_start(&p, &x, W_HOT); unsigned r = 1; int k = 0; for (; k < 60000 && p.state == PC_CLOSED; k++, x.now_ms += 10) { int g = 0; for (int i = 0; i < 12; i++) { r = r * 1103515245u + 12345u; g += (int)((r >> 16) % 7) - 3; } /* sigma 6.9 -> 0.7 K */ x.cell_dc[2] = (on ? 600 : 592) + g; pc_step(&p, &x); }
      CHECK(on ? "noise, sensor at 60.0 °C: trips within 10 s" : "noise 0.7 K, sensor at 59.2 °C: no trip in 10 min", on ? p.fault == E_TEMP && k < 1000 : p.state == PC_CLOSED); }
}
/* false trips: 24 h of the simulator's days, full pack on the mains, loads that pulse, inverter start dips */
static void normal_day(void) {
    rig_t g; rig_init(&g); g.s.k1101_fitted = 0; g.s.load_bleed_ohm = 2000; rig_boot(&g); press(&g); run(&g, 3000); g.loop_ms = 10; int trips = 0, waits = 0; unsigned r = 7; uint32_t next = 0; bool lying = false;
    for (int k = 0; k < 8640000; k++) { const uint32_t t = g.s.now_ms; const int h = k / 360000;
        if (h == 0 || (h >= 8 && h < 14)) g.s.ac_present = 1; else g.s.ac_present = 0;
        if (t >= next) { r = r * 1103515245u + 12345u; const int c = (r >> 16) % 8; g.s.load_a = c == 0 ? 150 : c == 1 ? 40 : c < 6 ? 9 : 0; next = t + (c == 0 ? 1500 : c == 1 ? 300 : 7000); if (h >= 8 && h < 14) g.s.load_a /= 10; }
        if (g.p.chg_ms >= PC_CHG_MAX_MS && g.s.ac_present) { waits++; g.p.chg_ms = 0; }   /* "Charge again". With a load after the plug is pulled the relay stays on (review M3), so its hours count */
        rig_loop(&g, false, false); lying |= !g.selftest_ok; if (g.p.state != PC_CLOSED) { trips++; WHY(g); break; } }
    printf("   24 h of pulsing loads and two charges: %d trips, %d times \"Charge again\", charge now %.0f %%\n", trips, waits, g.s.cell_soc[0] * 100); CHECK("24 h of normal use: no trip", !trips && !lying);
}

int main(int argc, char **argv) {
    if (argc > 1 && !strcmp(argv[1], "day")) { normal_day(); return fails != 0; }   /* about a minute: once in make check, not in every mutant */
    burst_budget(); lock_core(); steps(); gap(); hours(); windback(); partly_charged();
    /* 1. healthy close, every bus size */
    const double caps[] = {1e-3, 2.2e-3, 4.7e-3};   /* 0.5 mF fails boot P3 with the sim's 2 kΩ bleed: sim README finding 8 */
    for (int c = 0; c < 3; c++) {
        rig_t g; rig_init(&g); g.s.load_cap_f = caps[c]; rig_boot(&g);
        CHECK("healthy: self-test passes", g.selftest_ok);
        int contact_before = g.s.gv14_closed; press(&g); run(&g, 2000);
        char nm[96]; snprintf(nm, sizeof nm, "healthy %.1f mF: CLOSED, contacts closed, no fault", caps[c] * 1e3);
        CHECK(nm, g.p.state == PC_CLOSED && g.s.gv14_closed && !contact_before && g.p.fault == E_NONE);
        if (g.p.state != PC_CLOSED) printf("   state %s fault %s why %s load %.2f V\n", pc_state_name(g.p.state), st_code_name(g.p.fault), g.p.why, g.s.load_v);
        snprintf(nm, sizeof nm, "healthy %.1f mF: inrush through the contacts small (bus within 1 V before close)", caps[c] * 1e3);
        CHECK(nm, g.s.r911_mj < 21400);
        g.s.load_a = 50; run(&g, 1000);
        CHECK("closed under 50 A load stays CLOSED", g.p.state == PC_CLOSED);
        rig_loop(&g, false, true); run(&g, 200);
        CHECK("button off: READY, contacts open, coil off", g.p.state == PC_READY && !g.s.gv14_closed && !(g.s.out & OUT_GV14_EN));
        /* re-close inside 60 s: gate skipped, no false E_PRE_OPEN (fw review MAJOR 3) */
        g.s.load_a = 0; run(&g, 1000); press(&g); run(&g, 2000);
        snprintf(nm, sizeof nm, "%.1f mF: re-close inside 60 s closes (no false E_PRE_OPEN)", caps[c] * 1e3);
        CHECK(nm, g.p.state == PC_CLOSED);
        if (g.p.state != PC_CLOSED) printf("   state %s fault %s why %s\n", pc_state_name(g.p.state), st_code_name(g.p.fault), g.p.why);
    }
    /* 2. GV14_EN never high before precharge is done, and Q901 bounded */
    { rig_t g; rig_init(&g); g.s.load_cap_f = 4.7e-3; rig_boot(&g); press(&g);
      double vmin_at_close = 99; for (int t = 0; t < 2000; t += 10) { pc_out_t o = rig_loop(&g, false, false); if ((o.outs & OUT_GV14_EN) && g.gv14_hi_ms == 10) vmin_at_close = g.s.pack_v - g.s.load_v; }
      CHECK("GV14_EN first goes high with LOAD+ within 1 V of B+", vmin_at_close < 1.0);
      CHECK("precharge stays on >= 20 ms after GV14_EN (operate time)", g.overlap_ms >= 20);
      CHECK("Q901 on for at most 2 × 0.5 s + 20 ms in one go", g.max_q901_ms <= 1030); }
    /* 3. open load fuse: the band gate refuses (E_PRE_OPEN), contactor never driven */
    { rig_t g; rig_init(&g); rig_boot(&g); g.s.load_fuse_open = 1; g.s.load_bleed_ohm = 2000; run(&g, 61000); press(&g);   /* fuse blows after a good boot; > 60 s later */ run(&g, 2000);
      CHECK("open load fuse (bleeds): E_PRE_OPEN, GV14 never driven", g.p.state == PC_FAULT && g.p.fault == E_PRE_OPEN && g.s.gv14_closes == 0 && g.gv14_hi_ms == 0); }
    { rig_t g; rig_init(&g); rig_boot(&g); g.s.load_fuse_open = 1; g.s.load_bleed_ohm = 10e6; run(&g, 61000); press(&g); run(&g, 2000);
      CHECK("open load fuse (holds): E_PRE_OPEN, GV14 never driven", g.p.state == PC_FAULT && g.p.fault == E_PRE_OPEN && g.gv14_hi_ms == 0); }
    /* 4. precharge path dead (Q901 open): two time-outs, E_PRE, contactor never driven */
    { rig_t g; rig_init(&g); rig_boot(&g); g.s.q901 = FET_OPEN; run(&g, 61000); press(&g); run(&g, 5000);
      CHECK("Q901 open after boot: refused (E_PRE_OPEN or E_PRE), GV14 never driven", g.p.state == PC_FAULT && (g.p.fault == E_PRE_OPEN || g.p.fault == E_PRE) && g.gv14_hi_ms == 0); }
    /* 5. coil open: contacts never close: E_CLOSE (X2 reads low for an open coil, so LOAD+ decides) */
    { rig_t g; rig_init(&g); rig_boot(&g); g.s.gv14_coil_open = 1; g.s.load_a = 5; g.s.bus_idle_a = 5; run(&g, 300); press(&g);   /* the load also drains the bus while the contacts stay open */ run(&g, 5000);
      CHECK("coil open after boot, 5 A load: refused or E_CLOSE, never CLOSED", g.p.state == PC_FAULT && (g.p.fault == E_CLOSE || g.p.fault == E_PRE_OPEN) && !g.s.gv14_closed);
      if (g.p.state != PC_FAULT) printf("   state %s why %s\n", pc_state_name(g.p.state), g.p.why); }
    /* 6. guards */
    { rig_t g; rig_init(&g); rig_boot(&g); g.selftest_ok = false; press(&g); run(&g, 500);
      CHECK("self-test not passed: refused, stays READY", g.p.state == PC_READY && g.s.gv14_closes == 0); }
    { rig_t g; rig_init(&g); for (int i = 0; i < 4; i++) g.s.cell_soc[i] = 0.01; rig_boot(&g); press(&g); run(&g, 500);
      CHECK("cells under 3.00 V: refused", g.p.state != PC_CLOSED && g.s.gv14_closes == 0); }
    { rig_t g; rig_init(&g); rig_boot(&g); g.s.load_v = g.s.pack_v; g.s.load_bleed_ohm = 1e9; run(&g, 61000); press(&g); run(&g, 2000);
      CHECK("LOAD+ held at B+ for 61 s, bus never proven (could be an open F202 node): close refused, no latch, no E_WELD", g.p.state == PC_READY && g.p.fault == E_NONE && g.s.gv14_closes == 0); }
    { rig_t g; rig_init(&g); rig_boot(&g); press(&g); run(&g, 2000); CHECK("proven bus: closed", g.p.state == PC_CLOSED);
      rig_loop(&g, false, true); run(&g, 500); g.s.load_bleed_ohm = 1e9; run(&g, 120000); press(&g); run(&g, 2000);
      CHECK("bus proven by the last close, still held up 2 min later (no bleed): closes with the gate skipped (top-up)", g.p.state == PC_CLOSED && g.s.gv14_closes == 2); }
    { rig_t g; rig_init(&g); rig_boot(&g); g.s.load_fuse_open = 1; press(&g); run(&g, 1500);
      CHECK("F202 open: gate catches it, E_PRE_OPEN", g.p.state == PC_FAULT && g.p.fault == E_PRE_OPEN);
      g.s.load_bleed_ohm = 1e9; pc_clear(&g.p); run(&g, 5000); g.s.load_v = g.s.pack_v; run(&g, 400); press(&g); run(&g, 2000);
      CHECK("... cleared and pressed again with the PACK node still at B+: refused, contactor never driven (weld-rule review BLOCKER)", g.p.state == PC_READY && g.s.gv14_closes == 0 && g.gv14_hi_ms == 0); }
    { pc_in_t x = {.now_ms = 1000, .sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .load_mv = 13600, .shunt_ok = true, .selftest_ok = true, .close_press = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = 80};
      pc_t p; pc_init(&p); p.bus_good = true; pc_step(&p, &x); CHECK("LOAD+ 0.4 V above B+ (outside source): refused, no latch", p.state == PC_READY && p.fault == E_NONE); }
    { rig_t g; rig_init(&g); rig_boot(&g); press(&g); run(&g, 100); pc_in_t dummy; (void)dummy;
      bool pre = g.p.state == PC_PRE_GATE || g.p.state == PC_PRE_WAIT || g.p.state == PC_PRECHARGE; g.s.bq_fault_bits |= 0x2; run(&g, 50);
      CHECK("BQ COV (charge-side) during precharge: close aborted to READY, no latch (weld-rule review m)", pre && g.p.state == PC_READY && g.p.fault == E_NONE); }
    { rig_t g; rig_init(&g); rig_boot(&g); for (int t = 0; t < 500; t += 10) rig_loop(&g, false, false); g.p.state = PC_READY;
      pc_in_t x = {.now_ms = 1, .sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .shunt_ok = true, .current_ma = 5000, .selftest_ok = true, .close_press = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}};
      pc_step(&g.p, &x); CHECK("current with everything open: E_WELD", g.p.state == PC_FAULT && g.p.fault == E_WELD); }
    /* 7. trips while closed */
    { rig_t g; rig_init(&g); rig_boot(&g); press(&g); run(&g, 2000); g.s.q802 = FET_OPEN; run(&g, 100);
      CHECK("DDSG side opens while closed: E_DROP (X1), GV14_EN low, and no word of the inverter fuse", g.p.state == PC_FAULT && g.p.fault == E_DROP && !(g.s.out & OUT_GV14_EN) && !strstr(g.p.why, "fuse")); }
    { rig_t g; rig_init(&g); rig_boot(&g); press(&g); run(&g, 2000); g.s.gv14_coil_open = 1; g.s.load_a = 20; run(&g, 2000);   /* sim: an open bus only bleeds through 2 kΩ (the load isn't modelled on it), so LOAD+ falls slowly: worst case */
      CHECK("coil goes open while closed under load: E_DROP (X1b from LOAD+), GV14_EN low", g.p.state == PC_FAULT && g.p.fault == E_DROP && !(g.s.out & OUT_GV14_EN)); }
    { rig_t g; rig_init(&g); rig_boot(&g); press(&g); run(&g, 2000); g.s.bq_silent = 1; run(&g, 30);
      CHECK("BQ link lost while closed: E_SPI, everything low", g.p.state == PC_FAULT && g.p.fault == E_SPI && !(g.s.out & (OUT_GV14_EN | OUT_Q901))); }
    { rig_t g; rig_init(&g); rig_boot(&g); press(&g); run(&g, 2000); g.s.shunt_silent = 1; run(&g, 30);
      CHECK("shunt lost while closed: E_SHUNT, everything low", g.p.state == PC_FAULT && g.p.fault == E_SHUNT && !(g.s.out & OUT_GV14_EN)); }
    /* 8. after a fault nothing re-closes without a clear AND a new press (R1a) */
    { rig_t g; rig_init(&g); rig_boot(&g); press(&g); run(&g, 2000); g.s.shunt_silent = 1; run(&g, 30); g.s.shunt_silent = 0; run(&g, 5000);
      CHECK("fault cleared condition: still FAULT, no re-close", g.p.state == PC_FAULT && !g.s.gv14_closed);
      press(&g); run(&g, 500); CHECK("press while FAULT does nothing", g.p.state == PC_FAULT);
      pc_clear(&g.p); run(&g, 500); CHECK("after clear: READY, still open until a press", g.p.state == PC_READY && !g.s.gv14_closed); }
    /* 9. Q801 short (energised coil) can't be hidden: opening reports E_X2 only with current */
    { rig_t g; rig_init(&g); rig_boot(&g); press(&g); run(&g, 2000); g.s.q801 = FET_SHORT; g.s.load_a = 10; rig_loop(&g, false, true); run(&g, 1000);   /* off now goes through INV_OFF when K1101 is fitted */
      CHECK("Q801 shorted, off pressed under load: E_X2 (needs SHUTDOWN)", g.p.state == PC_FAULT && g.p.fault == E_X2 && st_needs_bq_shutdown(g.p.fault)); }
    /* 10. unit cases the sim can't reach */
    { pc_t p; pc_init(&p); pc_in_t x = {.now_ms = 100000, .sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 10000, .load_mv = 0, .shunt_ok = true, .selftest_ok = true, .close_press = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}};
      pc_step(&p, &x); CHECK("B+ under 10.5 V (measured apart from the cells): refused", p.state == PC_READY); }
    { pc_t p; pc_init(&p); p.state = PC_CLOSED; pc_in_t x = {.now_ms = 1000, .sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .load_mv = 13200, .shunt_ok = true, .x2_low = true, .bq_dsg_fault = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}};
      pc_out_t o = pc_step(&p, &x); CHECK("BQ discharge fault while CLOSED: E_BQ, GV14_EN low", p.state == PC_FAULT && p.fault == E_BQ && !(o.outs & OUT_GV14_EN)); }
    { pc_t p; pc_init(&p); p.state = PC_PRECHARGE; p.t_state = 0; pc_in_t x = {.sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .load_mv = 6000, .shunt_ok = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}};
      for (x.now_ms = 0; x.now_ms <= 600; x.now_ms += 10) pc_step(&p, &x);
      CHECK("precharge time-out once: one retry, still PRECHARGE", p.state == PC_PRECHARGE);
      for (; x.now_ms <= 1200; x.now_ms += 10) pc_step(&p, &x);
      CHECK("precharge time-out twice: E_PRE", p.state == PC_FAULT && p.fault == E_PRE); }
    { rig_t g; rig_init(&g); rig_boot(&g); g.s.q802 = FET_OPEN; run(&g, 61000); press(&g); run(&g, 5000);
      CHECK("lower coil FET open: E_CLOSE because the coil is not driven", g.p.state == PC_FAULT && g.p.fault == E_CLOSE && g.p.why[0] == 'c'); }
    /* 11. increment 2: limits and trips (spec §5 U1, T1, T2, C1, C3; §8; R1b) */
    CHECK("burst limit 25 °C, 50 %: 175 A (no 300 A bursts in first use)", pc_burst_limit_a(250, 50) == 175);
    CHECK("burst limit -5 °C: 175 A (the map says 1C, 210 A, guessed ⚠️)", pc_burst_limit_a(-50, 50) == 175);
        CHECK("burst limit 25 °C, 10 % SOC: 157 A (Table 13: 0.75C)", pc_burst_limit_a(250, 10) == 157);
    CHECK("burst limit SOC unknown: the most conservative row, 157 A", pc_burst_limit_a(250, -1) == 157);
    { rig_t g; rig_init(&g); g.s.k1101_fitted = 0; rig_boot(&g); run(&g, 60000); press(&g); run(&g, 3000); g.s.load_a = 300; run(&g, 900);
      CHECK("300 A for 0.9 s: still CLOSED", g.p.state == PC_CLOSED);
      run(&g, 300); CHECK("300 A for over 1 s: opened, not latched (C1)", g.p.state == PC_READY && !g.s.gv14_closed); }
    { rig_t g; rig_init(&g); g.s.k1101_fitted = 0; rig_boot(&g); press(&g); run(&g, 2000); g.s.load_a = 170; run(&g, 120000);
      CHECK("170 A for 2 min: stays CLOSED (under 175 A continuous)", g.p.state == PC_CLOSED); }
    { rig_t g; rig_init(&g); g.s.k1101_fitted = 0; rig_boot(&g); run(&g, 60000); press(&g); run(&g, 3000); g.s.load_a = 350; run(&g, 800);
      CHECK("350 A: still closed at 0.8 s", g.p.state == PC_CLOSED); run(&g, 500);
      CHECK("350 A over the 300 A cap for > 1 s: opened (C1)", g.p.state == PC_READY && !g.s.gv14_closed); }
    { rig_t g; rig_init(&g); g.s.k1101_fitted = 0; rig_boot(&g); press(&g); run(&g, 2000); g.s.load_a = 450; run(&g, 2000);
      CHECK("450 A, no K1101: C1 waits, GV14 stays closed (never break > 400 A)", g.p.state == PC_INV_OFF && g.s.gv14_closed);
      g.s.load_a = 380; run(&g, 100); CHECK("current falls to 380 A: opens", g.p.state == PC_READY && !g.s.gv14_closed); }
    { rig_t g; rig_init(&g); g.s.k1101_fitted = 1; g.inv_cuts_load = true; rig_boot(&g); run(&g, 60000); press(&g); run(&g, 3000); g.inv_offs = 0; g.s.load_a = 350; run(&g, 1050);
      CHECK("K1101 fitted: inverter-off pulse first, GV14 still closed", g.inv_offs == 1 && g.p.state == PC_INV_OFF && g.s.gv14_closed);
      run(&g, 200); CHECK("then GV14 opens after the inverter step", g.p.state == PC_READY && !g.s.gv14_closed && g.s.current_a < 1); }
    { rig_t g; rig_init(&g); rig_boot(&g); press(&g); run(&g, 2000); g.s.cell_temp_c[2] = 61; run(&g, 300);
      CHECK("cell 61 °C on a BQ NTC: the BQ's OTD (60 °C) trips first: E_BQ", g.p.state == PC_FAULT && g.p.fault == E_BQ); }
    { rig_t g; rig_init(&g); rig_boot(&g); press(&g); run(&g, 2000); g.inv_offs = 0; g.s.board_temp_c = 71; run(&g, 1500);
      CHECK("board 71 °C: still closed at 1.5 s", g.p.state == PC_CLOSED); run(&g, 700);
      CHECK("board 71 °C for 2 s: E_TEMP latched, open at once (no inverter step), the inverter-off pulse beside it", g.p.state == PC_FAULT && g.p.fault == E_TEMP && !(g.s.out & OUT_GV14_EN) && g.inv_offs == 1 && !g.s.inv_on); }
    for (int k = 0; k < 2; k++) {                              /* §2: K1101 on in CLOSED only: one pulse at the close, off in the step of a trip or before an ordered open; nothing without K1101 */
      rig_t g; rig_init(&g); g.s.k1101_fitted = k; rig_boot(&g); g.s.inv_on = 0; run(&g, 61000); int ons = 0, wrong = 0, late = 0; bool was = false;
      for (int i = 0; i < 400; i++) { const pc_out_t o = rig_loop(&g, i == 0, false); if (o.inv_on) { ons++; if (g.p.state != PC_CLOSED || was) wrong++; } was = g.p.state == PC_CLOSED; if (g.s.inv_on && !was) wrong++; if (k && was && !g.s.inv_on) late++; }
      CHECK("K1101: one on pulse, at the close, none before; none without K1101", g.p.state == PC_CLOSED && ons == k && !wrong && !late && g.s.inv_on == k);
      g.selftest_ok = false; const pc_out_t o = rig_loop(&g, false, false); CHECK("K1101: a trip drops GV14_EN and sends inverter-off in the same step", g.p.state == PC_FAULT && !(o.outs & OUT_GV14_EN) && o.inv_off == (bool)k && !g.s.inv_on); }
    { pc_t p; pc_init(&p); p.state = PC_CLOSED; pc_in_t x = {.sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .load_mv = 13200, .shunt_ok = true, .x2_low = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, -210}, .step_a = 175, .soc_pct = 50};
      for (x.now_ms = 1000; x.now_ms < 3100; x.now_ms += 10) pc_step(&p, &x);
      CHECK("NTC5 (ESP32 side) -21 °C for 2 s: E_TEMP latched", p.state == PC_FAULT && p.fault == E_TEMP);
      pc_init(&p); p.state = PC_CLOSED; x.cell_dc[4] = PC_T_BAD; for (x.now_ms = 1000; x.now_ms < 3100; x.now_ms += 10) pc_step(&p, &x);
      CHECK("NTC open while closed for 2 s: E_TEMP latched, reported as invalid", p.state == PC_FAULT && p.fault == E_TEMP && p.why[5] == 'N');
      pc_init(&p); p.state = PC_CLOSED; x.cell_dc[4] = 610; for (x.now_ms = 1000; x.now_ms < 3100; x.now_ms += 10) pc_step(&p, &x);
      CHECK("NTC5 (ESP32 side) 61 °C for 2 s: E_TEMP latched", p.state == PC_FAULT && p.fault == E_TEMP); }
    { rig_t g; rig_init(&g); rig_boot(&g); g.s.board_temp_c = 71; run(&g, 61000); press(&g); run(&g, 500);
      CHECK("board 71 °C: close refused", g.p.state == PC_READY && g.s.gv14_closes == 0); }
    { pc_t p; pc_init(&p); p.state = PC_CLOSED; pc_in_t x = {.sample_ok = true, .cell_mv = {3300, 2850, 3300, 3300}, .stack_mv = 12750, .load_mv = 12750, .shunt_ok = true, .current_ma = 20000, .x2_low = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = 20};
      for (x.now_ms = 1000; x.now_ms < 5900; x.now_ms += 10) pc_step(&p, &x);
      CHECK("cell 2.85 V for 4.9 s: still CLOSED (rides a sag)", p.state == PC_CLOSED);
      x.cell_mv[1] = 2950; for (; x.now_ms < 6000; x.now_ms += 10) pc_step(&p, &x); x.cell_mv[1] = 2850;
      CHECK("0.1 s of rest: still CLOSED", p.state == PC_CLOSED); const uint32_t again = x.now_ms; for (; x.now_ms < 7000 && p.state == PC_CLOSED; x.now_ms += 10) pc_step(&p, &x);
      CHECK("... takes back a quarter of that only: opening within 0.13 s, not latched (U1)", p.state == PC_OPENING && p.fault == E_NONE && x.now_ms - again <= 140);
      x.x2_low = false; pc_step(&p, &x); CHECK("U1 ends in READY", p.state == PC_READY); }
    { rig_t g; rig_init(&g); rig_boot(&g); press(&g); run(&g, 2000); g.s.gv14_welded = 1; rig_loop(&g, false, true); run(&g, 200); g.s.load_a = 10; run(&g, 1500);
      CHECK("current flowing while open (weld) for 1 s: E_WELD (C3)", g.p.state == PC_FAULT && g.p.fault == E_WELD); }
    /* 12. core review fixes */
    { rig_t g; rig_init(&g); rig_boot(&g); press(&g); run(&g, 2000);
      CHECK("closed before the quick re-close test", g.p.state == PC_CLOSED);
      rig_loop(&g, false, true); g.s.bus_idle_a = 1.0; run(&g, 150); press(&g);   /* inverter left on (no K1101): 1 A idle drains the bus within ms of the open */
      double worst = 0; for (int i = 0; i < 200; i++) { pc_out_t o = rig_loop(&g, false, false); if ((o.outs & OUT_GV14_EN) && !g.s.gv14_closed) { double d = g.s.pack_v - g.s.load_v; if (d > worst) worst = d; } }
      CHECK("off then on within 0.2 s, bus drained by a 1 A load: GV14_EN never onto a drained bus (core review BLOCKER)", worst < 1.0 && g.gv14_hi_ms <= 2000 + 10);
      CHECK("... and the close ends in E_PRE (10 Ω can't lift a 1 A load to B+ - 1 V)", g.p.state == PC_FAULT && g.p.fault == E_PRE);
      if (worst >= 1.0) printf("   gap at GV14_EN %.2f V\n", worst); }
    { rig_t g; rig_init(&g); rig_boot(&g); run(&g, 61000); press(&g); run(&g, 100); rig_loop(&g, false, true); run(&g, 100);
      CHECK("off press during precharge: back to READY, precharge off, GV14 never driven", g.p.state == PC_READY && !(g.s.out & (OUT_Q901 | OUT_GV14_EN)) && g.gv14_hi_ms == 0); }
    { pc_t p; pc_init(&p); p.state = PC_FAULT; p.fault = E_X2; CHECK("pc_clear refuses E_X2", !pc_clear(&p) && p.fault == E_X2);
      p.fault = E_TEMP; p.retried = true; CHECK("pc_clear clears E_TEMP and resets state", pc_clear(&p) && p.state == PC_READY && !p.retried); }
    { pc_t p; pc_init(&p); pc_in_t x = {.now_ms = 100000, .sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .shunt_ok = true, .selftest_ok = true, .close_press = true, .bq_any = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}};
      pc_step(&p, &x); CHECK("guard 2: any BQ status bit (charge side too) refuses a close", p.state == PC_READY); }
    { rig_t g; rig_init(&g); g.s.k1101_fitted = 0; rig_boot(&g); press(&g); run(&g, 2000); g.s.load_a = 450; run(&g, 2000); g.s.board_temp_c = 71; run(&g, 50);
      CHECK("waiting above 400 A, board 71 °C: E_TEMP opens at once", g.p.state == PC_FAULT && g.p.fault == E_TEMP && !(g.s.out & OUT_GV14_EN)); }
    { rig_t g; rig_init(&g); g.s.k1101_fitted = 0; rig_boot(&g); press(&g); run(&g, 2000); g.s.load_a = 450; run(&g, 9000);
      CHECK("above 400 A for 9 s: still waiting", g.p.state == PC_INV_OFF); run(&g, 2100);
      CHECK("above 400 A for 10 s: opens anyway", g.p.state == PC_READY && !g.s.gv14_closed); }
    { rig_t g; rig_init(&g); g.s.k1101_fitted = 1; rig_boot(&g); press(&g); run(&g, 2000); g.inv_offs = 0; g.s.load_a = 450; run(&g, 2500);
      CHECK("K1101 fitted but load stays > 400 A: inverter-off sent, GV14 waits", g.inv_offs == 1 && g.p.state == PC_INV_OFF && g.s.gv14_closed); }
    { rig_t g; rig_init(&g); rig_boot(&g); press(&g); run(&g, 2000); g.selftest_ok = false; run(&g, 20);
      CHECK("self-test report latched while CLOSED: opens (R1)", g.p.state == PC_FAULT && !(g.s.out & OUT_GV14_EN)); }
    { rig_t g; rig_init(&g); rig_boot(&g); press(&g); run(&g, 2000); g.s.gv14_welded = 1; g.s.board_temp_c = 71; g.s.load_a = 10; run(&g, 4000);
      CHECK("weld found while another fault is latched: escalates to E_WELD (C3 in FAULT)", g.p.state == PC_FAULT && g.p.fault == E_WELD); }
    { pc_in_t x = {.sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .load_mv = 13000, .shunt_ok = true, .x2_low = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = 50};
      pc_t p; pc_init(&p); p.state = PC_CLOSING; p.t_state = 1000; x.now_ms = 1100; x.load_mv = 11000; pc_out_t o = pc_step(&p, &x);
      CHECK("CLOSING: LOAD+ falls after the pump stops: E_CLOSE, GV14_EN low", p.state == PC_FAULT && p.fault == E_CLOSE && !(o.outs & OUT_GV14_EN));
      pc_init(&p); p.state = PC_PRECHARGE; p.t_state = 1000; x.now_ms = 1100; x.load_mv = 6000; x.board_dc = 710; o = pc_step(&p, &x);
      CHECK("PRECHARGE: board over 70 °C acts at once: E_TEMP, precharge off", p.state == PC_FAULT && p.fault == E_TEMP && !(o.outs & OUT_Q901));
      CHECK("a fault during precharge counts as an open (bus may be charged: no false E_WELD after the clear)", p.ever_opened && p.t_last_open == 1100);
      pc_init(&p); p.retried = true; p.ever_opened = true; p.t_last_open = 0; x.board_dc = 250; x.now_ms = 100000; x.load_mv = 0; x.close_press = true; pc_step(&p, &x);
      CHECK("a new press resets the one-retry budget", p.state == PC_PRE_GATE && !p.retried); }
    /* 13. review test gaps: wrap, burst recovery, exact X1 and C3 timing */
    { pc_in_t x = {.sample_ok = true, .cell_mv = {3300, 2850, 3300, 3300}, .stack_mv = 12750, .load_mv = 12750, .shunt_ok = true, .current_ma = 10000, .x2_low = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = 50};
      pc_t p; pc_init(&p); p.state = PC_CLOSED; uint32_t t0 = 0xFFFFFFFFu - 2000u; p.t_state = t0; p.t_pump = t0;
      for (uint32_t k = 0; k <= 4900; k += 10) { x.now_ms = t0 + k; pc_step(&p, &x); }
      CHECK("U1 timer across the uint32 wrap: not early (4.9 s)", p.state == PC_CLOSED);
      for (uint32_t k = 4910; k <= 5010; k += 10) { x.now_ms = t0 + k; pc_step(&p, &x); }
      CHECK("U1 timer across the uint32 wrap: trips at 5 s", p.state == PC_OPENING); }
    { pc_in_t x = {.sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .load_mv = 13200, .shunt_ok = true, .x2_low = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = 50};
      pc_t p; pc_init(&p); p.state = PC_CLOSED; p.t_state = 0; p.t_pump = 1000;
      x.x2_low = false; for (x.now_ms = 1010; x.now_ms <= 1040; x.now_ms += 10) pc_step(&p, &x);
      CHECK("X2 released 40 ms: still CLOSED (X1 is 50 ms)", p.state == PC_CLOSED);
      x.now_ms = 1060; pc_step(&p, &x); CHECK("X2 released 60 ms: E_DROP", p.state == PC_FAULT && p.fault == E_DROP);
      pc_init(&p); x.x2_low = false; x.current_ma = 5000; for (x.now_ms = 100000; x.now_ms <= 100900; x.now_ms += 10) pc_step(&p, &x);
      CHECK("current while open 0.9 s: no E_WELD yet", p.state == PC_READY);
      x.now_ms = 101010; pc_step(&p, &x); CHECK("current while open 1 s: E_WELD", p.state == PC_FAULT && p.fault == E_WELD); }
    { rig_t g; rig_init(&g); g.s.k1101_fitted = 0; rig_boot(&g); press(&g); run(&g, 2000); g.s.load_a = 190; run(&g, 360000);
      CHECK("190 A for 6 min: over 175 A continuous, budget runs out, opened", g.p.state == PC_READY && !g.s.gv14_closed); }
    { pc_in_t x = {.now_ms = 100000, .sample_ok = true, .cell_mv = {3300, 2950, 3300, 3300}, .stack_mv = 12850, .shunt_ok = true, .selftest_ok = true, .close_press = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}};
      pc_t p; pc_init(&p); pc_step(&p, &x); CHECK("cell 2.95 V: close refused (3.00 V)", p.state == PC_READY);
      x.cell_mv[1] = 3650; pc_init(&p); pc_step(&p, &x); CHECK("cell 3.65 V: close refused (3.60 V)", p.state == PC_READY);
      x.cell_mv[1] = 3300; x.close_press = false; pc_init(&p); p.state = PC_PRE_WAIT; p.t_state = 0; p.gate_n = PC_GATE_MAX_PULSES; x.load_mv = 800; pc_step(&p, &x);
      CHECK("band gate: 0.8 V after the pulse is out of band (open fuse)", p.state == PC_FAULT && p.fault == E_PRE_OPEN);
      pc_init(&p); p.state = PC_PRECHARGE; p.t_state = 0; p.retried = true; x.load_mv = 6000; x.now_ms = 700; pc_step(&p, &x);
      CHECK("E_PRE without K1101 says to fit K1101 or disconnect the inverter", p.fault == E_PRE && p.why[24] == ':'); }
    { rig_t g; rig_init(&g); g.s.k1101_fitted = 1; rig_boot(&g); g.s.inv_on = 1; run(&g, 61000); press(&g);
      CHECK("K1101 fitted: a press first sends inverter-off (held off through precharge)", g.inv_offs == 1 && !g.s.inv_on); }
    /* 14. charging (§6) */
    { rig_t g; rig_init(&g); rig_boot(&g); g.s.ac_present = 1; press(&g); run(&g, 2000);
      CHECK("AC present, CLOSED: charger relay on, about 20 A into the pack", g.p.state == PC_CLOSED && g.s.rly_closed && g.s.current_a < -15);
      g.s.ac_present = 0; run(&g, 30000);
      CHECK("AC lost: AC_SENSE reads the battery, relay stays on for now (pcb M4)", g.s.rly_closed);
      run(&g, 31000); CHECK("no charge current for 60 s: relay opened", !g.s.rly_closed && g.p.state == PC_CLOSED);
      run(&g, 5000); CHECK("re-read with the relay open: AC absent, stays open", !g.s.rly_closed);
      g.s.ac_present = 1; run(&g, 60000); CHECK("AC back inside the 10 min hold: still open (no relay cycling)", !g.s.rly_closed);
      run(&g, 600000); CHECK("after the 10 min hold: charging again", g.s.rly_closed && g.s.current_a < -15); }
    { rig_t g; rig_init(&g); for (int i = 0; i < 4; i++) g.s.cell_soc[i] = 0.995; rig_boot(&g); g.s.ac_present = 1; press(&g); run(&g, 2000);
      int on = g.s.rly_closed; run(&g, 600000);
      CHECK("near full: charger in CV, |I| < 5 A for 60 s: stops as full", on && !g.s.rly_closed && g.p.chg_full);
      run(&g, 120000); CHECK("full: no restart while the stack is above 13.3 V", !g.s.rly_closed); }
    { rig_t g; rig_init(&g); for (int i = 0; i < 4; i++) g.s.cell_temp_c[i] = 1.5; rig_boot(&g); g.s.ac_present = 1; press(&g); run(&g, 3000);
      CHECK("cells at 1.5 °C: closes, but no charging (2 °C floor)", g.p.state == PC_CLOSED && !g.s.rly_closed); }
    { rig_t g; rig_init(&g); rig_boot(&g); g.s.ac_present = 1; press(&g); run(&g, 2000); g.s.board_temp_c = 46; run(&g, 500);
      CHECK("board 46 °C: charging paused, contactor stays closed", !g.s.rly_closed && g.p.state == PC_CLOSED);
      g.s.board_temp_c = 42; run(&g, 2000); CHECK("board 42 °C: still paused (resume at 40 °C)", !g.s.rly_closed);
      g.s.board_temp_c = 39; run(&g, 2000); CHECK("board 39 °C: charging again", g.s.rly_closed); }
    { rig_t g; rig_init(&g); rig_boot(&g); press(&g); run(&g, 2000); g.s.qr1 = FET_SHORT; run(&g, 300);
      CHECK("charger relay closes uncommanded (upper FET short): E_RLY, everything opens", g.p.state == PC_FAULT && g.p.fault == E_RLY && !(g.s.out & OUT_GV14_EN)); }
    /* Calibration at its worst allowed corner (st_cal.c: gain 0.97, offset ±300 mA) can only move each current limit by a bounded amount (cal review 1 M2) */
    { cal_blob_t lo; cal_defaults(&lo); cal_set(&lo, "shunt_gain", CAL_FIELDS[CAL_SHUNT_GAIN_PPM].lo);   /* the table's own limits: widening a range fails this test */
      static const int32_t L[] = {PC_IDLE_MA, PC_C2_MA, PC_CONT_A * 1000, PC_BURST_CAP_A * 1000, PC_BREAK_MAX_A * 1000}; bool ok = true;
      for (int i = 0; i < 5; i++) for (int sgn = -1; sgn <= 1; sgn += 2) for (int k = 0; k < 2; k++) { const int32_t off = k ? CAL_FIELDS[CAL_SHUNT_OFFSET_MA].hi : CAL_FIELDS[CAL_SHUNT_OFFSET_MA].lo;
          ok &= cal_set(&lo, "shunt_off", off); const int32_t real = sgn * (int32_t)((int64_t)L[i] * 1031 / 1000 + 301);   /* 3.1 % and 301 mA past the limit */
          if (sgn * cal_shunt_ma(&lo, real) <= L[i]) { ok = false; printf("  cal hides %d mA: real %d reads %d (off %d)\n", (int)L[i], (int)real, (int)cal_shunt_ma(&lo, real), (int)off); } }
      CHECK("worst calibration: every current limit still trips within 3.1 % + 0.3 A of it, both directions", ok); }
    { cal_blob_t w; cal_defaults(&w); cal_set(&w, "shunt_gain", CAL_FIELDS[CAL_SHUNT_GAIN_PPM].lo); cal_set(&w, "shunt_off", CAL_FIELDS[CAL_SHUNT_OFFSET_MA].lo);   /* the corner that reads charge smallest */
      pc_in_t x = {.sample_ok = true, .cell_mv = {3400, 3400, 3400, 3400}, .stack_mv = 13600, .load_mv = 13600, .shunt_ok = true, .x2_low = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = 80, .ac_sense = true};
      pc_t p; pc_init(&p); p.state = PC_CLOSED; p.t_rly = 0; p.t_mis = 0; pc_out_t o;
      for (x.now_ms = 1000; x.now_ms < 1500; x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; }
      x.current_ma = cal_shunt_ma(&w, -26200); for (; x.now_ms < 3600; x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; }
      CHECK("worst calibration: a real 26.2 A charge still latches C2 within 2 s", p.chg_latched && !p.chg_on); }
    { pc_in_t x = {.sample_ok = true, .cell_mv = {3400, 3400, 3400, 3400}, .stack_mv = 13600, .load_mv = 13600, .shunt_ok = true, .x2_low = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = 80, .ac_sense = true};
      pc_t p; pc_init(&p); p.state = PC_CLOSED; p.t_rly = 0; p.t_mis = 0; pc_out_t o;
      for (x.now_ms = 1000; x.now_ms < 1500; x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; }
      CHECK("unit: charging on", p.chg_on);
      x.current_ma = -30000; for (; x.now_ms < 3600; x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; }
      CHECK("30 A charge for 2 s: relay off, charge latch, contactor stays closed (C2)", !p.chg_on && p.chg_latched && p.state == PC_CLOSED && (o.outs & OUT_GV14_EN));
      x.current_ma = 0; for (; x.now_ms < 10000; x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; }
      CHECK("C2 latch holds: no restart", !p.chg_on);
      pc_init(&p); p.state = PC_CLOSED; for (x.now_ms = 1000; x.now_ms < 1500; x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; }
      x.cell_mv[2] = 3620; for (; x.now_ms < 2400; x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; }
      CHECK("max cell 3.62 V for 0.9 s: still charging", p.chg_on);
      for (; x.now_ms < 2600; x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; }
      CHECK("max cell 3.62 V for 1 s: relay off, no latch (O1)", !p.chg_on && p.state == PC_CLOSED);
      pc_init(&p); p.state = PC_CLOSED; x.cell_mv[2] = 3400; for (x.now_ms = 1000; x.now_ms < 1500; x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; }
      x.bq_chg_stop = true; x.rly_driven = false; o = pc_step(&p, &x); x.now_ms += 10;
      CHECK("BQ COV stop: relay off, no E_RLY, no latch (O2, pcb M6)", !p.chg_on && p.state == PC_CLOSED);
      for (int k = 0; k < 600; k++, x.now_ms += 10) { x.cell_mv[2] = 3400 + k / 10; pc_step(&p, &x); }
      CHECK("max cell still rising 5 s after the COV stop: open, latched (O2)", p.state == PC_FAULT && p.fault == E_CHG); }
    /* 15. core review 2 */
    { rig_t g; rig_init(&g); g.s.load_cap_f = 1e-3; rig_boot(&g); g.s.load_bleed_ohm = 20000; run(&g, 200000); g.loop_ms = 50; press(&g); for (int i = 0; i < 60; i++) rig_loop(&g, false, false);
      CHECK("50 ms loop, 1 mF: the gate pulse is the RMT burst (a loop-timed pulse overshoots the band), first close still works", g.p.state == PC_CLOSED); }
    { pc_in_t base = {.sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .load_mv = 13200, .shunt_ok = true, .current_ma = 450000, .x2_low = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = 50};
      const char *nm[] = {"INV_OFF: BQ discharge fault opens at once", "INV_OFF: BQ link lost opens at once", "INV_OFF: shunt lost opens at once", "INV_OFF: self-test latch opens at once", "INV_OFF: coil drive released: E_DROP at once"};
      for (int k = 0; k < 5; k++) { pc_t p; pc_init(&p); p.state = PC_INV_OFF; p.t_state = 1000; pc_in_t x = base; x.now_ms = 1500;
        switch (k) { case 0: x.bq_dsg_fault = true; break; case 1: x.sample_ok = false; break; case 2: x.shunt_ok = false; break; case 3: x.selftest_ok = false; break; default: x.x2_low = false; }
        pc_out_t o = pc_step(&p, &x); CHECK(nm[k], p.state == PC_FAULT && !(o.outs & OUT_GV14_EN) && (k != 4 || p.fault == E_DROP)); }
      pc_t p; pc_init(&p); p.state = PC_CLOSING; p.t_state = 1000; pc_in_t x = base; x.current_ma = 0; x.now_ms = 1010; x.board_dc = 710;
      pc_out_t o = pc_step(&p, &x); CHECK("CLOSING: board over 70 °C acts at once", p.state == PC_FAULT && p.fault == E_TEMP && !(o.outs & OUT_GV14_EN));
      pc_init(&p); p.state = PC_CLOSING; p.t_state = 1000; x.board_dc = 250; x.off_press = true; o = pc_step(&p, &x);
      CHECK("off press in CLOSING: OPENING (the 50 ms release check still runs), GV14_EN low", p.state == PC_OPENING && !(o.outs & OUT_GV14_EN)); }
    { rig_t g; rig_init(&g); rig_boot(&g); run(&g, 61000); g.s.load_bleed_ohm = 1e9; press(&g); run(&g, 500); rig_loop(&g, false, true); run(&g, 5000);
      press(&g); run(&g, 100);
      CHECK("aborted close leaves the bus charged; press 5 s later: no false E_WELD (the abort counts as an open)", !(g.p.state == PC_FAULT && g.p.fault == E_WELD)); }
    { pc_t p; pc_init(&p); pc_in_t x = {.now_ms = 100000, .sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .shunt_ok = true, .selftest_ok = true, .close_press = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}};
      pc_step(&p, &x); CHECK("first press: retry available", !p.retried);
      p.state = PC_READY; x.now_ms = 110000; pc_step(&p, &x); CHECK("press 10 s after the last attempt: no fresh retry (R911 heat)", p.retried);
      p.state = PC_READY; x.now_ms = 200000; pc_step(&p, &x); CHECK("press 90 s later: retry available again", !p.retried); }
    /* 16. charge mutant survivors */
    { pc_in_t x = {.sample_ok = true, .cell_mv = {3400, 3400, 3400, 3400}, .stack_mv = 13600, .load_mv = 13600, .shunt_ok = true, .x2_low = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = 80, .ac_sense = true};
      pc_t p; pc_init(&p); p.state = PC_CLOSED; pc_out_t o;
      for (x.now_ms = 1000; x.now_ms < 1500; x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; }
      x.cell_mv[0] = 3620; for (; x.now_ms < 2600 && p.chg_on; x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; }
      CHECK("O1 stop", !p.chg_on);
      x.cell_mv[0] = 3400; int early = 0; for (int k = 0; k < 15; k++, x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; early |= p.chg_on; }
      CHECK("after a stop AC_SENSE is not trusted for 200 ms (it may still read the battery)", !early);
      for (int k = 0; k < 30; k++, x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; }
      CHECK("... and not 0.5 s later either: 10 min hold after an O1 stop (charge review M1)", !p.chg_on);
      for (int k = 0; k < 60100; k++, x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; }
      CHECK("... and not after 10 min at 13.6 V: an O1 stop counts as full (re-review m3)", !p.chg_on);
      x.stack_mv = 13200; for (int k = 0; k < 100; k++, x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; }
      CHECK("... then charging resumes below 13.3 V", p.chg_on);
      x.cell_dc[4] = 15; for (int k = 0; k < 3; k++, x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; }
      CHECK("ESP-side NTC 1.5 °C while charging: relay off (2 °C floor)", !p.chg_on && p.state == PC_CLOSED);
      x.cell_dc[4] = 250; x.cell_mv[3] = 3560; for (int k = 0; k < 100; k++, x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; }
      CHECK("max cell 3.56 V: charging does not start (3.55 V)", !p.chg_on); }
    /* 17. charge review */
    { pc_in_t x = {.sample_ok = true, .cell_mv = {3400, 3400, 3400, 3400}, .stack_mv = 13600, .load_mv = 13600, .shunt_ok = true, .x2_low = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = 80};
      pc_t p; pc_init(&p); p.state = PC_CLOSED; pc_out_t o = {0};
      x.current_ma = -15000; for (x.now_ms = 1000; x.now_ms < 5000 && p.state != PC_FAULT; x.now_ms += 10) o = pc_step(&p, &x);
      CHECK("15 A into the pack with the relay off (external source / welded relay): E_RLY, contactor open; still flowing after the open -> E_WELD", p.state == PC_FAULT && p.fault == E_RLY && !(o.outs & OUT_GV14_EN));
      pc_init(&p); p.state = PC_CLOSED; x.current_ma = 0; x.cell_mv[1] = 3660; for (x.now_ms = 1000; x.now_ms < 3100; x.now_ms += 10) o = pc_step(&p, &x);
      CHECK("cell 3.66 V for 2 s with the relay off: E_CHG, contactor open (charge review B1)", p.state == PC_FAULT && p.fault == E_CHG && !(o.outs & OUT_GV14_EN));
      pc_init(&p); p.state = PC_CLOSED; x.cell_mv[1] = 3400; x.ac_sense = true; int edges = 0; bool last = false;
      for (x.now_ms = 1000; x.now_ms < 61000; x.now_ms += 10) { x.cell_dc[2] = (x.now_ms / 10) % 2 ? 500 : 501; o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; if (x.rly_driven != last) edges++; last = x.rly_driven; }
      CHECK("NTC chatter at 50.0/50.1 °C for 60 s: no relay cycling (start band + hold)", edges <= 2); }
    { rig_t g; rig_init(&g); rig_boot(&g); g.s.ac_present = 1; press(&g); run(&g, 2000); g.s.load_a = 30; int edges = 0, last = g.s.rly_closed;
      for (int k = 0; k < 1800; k++) { run(&g, 1000); if (g.s.rly_closed != last) edges++; last = g.s.rly_closed; }
      CHECK("30 A load on AC for 30 min: the charger relay doesn't cycle (charge review M3)", edges == 0 && g.s.rly_closed); }
    { rig_t g; rig_init(&g); g.s.k1101_fitted = 0; rig_boot(&g); g.s.ac_present = 1; press(&g); run(&g, 2000); g.s.load_a = 360;
      int t_rly = -1, t_gv = -1; for (int k = 0; k < 300; k++) { rig_loop(&g, false, false); if (t_rly < 0 && !(g.s.out & OUT_CHG_RLY_EN)) t_rly = k; if (t_gv < 0 && !(g.s.out & OUT_GV14_EN)) t_gv = k; }
      CHECK("no K1101, C1 while charging: charger relay drops >= 20 ms before GV14 (R1b, charge review M4)", t_rly >= 0 && t_gv >= 0 && (t_gv - t_rly) * 10 >= 20); }
    { pc_in_t x = {.sample_ok = true, .cell_mv = {3400, 3400, 3400, 3400}, .stack_mv = 13900, .load_mv = 13900, .shunt_ok = true, .x2_low = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = 95, .ac_sense = true};
      pc_t p; pc_init(&p); p.state = PC_CLOSED; pc_out_t o;
      for (x.now_ms = 1000; x.now_ms < 63000; x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; }
      for (int k = 0; k < 100; k++, x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; }
      CHECK("charger present but no current (float under 14.1 V): treated as full, no 10 min retry loop (charge review M2)", p.chg_full && !p.chg_on); }
    /* 18. charge re-review */
    { rig_t g; rig_init(&g); g.s.k1101_fitted = 0; rig_boot(&g); g.s.ac_present = 1; press(&g); run(&g, 2000);
      int t_rly = -1, t_gv = -1; for (int k = 0; k < 100; k++) { rig_loop(&g, false, k == 0); if (t_rly < 0 && !(g.s.out & OUT_CHG_RLY_EN)) t_rly = k; if (t_gv < 0 && !(g.s.out & OUT_GV14_EN)) t_gv = k; }
      CHECK("button off while charging, no K1101: relay drops >= 20 ms before GV14 (re-review M1)", t_rly >= 0 && t_gv >= 0 && (t_gv - t_rly) * 10 >= 20 && !g.s.gv14_closed); }
    { pc_in_t x = {.sample_ok = true, .cell_mv = {3400, 3420, 3610, 3400}, .stack_mv = 13830, .load_mv = 13830, .shunt_ok = true, .x2_low = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = 90, .ac_sense = true, .current_ma = -19600};
      pc_t p; pc_init(&p); p.state = PC_CLOSED; pc_out_t o; int edges = 0; bool last = false;
      for (x.now_ms = 1000; x.now_ms < 1000 + 7200000; x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0;
        x.cell_mv[2] = x.rly_driven ? 3610 : 3500; x.current_ma = x.rly_driven ? -19600 : 0; if (x.rly_driven != last) edges++; last = x.rly_driven; }
      CHECK("imbalanced pack (one cell hits 3.60 V at 13.8 V): stops once, no 10 min cycling over 2 h (re-review m3)", edges <= 2 && p.chg_full && p.state == PC_CLOSED); }
    { pc_in_t x = {.sample_ok = true, .cell_mv = {3330, 3330, 3330, 3330}, .stack_mv = 13320, .load_mv = 13320, .shunt_ok = true, .x2_low = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = 60, .ac_sense = true};
      pc_t p; pc_init(&p); p.state = PC_CLOSED; pc_out_t o;
      for (x.now_ms = 1000; x.now_ms < 63000; x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; }
      for (int k = 0; k < 100; k++, x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; }
      CHECK("a load matching the charger at mid charge (no net current, 13.3 V): not marked full (re-review m4)", !p.chg_full); }
    { pc_in_t x = {.sample_ok = true, .cell_mv = {3330, 3330, 3330, 3330}, .stack_mv = 13320, .load_mv = 13320, .shunt_ok = true, .x2_low = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = 60, .current_ma = -1200};
      pc_t p; pc_init(&p); p.state = PC_CLOSED; for (x.now_ms = 1000; x.now_ms < 10000; x.now_ms += 10) pc_step(&p, &x);
      CHECK("-1.2 A shunt offset with no AC: no E_RLY (re-review m2: 2 A)", p.state == PC_CLOSED); }
    { pc_in_t x = {.sample_ok = true, .cell_mv = {3400, 3400, 3400, 3400}, .stack_mv = 13600, .load_mv = 13600, .shunt_ok = true, .x2_low = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = 80, .ac_sense = true, .current_ma = -19600};
      pc_t p; pc_init(&p); p.state = PC_CLOSED; pc_out_t o; int t_rly = -1, t_gv = -1;
      for (x.now_ms = 1000; x.now_ms < 2000; x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; }
      x.cell_dc[1] = 800; for (int k = 0; k < 400; k++, x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0;
        if (!x.rly_driven) { x.current_ma = 0; } if (t_rly < 0 && !(o.outs & OUT_CHG_RLY_EN)) t_rly = k; if (t_gv < 0 && !(o.outs & OUT_GV14_EN)) t_gv = k; }
      CHECK("cell at 80 °C while charging: relay first, GV14 >= 20 ms later, E_TEMP (re-review item 8)", t_rly >= 0 && t_gv >= 0 && (t_gv - t_rly) * 10 >= 20 && p.fault == E_TEMP); }
    /* 19. charge mutant survivors (mut6): stop hold, start band, start cell limit */
    { pc_in_t x = {.sample_ok = true, .cell_mv = {3400, 3400, 3400, 3400}, .stack_mv = 13600, .load_mv = 13600, .shunt_ok = true, .x2_low = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = 80, .ac_sense = true};
      pc_t p; pc_init(&p); p.state = PC_CLOSED; pc_out_t o;
#define RUN(ms) for (int k_ = 0; k_ < (ms) / 10; k_++, x.now_ms += 10) { o = pc_step(&p, &x); x.rly_driven = (o.outs & OUT_CHG_RLY_EN) != 0; }
      x.now_ms = 1000; RUN(1000); CHECK("19: charging at 25 °C", p.chg_on);
      x.cell_dc[2] = 505; RUN(100); CHECK("cell 50.5 °C: charge stop", !p.chg_on);
      x.cell_dc[2] = 400; RUN(60000); CHECK("cooled to 40 °C after 1 min: still held (10 min stop hold)", !p.chg_on);
      RUN(540500); CHECK("... restarts after the 10 min hold", p.chg_on);
      x.cell_dc[2] = 505; RUN(100); x.cell_dc[2] = 490; RUN(610000); CHECK("49.0 °C after the hold: no restart (start needs 2 K inside the 50 °C stop)", !p.chg_on);
      x.cell_dc[2] = 470; RUN(1000); CHECK("47.0 °C: restarts", p.chg_on); }
    { pc_in_t x = {.sample_ok = true, .cell_mv = {3560, 3400, 3400, 3400}, .stack_mv = 13200, .load_mv = 13200, .shunt_ok = true, .x2_low = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = 80, .ac_sense = true};
      pc_t p; pc_init(&p); p.state = PC_CLOSED; pc_out_t o; x.now_ms = 1000; RUN(2000);
      CHECK("max cell 3.56 V (over the 3.55 V start limit, under O1): charging doesn't start", !p.chg_on);
      x.cell_mv[0] = 3500; RUN(1000); CHECK("3.50 V: starts", p.chg_on); }
#undef RUN
    { pc_t p; pc_init(&p); p.state = PC_PRECHARGE; p.t_state = 0; p.t_pump = 0;   /* mutation run 10 survivor: an outside source appearing during precharge */
      pc_in_t x = {.now_ms = 500, .sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .load_mv = 13700, .shunt_ok = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = -1};
      pc_out_t o = pc_step(&p, &x);
      CHECK("PRECHARGE with LOAD+ 0.5 V above B+ (outside source): not done, GV14 not driven", p.state != PC_CLOSING && !(o.outs & OUT_GV14_EN)); }
    { pc_t p; pc_init(&p); p.state = PC_PRECHARGE; p.t_state = 0; p.t_pump = 0;   /* mutation run 10 survivor: "done" needs a PACK scan taken after precharge started */
      pc_in_t x = {.now_ms = 50, .sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .load_mv = 13200, .shunt_ok = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = -1};
      pc_out_t o = pc_step(&p, &x);
      CHECK("PRECHARGE 50 ms in, LOAD+ already at B+ (a stale scan): not done before PC_GATE_WAIT_MS, GV14 not driven", p.state == PC_PRECHARGE && !(o.outs & OUT_GV14_EN)); }
    { pc_t p; pc_init(&p); p.state = PC_PRECHARGE; p.t_state = 0; p.t_pump = 0;   /* fuzz v2 finding: a cell over 3.60 V appearing during precharge */
      pc_in_t x = {.now_ms = 500, .sample_ok = true, .cell_mv = {3300, 3660, 3300, 3300}, .stack_mv = 13560, .load_mv = 13500, .shunt_ok = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = -1};
      pc_out_t o = pc_step(&p, &x);
      CHECK("PRECHARGE, a cell at 3.66 V: aborted to READY without a latch, GV14 never driven", p.state == PC_READY && !(o.outs & OUT_GV14_EN) && p.fault == E_NONE); }
    { pc_t p; pc_init(&p); p.state = PC_CLOSING; p.t_state = 0; p.w_hv = 100;   /* re-review m1: CLOSING time is not counted as over-voltage time */
      pc_in_t x = {.now_ms = 600, .sample_ok = true, .cell_mv = {3300, 3500, 3300, 3300}, .stack_mv = 13400, .load_mv = 13400, .shunt_ok = true, .selftest_ok = true, .x2_low = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = -1};
      pc_step(&p, &x); CHECK("CLOSING with every cell under 3.65 V doesn't add to the B1 timer", p.w_hv <= 100); }
    { pc_t p; pc_init(&p); p.state = PC_PRECHARGE; p.t_state = 4500; p.t_pump = 4500; p.w_hv = PC_WIND_BACK * PC_HV_MS;   /* mutation run 11: B1 timer restarts at CLOSING entry */
      pc_in_t x = {.now_ms = 5000, .sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .load_mv = 13150, .shunt_ok = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = -1};
      pc_step(&p, &x); const int closing = p.state == PC_CLOSING;
      x.cell_mv[1] = 3660; x.stack_mv = 13560; x.load_mv = 13500; x.x2_low = true; int closed = 0, early = 0;
      for (uint32_t t = 5010; t <= 6900; t += 10) { x.now_ms = t; pc_step(&p, &x); if (p.state == PC_CLOSED) closed = 1; if (p.state == PC_FAULT && t < 5000 + PC_HV_MS) early = 1; }
      CHECK("a cell at 3.66 V from CLOSING entry: reaches CLOSED, no B1 trip before 2 s (timer restarted at CLOSING entry, not left stale)", closing && closed && !early); }
    /* 19b. pump re-arm (PC_PUMP_REARM_MS 40 -> 20, 2026-12-24): it never cuts a gate pulse short, and CLOSING starts one burst, at its entry; also with irregular ticks */
    for (int late = 0; late < 4; late++) for (int skip = 0; skip < 2; skip++) {
      pc_t p; pc_init(&p); p.bus_good = skip;
      pc_in_t x = {.now_ms = 100000, .sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .load_mv = skip ? 13100 : 0, .shunt_ok = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = -1};
      uint32_t kick = 0; int pulse = 0, gate = 0, cut = 0, closing = 0, inside = 0, gap = 0, pre = 0;
      for (int i = 0; i < 400 && p.state != PC_CLOSED && p.state != PC_FAULT; i++) {
          x.close_press = i == 0; const pc_state_t was = p.state; const pc_out_t o = pc_step(&p, &x);
          if (o.pump_kick) {
              if (kick && pulse && x.now_ms - kick < (uint32_t)pulse) cut++;
              if (was == PC_PRECHARGE && kick && !pulse && x.now_ms - kick > 45) gap++;
              if (p.state == PC_PRE_GATE) { gate++; if (o.pump_ms != PC_GATE_PULSE_MS) cut++; } else if (p.state == PC_PRECHARGE) pre++;
              if (p.state == PC_CLOSING) { closing++; if (was == PC_CLOSING) inside++; }
              kick = x.now_ms; pulse = o.pump_ms; }
          if (p.state == PC_PRE_WAIT) x.load_mv = 6000;
          if (p.state == PC_PRECHARGE) x.load_mv = 13150;
          x.x2_low = (o.outs & OUT_GV14_EN) != 0; x.now_ms += late == 0 ? 10 : late == 1 ? 9 + i % 3 : late == 2 ? (i % 10 ? 10 : 20) : (i % 3 ? 5 : 20); }
      CHECK("pump: gate pulses are never cut short or re-armed", p.state == PC_CLOSED && cut == 0 && gate == (skip ? 0 : 1));
      CHECK("pump: CLOSING starts exactly one burst, at its entry", closing == 1 && inside == 0);
      CHECK("pump: re-armed all through PRECHARGE, never later than the 45 ms burst", pre >= 10 && gap == 0); }
    /* 20. D2 LOAD_P bleed fitted (pcb, rev C hand-fit) */
    { pc_t p; pc_init(&p); pc_bus_charged(&p, 0);   /* mutation run 9 survivor: an off press that aborts a close must count as an open for the D2 1 s rule */
      pc_in_t x = {.now_ms = 10000, .sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .load_mv = 0, .shunt_ok = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = -1, .loadp_bleed = true, .x2_low = false};
      x.close_press = true; pc_step(&p, &x); x.close_press = false; CHECK("D2: press with LOAD+ low runs the gate pulse", p.state == PC_PRE_GATE);
      x.now_ms += 10; x.off_press = true; pc_step(&p, &x); x.off_press = false; CHECK("... off press aborts to READY", p.state == PC_READY);
      x.now_ms += 490; x.load_mv = 13200; x.close_press = true; pc_step(&p, &x);
      CHECK("... press 0.5 s after the abort with LOAD+ held up: refused (the pulse may have charged an isolated node), gate not skipped", p.state == PC_READY); }
    { rig_t g; rig_init(&g); g.s.loadp_bleed = 1; g.s.load_bleed_ohm = 1e9; rig_boot(&g); press(&g); run(&g, 2000);
      CHECK("D2 fitted, bus held up after boot (no bus bleed): a held-up LOAD+ 1 s after the last open is a real bus, closes", g.p.state == PC_CLOSED && g.s.gv14_closes == 1); }
    { rig_t g; rig_init(&g); g.s.loadp_bleed = 1; g.s.load_bleed_ohm = 1e9; rig_boot(&g); g.s.load_fuse_open = 1; g.s.load_v = 0; run(&g, 2000); press(&g); run(&g, 5000);
      CHECK("D2 fitted, F202 open: gate pulse, E_PRE_OPEN", g.p.state == PC_FAULT && g.p.fault == E_PRE_OPEN);
      pc_clear(&g.p); run(&g, 50); press(&g); run(&g, 5000);
      CHECK("... clear and press at once: the node can't be held up with D2, gate runs again, E_PRE_OPEN, never closed", g.p.fault == E_PRE_OPEN && g.s.gv14_closes == 0 && g.gv14_hi_ms == 0); }
    { pc_t p; pc_init(&p); p.state = PC_PRE_WAIT; p.t_state = 0;
      pc_in_t x = {.now_ms = 500, .sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .load_mv = 1500, .shunt_ok = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = 80, .loadp_bleed = true, .x2_low = false};
      p.gate_n = 1; pc_step(&p, &x); CHECK("1.5 V after the first pulse: pulse again (a big bus climbs slowly)", p.state == PC_PRE_GATE && p.gate_n == 2);
      for (int k = 0; k < 40 && p.state != PC_FAULT; k++) { x.now_ms += 100; pc_step(&p, &x); }
      CHECK("1.5 V after every pulse (FET leakage across D2 on an open-F202 node): E_PRE_OPEN after 8 pulses, not a healthy bus", p.state == PC_FAULT && p.fault == E_PRE_OPEN && p.gate_n == PC_GATE_MAX_PULSES); }
    { rig_t g; rig_init(&g); for (int i = 0; i < 4; i++) g.s.cell_soc[i] = 0.08; g.s.load_cap_f = 0.0047; rig_boot(&g); g.s.load_v = 0; run(&g, 400); press(&g); run(&g, 5000);
      CHECK("4.7 mF at a low stack (about 12.8 V or less): the gate climbs over several pulses and closes (re-review MAJOR)", g.p.state == PC_CLOSED && g.p.gate_n >= 2); }
    for (int dly = 2; dly <= PC_PUMP_DELAY_MS + 1; dly++) for (int lo = 0; lo < 2; lo++) {   /* gate-button review MAJOR 2: real turn-on delay 0..delay+1 ms, stack 10.5 or 14.6 V, 1 k bench bleed */
      const double soc = lo ? 0.06 : 1.0;   /* lowest stack the BQ still lets close in the sim (cells about 3.1 V) */
      rig_t g; rig_init(&g); for (int i = 0; i < 4; i++) g.s.cell_soc[i] = soc; g.s.pump_delay_ms = dly; g.s.load_cap_f = 0.0047; g.s.load_bleed_ohm = 1000; rig_boot(&g); g.s.load_v = 0; run(&g, 400); press(&g); run(&g, 6000);
      char w[120]; snprintf(w, sizeof w, "4.7 mF, %s stack, pump delay %d ms: gate passes, closes", lo ? "low" : "full", dly); if (g.p.state != PC_CLOSED) WHY(g); CHECK(w, g.p.state == PC_CLOSED);
      rig_t h; rig_init(&h); for (int i = 0; i < 4; i++) h.s.cell_soc[i] = soc; h.s.pump_delay_ms = dly; rig_boot(&h); h.s.load_cap_f = 0.0005; h.s.load_bleed_ohm = 1e9;   /* no bleed: the worst case for overshoot */ h.s.load_v = 0; run(&h, 400); press(&h); run(&h, 6000);
      snprintf(w, sizeof w, "0.5 mF, %s stack, pump delay %d ms: gate passes, closes", lo ? "low" : "full", dly); CHECK(w, h.p.state == PC_CLOSED); }
    { rig_t h; rig_init(&h); h.s.pump_delay_ms = 0; rig_boot(&h); h.s.load_cap_f = 0.0005; h.s.load_bleed_ohm = 1e9; h.s.load_v = 0; run(&h, 400); press(&h); run(&h, 3000);
      CHECK("0.5 mF, no bleed, full stack, real delay 0 ms (10 ms fully on): overshoots B+ - 2 V, fails SAFE (E_PRE_OPEN, GV14 never driven); bench 16d sets the delay", h.p.state == PC_FAULT && h.p.fault == E_PRE_OPEN && h.gv14_hi_ms == 0); }
    { rig_t g; rig_init(&g); rig_boot(&g); g.s.load_cap_f = 0.0005; g.s.load_v = 0; run(&g, 400); press(&g); run(&g, 3000);
      CHECK("0.5 mF bus: one 5 ms pulse stays under B+ - 2 V, closes", g.p.state == PC_CLOSED); }
    /* FW-11: the relay node drops without a command. main.c reads Safety Status in that pass: a BQ charge stop is a normal stop, anything else E_RLY after 50 ms, whatever ALERT says. late: ms until the stop is named, -1 = never; back: ms until the node is low again */
    { const struct { bool any; int late, back; st_code_t want; const char *name; } C[] = {
        {true, 0, -1, E_NONE, "charge stop named in the same pass: no latch"}, {true, 30, -1, E_NONE, "charge stop named three passes later: no latch"}, {true, 40, -1, E_NONE, "charge stop named in the last pass before E_RLY: no latch"},
        {true, -1, 10, E_NONE, "ALERT without a cause, relay back in the next pass: no latch"}, {true, -1, -1, E_RLY, "ALERT stuck, relay off: E_RLY after 50 ms"}, {false, -1, -1, E_RLY, "relay off, no ALERT: E_RLY after 50 ms"}};
      for (unsigned i = 0; i < sizeof C / sizeof *C; i++) {
        rig_t g; rig_init(&g); rig_boot(&g); press(&g); run(&g, 2000);
        pc_in_t x = {.now_ms = g.s.now_ms, .sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .load_mv = 13200, .shunt_ok = true, .current_ma = -15000, .x2_low = true, .selftest_ok = true, .step_a = 175, .soc_pct = 50, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .ac_sense = true};
        pc_t p = g.p; bool drv = false; for (int k = 0; k < 100; k++) { x.now_ms += 10; x.rly_driven = drv; if (!drv) x.current_ma = 0; drv = pc_step(&p, &x).outs & OUT_CHG_RLY_EN; }
        CHECK("L1 setup: charging", p.state == PC_CLOSED && p.chg_on);
        int t = 0; for (; t < 1000 && p.state == PC_CLOSED; t += 10) { x.now_ms += 10; x.bq_any = C[i].any; x.bq_chg_stop = C[i].late >= 0 && t >= C[i].late; x.rly_driven = C[i].back >= 0 && p.chg_on && t >= C[i].back; pc_step(&p, &x); }
        const bool ok = p.fault == C[i].want && (C[i].want == E_NONE ? p.state == PC_CLOSED : t - 10 >= PC_RLY_SETTLE_MS - 10 && t - 10 <= PC_RLY_SETTLE_MS); if (!ok) printf("   %s: %s %s after %d ms\n", C[i].name, pc_state_name(p.state), st_code_name(p.fault), t - 10);
        CHECK(C[i].name, ok); }
      { rig_t g; rig_init(&g); rig_boot(&g); press(&g); run(&g, 2000); g.s.qr1 = FET_SHORT; g.s.qr2 = FET_SHORT; pc_in_t x = {.now_ms = g.s.now_ms, .sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .load_mv = 13200, .shunt_ok = true, .x2_low = true, .selftest_ok = true, .step_a = 175, .soc_pct = 50, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .rly_driven = true, .bq_any = true};
        pc_t p = g.p; int t = 0; for (; t < 1000 && p.state == PC_CLOSED; t += 10) { x.now_ms += 10; pc_step(&p, &x); }
        CHECK("relay driven while commanded off: an ALERT explains nothing, E_RLY as before", p.fault == E_RLY && t <= PC_RLY_SETTLE_MS + 20); } }
    {   /* H2-4 (safety hunt 2): off press while charging, relay node stuck low: the contactor must not wait for it */
        rig_t g; rig_init(&g); rig_boot(&g); press(&g); run(&g, 2000);
        for (int k1101 = 0; k1101 < 2; k1101++) for (int stuck = 0; stuck < 2; stuck++) {
            pc_in_t x = {.now_ms = g.s.now_ms, .sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .load_mv = 13200, .shunt_ok = true, .x2_low = true, .selftest_ok = true, .step_a = 175, .soc_pct = 50, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .ac_sense = true, .k1101_fitted = k1101};
            pc_t p = g.p; bool drv = false; for (int k = 0; k < 100; k++) { x.now_ms += 10; x.rly_driven = drv; x.current_ma = drv ? -15000 : 0; drv = pc_step(&p, &x).outs & OUT_CHG_RLY_EN; }
            const bool chg = p.state == PC_CLOSED && p.chg_on; x.rly_driven = true; x.off_press = true; int t = 0; for (; t < 12000; t += 10) { x.now_ms += 10; const pc_out_t o = pc_step(&p, &x); x.off_press = false; if (!stuck) x.rly_driven = false; if (!(o.outs & OUT_GV14_EN)) break; }
            const int hi = k1101 ? PC_INV_OFF_MS : stuck ? PC_RLY_RELEASE_MS + PC_RLY_SETTLE_MS : PC_RLY_RELEASE_MS;
            if (!chg || t > hi || t < (k1101 ? PC_INV_OFF_MS : PC_RLY_RELEASE_MS)) printf("   H2-4 K1101 %d, relay node %s: GV14_EN low after %d ms (limit %d)\n", k1101, stuck ? "stuck low" : "released", t, hi);
            CHECK("off press while charging: GV14_EN low in time, relay node stuck or not", chg && t <= hi && t >= (k1101 ? PC_INV_OFF_MS : PC_RLY_RELEASE_MS)); } }
    {   /* B+ for every comparison with LOAD+ is the sum of the cells: the stack reading may be off by +-0.5 V (TI) */
        for (int e = -500; e <= 500; e += 500) {
            const struct { pc_state_t st; int load; pc_state_t want; st_code_t f; const char *n; } C[] = {
                {PC_PRECHARGE, 13200, PC_CLOSING, E_NONE, "precharge done with LOAD+ at B+"}, {PC_PRECHARGE, 12210, PC_CLOSING, E_NONE, "precharge done 0.99 V under B+"}, {PC_PRECHARGE, 12190, PC_PRECHARGE, E_NONE, "precharge not done 1.01 V under B+"},
                {PC_PRECHARGE, 13490, PC_CLOSING, E_NONE, "precharge done 0.29 V over B+"}, {PC_PRECHARGE, 13510, PC_PRECHARGE, E_NONE, "precharge not done 0.31 V over B+"},
                {PC_PRE_WAIT, 11210, PC_FAULT, E_PRE_OPEN, "open-fuse gate 1.99 V under B+"}, {PC_PRE_WAIT, 11190, PC_PRECHARGE, E_NONE, "open-fuse gate 2.01 V under B+"},
                {PC_CLOSING, 12190, PC_FAULT, E_CLOSE, "contacts not closed: 1.01 V under B+"}, {PC_CLOSING, 12210, PC_CLOSING, E_NONE, "contacts closed: 0.99 V under B+"}};
            for (size_t i = 0; i < sizeof C / sizeof *C; i++) { pc_t p; pc_init(&p); p.state = C[i].st; p.t_state = p.t_pump = 0; pc_in_t x = PRE_IN(e, C[i].load); pc_step(&p, &x);
                if (p.state != C[i].want || p.fault != C[i].f) printf("   stack reading %+d mV, %s: state %s\n", e, C[i].n, pc_state_name(p.state));
                CHECK("stack reading at TI's limit: LOAD+ judged against the cells", p.state == C[i].want && p.fault == C[i].f); }
            for (int over = 290; over <= 310; over += 20) { pc_t p; pc_init(&p); p.bus_good = true; pc_in_t x = PRE_IN(e, 13200 + over); x.close_press = true; pc_step(&p, &x); CHECK("press with LOAD+ 0.29 / 0.31 V over B+: taken / refused", (p.state == PC_PRECHARGE) == (over < 300)); }
            for (int g = 1990; g <= 2010; g += 20) { pc_t p; pc_init(&p); pc_in_t x = PRE_IN(e, 13200 - g); x.close_press = true; pc_step(&p, &x); CHECK("press with an unproven bus 1.99 / 2.01 V under B+: refused / starts with the gate", (p.state == PC_PRE_GATE) == (g > 2000)); }
            for (int g = 990; g <= 1010; g += 20) { pc_t p; pc_init(&p); p.state = PC_CLOSED; p.t_state = 0; pc_in_t x = PRE_IN(e, 13200 - g); for (int k = 0; k < 60; k++, x.now_ms += 10) pc_step(&p, &x); CHECK("X1b: 0.99 V under B+ stays closed, 1.01 V opens", (p.fault == E_DROP) == (g > 1000)); } }
        const int BAD[] = {0, -200, 5501}; const pc_state_t ST[] = {PC_PRE_GATE, PC_PRE_WAIT, PC_PRECHARGE, PC_CLOSING, PC_CLOSED};
        for (size_t b = 0; b < 3; b++) for (size_t s = 0; s < 5; s++) for (int c = 0; c < 4; c++) { pc_t p; pc_init(&p); p.state = ST[s]; p.t_state = p.t_pump = 0; pc_in_t x = PRE_IN(0, 9900); x.cell_mv[c] = BAD[b]; const pc_out_t o = pc_step(&p, &x);
            CHECK("a cell without a reading: no comparison passes, everything low, E_SPI", p.state == PC_FAULT && p.fault == E_SPI && !o.outs); }
        for (int c = 0; c < 4; c++) { pc_t p; pc_init(&p); p.bus_good = true; pc_in_t x = PRE_IN(0, 9900); x.cell_mv[c] = 0; x.close_press = true; pc_step(&p, &x); CHECK("... and a press is refused", p.state == PC_READY); } }
    {   /* a reading that is wrong (review r5). Before the coil is driven: refuse or abort at once, no latch */
        const pc_state_t ST[] = {PC_PRE_GATE, PC_PRE_WAIT, PC_PRECHARGE};
        for (size_t s = 0; s < 3; s++) for (int c = 0; c < 4; c++) {
            for (int v = 0; v < 3; v++) { const int mv[] = {100, 2999, 3000}; pc_t p; pc_init(&p); p.state = ST[s]; p.t_state = p.t_pump = 490; pc_in_t x = PRE_IN(0, 6000); x.cell_mv[c] = mv[v]; if (v) x.stack_mv = 9900 + mv[v]; const pc_out_t o = pc_step(&p, &x);
                CHECK("a cell under 3.00 V before the coil is driven: aborted, no latch; at 3.00 V not", v == 2 ? p.state != PC_READY && p.state != PC_FAULT : p.state == PC_READY && !o.outs && p.ever_opened && strstr(p.why, "under 3.00 V")); }
            for (int e = -610; e <= 610; e += e == -600 ? 1200 : 10) { pc_t p; pc_init(&p); p.state = ST[s]; p.t_state = p.t_pump = 490; pc_in_t x = PRE_IN(e, 6000); const pc_out_t o = pc_step(&p, &x);
                CHECK("cells and stack more than 0.6 V apart: aborted, no latch; 0.6 V not", abs(e) == 600 ? p.state != PC_READY && p.state != PC_FAULT : p.state == PC_READY && !o.outs && p.ever_opened && !strcmp(p.why, PC_TXT_SUM)); } }
        for (int e = -610; e <= 610; e += e == -600 ? 1200 : 10) { pc_t p; pc_init(&p); pc_in_t x = PRE_IN(e, 0); x.close_press = true; pc_step(&p, &x); CHECK("... and the press is refused, with the reason", abs(e) == 600 ? p.state == PC_PRE_GATE : p.state == PC_READY && !strcmp(p.why, PC_TXT_SUM)); }
        for (int s = 10490; s <= 10500; s += 10) { pc_t p; pc_init(&p); pc_in_t x = PRE_IN(0, 0); x.stack_mv = s; x.close_press = true; pc_step(&p, &x); CHECK("stack reading 10.49 V: refused with that reason; 10.50 V: the cells don't agree", p.state == PC_READY && !strcmp(p.why, s < 10500 ? "stack under 10.5 V" : PC_TXT_SUM)); }
        /* coil driven: whichever of the two trips sooner, as the old rule (stack) did */
        for (int k = 0; k < 2; k++) { const int cell = k ? 3300 : 100, st = k ? -1000 : 0, load = k ? 12190 : 11000;   /* cell 1 low, stack right; stack low, cells right */
            pc_t p; pc_init(&p); p.state = PC_CLOSING; p.t_state = p.t_pump = 0; pc_in_t x = PRE_IN(st, load); x.cell_mv[0] = cell; pc_step(&p, &x); CHECK("contacts not closed, one reading wrong: E_CLOSE at once", p.fault == E_CLOSE);
            pc_init(&p); p.state = PC_CLOSED; p.t_state = 0; uint32_t t = 0; for (x.now_ms = 500; !p.fault && t < 3000; t += 10, x.now_ms += 10) pc_step(&p, &x); CHECK("contacts open, one reading wrong: X1b after 0.4 s", p.fault == E_DROP && t <= PC_GATE_WAIT_MS + 10); }
        for (int q = 0; q < 2; q++) for (int e = -610; e <= 610; e += e == -600 ? 1200 : 10) { pc_t p; pc_init(&p); p.state = q ? PC_CLOSED : PC_CLOSING; p.t_state = 100; p.t_pump = 100; pc_in_t x = PRE_IN(e, 13200); uint32_t t = 0; x.now_ms = 200; for (; !p.fault && t < 3000; t += 10, x.now_ms += 10) pc_step(&p, &x);
            CHECK("closing or closed, cells and stack apart: E_SPI after 1 s, not at 0.6 V", abs(e) == 600 ? !p.fault : p.fault == E_SPI && t == PC_SUM_MS + 10 && !strcmp(p.why, PC_TXT_SUM)); }
        {   pc_t p; pc_init(&p); p.state = PC_CLOSED; p.t_state = 0; pc_in_t x = PRE_IN(0, 13200); bool f = false; for (int k = 0; k < 600; k++, x.now_ms += 10) { x.stack_mv = k % 99 == 98 ? 13200 : 14200; pc_step(&p, &x); f |= p.fault != E_NONE; } CHECK("one reading that agrees starts the second again", !f);
            p.state = PC_READY; x.stack_mv = 13200; pc_step(&p, &x); x.now_ms += 5000; p.state = PC_CLOSED; p.t_state = x.now_ms; p.t_pump = p.t_rly = x.now_ms; x.stack_mv = 14200; pc_step(&p, &x); CHECK("... and so does an open", !p.fault); }
        for (int g = 10; g < PC_SUM_MS; g += 10) { pc_t p; pc_init(&p); p.state = PC_CLOSED; p.t_state = 0; pc_in_t x = PRE_IN(1000, 13200); int t = 0;   /* one good reading, however early */
            for (; !p.fault && t < 3000; t += 10, x.now_ms += 10) { x.stack_mv = t == g ? 13200 : 14200; pc_step(&p, &x); } CHECK("a good reading at any moment: E_SPI a full second later", p.fault == E_SPI && t == g + 10 + PC_SUM_MS + 10); }
        {   pc_t p; pc_init(&p); p.state = PC_CLOSED; p.t_state = 0; pc_in_t x = PRE_IN(1000, 13200); pc_step(&p, &x); p.state = PC_READY; x.now_ms += 10; pc_step(&p, &x); x.now_ms += 5000; p.state = PC_CLOSED; p.t_state = p.t_pump = p.t_rly = x.now_ms; pc_step(&p, &x); CHECK("... also when the readings stayed apart while open", !p.fault); }
        for (int k = 0; k < 2; k++) { pc_t p; pc_init(&p); p.state = PC_INV_OFF; p.t_state = 490; pc_in_t x = PRE_IN(0, 13200); x.shunt_ok = k; x.sample_ok = !k; const pc_out_t o = pc_step(&p, &x);
            CHECK("shunt lost while opening: E_SHUNT with its text; the BQ: E_SPI", !o.outs && p.fault == (k ? E_SPI : E_SHUNT) && !strcmp(p.why, PC_TXT_SHUNT) == !k); }
        /* not in CLOSING: the contacts may be made and a load pulls a nearly empty cell under 3.00 V. That is U1's job (2.90 V, 5 s) */
        {   pc_t p; pc_init(&p); p.state = PC_CLOSING; p.t_state = p.t_pump = 0; pc_in_t x = PRE_IN(-1200, 12000); for (int c = 0; c < 4; c++) x.cell_mv[c] = 2990; pc_step(&p, &x); CHECK("a cell at 2.99 V under load in CLOSING: goes on", p.state == PC_CLOSING); } }
    inverter_fuse();
    printf("%d checks, %d failures\n", n, fails);
    return fails != 0;
}
