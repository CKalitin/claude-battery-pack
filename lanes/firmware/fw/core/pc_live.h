/* GET /api/live body (web/api.md): built from the core's state and its last inputs. Portable, host-tested (sim/test_live.c). */
#ifndef PC_LIVE_H
#define PC_LIVE_H
#include <stddef.h>
#include "pack_core.h"
#include "pc_soc.h"
typedef struct { int32_t ma, node, amps; } pc_rly_off_t;   /* charger relay switched off with the contactor closed (bench check 35 c): charge current before, ms to the node released, ms to 2 A or less; -1 = not within 1 s */
typedef struct { uint8_t outs; const pc_rly_off_t *rly_off; long rly_off_ago_s; /* may be NULL; -1 = before this start */ bool st_latched; st_code_t st_fault; const char *st_first; bool st_pass; const pc_soc_t *soc; bool air_cal; int air_off_dc; unsigned cal_mask; bool cal_rejected; uint8_t bal_mask; const struct pc_res_s *res; const void *ledger; const struct pc_lock_s *lock; long idle_left_s; bool idle_warn; int ntc_spread_dc; st_code_t last_fault; bool ctl, can_close, can_unlock, can_step, can_again, can_open, can_clear; const char *ctl_why; } pc_live_extra_t;   /* ctl: website control is on (spec/web-control.md); ctl_why: why nothing can be done now, or NULL; last_fault: core/pc_last, or E_NONE */   /* ntc_spread_dc: B2 cell-NTC spread at boot, 0.1 K (> 10 K warns) */   /* idle_left_s: auto-off countdown, -1 = none (0 in a zeroed struct means none too) */   /* ledger: a pc_ledger_blob_t, may be NULL */   /* res may be NULL */   /* bal_mask: bit i = cell i+1 balancing, as the BQ reports it */   /* air_*: cal ntc_off (TH1301 to box air), display only */   /* soc may be NULL */   /* outs = last pc_apply outputs; self-test summary */
#define PC_WELD_SUSPECT_MS (15UL * 60 * 1000)   /* ⚠️ > 1.9 x the 470 s bus decay with no bleed (pcb); bench 16a sets it */
#define PC_WELD_SUSPECT_MV 1000     /* one-sided: LOAD+ >= B+ - 1 V (two different BQ measurements; their combined error is unverified ⚠️). Healthy decay is ~2 V by 15 min */
const char *pc_weld_suspect(const pc_t *p, const pc_in_t *in);   /* display-only warning (spec §4 guard 6 gap), or NULL */
bool pc_weld_wait(const pc_t *p, const pc_in_t *in);             /* LOAD+ is up and the check above has not run yet: auto-off waits (pc_idle hold). Ends by itself at PC_WELD_SUSPECT_MS. The control loop calls it in every pass: it also keeps the last LOAD+ reading for the warning, which a lost reading must not withdraw */
bool pc_output_live(const pc_t *p, const pc_in_t *in, const pc_live_extra_t *x);   /* commanded closed, or evidence that the output is live although commanded open (E_WELD, E_X2 of either latch, the warning above). false is not proof of a dead output: the bus stays charged for minutes after an open */
size_t pc_live_json(const pc_t *p, const pc_in_t *in, const pc_live_extra_t *x, char *o, size_t n);   /* returns the length snprintf would need; o is always terminated */
#endif
