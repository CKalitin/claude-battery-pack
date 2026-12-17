/* Per-group resistance from load steps (plan phase 5; spec/group-resistance.md): finds a group whose resistance stands out,
 * e.g. one cell of a 2P pair open (its group's resistance about doubles and the other cell carries double current).
 * A warning only, never a trip. Pure C, host-tested (sim/test_res.c). */
#ifndef PC_RES_H
#define PC_RES_H
#include <stdbool.h>
#include <stdint.h>
#define PC_RES_STEP_MA     30000   /* a current step of at least 30 A between two samples ≤ 1.1 s apart */
#define PC_RES_GAP_MS      1100
#define PC_RES_MAX_UOHM    5000    /* an estimate outside 0-5 mΩ is noise or a bad sample: the whole event is dropped */
#define PC_RES_MIN_EVENTS  8       /* no verdict before 8 events */
#define PC_RES_ODD_PCT     160     /* a group 1.6x the median of the four ... ⚠️ */
#define PC_RES_ODD_UOHM    150     /* ... and at least 0.15 mΩ above it ⚠️ (one LF105: about 0.3 mΩ AC, cells.md) */
typedef struct pc_res_s { bool have; uint32_t t; int ma, mv[4]; int32_t r_uohm[4]; uint32_t events; } pc_res_t;
void pc_res_init(pc_res_t *r);
void pc_res_step(pc_res_t *r, uint32_t now_ms, bool ok, int current_ma, const int cell_mv[4]);   /* current: + = discharge; ok = BQ sample and shunt both valid */
int pc_res_odd(const pc_res_t *r);   /* index of the group that stands out, or -1 */
#endif
