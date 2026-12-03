#include "st_log.h"
#include <string.h>
static uint8_t crc(const log_entry_t *e) {                                  /* CRC-8 poly 7 over the fields, not the padding */
    uint32_t w[7] = {e->seq, e->time_s, e->code, (uint32_t)e->v[0], (uint32_t)e->v[1], (uint32_t)e->v[2], (uint32_t)e->v[3]}; uint8_t c = 0xA5;
    for (int i = 0; i < 7; i++) for (int b = 0; b < 4; b++) { c ^= (uint8_t)(w[i] >> (8 * b)); for (int k = 0; k < 8; k++) c = (uint8_t)((c & 0x80) ? (c << 1) ^ 7 : c << 1); }
    return c;
}
static bool good(const log_entry_t *e) { return e->seq != 0 && e->crc == crc(e); }
void st_log_open(st_log_t *l) {
    l->seq = 0; l->next = 0; log_entry_t e;
    for (int i = 0; i < LOG_N; i++) if (l->rd(l->ctx, i, &e) && good(&e) && e.seq > l->seq) { l->seq = e.seq; l->next = (i + 1) % LOG_N; }
    l->ready = true;
}
bool st_log_add(st_log_t *l, uint32_t time_s, uint16_t code, const int32_t v[4]) {
    if (!l->ready) return false;
    log_entry_t e; memset(&e, 0, sizeof e); e.seq = l->seq + 1; e.time_s = time_s; e.code = code; memcpy(e.v, v, sizeof e.v); e.crc = crc(&e);
    if (!l->wr(l->ctx, l->next, &e)) return false;                          /* position moves only after a good write */
    l->seq = e.seq; l->next = (l->next + 1) % LOG_N; return true;
}
int st_log_list(st_log_t *l, log_entry_t out[LOG_N]) {
    int n = 0; log_entry_t e;
    for (int i = 0; i < LOG_N; i++) if (l->rd(l->ctx, i, &e) && good(&e)) { int k = n++; while (k > 0 && out[k - 1].seq > e.seq) { out[k] = out[k - 1]; k--; } out[k] = e; }
    return n;
}
