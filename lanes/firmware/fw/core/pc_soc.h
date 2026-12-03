/* Charge-level estimate for the dashboard (plan phase 5, first step). DISPLAY ONLY: nothing in the safety core reads it
   (pc_in_t.soc_pct stays -1, the most conservative burst-limit row, until this has had its own review and bench check).
   Coulomb count from the shunt, anchored at full (the core's charge stop at full, chg_full) and at a long rest low on the
   LFP curve, where the voltage still means something. Unknown until the first anchor. Portable, host-tested (sim/test_soc.c). */
#ifndef PC_SOC_H
#define PC_SOC_H
#include <stdbool.h>
#include <stdint.h>
#define PC_SOC_CAP_MAH      210000   /* 2P x EVE LF105 105 Ah (cells.md, EVE spec F) ⚠️ nominal, not measured; phase 5 measures it */
#define PC_SOC_REST_MA      500      /* "at rest": |I| under 0.5 A ... ⚠️ no shunt offset figure yet (bench); a steady 0.3-0.5 A load also counts as rest */
#define PC_SOC_REST_MS      (30L * 60 * 1000)   /* ... for 30 min ⚠️ LFP relaxation; generic, not from EVE */
#define PC_SOC_GAP_MS       10000    /* shunt missing longer than this: the count is lost, back to unknown */
typedef struct {
    bool known; int64_t rem_uah;      /* remaining charge, µAh (0 … CAP) */
    uint32_t t_last, t_rest; bool have_t, resting;
    int64_t rem_mams;                  /* mA x ms not yet a whole µAh (soc review M1: truncating each 10 ms step lost every current under 360 mA) */
    uint32_t full_seen;
} pc_soc_t;
void pc_soc_init(pc_soc_t *s);
/* current_ma: + = discharge. full_stops: the core's pc_t.full_stops (a change is the 100 % anchor). min_cell_mv: lowest group. */
void pc_soc_step(pc_soc_t *s, uint32_t now_ms, bool shunt_ok, int current_ma, uint32_t full_stops, bool sample_ok, int min_cell_mv);
int pc_soc_pct10(const pc_soc_t *s);   /* 0-1000 (0.1 %), or -1 = unknown */
long pc_soc_runtime_s(const pc_soc_t *s, int current_ma);   /* time to empty at this discharge, or time to full at this charge; -1 = n/a */
#endif
