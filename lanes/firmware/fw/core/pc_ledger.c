#include "pc_ledger.h"
#include <string.h>
static uint32_t crc32(const uint8_t *p, size_t n) { uint32_t c = 0xFFFFFFFFu; while (n--) { c ^= *p++; for (int k = 0; k < 8; k++) c = (c >> 1) ^ (0xEDB88320u & (0u - (c & 1u))); } return ~c; }
static uint32_t crc_of(const pc_ledger_blob_t *b) { return crc32((const uint8_t *)b, offsetof(pc_ledger_blob_t, crc)); }
void pc_ledger_init(pc_ledger_t *l, const void *raw, size_t len) {
    memset(l, 0, sizeof *l);
    if (raw && len == sizeof l->b) { memcpy(&l->b, raw, sizeof l->b); if (l->b.version == PC_LEDGER_VERSION && l->b.crc == crc_of(&l->b)) return; }
    memset(&l->b, 0, sizeof l->b); l->b.version = PC_LEDGER_VERSION;
}
void pc_ledger_step(pc_ledger_t *l, uint32_t now, bool ok, int mv, int ma) {
    if (!ok || mv <= 0) { l->have = false; return; }
    if (l->have) { const uint32_t dt = now - l->t;
        if (dt <= PC_LEDGER_GAP_MS && ma != 0) {
            const int64_t a = ma < 0 ? -(int64_t)ma : ma, p_uw = a * mv;   /* mA x mV = µW */
            const int64_t uwms = p_uw * dt, mams = a * dt;                  /* µW·ms and mA·ms, exact; converted below with the remainder kept */
            int64_t *e = ma > 0 ? &l->acc_uwh_out : &l->acc_uwh_in, *q = ma > 0 ? &l->acc_mams_out : &l->acc_mams_in;
            uint64_t *E = ma > 0 ? &l->b.out_mwh : &l->b.in_mwh, *Q = ma > 0 ? &l->b.out_mas : &l->b.in_mas;
            *e += uwms; *q += mams;
            if (*e >= 3600000000LL) { *E += (uint64_t)(*e / 3600000000LL); *e %= 3600000000LL; l->dirty = true; }   /* 1 mWh = 3.6e9 µW·ms */
            if (*q >= 1000) { *Q += (uint64_t)(*q / 1000); *q %= 1000; l->dirty = true; } } }
    l->have = true; l->t = now;
}
bool pc_ledger_due(const pc_ledger_t *l, uint32_t now) { return l->dirty && (uint32_t)(now - l->saved_t) >= PC_LEDGER_SAVE_MS; }
const pc_ledger_blob_t *pc_ledger_seal(pc_ledger_t *l, uint32_t now) { l->b.crc = crc_of(&l->b); l->dirty = false; l->saved_t = now; return &l->b; }
uint32_t pc_ledger_cycles_x100(const pc_ledger_t *l, uint32_t cap_mah) { return cap_mah ? (uint32_t)(l->b.out_mas / 36 / cap_mah) : 0; }   /* mAs / 3600 = mAh; x100 */
