#include "pc_webctl.h"
#include <stdio.h>
#include <string.h>
wc_cls_t wc_class(pc_state_t s) {
    switch (s) {
    case PC_READY: return WC_S_READY;
    case PC_PRE_GATE: case PC_PRE_WAIT: case PC_PRECHARGE: case PC_CLOSING: return WC_S_CLOSING;
    case PC_CLOSED: return WC_S_CLOSED;
    case PC_INV_OFF: case PC_OPENING: return WC_S_OPENING;
    case PC_FAULT: default: return WC_S_FAULT;
    }
}
wc_cmd_t wc_cmd_parse(const char *s) {
    if (!s) return WC_NONE;
    return !strcmp(s, "close") ? WC_CLOSE : !strcmp(s, "open") ? WC_OPEN : !strcmp(s, "clear") ? WC_CLEAR : WC_NONE;
}
bool wc_code_parse(const char *s, uint64_t *code) {
    uint64_t c = 0; if (!s || strlen(s) != WC_CODE_LEN) return false;
    for (int i = 0; i < WC_CODE_LEN; i++) {
        const char h = s[i]; int d;
        if (h >= '0' && h <= '9') d = h - '0'; else if (h >= 'a' && h <= 'f') d = h - 'a' + 10; else return false;
        c = c << 4 | (uint64_t)d;
    }
    *code = c; return true;
}
void wc_code_str(uint64_t code, char out[WC_CODE_LEN + 1]) {
    for (int i = 0; i < WC_CODE_LEN; i++) out[i] = "0123456789abcdef"[code >> (60 - 4 * i) & 15];
    out[WC_CODE_LEN] = 0;
}
const char *wc_ref_name(wc_ref_t r) {
    switch (r) {
    case WC_OK: return "ok";
    case WC_R_BUSY: return "the pack is busy, try again in a few seconds";
    case WC_R_OTA: return "a firmware update is running";
    case WC_R_OFF: return "the pack is switching off";
    case WC_R_JOB: return "a self-test is running";
    case WC_R_UNVERIFIED: return "new firmware is still proving itself, try again in a minute";
    case WC_R_FAULT: return "a fault is latched, clear it first";
    case WC_R_NOT_READY: return "the contactor is not open and ready";
    case WC_R_SELFTEST: return "the self-test has not passed, or the precharge circuit is not tested yet";
    case WC_R_NOT_CLOSED: return "the contactor is not closed";
    case WC_R_NO_FAULT: return "no fault is latched";
    case WC_R_X2: return "this fault (E_X2) clears only by switching the pack's power off and on";
    case WC_R_CELLS: return "this fault clears only once every cell is at 3.00 V or more";
    case WC_R_SEEN: return "the pack is not in the state the page showed, look again";
    case WC_R_CODE: return "the confirmation was already used, too old or not known, start again";
    case WC_R_CHANGED: return "the pack's state changed or the lid button was pressed, look again";
    case WC_R_LATE: return "the pack did not get to it in time, so nothing was done";
    case WC_R_BAD: return "request not understood";
    case WC_R_HELD: return "the lid button is being pressed";
    case WC_R_ACTIVE: return "the contactor must be open first";
    case WC_R_COUNT: break;
    }
    return "?";
}
void wc_seen(const wc_view_t *v, char out[WC_SEEN_LEN]) { snprintf(out, WC_SEEN_LEN, "%s-%s", v->cls == WC_S_FAULT ? st_code_name(v->core_fault) : "none", v->st_latched ? st_code_name(v->st_fault) : "none"); }
bool wc_requal(bool ok, const int mv[4]) { for (int i = 0; i < 4; i++) if (mv[i] < WC_REQUAL_MV) return false; return ok; }
wc_ref_t wc_check(const wc_view_t *v, wc_cmd_t c) {
    if (c != WC_CLOSE && c != WC_OPEN && c != WC_CLEAR) return WC_R_BAD;
    if (v->ota_busy) return WC_R_OTA;
    if (v->off_pending) return WC_R_OFF;
    if (v->job) return WC_R_JOB;
    if (c == WC_OPEN) return v->cls == WC_S_CLOSED || v->cls == WC_S_CLOSING ? WC_OK : WC_R_NOT_CLOSED;
    const bool faulted = v->cls == WC_S_FAULT || v->st_latched;
    if (c == WC_CLOSE) return v->btn_down ? WC_R_HELD : faulted ? WC_R_FAULT : v->cls != WC_S_READY ? WC_R_NOT_READY : v->ota_unverified ? WC_R_UNVERIFIED : !v->close_ok ? WC_R_SELFTEST : WC_OK;
    if (!faulted) return WC_R_NO_FAULT;
    if (v->cls != WC_S_READY && v->cls != WC_S_FAULT) return WC_R_ACTIVE;   /* a self-test latch while the contactor is still in use */
    if (v->core_fault == E_X2 || v->st_fault == E_X2) return WC_R_X2;
    if ((v->core_fault == E_BQ || v->st_fault == E_BQ) && v->min_cell_mv < WC_REQUAL_MV) return WC_R_CELLS;
    return WC_OK;
}

void wc_update(wc_view_t *v, wc_view_t n, bool btn) {
    const bool same = v->cls == n.cls && v->core_fault == n.core_fault && v->st_fault == n.st_fault && v->st_latched == n.st_latched && v->ota_busy == n.ota_busy
                      && v->ota_unverified == n.ota_unverified && v->off_pending == n.off_pending && v->job == n.job && v->btn_down == n.btn_down && v->jobs == n.jobs;
    n.epoch = v->epoch + (same && !btn ? 0u : 1u); *v = n;
}
/* now - t; a t up to WC_SKEW_MS in the future is age 0 (review 2 m1). Older codes can't come back through this: wc_step erases them at 12 s */
static uint32_t age(uint32_t now, uint32_t t) { return (uint32_t)(t - now) <= WC_SKEW_MS ? 0u : now - t; }
static void finish(wc_t *w, bool ok, const char *why) { w->phase = WC_DONE; w->ok = ok; w->why = why; }
wc_cmd_t wc_step(wc_t *w, const wc_view_t *v, uint32_t now) {
    w->v = *v; w->v_ms = now; w->have = true;
    if (w->armed != WC_NONE && age(now, w->arm_ms) >= WC_ARM_MS) w->armed = WC_NONE;   /* so an old code can't come back when the ms counter wraps */
    if (w->phase != WC_PENDING) return WC_NONE;
    const wc_ref_t r = age(now, w->t) >= WC_PEND_MS ? WC_R_LATE : w->cmd != WC_OPEN && w->epoch != v->epoch ? WC_R_CHANGED : wc_check(v, w->cmd);
    if (r != WC_OK) { finish(w, false, wc_ref_name(r)); return WC_NONE; }
    w->phase = WC_TAKEN; w->t = now; return w->cmd;
}
wc_ref_t wc_still(const wc_view_t *v, uint32_t epoch, wc_cmd_t c, uint32_t t, uint32_t now) {
    return (uint32_t)(now - t) >= WC_ACT_MS ? WC_R_LATE : v->epoch != epoch ? WC_R_CHANGED : wc_check(v, c);
}
void wc_done(wc_t *w, bool ok, const char *why) { if (w->phase == WC_TAKEN) finish(w, ok, why); }
wc_req_t wc_requests(wc_cmd_t web, st_btn_ev_t e, bool held, bool idle_off, pc_state_t s, bool off_pending, bool unverified, bool ota) {
    const wc_cls_t k = wc_class(s); wc_req_t q;
    if (e != BTN_NONE && web != WC_OPEN) web = WC_NONE;              /* the lid button wins, but never against an open */
    q.close = (e == BTN_SHORT || web == WC_CLOSE) && s == PC_READY && !idle_off && !off_pending && !unverified && !ota;
    q.off = (held || idle_off || web == WC_OPEN) && (k == WC_S_CLOSING || k == WC_S_CLOSED);   /* a held button opens at once, whatever its length; its release adds nothing (review 3 M2). Once, not again while it opens */
    return q;
}

static wc_ref_t fresh(const wc_t *w, uint32_t now) { return !w->have || (uint32_t)(now - w->v_ms) >= WC_VIEW_MS || w->phase != WC_IDLE ? WC_R_BUSY : WC_OK; }
wc_ref_t wc_arm(wc_t *w, wc_cmd_t c, const char *seen, uint64_t rnd, uint32_t now) {
    wc_ref_t r = fresh(w, now); if (r != WC_OK) return r;
    if ((r = wc_check(&w->v, c)) != WC_OK) return r;
    char must[WC_SEEN_LEN] = "READY"; if (c == WC_CLEAR) wc_seen(&w->v, must);
    if (c != WC_OPEN && (!seen || strcmp(seen, must) != 0)) return WC_R_SEEN;
    w->armed = c; w->code = rnd; w->arm_ms = now; w->arm_epoch = w->v.epoch; return WC_OK;
}
wc_ref_t wc_confirm(wc_t *w, wc_cmd_t c, uint64_t code, uint32_t now) {
    if (c == WC_NONE) return WC_R_BAD;
    if (w->armed != c || w->code != code || (uint32_t)(now - w->arm_ms) >= WC_ARM_MS) return WC_R_CODE;   /* a wrong code leaves the armed one alone */
    w->armed = WC_NONE;                                              /* used, whatever happens next */
    wc_ref_t r = fresh(w, now); if (r != WC_OK) return r;
    if (c != WC_OPEN && w->arm_epoch != w->v.epoch) return WC_R_CHANGED;   /* opening is the safe direction: only wc_check judges it (review 2 M2) */
    if ((r = wc_check(&w->v, c)) != WC_OK) return r;
    w->phase = WC_PENDING; w->cmd = c; w->t = now; w->epoch = w->arm_epoch; return WC_OK;
}
wc_res_t wc_poll(wc_t *w, uint32_t now, const char **why) {
    const uint32_t dt = now - w->t; wc_res_t r;
    if (w->phase == WC_DONE) { *why = w->why; r = w->ok ? WC_ACCEPTED : WC_REFUSED; }
    else if (w->phase == WC_PENDING) { if (dt < WC_PEND_MS) return WC_WAIT; *why = wc_ref_name(WC_R_LATE); r = WC_REFUSED; }
    else if (w->phase == WC_TAKEN) { if (dt < WC_RES_MS) return WC_WAIT; *why = "taken, result not known: watch the state"; r = WC_UNKNOWN; }
    else { *why = wc_ref_name(WC_R_CODE); return WC_REFUSED; }
    w->phase = WC_IDLE; return r;
}
void wc_cancel(wc_t *w) { w->armed = WC_NONE; if (w->phase == WC_PENDING) finish(w, false, wc_ref_name(WC_R_CHANGED)); }
