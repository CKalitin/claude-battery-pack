/* Phase 3 core against the pack simulator: close sequence, open, and the faults of increment 1. make core */
#include <stdio.h>
#include <math.h>
#include "pack_sim.h"
#include "../core/pack_core.h"
#include "../selftest/st_boot_aux.h"

static int n, fails;
#define CHECK(name, cond) do { n++; if (!(cond)) { fails++; printf("FAIL %s (%s:%d)\n", name, __FILE__, __LINE__); } } while (0)

typedef struct { pack_sim_t s; pc_t p; st_report_t r; st_hal_t h; bool selftest_ok; uint32_t gv14_hi_ms, max_q901_ms, q901_ms, overlap_ms; int kicks; } rig_t;

static void rig_init(rig_t *g) { sim_init(&g->s); pc_init(&g->p); }
static void rig_boot(rig_t *g) { g->h = sim_hal(&g->s); sim_step(&g->s, 300); st_boot(&g->h, &g->r); g->selftest_ok = st_close_allowed(&g->h, &g->r); g->h.gpo_restore(g->h.ctx); pc_bus_charged(&g->p, g->s.now_ms); }

/* one 10 ms loop: read, step the core, drive outputs, advance physics */
static pc_out_t rig_loop(rig_t *g, bool close, bool off) {
    st_sample_t sm = {0}; bool ok = g->h.sample(g->h.ctx, &sm); int ma = 0; bool oc = false; bool sh = g->h.shunt(g->h.ctx, &ma, &oc);
    uint8_t in = g->h.inputs(g->h.ctx);
    pc_in_t x = {.now_ms = g->s.now_ms, .sample_ok = ok, .stack_mv = sm.pack_mv, .load_mv = sm.load_mv, .shunt_ok = sh, .current_ma = ma,
                 .x2_low = !(in & IN_SNS_GV14), .bq_dsg_fault = g->s.bq_fault_bits & 0x29 /* CUV, OTD, UTD in the sim's bits */ ? true : false,
                 .temps_ok = true, .selftest_ok = g->selftest_ok, .close_press = close, .off_press = off};
    for (int i = 0; i < 4; i++) x.cell_mv[i] = sm.cell_mv[i];
    pc_out_t o = pc_step(&g->p, &x);
    g->h.set(g->h.ctx, OUT_GV14_EN | OUT_Q901 | OUT_CHG_RLY_EN, false); if (o.outs) g->h.set(g->h.ctx, o.outs, true);
    if (o.pump_kick) { g->h.set(g->h.ctx, OUT_PUMP_RUN, true); g->kicks++; }
    if (o.outs & OUT_GV14_EN) g->gv14_hi_ms += 10;
    if ((o.outs & OUT_GV14_EN) && (o.outs & OUT_Q901)) g->overlap_ms += 10;
    if (o.outs & OUT_Q901) { g->q901_ms += 10; if (g->q901_ms > g->max_q901_ms) g->max_q901_ms = g->q901_ms; } else g->q901_ms = 0;
    sim_step(&g->s, 10);
    return o;
}
static void run(rig_t *g, int ms) { for (int t = 0; t < ms; t += 10) rig_loop(g, false, false); }
static void press(rig_t *g) { rig_loop(g, true, false); }

int main(void) {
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
    { rig_t g; rig_init(&g); rig_boot(&g); g.s.q901 = FET_OPEN; run(&g, 61000); press(&g); run(&g, 3000);
      CHECK("Q901 open after boot: refused (E_PRE_OPEN or E_PRE), GV14 never driven", g.p.state == PC_FAULT && (g.p.fault == E_PRE_OPEN || g.p.fault == E_PRE) && g.gv14_hi_ms == 0); }
    /* 5. coil open: contacts never close: E_CLOSE (X2 reads low for an open coil, so LOAD+ decides) */
    { rig_t g; rig_init(&g); rig_boot(&g); g.s.gv14_coil_open = 1; g.s.load_a = 5; press(&g); run(&g, 2000);
      CHECK("coil open after boot, 5 A load: E_CLOSE, not CLOSED", g.p.state == PC_FAULT && g.p.fault == E_CLOSE);
      if (g.p.state != PC_FAULT) printf("   state %s why %s\n", pc_state_name(g.p.state), g.p.why); }
    /* 6. guards */
    { rig_t g; rig_init(&g); rig_boot(&g); g.selftest_ok = false; press(&g); run(&g, 500);
      CHECK("self-test not passed: refused, stays READY", g.p.state == PC_READY && g.s.gv14_closes == 0); }
    { rig_t g; rig_init(&g); for (int i = 0; i < 4; i++) g.s.cell_soc[i] = 0.01; rig_boot(&g); press(&g); run(&g, 500);
      CHECK("cells under 3.00 V: refused", g.p.state != PC_CLOSED && g.s.gv14_closes == 0); }
    { rig_t g; rig_init(&g); rig_boot(&g); g.s.load_v = g.s.pack_v; g.s.load_bleed_ohm = 1e9; run(&g, 61000); press(&g); run(&g, 500);
      CHECK("LOAD+ held at B+ with everything open, never opened before: E_WELD, no close", g.p.state == PC_FAULT && g.p.fault == E_WELD && g.gv14_hi_ms == 0); }
    { rig_t g; rig_init(&g); rig_boot(&g); for (int t = 0; t < 500; t += 10) rig_loop(&g, false, false); g.p.state = PC_READY;
      pc_in_t x = {.now_ms = 1, .sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .shunt_ok = true, .current_ma = 5000, .temps_ok = true, .selftest_ok = true, .close_press = true};
      pc_step(&g.p, &x); CHECK("current with everything open: E_WELD", g.p.state == PC_FAULT && g.p.fault == E_WELD); }
    /* 7. trips while closed */
    { rig_t g; rig_init(&g); rig_boot(&g); press(&g); run(&g, 2000); g.s.q802 = FET_OPEN; run(&g, 100);
      CHECK("DDSG side opens while closed: E_DROP (X1), GV14_EN low", g.p.state == PC_FAULT && g.p.fault == E_DROP && !(g.s.out & OUT_GV14_EN)); }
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
    { rig_t g; rig_init(&g); rig_boot(&g); press(&g); run(&g, 2000); g.s.q801 = FET_SHORT; g.s.load_a = 10; rig_loop(&g, false, true); run(&g, 100);
      CHECK("Q801 shorted, off pressed under load: E_X2 (needs SHUTDOWN)", g.p.state == PC_FAULT && g.p.fault == E_X2 && st_needs_bq_shutdown(g.p.fault)); }
    /* 10. unit cases the sim can't reach */
    { pc_t p; pc_init(&p); pc_in_t x = {.now_ms = 100000, .sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 10000, .load_mv = 0, .shunt_ok = true, .temps_ok = true, .selftest_ok = true, .close_press = true};
      pc_step(&p, &x); CHECK("B+ under 10.5 V (measured apart from the cells): refused", p.state == PC_READY); }
    { pc_t p; pc_init(&p); p.state = PC_CLOSED; pc_in_t x = {.now_ms = 1000, .sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .load_mv = 13200, .shunt_ok = true, .x2_low = true, .bq_dsg_fault = true, .temps_ok = true, .selftest_ok = true};
      pc_out_t o = pc_step(&p, &x); CHECK("BQ discharge fault while CLOSED: E_BQ, GV14_EN low", p.state == PC_FAULT && p.fault == E_BQ && !(o.outs & OUT_GV14_EN)); }
    { pc_t p; pc_init(&p); p.state = PC_PRECHARGE; p.t_state = 0; pc_in_t x = {.sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .load_mv = 6000, .shunt_ok = true, .temps_ok = true, .selftest_ok = true};
      for (x.now_ms = 0; x.now_ms <= 600; x.now_ms += 10) pc_step(&p, &x);
      CHECK("precharge time-out once: one retry, still PRECHARGE", p.state == PC_PRECHARGE);
      for (; x.now_ms <= 1200; x.now_ms += 10) pc_step(&p, &x);
      CHECK("precharge time-out twice: E_PRE", p.state == PC_FAULT && p.fault == E_PRE); }
    { rig_t g; rig_init(&g); rig_boot(&g); g.s.q802 = FET_OPEN; run(&g, 61000); press(&g); run(&g, 2000);
      CHECK("lower coil FET open: E_CLOSE because the coil is not driven", g.p.state == PC_FAULT && g.p.fault == E_CLOSE && g.p.why[0] == 'c'); }
    printf("%d checks, %d failures\n", n, fails);
    return fails != 0;
}
