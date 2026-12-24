#include "pc_hist.h"
#include <stdio.h>
#include <string.h>
int64_t pc_rdiv(int64_t a, int64_t b) { return (a >= 0 ? a + b / 2 : a - b / 2) / b; }
static int16_t c16(int64_t v) { return (int16_t)(v > 32767 ? 32767 : v < -32767 ? -32767 : v); }   /* never PC_HIST_NONE */
static int dist(int a, int b) { return a > b ? a - b : b - a; }

void pc_mark(pc_mark_t *m, pc_sample_t *s) {
    s->sw = s->settled = false;
    if (!s->i_ok) { m->have = false; return; }                              /* no reading: start again, and don't count the change */
    if (!m->have) { m->have = true; m->moving = false; m->level = s->ma; m->t_sw = s->ms; m->dir = 0; return; }
    if (dist(s->ma, m->level) <= PC_LVL_BAND_MA) { m->moving = false; m->level += (s->ma - m->level) / 64; }   /* follows a slow drift (charge taper) */
    else if (!m->moving || dist(s->ma, m->cand) > PC_LVL_BAND_MA / 2) { m->moving = true; m->cand = s->ma; m->t_cand = s->ms; }
    else if ((uint32_t)(s->ms - m->t_cand) >= PC_LVL_HOLD_MS) {
        const int d = s->ma > m->level ? 1 : -1;
        s->sw = d != m->dir || (uint32_t)(s->ms - m->t_sw) >= PC_LVL_RAMP_MS;
        m->dir = d; m->level = s->ma; m->t_sw = s->ms; m->moving = false;
    }
    s->settled = !m->moving && (uint32_t)(s->ms - m->t_sw) >= PC_LVL_CELL_MS;
}

static int mean(const pc_clu_t *k) { return (int)pc_rdiv(k->i, k->n); }
static void fold(pc_clu_t *a, const pc_clu_t *b) { a->n += b->n; a->nc += b->nc; a->i += b->i; for (int g = 0; g < 4; g++) a->c[g] += b->c[g]; }
void pc_acc_add(pc_acc_t *a, const pc_sample_t *s) {
    if (s->soc10 >= 0) { a->soc += s->soc10; a->ns++; }
    for (int k = 0; k < 5; k++) if (s->cell_dc[k] != PC_HIST_NONE) { a->t[k] += s->cell_dc[k]; a->nt[k]++; }
    if (s->c_ok) { for (int g = 0; g < 4; g++) a->ca[g] += s->cell_mv[g]; a->na++; }
    if (!s->i_ok) return;
    if (!a->nk || s->ma < a->min) a->min = s->ma;
    if (!a->nk || s->ma > a->max) a->max = s->ma;
    if (s->sw) a->sw++;
    pc_clu_t one = {.n = 1, .i = s->ma}; int b = -1, bd = PC_LVL_BAND_MA / 2 + 1;   /* clusters are kept in rising order of current */
    if (s->c_ok && s->settled) { one.nc = 1; for (int g = 0; g < 4; g++) one.c[g] = s->cell_mv[g]; }
    for (int k = 0; k < a->nk; k++) { const int d = dist(s->ma, mean(&a->k[k])); if (d < bd) { bd = d; b = k; } }
    if (b >= 0) { fold(&a->k[b], &one); return; }
    if (a->nk == PC_CLU) {                                                  /* full: the two nearest become one, sums kept */
        int m = 0; for (int k = 1; k < PC_CLU - 1; k++) if (mean(&a->k[k + 1]) - mean(&a->k[k]) < mean(&a->k[m + 1]) - mean(&a->k[m])) m = k;
        fold(&a->k[m], &a->k[m + 1]); memmove(&a->k[m + 1], &a->k[m + 2], sizeof a->k[0] * (size_t)(PC_CLU - m - 2)); a->nk--;
    }
    int p = a->nk; while (p > 0 && mean(&a->k[p - 1]) > s->ma) { a->k[p] = a->k[p - 1]; p--; }
    a->k[p] = one; a->nk++;
}
/* The split into a low and a high level that explains most of the variation (largest n1 n2 (mean1 - mean2)²). Exact for two levels; with more, each side is a mean of its levels and MIN / MAX tell. */
bool pc_acc_levels(const pc_acc_t *a, pc_lv_t *l) {
    for (int g = 0; g < 4; g++) l->c_lo[g] = l->c_hi[g] = a->na ? (int)pc_rdiv(a->ca[g], a->na) : -1;
    l->lo = l->hi = l->share = 0; if (!a->nk) return false;
    pc_clu_t all = {0}, L = {0}, H = {0}; double best = -1;
    for (int k = 0; k < a->nk; k++) fold(&all, &a->k[k]);
    for (int s = 1; s < a->nk; s++) {
        pc_clu_t x = {0}, y = {0}; for (int k = 0; k < a->nk; k++) fold(k < s ? &x : &y, &a->k[k]);
        const double d = (double)y.i / y.n - (double)x.i / x.n, q = (double)x.n * y.n * d * d; if (q > best) { best = q; L = x; H = y; }
    }
    if (best < 0 || mean(&H) - mean(&L) < PC_LVL_BAND_MA) {                 /* one level */
        l->lo = l->hi = mean(&all); if (all.nc) for (int g = 0; g < 4; g++) l->c_lo[g] = l->c_hi[g] = (int)pc_rdiv(all.c[g], all.nc);
        return true;
    }
    l->lo = mean(&L); l->hi = mean(&H); l->share = (int)pc_rdiv((int64_t)H.n * 10000, all.n);
    if (L.nc || H.nc) for (int g = 0; g < 4; g++) { l->c_lo[g] = L.nc ? (int)pc_rdiv(L.c[g], L.nc) : -1; l->c_hi[g] = H.nc ? (int)pc_rdiv(H.c[g], H.nc) : -1; }   /* neither side ever settled: both keep the plain mean */
    return true;
}

static pc_row_t empty(void) { pc_row_t w; for (int k = 0; k < PH_N; k++) w.v[k] = PC_HIST_NONE; return w; }
static pc_row_t finish(const pc_acc_t *a) {
    pc_row_t w = empty(); pc_lv_t l;
    if (pc_acc_levels(a, &l)) {
        w.v[PH_MIN] = c16(pc_rdiv(a->min, 100)); w.v[PH_MAX] = c16(pc_rdiv(a->max, 100)); w.v[PH_LO] = c16(pc_rdiv(l.lo, 100)); w.v[PH_HI] = c16(pc_rdiv(l.hi, 100));
        w.v[PH_SHARE] = (int16_t)l.share; w.v[PH_SW] = c16(a->sw);
    }
    for (int g = 0; g < 4; g++) { if (l.c_lo[g] >= 0) w.v[PH_CL + g] = c16(l.c_lo[g]); if (l.c_hi[g] >= 0) w.v[PH_CH + g] = c16(l.c_hi[g]); }
    if (a->ns) w.v[PH_SOC] = c16(pc_rdiv(a->soc, a->ns));
    for (int k = 0; k < 5; k++) if (a->nt[k]) w.v[PH_T + k] = c16(pc_rdiv(a->t[k], a->nt[k]));
    return w;
}
static void ring_init(pc_ring_t *r, int16_t *b, uint32_t cap, uint32_t cols, uint32_t period) { memset(r, 0, sizeof *r); r->buf = b; r->cap = cap; r->cols = cols; r->period_s = period; }
void pc_hist_init(pc_hist_t *h) { ring_init(&h->sec, h->sec_buf, 600, PH_NE, 1); ring_init(&h->min, h->min_buf, 1440, PH_N, 60); memset(&h->mark, 0, sizeof h->mark); }
static void store(pc_ring_t *r, uint32_t slot, pc_row_t w) { memcpy(r->buf + slot % r->cap * r->cols, w.v, r->cols * sizeof w.v[0]); }
pc_row_t pc_hist_row(const pc_ring_t *r, uint32_t slot) {
    pc_row_t w = empty(); if (r->any && slot <= r->newest && r->newest - slot < r->cap) memcpy(w.v, r->buf + slot % r->cap * r->cols, r->cols * sizeof w.v[0]);
    return w;
}
static void ring_add(pc_ring_t *r, const pc_sample_t *s) {
    const uint32_t slot = s->up_s / r->period_s;
    if (r->open && slot != r->slot) {
        const uint32_t skip = r->any ? r->slot - r->newest - 1 : r->cap;    /* time without data becomes empty rows: old ones must not show through */
        for (uint32_t k = 1; k <= skip && k <= r->cap; k++) store(r, r->slot + r->cap - k % r->cap, empty());
        store(r, r->slot, finish(&r->acc)); r->newest = r->slot; r->any = true; r->open = false;
    }
    if (!r->open) { memset(&r->acc, 0, sizeof r->acc); r->slot = slot; r->open = true; }
    pc_acc_add(&r->acc, s);
}
void pc_hist_add(pc_hist_t *h, pc_sample_t *s) {
    pc_mark(&h->mark, s);
    if (h->sec.open && s->up_s < h->sec.slot) return;                       /* time since boot never runs back; if it does, wait */
    ring_add(&h->min, s); ring_add(&h->sec, s);
}
static pc_row_t get(const pc_ring_t *r, uint32_t slot, const pc_io_t *io) { io->lock(io->ctx); const pc_row_t w = pc_hist_row(r, slot); io->unlock(io->ctx); return w; }
static void le(uint8_t *b, uint32_t v, int n) { for (int k = 0; k < n; k++) b[k] = (uint8_t)(v >> (8 * k)); }
void pc_hdr(uint8_t b[PC_HDR], const char *magic, uint32_t period_s, uint32_t up0, uint32_t up_now, uint32_t unix_now, uint16_t row, uint16_t boot) {
    memcpy(b, magic, 4); le(b + 4, period_s, 4); le(b + 8, up0, 4); le(b + 12, up_now, 4); le(b + 16, unix_now, 4); le(b + 20, row, 2); le(b + 22, boot, 2);
}
void pc_hist_bin(const pc_hist_t *h, uint32_t up_now, uint32_t unix_now, uint32_t span_s, uint16_t boot, const pc_io_t *io) {
    const pc_ring_t *r = span_s <= 600 ? &h->sec : &h->min; uint8_t b[2 * PH_N]; const uint16_t bytes = (uint16_t)(2 * r->cols);
    io->lock(io->ctx); const bool late = r->open && r->slot + 1 == up_now / r->period_s; io->unlock(io->ctx);   /* that period is over, but no sample has come yet to finish its row */
    const uint32_t end = up_now / r->period_s - late, want = span_s / r->period_s, m = want < r->cap ? want : r->cap, n = end < m ? end : m;
    pc_hdr(b, "PCH1", r->period_s, (end - n) * r->period_s, up_now, unix_now, bytes, boot); if (!io->emit(io->ctx, (const char *)b, PC_HDR)) return;
    for (uint32_t s = end - n; s < end; s++) { const pc_row_t w = get(r, s, io); for (uint32_t c = 0; c < r->cols; c++) le(b + 2 * c, (uint16_t)w.v[c], 2); if (!io->emit(io->ctx, (const char *)b, bytes)) return; }
}

/* old JSON: one point from m rows; false when nothing was measured */
static bool point(const pc_ring_t *r, uint32_t slot, uint32_t m, const pc_io_t *io, int o[5]) {   /* v 0.01 V, i 0.1 A, lowest and highest pair mV, hottest cell 0.1 °C */
    int64_t s[5] = {0}; int n[5] = {0};
    for (uint32_t k = 0; k < m; k++) {
        const pc_row_t w = get(r, slot + k, io); const int16_t *v = w.v; const int sh = v[PH_SHARE] == PC_HIST_NONE ? 0 : v[PH_SHARE];
        int64_t sum = 0, lo = INT64_MAX, hi = 0; bool cells = true;
        for (int g = 0; g < 4; g++) {
            int a = v[PH_CL + g], b = v[PH_CH + g]; if (a == PC_HIST_NONE) a = b; if (b == PC_HIST_NONE) b = a;
            if (a == PC_HIST_NONE) { cells = false; break; }
            const int64_t x = (int64_t)a * (10000 - sh) + (int64_t)b * sh; sum += x; if (x < lo) lo = x; if (x > hi) hi = x;   /* 0.0001 mV */
        }
        int t = PC_HIST_NONE; for (int c = 0; c < 5; c++) if (v[PH_T + c] > t) t = v[PH_T + c];
        if (cells) { s[0] += sum; s[2] += lo; s[3] += hi; n[0]++; n[2]++; n[3]++; }
        if (v[PH_LO] != PC_HIST_NONE) { s[1] += (int64_t)v[PH_LO] * (10000 - sh) + (int64_t)v[PH_HI] * sh; n[1]++; }
        if (t != PC_HIST_NONE) { s[4] += t; n[4]++; }
    }
    static const int unit[5] = {100000, 10000, 10000, 10000, 1};
    for (int c = 0; c < 5; c++) o[c] = n[c] ? c16(pc_rdiv(s[c], (int64_t)n[c] * unit[c])) : PC_HIST_NONE;
    return n[0] && n[1];
}
void pc_hist_json(const pc_hist_t *h, uint32_t up_now, uint32_t span_s, const pc_io_t *io) {
    const bool fine = span_s <= 600; const pc_ring_t *r = fine ? &h->sec : &h->min; const uint32_t p = fine ? 10 : 60, m = p / r->period_s, end = up_now / p, want = span_s / p < 1440 ? span_s / p : 1440, n = end < want ? end : want, s0 = end - n;
    static const char *const col[] = {"v", "i", "cell_min_mv", "cell_max_mv", "temp_max"}; static const int div[] = {100, 10, 1, 1, 10};
    uint8_t has[180] = {0}; char b[64]; int o[5];                           /* which points exist is fixed first: a row overwritten meanwhile becomes null, so the columns stay the same length */
    int len = snprintf(b, sizeof b, "{\"period_s\":%lu,\"t\":[", (unsigned long)p); if (!io->emit(io->ctx, b, (size_t)len)) return;
    for (int c = -1; c < 5; c++) {
        bool first = true;
        if (c >= 0) { len = snprintf(b, sizeof b, "],\"%s\":[", col[c]); if (!io->emit(io->ctx, b, (size_t)len)) return; }
        for (uint32_t k = 0; k < n; k++) {
            if (c < 0) { if (point(r, (s0 + k) * m, m, io, o)) has[k / 8] |= (uint8_t)(1u << k % 8); }
            if (!(has[k / 8] >> k % 8 & 1)) continue;
            const char *sep = first ? "" : ","; first = false;
            if (c < 0) len = snprintf(b, sizeof b, "%s%lu", sep, (unsigned long)((s0 + k) * p));
            else {
                if (c == 4 && fine) point(&h->min, (s0 + k) / 6, 1, io, o); else point(r, (s0 + k) * m, m, io, o);   /* temperature lives in the minute ring; null in the unfinished minute */
                const int v = o[c], a = v < 0 ? -v : v;
                if (v == PC_HIST_NONE) len = snprintf(b, sizeof b, "%snull", sep);
                else if (div[c] == 1) len = snprintf(b, sizeof b, "%s%d", sep, v);
                else len = snprintf(b, sizeof b, "%s%s%d.%0*d", sep, v < 0 ? "-" : "", a / div[c], div[c] == 100 ? 2 : 1, a % div[c]);
            }
            if (!io->emit(io->ctx, b, (size_t)len)) return;
        }
    }
    io->emit(io->ctx, "]}", 2);
}
