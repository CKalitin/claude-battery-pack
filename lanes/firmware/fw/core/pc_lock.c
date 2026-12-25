#include "pc_lock.h"
#include <string.h>
#define MAGIC 0x47563134u
uint32_t pc_crc32(const void *v, size_t n) { const uint8_t *p = v; uint32_t c = 0xFFFFFFFFu; while (n--) { c ^= *p++; for (int k = 0; k < 8; k++) c = (c >> 1) ^ (0xEDB88320u & (0u - (c & 1u))); } return ~c; }
const pc_lock_blob_t *pc_lock_seal(pc_lock_blob_t *b) { b->version = PC_LOCK_VERSION; b->crc = pc_crc32(b, offsetof(pc_lock_blob_t, crc)); return b; }
void pc_lock_init(pc_lock_t *l, const void *raw, size_t len, bool never) {
    memset(l, 0, sizeof *l);
    if (never) return;
    if (raw && len == sizeof l->b) { memcpy(&l->b, raw, sizeof l->b); if (l->b.version == PC_LOCK_VERSION && l->b.crc == pc_crc32(&l->b, offsetof(pc_lock_blob_t, crc))) return; }
    memset(&l->b, 0, sizeof l->b); l->b.on = PC_LOCK_ON; l->bad = true;
}
static void book(pc_lock_t *l, const int32_t v[4], uint32_t on) {    /* in RAM at once; log and flash follow with the outputs off */
    memcpy(l->b.v, v, sizeof l->b.v); l->b.v[3] = (v[3] & ~PC_LOCK_TOCHECK) | (on == PC_LOCK_CHECK ? PC_LOCK_TOCHECK : on == PC_LOCK_NO ? PC_LOCK_OK : 0);
    if (l->b.on != PC_LOCK_ON) l->b.on = on;                         /* only a measurement takes a lock away */
    if (on == PC_LOCK_ON) l->b.count++; else if (on == PC_LOCK_NO) l->b.healthy++;
    if (v[0] > l->b.max_ma) l->b.max_ma = v[0];   /* unknown is the lowest number there is */
    l->ev = l->dirty = true; l->tried = false;
}
void pc_lock_restart(pc_lock_t *l, pc_lock_rtc_t *r) {
    if (r->magic == MAGIC && r->chk == (MAGIC ^ (uint32_t)r->ma ^ 0xA5A5A5A5u)) { const int32_t v[4] = {r->ma, -1, -1, PC_LOCK_BY_RESTART}; book(l, v, PC_LOCK_CHECK); }   /* age and LOAD+ not known */
    r->magic = 0;
}
void pc_lock_step(pc_lock_t *l, const pc_lock_in_t *in, pc_lock_rtc_t *r) {
    const uint32_t now = in->now_ms;
    if (in->rly_on) l->t_rly = now;
    if (l->wait == 3 || (l->wait == 1 && now - l->t_rly >= PC_RLY_SETTLE_MS)) {
        if (l->wait == 3 || in->driven || (in->shunt_ok && -in->ma > PC_EXT_MA)) { if (in->driven) l->v[3] |= PC_LOCK_AFTER; book(l, l->v, PC_LOCK_ON); l->wait = 0; }
        else { if (!in->shunt_ok || !in->sample_ok) l->v[3] |= PC_LOCK_TOCHECK; l->wait = 4; }
    } else if ((l->wait == 2 || l->wait == 4) && now - l->t_open >= PC_GATE_WAIT_MS) {
        const bool over = in->sample_ok && in->load_mv > in->bplus_mv + PC_LOAD_OVER_MV; if (over) l->v[2] = in->load_mv;
        /* 2: the relay opened first, so only welded contacts lift LOAD+. 4: both opened together, and the charger may have lifted it in the last ms: that alone proves nothing */
        if (l->wait == 4) book(l, l->v, over || !in->sample_ok || (l->v[3] & PC_LOCK_TOCHECK) ? PC_LOCK_CHECK : PC_LOCK_NO); else if (over) book(l, l->v, PC_LOCK_ON);
        l->wait = 0;
    }
    const uint32_t since = now - l->t_drv; const bool lately = l->drv && since < PC_RLY_SETTLE_MS;   /* the node was still driven just before: a healthy relay is opening, and a shunt reading can be from before that */
    if (in->shunt_ok) { l->have = true; l->ma = -in->ma; l->t_ma = now; }
    if (l->have && now - l->t_ma >= PC_LOCK_BACK_MS) l->have = false;
    if (in->driven) { l->drv = true; l->t_drv = now; } else if (since >= PC_LOCK_BACK_MS) l->drv = false;
    if (l->b.on == PC_LOCK_CHECK && !l->wait && !in->was_on && !in->on) {   /* are the relay's contacts open? The shunt can't tell: the GV14 is open too */
        const int d = in->load_mv - in->ac_mv; const bool open = !in->driven && in->shunt_ok && -in->ma <= PC_EXT_MA && in->sample_ok && in->ac_mv >= 0 && (d >= PC_LOCK_APART_MV || -d >= PC_LOCK_APART_MV);
        const int see = open ? 1 : in->pre && in->sample_ok && in->load_mv >= in->bplus_mv - PC_PRE_DONE_GAP_MV ? 2 : 0;
        if (see != l->see) { l->see = see; l->t_see = now; }
        else if (see && now - l->t_see >= PC_LOCK_SEE_MS) { memcpy(l->v, l->b.v, sizeof l->v); if (see == 2) l->v[2] = in->load_mv; if (in->driven) l->v[3] |= PC_LOCK_AFTER; book(l, l->v, see == 1 ? PC_LOCK_NO : PC_LOCK_ON); l->see = 0; }
    }
    const bool chg = l->have && l->ma > PC_EXT_MA, feeding = in->driven || (chg && !lately);
    if (in->on && (in->driven || chg)) { r->ma = l->have ? l->ma : PC_LOCK_UNKNOWN; r->chk = MAGIC ^ (uint32_t)r->ma ^ 0xA5A5A5A5u; r->magic = MAGIC; } else r->magic = 0;
    if (in->was_on && !in->on) {
        const bool back = !feeding && in->by != E_NONE && in->by != E_TEMP && in->by < PC_LOCK_BY_UV && l->fed && now - l->t_fed < PC_LOCK_BACK_MS;
        l->v[0] = l->have ? l->ma : PC_LOCK_UNKNOWN; l->v[1] = l->have ? (int32_t)(now - l->t_ma) : -1; l->v[2] = in->sample_ok ? in->load_mv : -1; l->v[3] = in->by | (in->driven ? PC_LOCK_BEFORE : 0);
        if (back) { l->v[0] = l->fed_ma; l->v[1] = (int32_t)(now - l->t_fed); l->v[3] |= PC_LOCK_BEFORE; }
        l->wait = feeding && !in->driven ? 3 : feeding || back ? 1 : chg ? 2 : 0; l->t_open = now;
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
bool pc_lock_measure(const pc_lock_t *l) { return l->b.on == PC_LOCK_ON || (l->b.on == PC_LOCK_NO && l->b.healthy >= PC_LOCK_MANY); }
bool pc_lock_clear(pc_lock_t *l, uint32_t uv, uint32_t ma, bool (*save)(const pc_lock_blob_t *b), const char **why) {
    if (!pc_lock_measure(l) || l->wait || pc_lock_judge(uv, ma) != PC_OHM_OK) { *why = "nothing changed: no measurement is due, or the values are not possible"; return false; }
    pc_lock_blob_t n = l->b; n.on = PC_LOCK_NO; n.healthy = 0; n.v[0] = (int32_t)uv; n.v[1] = (int32_t)ma; n.v[2] = (int32_t)pc_lock_uohm(uv, ma); n.v[3] = PC_LOCK_MEASURED;
    if (!save(pc_lock_seal(&n))) { *why = "the pack could not store this, so nothing changed: a locked contactor stays locked"; return false; }
    l->b = n; l->bad = l->dirty = false; l->ev = true; *why = "values stored, the contactor is not locked. A charger relay fault stays until it is cleared"; return true;
}
const char *pc_lock_by(int32_t v3) {
    const int c = v3 & 0xFF;
    return c == PC_LOCK_BY_ORDER ? "switched off (button, website or idle time)" : c == PC_LOCK_BY_UV ? "a cell under 2.90 V" : c == PC_LOCK_BY_OC ? "discharge current over the limit" : c == PC_LOCK_BY_RESTART ? "the controller restarted while the charger was on: it may have happened" : st_code_name((st_code_t)c);
}
