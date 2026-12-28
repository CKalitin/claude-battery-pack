/* Not a test: shows limits of the present rules that are open for the owner (safety hunt 2026-12-24, L3 and X1). make demo. Nothing here passes or fails. */
#define main core_suite
#include "test_core.c"
#undef main
static int start_of_false_gate(double cap, bool fuse_open, int *mv_after) {   /* lowest LOAD+ in mV at the close request from which the gate latches E_PRE_OPEN; -1 = never */
    int lowest = -1; for (int mv = 0; mv <= 11100; mv += 100) { bool trip = false; int after = 0;
        for (int ph = 0; ph < 190; ph += 40) { rig_t g; rig_init(&g); rig_boot(&g); g.s.load_cap_f = cap; g.s.load_fuse_open = fuse_open; g.s.load_bleed_ohm = 1e9; run(&g, 400 + ph); g.s.load_v = mv / 1000.0; run(&g, 400); g.s.load_v = mv / 1000.0; press(&g); for (int t = 0; t < 3000 && g.p.state != PC_FAULT && g.p.state != PC_CLOSED; t += 10) rig_loop(&g, false, false); if (g.p.fault == E_PRE_OPEN) { trip = true; after = (int)(g.s.bq_pack_scan_v * 1000); } }
        if (trip && lowest < 0) { lowest = mv; *mv_after = after; } }
    return lowest;   /* the self-test ran with the default bus */
}
static pc_in_t healthy(const rig_t *g) { return (pc_in_t){.now_ms = g->s.now_ms, .sample_ok = true, .cell_mv = {3200, 3200, 3200, 3200}, .stack_mv = 12800, .load_mv = 12800, .shunt_ok = true, .x2_low = true, .selftest_ok = true, .step_a = 175, .soc_pct = 50, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .current_ma = 50000}; }
int main(void) {
    printf("X1: healthy fuse, LOAD+ partly charged at the close request (B+ from the simulator):\n");
    const double C[] = {0.0005, 0.001, 0.0022, 0.0047}; for (int i = 0; i < 4; i++) { int a = 0; const int s = start_of_false_gate(C[i], false, &a); printf("  %.1f mF: false E_PRE_OPEN from %.1f V up (LOAD+ then reads %.1f V)\n", C[i] * 1000, s / 1000.0, a / 1000.0); }
    { int a = 0; const int s = start_of_false_gate(0.0005, true, &a); printf("  F202 really open: E_PRE_OPEN from %.1f V up (reads %.1f V)\n", s / 1000.0, a / 1000.0); }
    printf("L3: cell 1 at 2.816 V, one 10 ms sample at 2.900 V every T: does U1 (under 2.90 V for 5 s) open within 10 min?\n");
    const int T[] = {0, 6000, 5100, 4900, 3000, 1000}; rig_t g; rig_init(&g); rig_boot(&g); press(&g); run(&g, 2000);
    for (unsigned i = 0; i < sizeof T / sizeof *T; i++) { pc_t p = g.p; pc_in_t x = healthy(&g); int t = 0; for (; t < 600000 && p.state == PC_CLOSED; t += 10) { x.now_ms += 10; x.cell_mv[0] = T[i] && t % T[i] == 0 ? 2900 : 2816; pc_step(&p, &x); }
        printf("  T %d ms: %s after %.1f s\n", T[i], pc_state_name(p.state), t / 1000.0); }
    printf("CUV: the BQ trips at cell 2.5 V or less, DDSG drops, and recovers by itself 3 s after the cell is over 3.036 V. GV14_EN after the trip:\n");
    { rig_t c; rig_init(&c); rig_boot(&c); press(&c); run(&c, 2000); c.s.ddsg_high = 0; c.s.bq_fault_bits = 0; c.s.q802 = FET_OPEN; int t = 0; while (t < 3000 && (c.s.out & OUT_GV14_EN)) { rig_loop(&c, false, false); t += 10; } printf("  DDSG low, no other sign (worst case): GV14_EN low after %d ms, %s %s\n", t, pc_state_name(c.p.state), st_code_name(c.p.fault)); }
    return 0;
}
