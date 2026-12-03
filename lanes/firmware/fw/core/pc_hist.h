/* History for GET /api/history (web/api.md): means over 10 s (last 10 min) and 1 min (last 24 h). Display only, never used by a safety decision.
   Portable, host-tested (sim/test_hist.c). RAM: (60 + 1440) x 12 B = 18 kB. */
#ifndef PC_HIST_H
#define PC_HIST_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
typedef struct { uint32_t t_s; int16_t v_cv, i_da, cmin_mv, cmax_mv, tmax_dc; } pc_hist_pt_t;   /* v 0.01 V, i 0.1 A (+ = discharge), cells mV, temp 0.1 °C; INT16_MIN = no data */
typedef struct { pc_hist_pt_t *buf; int cap, n, head; uint32_t period_s, t0; long sv, si, scmin, scmax, stmax; int cnt, cnt_t; } pc_ring_t;
typedef struct { pc_hist_pt_t fine_buf[60], coarse_buf[1440]; pc_ring_t fine, coarse; } pc_hist_t;
#define PC_HIST_NONE INT16_MIN
void pc_hist_init(pc_hist_t *h);
/* one valid sample (call once a second or faster); temps/cells may be PC_HIST_NONE */
void pc_hist_add(pc_hist_t *h, uint32_t now_s, int stack_mv, int current_ma, int cmin_mv, int cmax_mv, int tmax_dc);
typedef void (*pc_emit_t)(void *ctx, const char *s, size_t n);
/* span_s <= 600: the 10 s ring, else the 1 min ring (up to 24 h). Columnar JSON, oldest first; chunks go to emit. */
void pc_hist_json(const pc_hist_t *h, uint32_t now_s, uint32_t span_s, pc_emit_t emit, void *ctx);
#endif
