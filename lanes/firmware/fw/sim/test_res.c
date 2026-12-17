/* pc_res: per-group resistance from load steps (spec/group-resistance.md). */
#include <stdio.h>
#include <stdlib.h>
#include "../core/pc_res.h"
static int n, f;
#define T(c, msg) do { n++; if (!(c)) { f++; printf("FAIL %s (%s:%d)\n", msg, __FILE__, __LINE__); } } while (0)
/* a pack whose groups have resistances r[] (µΩ), steps between idle and load_ma every second, with +-noise mV on each reading */
static pc_res_t run(const int r[4], int load_ma, int steps, int noise) {
    pc_res_t s; pc_res_init(&s); srand(7);
    for (int k = 0; k < steps; k++) { const int ma = (k & 1) ? load_ma : 0; int mv[4];
        for (int i = 0; i < 4; i++) mv[i] = 3300 - (int)((long long)ma * r[i] / 1000000) + (noise ? rand() % (2 * noise + 1) - noise : 0);
        pc_res_step(&s, (uint32_t)k * 1000, true, ma, mv); }
    return s;
}
int main(void) {
    const int even[4] = {400, 420, 390, 410}, open[4] = {400, 820, 390, 410};
    { pc_res_t s = run(even, 100000, 40, 0); T(s.events >= 30 && s.r_uohm[0] > 350 && s.r_uohm[0] < 450, "100 A steps: about 0.4 mΩ found"); T(pc_res_odd(&s) == -1, "even pack: nothing flagged"); }
    { pc_res_t s = run(open, 100000, 40, 0); T(pc_res_odd(&s) == 1, "group 2 at double resistance (open cell in the pair): flagged"); }
    { pc_res_t s = run(open, 60000, 60, 2); T(pc_res_odd(&s) == 1, "60 A steps, ±2 mV noise: still flagged"); }
    { pc_res_t s = run(even, 60000, 60, 2); T(pc_res_odd(&s) == -1, "60 A steps, ±2 mV noise, even pack: no false flag"); }
    { pc_res_t s = run(open, 100000, 7, 0); T(pc_res_odd(&s) == -1, "under 8 events: no verdict"); }
    { pc_res_t s = run(open, 20000, 40, 0); T(s.events == 0, "20 A steps: under the 30 A threshold, ignored"); }
    { const int two[4] = {800, 820, 390, 410}; pc_res_t s = run(two, 100000, 40, 0); T(pc_res_odd(&s) == -1, "two high groups: no single verdict"); }
    { pc_res_t s; pc_res_init(&s); int a[4] = {3300, 3300, 3300, 3300}, b[4] = {3260, 3260, 3260, 3260};
      pc_res_step(&s, 0, true, 0, a); pc_res_step(&s, 2000, true, 100000, b); T(s.events == 0, "samples 2 s apart: no event");
      pc_res_step(&s, 3000, false, 0, a); pc_res_step(&s, 3500, true, 100000, b); T(s.events == 0, "a bad sample breaks the pair");
      pc_res_step(&s, 4000, true, 0, a); const uint32_t e0 = s.events; int c[4] = {3260, 3310, 3260, 3260}; pc_res_step(&s, 5000, true, 100000, c); T(s.events == e0, "a reading that rises under load (negative R): event dropped"); }
    printf("res: %d checks, %d failures\n", n, f);
    return f != 0;
}
