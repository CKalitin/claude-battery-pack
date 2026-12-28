/* Auto-off with the contactor open against the weld warning (safety hunt B, 2026-12-24): the real core, pc_idle and pc_live. Contacts welded onto a 0.4 A load are under every current limit;
   only LOAD+ staying up 15 min shows them, and auto-off used to come at 10 min. `hold` is written as main.c's core_tick has it (integration: `|| pc_weld_wait(&s_core, &x)`). */
#include <math.h>
#include <stdio.h>
#include <string.h>
#include "st_cal.h"
#include "../core/pack_core.h"
#include "../core/pc_idle.h"
#include "../core/pc_live.h"
static int n, f;
#define T(c, msg) do { n++; if (!(c)) { f++; printf("FAIL %s (line %d): warning at %.1f min, off at %.1f min\n", msg, __LINE__, t_warn / 60000.0, t_off / 60000.0); } } while (0)
static pc_t c; static pc_in_t x; static uint32_t t; static double t_warn, t_off; static bool lit;   /* -1 = never. lit: the warning was still showing when the off came */
static void run(int ms) { for (int i = 0; i < ms; i += 10) { t += 10; x.now_ms = t; const pc_out_t o = pc_step(&c, &x); x.x2_low = !!(o.outs & OUT_GV14_EN); x.rly_driven = !!(o.outs & OUT_CHG_RLY_EN); } }
static bool closed(uint32_t t0) {
    memset(&x, 0, sizeof x); x.sample_ok = x.shunt_ok = x.selftest_ok = true; for (int i = 0; i < 4; i++) x.cell_mv[i] = 3300; x.stack_mv = 13200; for (int i = 0; i < 5; i++) x.cell_dc[i] = 250; x.board_dc = 250; x.soc_pct = -1;
    pc_init(&c); t = t0; x.close_press = true; run(10); x.close_press = false;
    for (int i = 0; i < 400 && c.state != PC_CLOSED; i++) { if (c.state == PC_PRE_WAIT && x.load_mv < 5000) x.load_mv = 5000; if (c.state == PC_PRECHARGE) x.load_mv = 13200; run(10); }
    return c.state == PC_CLOSED;
}
enum { WELD, DECAY, SOURCE, NOSAMPLE };
static void open_and_wait(int how, bool fault, uint32_t t0) {
    if (!closed(t0)) { printf("SETUP FAILED %s\n", c.why); f++; }
    if (fault) { x.cell_dc[2] = 700; run(5000); x.cell_dc[2] = 250; } else { x.off_press = true; run(10); x.off_press = false; }
    run(500); x.current_ma = how == WELD ? 400 : 30; const uint32_t to = c.t_last_open; pc_idle_t id; pc_idle_init(&id, 60 * 60000u, 10 * 60000u, t); t_warn = t_off = -60000; lit = false;
    for (int s = 0; s < 3600 && t_off < 0; s++) {
        x.load_mv = how == WELD ? 13150 : how == DECAY ? (int)(13200 * exp(-(double)(t - to) / 470000)) : 13000;   /* DECAY: 470 s with no bleed (pcb) */
        x.sample_ok = how != NOSAMPLE; run(1000);
        const pc_idle_in_t ii = {.now_ms = t, .closed = c.state == PC_CLOSED, .hold = c.weld_on || (c.state == PC_FAULT && (c.fault == E_WELD || c.fault == E_X2)) || pc_weld_wait(&c, &x), .shunt_ok = true, .current_ma = x.current_ma};
        const bool w = pc_weld_suspect(&c, &x) != NULL; if (w && t_warn < 0) t_warn = t - to;
        if (pc_idle_step(&id, &ii).off) { t_off = t - to; lit = w; }
    }
}
int main(void) {
    open_and_wait(WELD, false, 100000); T(t_warn >= 0 && t_warn < 15.1 * 60000 && lit && t_off >= t_warn + 9 * 60000 && t_off < 26 * 60000, "welded, 0.4 A: the warning shows for 10 min, then off");
    open_and_wait(WELD, true, 100000); T(c.state == PC_FAULT && t_warn >= 0 && lit && t_off < 26 * 60000, "the same after a fault opened it");
    open_and_wait(WELD, false, 0xFFFFFFFFu - 300000); T(t_warn >= 0 && lit && t_off > 0 && t_off < 26 * 60000, "the ms counter wraps while waiting");
    open_and_wait(DECAY, false, 100000); T(t_warn < 0 && t_off > 0 && t_off < 11 * 60000, "charged bus, no weld, no bleed: off within a minute of the 10 min");
    open_and_wait(SOURCE, false, 100000); T(t_warn >= 0 && t_off > 0 && t_off < 26 * 60000, "LOAD+ held up for good by another source: still off, at 25 min");
    open_and_wait(NOSAMPLE, false, 100000); T(t_off > 0 && t_off < 10.2 * 60000, "no cell reading: as before");
    closed(100000); T(!pc_weld_wait(&c, &x), "closed: nothing to wait for");
    pc_init(&c); x.load_mv = 13200; T(!pc_weld_wait(&c, &x), "never opened since power-up: nothing to wait for, no warning can come");
    /* B+ for the warning: the sum of the cells; the stack reading only when a cell is missing or wrong */
    { const struct { int cell, stack, load; bool warn; const char *n; } W[] = {{3300, 13700, 12210, true, "stack +0.5 V, 0.99 V under B+"}, {3300, 12700, 12190, false, "stack -0.5 V, 1.01 V under B+"}, {0, 13200, 12210, true, "a cell reads 0, 0.99 V under the stack"},
          {0, 13200, 100, false, "a cell reads 0, LOAD+ down"}, {100, 13200, 9500, false, "a cell falsely reads 0.1 V, LOAD+ 3.7 V down"}, {5400, 13200, 12500, true, "a cell falsely reads 5.4 V, 0.7 V under the stack"}};
      for (size_t i = 0; i < sizeof W / sizeof *W; i++) { pc_init(&c); c.ever_opened = true; c.t_last_open = 0; x.now_ms = 16u * 60000u; for (int k = 0; k < 4; k++) x.cell_mv[k] = 3300; x.cell_mv[1] = W[i].cell; x.stack_mv = W[i].stack; x.load_mv = W[i].load; pc_weld_wait(&c, &x); T((pc_weld_suspect(&c, &x) != NULL) == W[i].warn, W[i].n); }
      for (int k = 0; k < 4; k++) x.cell_mv[k] = 3300;
      x.stack_mv = 13200; }
    for (int b = 0; b < CAL_N; b++) { static char js[8192]; pc_live_extra_t y = {0}; y.cal_mask = (uint16_t)(1u << b); pc_init(&c); pc_live_json(&c, &x, &y, js, sizeof js); T(!!strstr(js, "\"load_cal\":true") == (b == CAL_LOAD_OFFSET_MV), "load_cal: only load_off's own bit"); }
    printf("weldwait: %d checks, %d failures\n", n, f); return f != 0;
}
