#include "pc_lock.h"
#include <string.h>
#define MAGIC 0x47563134u
uint32_t pc_crc32(const void *v, size_t n) { const uint8_t *p = v; uint32_t c = 0xFFFFFFFFu; while (n--) { c ^= *p++; for (int k = 0; k < 8; k++) c = (c >> 1) ^ (0xEDB88320u & (0u - (c & 1u))); } return ~c; }
const pc_lock_blob_t *pc_lock_seal(pc_lock_blob_t *b) { b->version = PC_LOCK_VERSION; b->crc = pc_crc32(b, offsetof(pc_lock_blob_t, crc)); return b; }
void pc_lock_init(pc_lock_t *l, const void *raw, size_t len, bool never) {
    memset(l, 0, sizeof *l);
    if (never) return;
    if (raw && len == sizeof l->b) { memcpy(&l->b, raw, sizeof l->b); if (l->b.version == PC_LOCK_VERSION && l->b.crc == pc_crc32(&l->b, offsetof(pc_lock_blob_t, crc))) return; }
    memset(&l->b, 0, sizeof l->b); l->b.on = 1; l->bad = true;
}
static void book(pc_lock_t *l, const int32_t v[4]) {                 /* lock in RAM at once; log and flash follow with the outputs off */
    memcpy(l->b.v, v, sizeof l->b.v); l->b.on = 1; l->b.count++; if (v[0] > l->b.max_ma) l->b.max_ma = v[0];   /* unknown is the lowest number there is */
    l->ev = l->dirty = true; l->tried = false;
}
void pc_lock_restart(pc_lock_t *l, pc_lock_rtc_t *r) {
    if (r->magic == MAGIC && r->chk == (MAGIC ^ (uint32_t)r->ma ^ 0xA5A5A5A5u)) { const int32_t v[4] = {r->ma, -1, -1, PC_LOCK_BY_RESTART}; book(l, v); }   /* age and LOAD+ not known */
    r->magic = 0;
}
void pc_lock_step(pc_lock_t *l, const pc_lock_in_t *in, pc_lock_rtc_t *r) {
    const uint32_t now = in->now_ms;
    if (l->wait == 1 || (l->wait == 2 && now - l->t_open >= PC_GATE_WAIT_MS)) {
        if (l->wait == 1 || (in->sample_ok && in->load_mv > in->bplus_mv + PC_LOAD_OVER_MV)) { if (in->driven) l->v[3] |= PC_LOCK_AFTER; if (l->wait == 2 && in->sample_ok) l->v[2] = in->load_mv; book(l, l->v); }
        l->wait = 0;
    }
    const uint32_t since = now - l->t_drv; const bool lately = l->drv && since < PC_RLY_SETTLE_MS;   /* the node was still driven just before: a healthy relay is opening, and a shunt reading can be from before that */
    if (in->shunt_ok) { l->have = true; l->ma = -in->ma; l->t_ma = now; }
    if (l->have && now - l->t_ma >= PC_LOCK_BACK_MS) l->have = false;
    if (in->driven) { l->drv = true; l->t_drv = now; } else if (since >= PC_LOCK_BACK_MS) l->drv = false;
    const bool chg = l->have && l->ma > PC_EXT_MA, feeding = in->driven || (chg && !lately);
    if (in->on && (in->driven || chg)) { r->ma = l->have ? l->ma : PC_LOCK_UNKNOWN; r->chk = MAGIC ^ (uint32_t)r->ma ^ 0xA5A5A5A5u; r->magic = MAGIC; } else r->magic = 0;
    if (in->was_on && !in->on) {
        const bool back = !feeding && in->by != E_NONE && in->by != E_TEMP && in->by < PC_LOCK_BY_UV && l->fed && now - l->t_fed < PC_LOCK_BACK_MS;
        l->v[0] = l->have ? l->ma : PC_LOCK_UNKNOWN; l->v[1] = l->have ? (int32_t)(now - l->t_ma) : -1; l->v[2] = in->sample_ok ? in->load_mv : -1; l->v[3] = in->by | (in->driven ? PC_LOCK_BEFORE : 0);
        if (back) { l->v[0] = l->fed_ma; l->v[1] = (int32_t)(now - l->t_fed); l->v[3] |= PC_LOCK_BEFORE; }
        l->wait = feeding || back ? 1 : chg ? 2 : 0; l->t_open = now;
    }
    if (in->was_on && in->on && (in->driven || (feeding && in->shunt_ok))) { l->fed = true; l->t_fed = now; l->fed_ma = l->have ? l->ma : PC_LOCK_UNKNOWN; } else if (now - l->t_fed >= PC_LOCK_BACK_MS) l->fed = false;
}
bool pc_lock_due(const pc_lock_t *l, uint32_t now) { return l->dirty && (!l->tried || now - l->t_try >= PC_LOCK_RETRY_MS); }
void pc_lock_saved(pc_lock_t *l, bool ok, uint32_t now) { l->dirty = !ok; l->tried = true; l->t_try = now; }
uint32_t pc_lock_uohm(uint32_t uv, uint32_t ma) { return ma ? (uint32_t)(((uint64_t)uv * 1000 + ma - 1) / ma) : 0; }
pc_ohm_t pc_lock_judge(uint32_t uv, uint32_t ma) {
    if (ma < PC_LOCK_MIN_MA || ma > PC_LOCK_MAX_MA) return PC_OHM_AMPS;
    const uint64_t n = (uint64_t)uv * 1000;                          /* compared exactly, nothing rounded in anyone's favour */
    return n < (uint64_t)PC_LOCK_MIN_UOHM * ma ? PC_OHM_METER : n > (uint64_t)PC_LOCK_MAX_UOHM * ma ? PC_OHM_HIGH : PC_OHM_OK;
}
bool pc_lock_clear(pc_lock_t *l, uint32_t uv, uint32_t ma, bool (*save)(const pc_lock_blob_t *b), const char **why) {
    if (!l->b.on || l->wait || pc_lock_judge(uv, ma) != PC_OHM_OK) { *why = "nothing changed: the contactor is not locked, or the values are not possible"; return false; }
    pc_lock_blob_t n = l->b; n.on = 0; n.v[0] = (int32_t)uv; n.v[1] = (int32_t)ma; n.v[2] = (int32_t)pc_lock_uohm(uv, ma); n.v[3] = PC_LOCK_MEASURED;
    if (!save(pc_lock_seal(&n))) { *why = "the pack could not store this, so the contactor stays locked"; return false; }
    l->b = n; l->bad = l->dirty = false; l->ev = true; *why = "contactor unlocked, values stored. A charger relay fault stays until it is cleared"; return true;
}
const char *pc_lock_by(int32_t v3) {
    const int c = v3 & 0xFF;
    return c == PC_LOCK_BY_ORDER ? "switched off (button, website or idle time)" : c == PC_LOCK_BY_UV ? "a cell under 2.90 V" : c == PC_LOCK_BY_OC ? "discharge current over the limit" : c == PC_LOCK_BY_RESTART ? "the controller restarted while the charger was on: it may have happened" : st_code_name((st_code_t)c);
}
