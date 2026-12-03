#include "pc_hist.h"
#include <stdio.h>
#include <string.h>
static void ring_init(pc_ring_t *r, pc_hist_pt_t *b, int cap, uint32_t period) { memset(r, 0, sizeof *r); r->buf = b; r->cap = cap; r->period_s = period; }
static int16_t clamp16(long v) { return (int16_t)(v > 32767 ? 32767 : v < -32767 ? -32767 : v); }
static void ring_flush(pc_ring_t *r) {
    if (!r->cnt) return;
    pc_hist_pt_t p = {r->t0, clamp16(r->sv / r->cnt), clamp16(r->si / r->cnt), clamp16(r->scmin / r->cnt), clamp16(r->scmax / r->cnt), r->cnt_t ? clamp16(r->stmax / r->cnt_t) : PC_HIST_NONE};
    r->buf[r->head] = p; r->head = (r->head + 1) % r->cap; if (r->n < r->cap) r->n++;
    r->sv = r->si = r->scmin = r->scmax = r->stmax = 0; r->cnt = r->cnt_t = 0;
}
static void ring_add(pc_ring_t *r, uint32_t now, long v, long i, long cmin, long cmax, int tmax) {
    const uint32_t slot = now / r->period_s * r->period_s;
    if (r->cnt && slot != r->t0) ring_flush(r);
    if (!r->cnt) r->t0 = slot;
    r->sv += v; r->si += i; r->scmin += cmin; r->scmax += cmax; r->cnt++;
    if (tmax != PC_HIST_NONE) { r->stmax += tmax; r->cnt_t++; }
}
void pc_hist_init(pc_hist_t *h) { ring_init(&h->fine, h->fine_buf, 60, 10); ring_init(&h->coarse, h->coarse_buf, 1440, 60); }
void pc_hist_add(pc_hist_t *h, uint32_t now_s, int stack_mv, int current_ma, int cmin_mv, int cmax_mv, int tmax_dc) {
    const long v = stack_mv / 10, i = current_ma / 100;
    ring_add(&h->fine, now_s, v, i, cmin_mv, cmax_mv, tmax_dc); ring_add(&h->coarse, now_s, v, i, cmin_mv, cmax_mv, tmax_dc);
}
static void num(char *b, size_t n, int16_t v, int scale_div) {       /* fixed point: v / scale_div with the right decimals, or null */
    if (v == PC_HIST_NONE) { snprintf(b, n, "null"); return; }
    const int a = v < 0 ? -v : v;
    if (scale_div == 1) snprintf(b, n, "%d", v);
    else if (scale_div == 10) snprintf(b, n, "%s%d.%d", v < 0 ? "-" : "", a / 10, a % 10);
    else snprintf(b, n, "%s%d.%02d", v < 0 ? "-" : "", a / 100, a % 100);
}
void pc_hist_json(const pc_hist_t *h, uint32_t now_s, uint32_t span_s, pc_emit_t emit, void *ctx) {
    const pc_ring_t *r = span_s <= 600 ? &h->fine : &h->coarse;
    char b[48]; int first = (r->head - r->n + r->cap) % r->cap, k0 = 0;
    for (int k = 0; k < r->n; k++) { const pc_hist_pt_t *p = &r->buf[(first + k) % r->cap]; if (now_s >= span_s && p->t_s < now_s - span_s) k0 = k + 1; }
    int len = snprintf(b, sizeof b, "{\"period_s\":%lu,\"t\":[", (unsigned long)r->period_s); emit(ctx, b, (size_t)len);
    static const char *const col[] = {"v", "i", "cell_min_mv", "cell_max_mv", "temp_max"};
    for (int c = -1; c < 5; c++) {
        if (c >= 0) { len = snprintf(b, sizeof b, "],\"%s\":[", col[c]); emit(ctx, b, (size_t)len); }
        for (int k = k0; k < r->n; k++) {
            const pc_hist_pt_t *p = &r->buf[(first + k) % r->cap];
            char v[24];
            if (c < 0) snprintf(v, sizeof v, "%lu", (unsigned long)p->t_s);
            else num(v, sizeof v, c == 0 ? p->v_cv : c == 1 ? p->i_da : c == 2 ? p->cmin_mv : c == 3 ? p->cmax_mv : p->tmax_dc, c == 0 ? 100 : c == 1 || c == 4 ? 10 : 1);
            len = snprintf(b, sizeof b, "%s%s", k > k0 ? "," : "", v); emit(ctx, b, (size_t)len);
        }
    }
    emit(ctx, "]}", 2);
}
