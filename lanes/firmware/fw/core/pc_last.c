#include "pc_last.h"
_Static_assert(E_COUNT <= 32, "one bit per fault code");
void pc_last_load(pc_last_t *n, st_log_t *l) {
    static log_entry_t e[LOG_N]; uint32_t done = n->done; n->code = E_NONE;   /* newest first: an entry counts unless something newer covers its code */
    for (int i = st_log_list(l, e) - 1; i >= 0; i--) {
        const st_code_t c = (st_code_t)e[i].code;
        if (c == E_GV_CHG || c == E_STEP) continue;                          /* the first has its own note and its own way out (core/pc_lock), the second is no fault */
        if (c == E_NONE) { done |= (uint32_t)e[i].v[0]; continue; }
        if (e[i].code >= E_COUNT || (done & PC_LAST_BIT(c))) continue;
        if (pc_last_fuse(c)) { n->code = c; return; }                        /* the newest of these, else the newest of the others */
        if (n->code == E_NONE) n->code = c;
    }
}
static st_code_t fresh(const pc_last_t *n, st_code_t c) { return n->seen & PC_LAST_BIT(c) ? E_NONE : c; }
st_code_t pc_last_st(const pc_last_t *n, const st_report_t *r, st_code_t mon) {
    const st_code_t c = r->latched ? fresh(n, r->fault) : E_NONE;
    return c != E_NONE ? c : fresh(n, mon);
}
st_code_t pc_last_core(const pc_last_t *n, const st_report_t *r, bool fault, st_code_t c) { return !fault || (c == E_BOOT && r->latched) ? E_NONE : fresh(n, c); }
st_code_t pc_last_show(const st_report_t *r, bool fault, st_code_t c) {
    if (fault && pc_last_fuse(c) && !(r->latched && r->fault == E_X2)) return c;
    return r->latched ? r->fault : fault ? c : E_NONE;
}
bool pc_last_bq(uint8_t was[3], const uint8_t ss[3], bool dsg, bool ok) {
    if (!dsg) { memset(was, 0, 3); return false; }
    if (!ok || !memcmp(was, ss, 3)) return false;
    memcpy(was, ss, 3); return true;
}
void pc_last_fault(pc_last_t *n, st_code_t c) {
    n->seen |= PC_LAST_BIT(c); n->done &= ~PC_LAST_BIT(c);                   /* what is waiting to be written must not cover the new one */
    n->closed = false;                                                       /* the core may stay CLOSED for some ticks: the 60 s start again */
    if (pc_last_fuse(c) || !pc_last_fuse(n->code)) n->code = c;              /* the same choice as pc_last_load */
}
void pc_last_dealt(pc_last_t *n, st_log_t *l) { n->done |= n->seen; n->seen = 0; pc_last_load(n, l); }
void pc_last_tick(pc_last_t *n, uint32_t now, bool closed) {
    if (!n->closed) n->t = now;
    n->closed = closed;
    if (n->code != E_NONE && now - n->t >= PC_LAST_OK_MS) { n->code = E_NONE; n->done = UINT32_MAX; }
}
void pc_last_write(pc_last_t *n, st_log_t *l, uint32_t time_s) {
    if (!n->done) return;
    const int32_t v[4] = {(int32_t)n->done, 0, 0, 0}; n->done = 0; st_log_add(l, time_s, E_NONE, v);
}
