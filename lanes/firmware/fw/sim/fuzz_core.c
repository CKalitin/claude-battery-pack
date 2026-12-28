/* Randomised invariant test for core/pack_core.c (phase 3 host tests, spec §10). Seeded random 60 s sequences, 10 ms steps.
   v2 (weld-fuzz review, 2026-12-03): faults come as held EPISODES (0.5-6 s) so the timed rules are really exercised; most
   sequences close early and stay closed; the > 400 A exemption lasts only while the current is over 400 A; every rule counts
   its exposure and the run fails if a rule was barely exercised. A failure prints its seed and step. */
#include <stdio.h>
#include <stdlib.h>
#include "../core/pack_core.h"
static unsigned long long rs;
static unsigned rnd(void) { rs = rs * 6364136223846793005ULL + 1442695040888963407ULL; return (unsigned)(rs >> 33); }
static int chance(int per_mille) { return (int)(rnd() % 1000) < per_mille; }
static int span(int lo, int hi) { return lo + (int)(rnd() % (unsigned)(hi - lo + 1)); }
static int fails;
#define BAD(seq, k, w) do { if (fails++ < 20) printf("FAIL seed %d step %d: %s\n", seq, k, w); } while (0)
enum { EP_NONE, EP_HV, EP_HOT, EP_COLD, EP_DSG, EP_SAMPLE, EP_SHUNT, EP_BIGI, EP_OFF, EP_BQANY, EP_X2, EP_RLY, EP_LOADJUMP, EP_N };
enum { X_R2, X_RLY, X_RISE, X_LEAVE, X_HV, X_HOT, X_OFF, X_Q901, X_RISE_BAD, X_RLY_GV, X_INVOFF, X_N };
static const char *XN[X_N] = {"R2 outputs off", "relay only CLOSED", "GV14 rise from precharge", "leave READY on valid press", "B1 3.65 V 2 s",
                              "T1 60 C 2 s", "off press 1 s", "Q901 on-time", "no GV14 rise on bad inputs", "relay needs GV14", "INV_OFF bounded"};
/* The comparisons with LOAD+ against the rule until 2026-12-25 (B+ = the BQ's stack reading). One step per case, all errors at random inside TI's limits, one cell that may lie.
   Whatever the old rule stopped because of a real gap (over 1 V) the new one must stop too. Exceptions, bounded here:
   (1) no lying cell: only gaps up to 1 V + LOAD+'s own error + 4 x 10 mV: the stack reading was high by luck;
   (2) a lying cell that the 0.6 V check can't see. Before the coil is driven it reads 3.00-3.60 V and is real up to 3.65 V: at most 0.65 V; later at most 0.6 + 0.5 + 0.04 + 0.01 V */
static void against_old(void) {
    long n[2][3] = {{0}}, both = 0, more = 0; int worst[2][2] = {{0}}, old_worst[2] = {0}; rs = 77; for (int w = 0; w < 4; w++) rnd();
    for (int k = 0; k < 3000000; k++) {
        const int which = span(0, 3), late = which >= 2; const pc_state_t ST[] = {PC_READY, PC_PRECHARGE, PC_CLOSING, PC_CLOSED}; int real = 0, cell[4], lie = 0;
        pc_in_t x = {.now_ms = 1000, .sample_ok = true, .shunt_ok = true, .selftest_ok = true, .x2_low = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = -1};
        const int soc = span(3000, 3600); for (int i = 0; i < 4; i++) { cell[i] = soc + span(-30, 30); if (cell[i] > 3650) cell[i] = 3650; real += cell[i]; x.cell_mv[i] = cell[i] + span(-10, 10); }
        const bool liar = chance(500); if (liar) { const int c = span(0, 3); x.cell_mv[c] = chance(500) ? span(1, 5500) : x.cell_mv[c] + span(-1200, 1200); if (x.cell_mv[c] < 1) x.cell_mv[c] = 1; lie = cell[c] - x.cell_mv[c]; }
        x.stack_mv = (real + span(-500, 500)) / 10 * 10; const int gap = chance(800) ? span(-1000, 4000) : span(-1000, real), le = chance(500) ? span(-10, 10) : span(-500, 500); x.load_mv = (real - gap + le) / 10 * 10; if (x.load_mv < 0) x.load_mv = 0;
        pc_t p; pc_init(&p); p.state = ST[which]; p.t_state = which == 1 ? 500 : 0; p.t_pump = 1000; p.t_rly = 1000; bool old, nw;
        if (which == 0) { p.bus_good = chance(500); x.close_press = true; old = x.load_mv > x.stack_mv + PC_LOAD_OVER_MV || (x.load_mv >= x.stack_mv - PC_GATE_HI_GAP_MV && !p.bus_good); pc_step(&p, &x); nw = p.state == PC_READY || p.state == PC_FAULT;
            if (old && !nw && gap < -(PC_LOAD_OVER_MV + 40 + 10 + abs(le) + (liar ? abs(lie) : 0))) { BAD(k, which, "press over an outside source that the old rule refused"); }
            if (old && !nw && liar && abs(lie) > 1160) { BAD(k, which, "press with a cell wrong by over 1.16 V"); }
            continue; }   /* a gap within 2 V only decides whether the gate runs first */
        if (which == 1) { old = !(x.load_mv >= x.stack_mv - PC_PRE_DONE_GAP_MV && x.load_mv <= x.stack_mv + PC_LOAD_OVER_MV); pc_step(&p, &x); nw = p.state != PC_CLOSING; }
        else { old = x.load_mv < x.stack_mv - PC_PRE_DONE_GAP_MV; if (which == 3) { p.drop_scans = 1; p.t_drop = 1000 - PC_GATE_WAIT_MS; } pc_step(&p, &x); nw = p.fault == E_CLOSE || p.fault == E_DROP; }
        const int g = abs(gap); if (!old && g - abs(le) > old_worst[late]) old_worst[late] = g - abs(le);
        if (which == 1 ? gap <= 1000 && gap >= -300 : g <= 1000) continue;
        if (old && nw) both++; else if (!old && nw) more++; else if (old && !nw) {
            const int lim = gap < 0 ? PC_LOAD_OVER_MV : PC_PRE_DONE_GAP_MV, over = g - abs(le) - lim; n[late][liar]++; if (over > worst[late][liar]) worst[late][liar] = over;
            if (over > (liar ? late ? 1150 + 40 : 650 + 40 : 40) + 20) BAD(k, which, liar ? "a lying cell: closed or stayed closed over a gap the old rule stopped" : "closed or stayed closed over a gap the old rule stopped"); }
    }
    printf("against the old rule, real gap: both stop %ld, only the new one %ld; only the old one (before / after the coil is driven): no lying cell %ld / %ld, at most %d / %d mV over limit + LOAD+ error; lying cell %ld / %ld, %d / %d mV; old rule itself %d / %d mV over the limit\n",
           both, more, n[0][0], n[1][0], worst[0][0], worst[1][0], n[0][1], n[1][1], worst[0][1], worst[1][1], old_worst[0] - 1000, old_worst[1] - 1000);
}
/* Load steps on a healthy pack, stack reading anywhere inside TI's +-0.5 V, 0-300 A, 2 or 4 mohm in all: cells are read every 63 ms, stack and PACK every 189 ms at different moments.
   The readings may be apart for a moment, never long enough to trip */
static void load_steps(void) {
    int longest = 0, trips = 0; long apart = 0, passes = 0; rs = 5; for (int w = 0; w < 4; w++) rnd();
    for (int run = 0; run < 400; run++) {
        const int se = run & 1 ? span(-500, 500) : run & 2 ? 500 : -500, ce = run & 4 ? 10 : -10, r = run & 8 ? 4 : 2, top = run & 16 ? 300 : 175; int amp = 0, next = 0, on = 0;
        pc_in_t x = {.sample_ok = true, .shunt_ok = true, .selftest_ok = true, .x2_low = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = -1};
        pc_t p; pc_init(&p); p.state = PC_CLOSED; for (int i = 0; i < 4; i++) x.cell_mv[i] = 3300 + ce;
        x.stack_mv = x.load_mv = 13200 + se; const int ph = span(0, 62), ph3 = span(0, 188);
        x.load_mv = 13200;
        for (int t = 1; t < 120000; t++) {   /* 1 ms */
            if (t >= next) { amp = chance(500) ? span(0, top) : chance(500) ? top : 0; next = t + (chance(300) ? span(5, 60) : span(60, 1500)); }
            const int b = 13200 - amp * r; if (t % 63 == ph) { for (int i = 0; i < 4; i++) x.cell_mv[i] = b / 4 + ce; } if (t % 189 == ph3) x.stack_mv = (b + se) / 10 * 10; if (t % 189 == (ph3 + 63) % 189) x.load_mv = (b - amp / 2) / 10 * 10;
            if (t % 10) continue;
            x.now_ms = (unsigned)t; pc_step(&p, &x); passes++; if (p.sum_on) { apart++; on += 10; if (on > longest) longest = on; } else on = 0;
            if (p.state != PC_CLOSED) { trips++; printf("   run %d, %d ms: %s\n", run, t, p.why); break; } } }
    printf("load steps: %ld passes, cells and stack apart in %ld, longest %d ms (trips at %d), %d trips\n", passes, apart, longest, PC_SUM_MS, trips); fails += trips; if (longest < 100) { printf("FAIL load steps: the limit was hardly reached\n"); fails++; }
}
int main(int argc, char **argv) {
    const int SEQ = argc > 1 ? atoi(argv[1]) : 400, STEPS = 6000;
    long checks = 0, cov[16] = {0}, gv_on = 0, rly_on = 0, expo[X_N] = {0};
    for (int seq = 0; seq < SEQ; seq++) {
        rs = 0x9E3779B97F4A7C15ULL ^ (unsigned long long)seq * 0x2545F4914F6CDD1DULL; for (int w = 0; w < 4; w++) rnd();
        pc_t p; pc_init(&p); pc_bus_charged(&p, 0);
        pc_in_t in = {.sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .shunt_ok = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .step_a = 175, .soc_pct = -1, .k1101_fitted = (seq & 1), .loadp_bleed = (seq & 2), .ac_sense = (seq & 4)};
        int ep = EP_NONE, ep_end = 0, ep_cell = 0, ep_next = span(300, 1500);   /* first episode 3-15 s in, after a close */
        uint8_t prev_outs = 0; bool inv = false; pc_state_t before; int hv_ms = 0, hot_ms = 0, q_ms = 0, inv_ms = 0, prev_big = 0, off_pending = 0; uint32_t off_at = 0;
        for (int k = 0; k < STEPS; k++) {
            in.now_ms = 10u * (unsigned)(k + 1);
            if (ep == EP_NONE && k >= ep_next) { ep = span(1, EP_N - 1); ep_end = k + span(50, 600); ep_cell = span(0, 3); }
            if (ep != EP_NONE && k >= ep_end) { ep = EP_NONE; ep_next = k + span(100, 1500); }
            /* healthy values, then the episode overrides one thing for its whole length */
            for (int i = 0; i < 4; i++) in.cell_mv[i] = 3300 + (int)(rnd() % 21) - 10;
            for (int i = 0; i < 5; i++) in.cell_dc[i] = 250 + (int)(rnd() % 11) - 5;
            in.board_dc = 300;
            in.sample_ok = true; in.shunt_ok = true; in.bq_dsg_fault = false; in.bq_any = false; in.bq_chg_stop = false;
            in.current_ma = (prev_outs & OUT_GV14_EN) ? span(-15000, 60000) : span(-200, 200);
            if (prev_outs & OUT_GV14_EN) in.load_mv = in.stack_mv - span(0, 150);
            else if (prev_outs & OUT_Q901) in.load_mv += (in.stack_mv - in.load_mv) / 4;
            else in.load_mv -= in.load_mv / 300;
            in.x2_low = !!(prev_outs & OUT_GV14_EN); in.rly_driven = !!(prev_outs & OUT_CHG_RLY_EN);
            switch (ep) {
            case EP_HV: in.cell_mv[ep_cell] = span(3650, 3700); break;
            case EP_HOT: in.cell_dc[ep_cell] = span(600, 700); break;
            case EP_COLD: in.cell_dc[ep_cell] = span(-250, -200); break;
            case EP_DSG: in.bq_dsg_fault = true; break;
            case EP_SAMPLE: in.sample_ok = false; break;
            case EP_SHUNT: in.shunt_ok = false; break;
            case EP_BIGI: if (prev_outs & OUT_GV14_EN) in.current_ma = span(401000, 600000); break;
            case EP_OFF: break;
            case EP_BQANY: in.bq_any = true; break;
            case EP_X2: in.x2_low = !in.x2_low; break;
            case EP_RLY: in.rly_driven = !in.rly_driven; break;
            case EP_LOADJUMP: if (chance(50)) in.load_mv = span(0, in.stack_mv + 600); break;
            }
            in.stack_mv = in.cell_mv[0] + in.cell_mv[1] + in.cell_mv[2] + in.cell_mv[3];
            if (prev_outs & OUT_GV14_EN && ep != EP_LOADJUMP) in.load_mv = in.stack_mv - span(0, 150);
            /* button: close presses only when READY (a short press while active is an off press, main.c); off presses in their episode */
            in.close_press = p.state == PC_READY && chance(20);
            in.off_press = ep == EP_OFF && chance(p.state == PC_CLOSED ? 30 : 5);   /* more presses while closed (re-review m2) */
            if (p.state == PC_FAULT && chance(3)) pc_clear(&p);
            before = p.state;
            const pc_out_t o = pc_step(&p, &in); checks++;
            inv = in.k1101_fitted && (o.inv_on || (inv && !o.inv_off)); if (inv && p.state != PC_CLOSED) BAD(seq, k, "inverter remote on outside CLOSED");
            if (in.k1101_fitted ? p.state == PC_CLOSED && !inv : o.inv_on || o.inv_off) BAD(seq, k, "inverter remote off in CLOSED, or pulsed without K1101");
            const int gv = !!(o.outs & OUT_GV14_EN), rly = !!(o.outs & OUT_CHG_RLY_EN), q = !!(o.outs & OUT_Q901);
            cov[p.state & 15]++; gv_on += gv; rly_on += rly;
            const int big = in.current_ma > 400000 || in.current_ma < -400000, exempt = big || prev_big; prev_big = big;
            /* R2 */ if (p.state == PC_READY || p.state == PC_OPENING || p.state == PC_FAULT) { expo[X_R2]++; if (o.outs) BAD(seq, k, "outputs driven in READY/OPENING/FAULT"); }
            /* R1b */ if (rly) { expo[X_RLY]++; if (p.state != PC_CLOSED) BAD(seq, k, "charger relay outside CLOSED"); if (!gv) BAD(seq, k, "charger relay on with GV14 off"); expo[X_RLY_GV]++; }
            const int rise = gv && !(prev_outs & OUT_GV14_EN);
            if (rise) { expo[X_RISE]++; if (!(before == PC_PRECHARGE || before == PC_CLOSING)) BAD(seq, k, "GV14_EN rose without a precharge before it");
                        expo[X_RISE_BAD]++; if (in.bq_dsg_fault || !in.sample_ok || !in.shunt_ok) BAD(seq, k, "GV14_EN rose on a BQ fault or missing sample/shunt"); }
            if (before == PC_READY && p.state != PC_READY) { expo[X_LEAVE]++; if (p.state != PC_FAULT && !(in.close_press && in.selftest_ok && in.sample_ok && !in.bq_any)) BAD(seq, k, "left READY without a valid close press"); }
            int mx = 0; for (int i = 0; i < 4; i++) if (in.cell_mv[i] > mx) mx = in.cell_mv[i];
            hv_ms = in.sample_ok && mx >= PC_HV_MV && (prev_outs & OUT_GV14_EN) ? hv_ms + 10 : 0;   /* B1 is about GV14 closed onto a high cell; with it open nothing charges the cells */
            if (hv_ms >= 1000 && !exempt) expo[X_HV]++;   /* GV14 on with a high cell for 1 s: the rule is being tested */
            if (hv_ms > PC_HV_MS + 500) { if (!exempt) { if (gv) BAD(seq, k, "GV14 still on 2.5 s into a cell >= 3.65 V"); } }
            int hot = 0; for (int i = 0; i < 5; i++) if (in.cell_dc[i] != PC_T_BAD && in.cell_dc[i] >= 600) hot = 1;
            hot_ms = hot ? hot_ms + 10 : 0;
            if (hot_ms >= 1000 && !exempt) expo[X_HOT]++;
            if (hot_ms > 3000 && !exempt) { if (gv) BAD(seq, k, "GV14 still on 3 s into a cell at 60 C"); }
            if (in.off_press && p.state != PC_READY && p.state != PC_FAULT && !off_pending) { off_pending = 1; off_at = in.now_ms; }
            if (off_pending && in.now_ms - off_at > 1000) { if (!exempt) { if (gv) BAD(seq, k, "GV14 still on 1 s after an off press"); } off_pending = 0; }
            if (off_pending && !gv) { expo[X_OFF]++; off_pending = 0; }   /* opened in time: this off press passed (a later close press starts afresh) */
            q_ms = q ? q_ms + 10 : 0; if (q) { expo[X_Q901]++; if (q_ms > 2 * PC_PRE_TIMEOUT_MS + 200) BAD(seq, k, "Q901 on continuously past two precharge time-outs (R911 energy)"); }
            inv_ms = p.state == PC_INV_OFF ? inv_ms + 10 : 0; if (p.state == PC_INV_OFF) { expo[X_INVOFF]++; if (inv_ms > PC_BREAK_WAIT_MS + 1000) BAD(seq, k, "INV_OFF longer than the break wait"); }
            prev_outs = o.outs;
        }
    }
    printf("coverage (steps per state):"); for (int i = 0; i < 16; i++) if (cov[i]) printf(" %s %ld", pc_state_name((pc_state_t)i), cov[i]); printf("; GV14 on %ld, relay on %ld\n", gv_on, rly_on);
    printf("exposure (steps each rule was really tested):"); for (int i = 0; i < X_N; i++) printf(" [%s] %ld", XN[i], expo[i]); printf("\n");
    against_old(); load_steps();
    const long need = SEQ / 10 + 1;   /* every rule must be exercised, scaled with the run */
    for (int i = 0; i < X_N; i++) if (expo[i] < need) { printf("FAIL rule barely exercised: %s (%ld < %ld)\n", XN[i], expo[i], need); fails++; }
    printf("fuzz: %d sequences, %ld steps, %d failures\n", SEQ, checks, fails); return fails != 0;
}
