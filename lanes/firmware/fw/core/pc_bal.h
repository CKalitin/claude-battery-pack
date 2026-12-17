/* Cell balancing policy (spec/balancing.md): which cells the BQ76952 bleeds, decided once a second by the host.
 * Hardware rules from pcb (lanes/pcb/bms/design/parts/bq76952.md §3, 2026-12): about 50 mA per cell, autonomous balancing off in OTP,
 * host-controlled balancing: at most 2 cells, never two adjacent ones (cells 3 and 4 share node VC3). Pure C, host-tested (sim/test_bal.c). */
#ifndef PC_BAL_H
#define PC_BAL_H
#include <stdbool.h>
#include <stdint.h>
#define PC_BAL_MIN_MV      3400   /* start only above the LFP knee: lower down the voltage says little about SOC ⚠️ */
#define PC_BAL_KEEP_MV     3380   /* keep going down to here (hysteresis) */
#define PC_BAL_START_MV    15     /* a cell this far above the lowest starts bleeding ⚠️ */
#define PC_BAL_STOP_MV     5      /* and stops within this of the lowest */
#define PC_BAL_HOT_CELL_DC 450    /* no balancing at or above 45 °C cells ⚠️ */
#define PC_BAL_HOT_BOARD_DC 550   /* nor at or above 55 °C board: the BQ itself heats up to about 11 K (bq76952.md §3) ⚠️ */
#define PC_BAL_MAX_MA      5000   /* only at rest or at the end of charge: not above 5 A either way (charge current through unequal group or busbar resistance shifts readings by mV, review m7) */
#define PC_BAL_UNKNOWN     0xFF   /* read-back failed: shown as unknown */
typedef struct { bool ok; const int *cell_mv; const int *cell_dc; int n_dc; int board_dc; int current_ma; bool fault; } pc_bal_in_t;   /* current: + = discharge; n_dc 0 = no temperatures = no balancing */
uint8_t pc_bal_pick(const pc_bal_in_t *in, uint8_t prev);   /* bit i = cell i+1; prev = last mask, for the hysteresis. Never two adjacent bits, never more than 2 */
#endif
