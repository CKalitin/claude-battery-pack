#include "pc_days.h"
#include <string.h>
#define REC ((uint32_t)sizeof(pc_day_t))
#define MAGIC 0x50434431u                                                  /* changes with the layout */
#define UNIT (3600000000LL * 1000 / PC_DAYS_WH)                            /* 20 mWh in µW·ms */
static uint16_t crc_of(const pc_day_t *r) {
    const uint8_t *p = (const uint8_t *)r; uint16_t c = 0xFFFFu ^ 1u;       /* format 1 */
    for (size_t k = 0; k < offsetof(pc_day_t, crc); k++) { c ^= (uint16_t)(p[k] << 8); for (int b = 0; b < 8; b++) c = (uint16_t)(c << 1 ^ (c & 0x8000u ? 0x1021 : 0)); }
    return c;
}
static bool after(const pc_day_t *a, const pc_day_t *b) { const int16_t d = (int16_t)(a->boot - b->boot); return d > 0 || (d == 0 && a->up_s > b->up_s); }   /* boot numbers may wrap */
static uint32_t q_check(const pc_days_q_t *q) { return ~(q->magic ^ q->head * 0x9E3779B1u ^ q->n * 0x85EBCA77u); }
static void q_set(pc_days_q_t *q, uint32_t head, uint32_t n) { q->magic = MAGIC; q->head = head; q->n = n; q->check = q_check(q); }
static pc_day_t *q_at(pc_days_q_t *q, uint32_t k) { return &q->r[(q->head + k) % PC_DAYS_QUEUE]; }

/* flash log: a ring of sectors, each filled in order. A record that fails its CRC (half written, worn) is skipped. */
static const uint8_t *at(const pc_days_t *d, uint32_t sec, uint32_t pos) { return d->log + sec * PC_DAYS_SECTOR + pos * REC; }
static bool blank(const uint8_t *p, uint32_t n) { while (n--) if (*p++ != 0xFF) return false; return true; }
static bool rd(const pc_days_t *d, uint32_t sec, uint32_t pos, pc_day_t *r) { memcpy(r, at(d, sec, pos), REC); return r->up_s != UINT32_MAX && r->crc == crc_of(r); }   /* an erased place needs no checksum: 2,600 of them took 60 ms with the lock held */
static void log_find(pc_days_t *d, pc_day_t *last, bool *any) {
    pc_day_t r; *any = false; d->sec = d->nsec - 1; d->pos = PC_DAYS_PER_SEC;   /* empty log: the first job moves on to sector 0 */
    for (uint32_t s = 0; s < d->nsec; s++) for (uint32_t k = PC_DAYS_PER_SEC; k-- > 0;) if (rd(d, s, k, &r)) { if (!*any || after(&r, last)) { *last = r; *any = true; d->sec = s; } break; }
    if (*any) while (d->pos > 0 && blank(at(d, d->sec, d->pos - 1), REC)) d->pos--;   /* behind the last touched place, readable or not */
}
void pc_days_init(pc_days_t *d, pc_days_q_t *q, const uint8_t *log, uint32_t bytes) {
    memset(d, 0, sizeof *d); d->q = q; d->log = log; d->nsec = log ? bytes / PC_DAYS_SECTOR : 0;
    pc_day_t last = {0}; bool any = false; if (d->nsec) log_find(d, &last, &any);
    const bool kept = q->magic == MAGIC && q->check == q_check(q) && q->n <= PC_DAYS_QUEUE && q->head < PC_DAYS_QUEUE;
    const uint32_t n = kept ? q->n : 0, h = kept ? q->head : 0; q_set(q, h, 0);
    for (uint32_t k = 0; k < n; k++) {                                      /* waiting records that survived the reset: valid, and newer than the log (one may have been written just before) */
        const pc_day_t r = q->r[(h + k) % PC_DAYS_QUEUE]; if (r.crc != crc_of(&r) || (any && !after(&r, &last))) continue;
        q->r[(h + q->n) % PC_DAYS_QUEUE] = r; q_set(q, h, q->n + 1); last = r; any = true;
    }
    d->boot = (uint16_t)(any ? last.boot + 1 : 1);
}
bool pc_days_op(pc_days_t *d, pc_days_op_t *op) {
    if (!d->nsec || d->stopped || !d->q->n) return false;
    if (d->pos >= PC_DAYS_PER_SEC) { d->sec = (d->sec + 1) % d->nsec; d->pos = 0; }
    const uint32_t off = d->sec * PC_DAYS_SECTOR;
    if (!d->pos && !blank(d->log + off, PC_DAYS_SECTOR)) { *op = (pc_days_op_t){.erase = true, .off = off, .len = PC_DAYS_SECTOR}; return true; }
    *op = (pc_days_op_t){.off = off + d->pos * REC, .src = q_at(d->q, 0), .len = REC}; return true;   /* one record: after a bad write the next one still comes later in the log, so the reader never meets them out of order */
}
void pc_days_done(pc_days_t *d, const pc_days_op_t *op, bool ok) {
    ok = ok && (op->erase ? blank(d->log + op->off, op->len) : !memcmp(d->log + op->off, op->src, op->len));
    if (!op->erase) { d->pos++; if (ok) q_set(d->q, (d->q->head + 1) % PC_DAYS_QUEUE, d->q->n - 1); }   /* not read back right: written again further on */
    else if (!ok) d->pos = PC_DAYS_PER_SEC;                                /* a sector that won't erase is passed over */
    if (ok) d->fails = 0; else if (++d->fails >= 4) d->stopped = true;      /* the flash doesn't work: write nothing until the next boot */
}

static uint16_t u16(int64_t v) { return (uint16_t)(v < 0 ? 0 : v > 65534 ? 65534 : v); }   /* never the "none" value */
static int16_t da(int ma) { const int64_t v = pc_rdiv(ma, 100); return (int16_t)(v > 32767 ? 32767 : v < -32767 ? -32767 : v); }
static pc_day_t make(const pc_days_t *d) {
    pc_day_t r = {.up_s = d->up0, .unix_s = pc_days_unix(d, d->up0), .boot = d->boot, .cov_s = u16(pc_rdiv(d->cov, 1000)), .out = u16(d->out / UNIT), .in = u16(d->in / UNIT),
                  .peak_w = u16(d->peak_w), .peak_at_s = u16(d->peak_up - d->up0), .soc10 = d->acc.ns ? u16(pc_rdiv(d->acc.soc, d->acc.ns)) : PC_DAYS_U16_NONE, .tmax_dc = (int16_t)d->tmax,
                  .lo_da = PC_HIST_NONE, .hi_da = PC_HIST_NONE, .v_lo = PC_DAYS_U16_NONE, .v_hi = PC_DAYS_U16_NONE, .sw = u16(d->acc.sw)};
    pc_lv_t l; if (pc_acc_levels(&d->acc, &l)) { r.lo_da = da(l.lo); r.hi_da = da(l.hi); r.share = (uint16_t)l.share; }
    if (l.c_lo[0] >= 0) r.v_lo = u16(l.c_lo[0] + l.c_lo[1] + l.c_lo[2] + l.c_lo[3]);
    if (l.c_hi[0] >= 0) r.v_hi = u16(l.c_hi[0] + l.c_hi[1] + l.c_hi[2] + l.c_hi[3]);
    int64_t t = 0; for (int k = 0; k < PC_DAYS_BINS; k++) t += d->bin[k];
    if (t) for (int k = 1; k < PC_DAYS_BINS; k++) r.bin[k - 1] = (uint8_t)(d->bin[k] * 255 / t);
    r.crc = crc_of(&r); return r;
}
void pc_days_seal(pc_days_t *d) {
    if (!d->open) return;
    const pc_day_t r = make(d); pc_days_q_t *q = d->q;
    if (q->n == PC_DAYS_QUEUE) q_set(q, (q->head + 1) % PC_DAYS_QUEUE, q->n - 1);   /* full: the oldest goes */
    *q_at(q, q->n) = r; q_set(q, q->head, q->n + 1);
    d->open = false; d->out -= d->out / UNIT * UNIT; d->in -= d->in / UNIT * UNIT;   /* what is left under 20 mWh counts in the next record */
}
void pc_days_add(pc_days_t *d, const pc_sample_t *s) {
    const uint32_t slot = s->up_s / PC_DAYS_SLOT_S;
    if (d->open && s->up_s < d->up_last) return;
    if (d->open && slot != d->slot) pc_days_seal(d);
    if (!d->open) {
        if (!s->i_ok && !s->c_ok) { d->have = false; return; }              /* nothing measured: no record */
        d->open = true; d->slot = slot; d->up0 = d->peak_up = s->up_s; d->peak_w = 0; d->tmax = PC_HIST_NONE; memset(&d->acc, 0, sizeof d->acc); memset(d->bin, 0, sizeof d->bin); d->pk_n = 0; d->cov = 0;
    }
    d->up_last = s->up_s; pc_acc_add(&d->acc, s);
    for (int k = 0; k < 5; k++) if (s->cell_dc[k] > d->tmax) d->tmax = s->cell_dc[k];
    if (!s->i_ok || !s->c_ok) { d->have = false; return; }
    const int64_t uw = (int64_t)s->ma * (s->cell_mv[0] + s->cell_mv[1] + s->cell_mv[2] + s->cell_mv[3]); const uint32_t dt = s->ms - d->t_ms;
    if (d->have && dt <= PC_DAYS_GAP_MS) {
        d->cov += dt;                                                       /* covered = what the energy was measured for, nothing else */
        if (uw >= 0) { d->out += uw * dt; const int64_t b = uw / (PC_DAYS_BIN_W * 1000000LL); d->bin[b < PC_DAYS_BINS ? b : PC_DAYS_BINS - 1] += uw * dt; } else d->in += -uw * dt;
    } else d->pk_n = 0;
    d->have = true; d->t_ms = s->ms;
    if (d->pk_n && (uint32_t)(s->ms - d->pk_t) >= PC_DAYS_PEAK_MS) { const int w = (int)pc_rdiv(d->pk_sum / d->pk_n, 1000000); if (w > d->peak_w) { d->peak_w = w; d->peak_up = d->pk_up; } d->pk_n = 0; }
    if (!d->pk_n) { d->pk_sum = 0; d->pk_t = s->ms; d->pk_up = s->up_s; }
    d->pk_sum += uw; d->pk_n++;
}

bool pc_days_clock(pc_days_t *d, uint32_t up_s, uint32_t unix_s) {
    if (unix_s < PC_UNIX_MIN || unix_s > PC_UNIX_MAX || up_s > unix_s) return false;
    d->unix0 = unix_s - up_s; return true;
}
uint32_t pc_days_unix(const pc_days_t *d, uint32_t up_s) { return d->unix0 ? d->unix0 + up_s : 0; }

/* Reading: log, then queue, then the record being filled. Between two steps the main task may write or erase; a record that moves from the queue to the log
   is found there, and `last` keeps any from coming twice. If the writer moves into the oldest sector while it is read, the rest of that sector is gone: go on with the next. */
typedef struct { uint32_t sec, pos, i; bool init, any; pc_day_t last; } cur_t;
static bool next(const pc_days_t *d, cur_t *c, pc_day_t *r, const pc_io_t *io) {
    bool ok = false; io->lock(io->ctx);
    if (d->nsec) {
        if (!c->init) { c->init = true; c->sec = (d->sec + 1) % d->nsec; c->pos = 0; if (d->nsec == 1) c->sec = 0; }
        while (!ok && (c->i + 1 < d->nsec || c->sec != d->sec || c->pos < d->pos)) {   /* i: sectors done */
            if (c->pos >= PC_DAYS_PER_SEC || (c->i + 1 < d->nsec && c->sec == d->sec)) { c->sec = (c->sec + 1) % d->nsec; c->pos = 0; c->i++; continue; }
            ok = rd(d, c->sec, c->pos++, r) && (!c->any || after(r, &c->last));
        }
    }
    for (uint32_t k = 0; !ok && k < d->q->n; k++) { *r = *q_at(d->q, k); ok = !c->any || after(r, &c->last); }
    if (!ok && d->open) { *r = make(d); ok = !c->any || after(r, &c->last); }
    io->unlock(io->ctx); if (ok) { c->last = *r; c->any = true; }
    return ok;
}
/* One boot's records: its clock is the last one any of them carries (a clock learned late dates the whole boot). */
typedef struct { bool any; uint16_t boot; int64_t unix0, first, end; } run_t;
static run_t run_of(const pc_days_t *d, cur_t *c, pc_day_t *r, bool *more, const pc_io_t *io) {   /* r: its first record in, the next boot's first out */
    run_t u = {.any = true, .boot = r->boot, .first = r->up_s};
    do { u.end = (int64_t)r->up_s + r->cov_s; if (r->unix_s) u.unix0 = (int64_t)r->unix_s - r->up_s; } while ((*more = next(d, c, r, io)) && r->boot == u.boot);
    return u;
}
void pc_days_bin(const pc_days_t *d, uint32_t up_now, uint32_t days, const pc_io_t *io) {
    uint8_t h[PC_HDR]; io->lock(io->ctx); const uint32_t now = pc_days_unix(d, up_now), ram_only = d->stopped || !d->nsec; io->unlock(io->ctx);
    pc_hdr(h, "PCD1", PC_DAYS_SLOT_S, ram_only, up_now, now, (uint16_t)REC, d->boot); if (!io->emit(io->ctx, (const char *)h, PC_HDR)) return;
    cur_t c = {0}, a = {0}; pc_day_t r, ra; run_t u = {0}, nd = {0}; bool more = next(d, &c, &r, io), amore = false, dated = false;
    for (; more; more = next(d, &c, &r, io)) {
        if (!u.any || r.boot != u.boot) {
            cur_t t = c; pc_day_t rt = r; bool tm; u = run_of(d, &t, &rt, &tm, io);
            if (!a.any || (nd.any && nd.boot == u.boot) || !after(&a.last, &r)) { a = t; ra = rt; amore = tm; nd.any = false; while (amore && !nd.any) { nd = run_of(d, &a, &ra, &amore, io); if (!nd.unix0) nd.any = false; } }   /* the next boot with a clock */
            dated = u.unix0 && !(nd.any && u.unix0 + u.end > nd.unix0 + nd.first + 60);   /* it can't end after a later boot began: one of the two clocks was wrong, the later one is believed */
        }
        r.unix_s = dated ? (uint32_t)(u.unix0 + r.up_s) : 0; r.crc = crc_of(&r);
        if (now && r.unix_s && (int64_t)r.unix_s + (int64_t)days * 86400 < now) continue;
        if (!io->emit(io->ctx, (const char *)&r, REC)) return;
    }
}
