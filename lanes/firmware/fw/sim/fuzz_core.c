/* Randomised invariant test for core/pack_core.c (phase 3 host tests). Thousands of random input sequences, 10 ms steps, inputs a
   random walk with rare jumps; after every step the rules below must hold whatever the inputs did. Seeded: a failure prints its seed. */
#include <stdio.h>
#include <stdlib.h>
#include "../core/pack_core.h"
static unsigned long long rs;
static unsigned rnd(void) { rs = rs * 6364136223846793005ULL + 1442695040888963407ULL; return (unsigned)(rs >> 33); }
static int chance(int per_mille) { return (int)(rnd() % 1000) < per_mille; }
static int walk(int v, int step, int lo, int hi) { v += (int)(rnd() % (2 * step + 1)) - step; if (chance(2)) v = lo + (int)(rnd() % (unsigned)(hi - lo + 1)); return v < lo ? lo : v > hi ? hi : v; }
static int fails;
#define BAD(seed, k, w) do { if (fails++ < 20) printf("FAIL seed %lu step %d: %s\n", (unsigned long)(seed), k, w); } while (0)
int main(int argc, char **argv) {
    const int SEQ = argc > 1 ? atoi(argv[1]) : 400, STEPS = 6000;   /* 400 x 60 s */
    long checks = 0, cov[16] = {0}, gv_on = 0, rly_on = 0;
    for (int seq = 0; seq < SEQ; seq++) {
        rs = 0x9E3779B97F4A7C15ULL ^ (unsigned long long)seq * 0x2545F4914F6CDD1DULL; for (int w = 0; w < 4; w++) rnd();
        pc_t p; pc_init(&p); pc_bus_charged(&p, 0);
        pc_in_t in = {.sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .shunt_ok = true, .selftest_ok = true, .board_dc = 250, .cell_dc = {250, 250, 250, 250, 250}, .soc_pct = -1, .k1101_fitted = (seq & 1), .loadp_bleed = (seq & 2)};
        pc_state_t prev = p.state; uint8_t prev_outs = 0; int hv_ms = 0, hot_ms = 0, big_i = 0; uint32_t off_at = 0; int off_pending = 0;
        for (int k = 0; k < STEPS; k++) {
            in.now_ms = 10u * (unsigned)(k + 1);
            /* healthy most of the time: values sit in their normal bands, with rare jumps anywhere (walk) and rare flag episodes */
            for (int i = 0; i < 4; i++) in.cell_mv[i] = chance(997) ? walk(in.cell_mv[i], 2, 3000, 3500) : walk(in.cell_mv[i], 50, 2500, 3800);
            in.stack_mv = in.cell_mv[0] + in.cell_mv[1] + in.cell_mv[2] + in.cell_mv[3];
            /* LOAD+ follows the outputs (crude bus): GV14 holds it at B+, precharge pulls it up, otherwise it sags; plus noise and rare jumps */
            if (prev_outs & OUT_GV14_EN) in.load_mv = in.stack_mv - (int)(rnd() % 200);
            else if (prev_outs & OUT_Q901) in.load_mv += (in.stack_mv - in.load_mv) / 4;
            else in.load_mv -= in.load_mv / 200;
            if (chance(3)) in.load_mv = (int)(rnd() % (unsigned)(in.stack_mv + 600));
            in.current_ma = (prev_outs & OUT_GV14_EN) ? walk(in.current_ma, 500, -30000, 150000) : (chance(995) ? (int)(rnd() % 400) - 200 : walk(0, 1, -30000, 500000));
            if (chance(1)) in.current_ma = 450000;
            for (int i = 0; i < 5; i++) in.cell_dc[i] = chance(1) ? PC_T_BAD : walk(in.cell_dc[i] == PC_T_BAD ? 250 : in.cell_dc[i], chance(995) ? 1 : 100, -300, 800);
            in.board_dc = walk(in.board_dc, 1, -300, 900);
            in.x2_low = chance(995) ? !!(prev_outs & OUT_GV14_EN) : !(prev_outs & OUT_GV14_EN);          /* coil node follows the drive, rarely wrong */
            in.rly_driven = chance(995) ? !!(prev_outs & OUT_CHG_RLY_EN) : !(prev_outs & OUT_CHG_RLY_EN);
            in.sample_ok = chance(998); in.shunt_ok = chance(998);
            if (chance(2)) in.bq_dsg_fault = !in.bq_dsg_fault;
            if (in.bq_dsg_fault && chance(50)) in.bq_dsg_fault = false;
            if (chance(2)) in.bq_any = !in.bq_any;
            if (in.bq_any && chance(30)) in.bq_any = false;
            if (chance(2)) in.bq_chg_stop = !in.bq_chg_stop;
            if (in.bq_chg_stop && chance(30)) in.bq_chg_stop = false;
            if (chance(5)) in.ac_sense = !in.ac_sense;
            in.selftest_ok = chance(999);
            if (p.state == PC_FAULT && chance(2)) pc_clear(&p);   /* long press: keep exploring after a fault */
            in.close_press = chance(8); in.off_press = chance(2);
            const pc_state_t before = p.state;
            const pc_out_t o = pc_step(&p, &in); checks++;
            const int gv = !!(o.outs & OUT_GV14_EN), rly = !!(o.outs & OUT_CHG_RLY_EN); cov[p.state & 15]++; gv_on += gv; rly_on += rly;
            /* R2: READY, OPENING and FAULT drive nothing */
            if ((p.state == PC_READY || p.state == PC_OPENING || p.state == PC_FAULT) && o.outs) BAD(seq, k, "outputs driven in READY/OPENING/FAULT");
            /* R1b: the charger relay only while CLOSED */
            if (rly && p.state != PC_CLOSED) BAD(seq, k, "charger relay outside CLOSED");
            /* the GV14 never rises except out of a finished precharge */
            if (gv && !(prev_outs & OUT_GV14_EN) && !(before == PC_PRECHARGE || before == PC_CLOSING)) BAD(seq, k, "GV14_EN rose without a precharge before it");
            /* leaving READY needs a close press with a passed self-test, a fresh sample and no BQ alarm */
            if (before == PC_READY && p.state != PC_READY && p.state != PC_FAULT && !(in.close_press && in.selftest_ok && in.sample_ok && !in.bq_any)) BAD(seq, k, "left READY without a valid close press");
            /* B1: a cell at 3.65 V for 2 s opens the GV14 (allow 0.5 s for the relay-first order; > 400 A may wait for the fuse) */
            int mx = 0; for (int i = 0; i < 4; i++) if (in.cell_mv[i] > mx) mx = in.cell_mv[i];
            hv_ms = in.sample_ok && mx >= PC_HV_MV ? hv_ms + 10 : 0;
            big_i = in.current_ma > 400000 || in.current_ma < -400000 ? PC_BREAK_WAIT_MS + 1000 : (big_i > 10 ? big_i - 10 : 0);
            if (hv_ms > PC_HV_MS + 500 && !big_i && gv) BAD(seq, k, "GV14 still closed 2.5 s into a cell >= 3.65 V");
            /* T1: a valid cell NTC >= 60 °C for 2 s opens it (allow 1 s more) */
            int hot = 0; for (int i = 0; i < 5; i++) if (in.cell_dc[i] != PC_T_BAD && in.cell_dc[i] >= 600) hot = 1;
            hot_ms = hot ? hot_ms + 10 : 0;
            if (hot_ms > 3000 && !big_i && gv) BAD(seq, k, "GV14 still closed 3 s into a cell at 60 °C");
            /* off press: open within 1 s unless > 400 A waits for the fuse, or a new close press came after */
            if (in.off_press && p.state != PC_READY && p.state != PC_FAULT) { off_pending = 1; off_at = in.now_ms; }
            if (in.close_press && !in.off_press) off_pending = 0;
            if (off_pending && gv && !big_i && in.now_ms - off_at > 1000) { BAD(seq, k, "GV14 still closed 1 s after an off press"); off_pending = 0; }
            if (!gv) off_pending = 0;
            prev = p.state; prev_outs = o.outs; (void)prev;
        }
    }
    printf("coverage (steps per state):"); for (int i = 0; i < 16; i++) if (cov[i]) printf(" %s %ld", pc_state_name((pc_state_t)i), cov[i]); printf("; GV14 on %ld, relay on %ld\n", gv_on, rly_on);
    printf("fuzz: %d sequences, %ld steps, %d invariant failures\n", SEQ, checks, fails); return fails != 0;
}
