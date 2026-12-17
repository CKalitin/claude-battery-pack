#include "pc_bal.h"
#ifndef PC_T_BAD
#define PC_T_BAD (-32768)
#endif
uint8_t pc_bal_pick(const pc_bal_in_t *in, uint8_t prev) {
    if (!in || !in->ok || !in->cell_mv || in->fault || in->current_ma > PC_BAL_MAX_MA || in->current_ma < -PC_BAL_MAX_MA || in->n_dc <= 0 || !in->cell_dc) return 0;
    if (in->board_dc == PC_T_BAD || in->board_dc >= PC_BAL_HOT_BOARD_DC) return 0;
    for (int i = 0; i < in->n_dc; i++) if (!in->cell_dc || in->cell_dc[i] == PC_T_BAD || in->cell_dc[i] >= PC_BAL_HOT_CELL_DC) return 0;
    int lo = in->cell_mv[0], hi = in->cell_mv[0];
    for (int i = 1; i < 4; i++) { if (in->cell_mv[i] < lo) lo = in->cell_mv[i]; if (in->cell_mv[i] > hi) hi = in->cell_mv[i]; }
    if (lo <= 0 || hi > 4000) return 0;                                    /* implausible reading: do nothing */
    if (hi < (prev ? PC_BAL_KEEP_MV : PC_BAL_MIN_MV)) return 0;
    int ord[4] = {0, 1, 2, 3};                                             /* cells by voltage, highest first (stable: lower index wins a tie) */
    for (int a = 1; a < 4; a++) for (int b = a; b > 0 && in->cell_mv[ord[b]] > in->cell_mv[ord[b - 1]]; b--) { int t = ord[b]; ord[b] = ord[b - 1]; ord[b - 1] = t; }
    uint8_t m = 0; int n = 0;
    for (int k = 0; k < 4 && n < 2; k++) {
        const int i = ord[k], d = in->cell_mv[i] - lo, need = (prev & (1u << i)) ? PC_BAL_STOP_MV : PC_BAL_START_MV;
        if (d < need) continue;
        if ((m & (1u << (i + 1))) || (i > 0 && (m & (1u << (i - 1))))) continue;   /* never next to one already chosen */
        m |= (uint8_t)(1u << i); n++;
    }
    return m;
}
