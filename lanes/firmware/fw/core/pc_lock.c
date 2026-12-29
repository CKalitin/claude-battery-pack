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
static void book(pc_lock_t *l, uint32_t on) {                         /* l->b.v says what happened. In RAM at once; log and flash follow with the outputs off */
    const int by = l->b.v[3] & 0xFF; const bool quiet = on != PC_LOCK_ON && (by == PC_LOCK_BY_ORDER || by == PC_LOCK_BY_POWER);   /* nothing went wrong: not counted, no log entry */
    l->b.v[3] = (l->b.v[3] & ~(PC_LOCK_TOCHECK | PC_LOCK_OK)) | (on == PC_LOCK_CHECK ? PC_LOCK_TOCHECK : on == PC_LOCK_NO ? PC_LOCK_OK : 0);
    if (l->b.on != PC_LOCK_ON) l->b.on = on;                         /* only a measurement takes a lock away */
    if (on == PC_LOCK_ON) l->b.count++; else if (on == PC_LOCK_NO && !quiet) l->b.healthy++;
    if (!quiet) { l->ev = true; if (l->b.v[0] > l->b.max_ma) l->b.max_ma = l->b.v[0]; }   /* unknown is the lowest number there is */
    l->dirty = true; l->tried = false;
}
static void event(pc_lock_t *l, int32_t ma, int32_t age, int32_t load, int32_t by) { l->b.v[0] = ma; l->b.v[1] = age; l->b.v[2] = load; l->b.v[3] = by; book(l, PC_LOCK_CHECK); }
void pc_lock_restart(pc_lock_t *l, const pc_lock_rtc_t *r, bool lost) {
    const bool crash = r->magic == MAGIC && r->chk == (MAGIC ^ (uint32_t)r->ma ^ 0xA5A5A5A5u);
    if (l->b.on == PC_LOCK_NO && (crash || lost)) event(l, crash ? r->ma : PC_LOCK_UNKNOWN, -1, -1, crash ? PC_LOCK_BY_RESTART : PC_LOCK_BY_POWER);   /* age and LOAD+ not known */
}
void pc_lock_step(pc_lock_t *l, const pc_lock_in_t *in, pc_lock_rtc_t *r) {
    const uint32_t now = in->now_ms; if (in->rly_on) l->t_rly = now;
    const bool cur = in->shunt_ok && -in->ma > PC_EXT_MA, late = (in->driven && now - l->t_rly >= PC_RLY_SETTLE_MS) || (cur && now - l->t_rly >= PC_LOCK_ENDED_MS);   /* late: the relay should have been open by now. The current gets longer: the module's own delay isn't known, and an old reading must not lock a healthy contactor */
    if (l->wait) {
        const bool end = now - l->t_open >= PC_GATE_WAIT_MS, over = end && in->sample_ok && in->load_mv > in->bplus_mv + PC_LOAD_OVER_MV;
        if (over) l->b.v[2] = in->load_mv;
        if (l->late || late || (over && l->first)) { if (in->driven) l->b.v[3] |= PC_LOCK_AFTER; book(l, PC_LOCK_ON); l->wait = false; }   /* over: the relay opened first, so only welded contacts lift LOAD+. Both together: the charger may have lifted it in the last ms, that alone proves nothing */
        else if (end) l->wait = false;                               /* still to be checked */
    } else if (l->b.on == PC_LOCK_CHECK && !in->was_on && !in->on) {   /* are the relay's contacts open? The shunt can't tell: the GV14 is open too */
        const int d = in->load_mv - in->ac_mv; const bool both = in->sample_ok && in->ac_mv >= 0, apart = both && (d >= PC_LOCK_APART_MV || -d >= PC_LOCK_APART_MV);
        const int see = apart && !in->driven && in->shunt_ok && !cur ? 1 : in->pre && in->sample_ok && in->load_mv >= in->bplus_mv - PC_PRE_DONE_GAP_MV && (in->driven || (both && !apart)) ? 2 : 0;
        if (see != l->see || now - l->t_look > PC_LOCK_GAP_MS) { l->see = see; l->t_see = now; l->lo = l->hi = in->ac_mv; }
        l->t_look = now; if (in->ac_mv < l->lo) l->lo = in->ac_mv; if (in->ac_mv > l->hi) l->hi = in->ac_mv;
        if (see == 1 && in->load_mv < l->hi + PC_LOCK_APART_MV && in->load_mv > l->lo - PC_LOCK_APART_MV) l->see = 0;   /* AC_SENSE has been where LOAD+ is: it may be one node that moved */
        else if (see && now - l->t_see >= PC_LOCK_SEE_MS) { if (see == 2) l->b.v[2] = in->load_mv; if (in->driven) l->b.v[3] |= PC_LOCK_AFTER; book(l, see == 1 ? PC_LOCK_NO : PC_LOCK_ON); l->see = 0; }
    }
    if (l->have && now - l->t_ma >= PC_LOCK_BACK_MS) l->have = l->fed = false;
    if (in->shunt_ok && (cur || !l->fed)) { l->have = true; l->fed = cur; l->ma = -in->ma; l->t_ma = now; }   /* a charge current stays noted for 1 s: the contacts can have opened by themselves before a fault is seen */
    if (in->was_on) {                                                /* these readings are from before this pass's outputs: the GV14 was still closed */
        if (in->rly_on || in->driven || cur) { l->chg = true; l->t_chg = now; } else if (in->shunt_ok && now - l->t_chg >= PC_LOCK_ENDED_MS) l->chg = false;
        if (!in->on && l->chg) { l->wait = true; l->t_open = now; l->late = late; l->first = !in->driven && now - l->t_rly >= PC_RLY_RELEASE_MS; event(l, l->have ? l->ma : PC_LOCK_UNKNOWN, l->have ? (int32_t)(now - l->t_ma) : -1, in->sample_ok ? in->load_mv : -1, in->by | (in->driven ? PC_LOCK_BEFORE : 0)); }
    }
    if (in->was_on && l->chg) { r->ma = l->have ? l->ma : PC_LOCK_UNKNOWN; r->chk = MAGIC ^ (uint32_t)r->ma ^ 0xA5A5A5A5u; r->magic = MAGIC; } else if (in->on || !l->dirty) r->magic = 0;   /* a reset finds it until the record is in flash */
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
    return c == PC_LOCK_BY_ORDER ? "switched off (button, website or idle time)" : c == PC_LOCK_BY_UV ? "a cell under 2.90 V" : c == PC_LOCK_BY_OC ? "discharge current over the limit" : c == PC_LOCK_BY_RESTART ? "the controller restarted while the charger was on: it may have happened" : c == PC_LOCK_BY_POWER ? "the power was lost while the pack was in use: it may have happened" : st_code_name((st_code_t)c);
}
