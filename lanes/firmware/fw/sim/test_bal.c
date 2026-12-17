/* pc_bal_pick: the balancing policy (spec/balancing.md). */
#include <stdio.h>
#include "../core/pc_bal.h"
static int n, f;
#define T(c, msg) do { n++; if (!(c)) { f++; printf("FAIL %s (%s:%d)\n", msg, __FILE__, __LINE__); } } while (0)
static uint8_t pick(int a, int b, int c, int d, uint8_t prev) {
    static int mv[4], dc[5] = {250, 250, 250, 250, 250}; mv[0] = a; mv[1] = b; mv[2] = c; mv[3] = d;
    pc_bal_in_t x = {.ok = true, .cell_mv = mv, .cell_dc = dc, .n_dc = 5, .board_dc = 300, .current_ma = -3000};
    return pc_bal_pick(&x, prev);
}
static int adjacent_or_many(uint8_t m) { int k = 0; for (int i = 0; i < 4; i++) k += (m >> i) & 1; return k > 2 || (m & (m >> 1)); }
int main(void) {
    T(pick(3450, 3430, 3430, 3430, 0) == 0x1, "one cell 20 mV high: bleed it");
    T(pick(3440, 3430, 3430, 3430, 0) == 0, "10 mV: under the 15 mV start");
    T(pick(3440, 3430, 3430, 3430, 0x1) == 0x1 && pick(3434, 3430, 3430, 3430, 0x1) == 0, "hysteresis: keeps going to 5 mV, then stops");
    T(pick(3300, 3270, 3270, 3270, 0) == 0, "below the 3.40 V knee: never");
    T(pick(3390, 3360, 3360, 3360, 0x1) == 0x1 && pick(3370, 3340, 3340, 3340, 0x1) == 0, "running: keeps down to 3.38 V");
    T(pick(3460, 3460, 3430, 3430, 0) == 0x1, "cells 1 and 2 high (adjacent): only one");
    T(pick(3460, 3430, 3460, 3430, 0) == 0x5, "cells 1 and 3 high: both");
    T(pick(3430, 3430, 3460, 3460, 0) == 0x4, "cells 3 and 4 high: never both (shared VC3 node)");
    T(pick(3470, 3460, 3465, 3430, 0) == 0x5, "three high: two non-adjacent, the highest first");
    { int bad = 0; for (int a = 3380; a <= 3480; a += 20) for (int b = 3380; b <= 3480; b += 20) for (int c = 3380; c <= 3480; c += 20) for (int d = 3380; d <= 3480; d += 20)
          for (int p = 0; p < 16; p++) { bad += adjacent_or_many(pick(a, b, c, d, (uint8_t)p)); }
      T(bad == 0, "sweep: never more than 2 cells, never two adjacent"); }
    { int mv[4] = {3450, 3430, 3430, 3430}, dc[5] = {250, 250, 250, 250, 250}; pc_bal_in_t x = {.ok = true, .cell_mv = mv, .cell_dc = dc, .n_dc = 5, .board_dc = 300};
      T(pc_bal_pick(&x, 0) == 0x1, "at rest: allowed");
      x.current_ma = 6000; T(pc_bal_pick(&x, 0) == 0, "discharging 6 A: off");
      x.current_ma = -6000; T(pc_bal_pick(&x, 0) == 0, "charging 6 A: off (end of charge only)");
      x.current_ma = -5000; T(pc_bal_pick(&x, 0) == 0x1, "charging 5 A taper: on");
      x.current_ma = 0; x.n_dc = 0; T(pc_bal_pick(&x, 0) == 0, "no temperatures given: off"); x.n_dc = 5;
      x.current_ma = 0; x.fault = true; T(pc_bal_pick(&x, 0) == 0, "fault: off"); x.fault = false;
      x.ok = false; T(pc_bal_pick(&x, 0) == 0, "no sample: off"); x.ok = true;
      dc[2] = 450; T(pc_bal_pick(&x, 0) == 0, "a cell at 45 °C: off"); dc[2] = -32768; T(pc_bal_pick(&x, 0) == 0, "a bad NTC: off"); dc[2] = 250;
      x.board_dc = 550; T(pc_bal_pick(&x, 0) == 0, "board 55 °C: off"); x.board_dc = -32768; T(pc_bal_pick(&x, 0) == 0, "board NTC bad: off"); x.board_dc = 300;
      mv[1] = 0; T(pc_bal_pick(&x, 0) == 0, "a cell reading 0: off"); mv[1] = 3430;
      T(pc_bal_pick(NULL, 0) == 0, "NULL: off"); }
    printf("bal: %d checks, %d failures\n", n, f);
    return f != 0;
}
