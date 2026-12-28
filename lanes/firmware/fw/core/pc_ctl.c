#include "pc_ctl.h"
#include <stdio.h>
#include <string.h>
bool ctl_close_allowed(const st_hal_t *h, st_report_t *r) { st_hal_t nb = *h; nb.button_held = NULL; return st_close_allowed(&nb, r); }

static void view(ctl_t *c, const ctl_in_t *in) {
    int mn = 0; if (in->sample_ok) { mn = in->cell_mv[0]; for (int i = 1; i < 4; i++) if (in->cell_mv[i] < mn) mn = in->cell_mv[i]; }
    wc_view_t n; memset(&n, 0, sizeof n);
    n.cls = wc_class(c->core->state); n.core_fault = c->core->state == PC_FAULT ? c->core->fault : E_NONE; n.st_latched = c->r->latched; n.st_fault = c->r->latched ? c->r->fault : E_NONE;
    n.ota_busy = in->ota_busy; n.ota_unverified = in->ota_unverified; n.off_pending = in->off_pending; n.job = in->job; n.jobs = in->jobs; n.locked = in->locked; n.measure = in->measure; n.step_a = in->step_a; n.again = in->again; n.soc_pct = in->soc_pct; n.t_min_dc = in->t_min_dc; n.btn_down = in->btn_down;
    n.close_ok = ctl_close_allowed(c->h, c->r); n.min_cell_mv = mn;
    wc_update(&c->view, n, in->ev != BTN_NONE);
}
static uint32_t faults(const ctl_t *c) { return (c->core && c->core->state == PC_FAULT ? 1u + c->core->fault : 0u) << 16 | (c->r->latched ? 1u + c->r->fault : 0u); }   /* both latches, 0 = none */
/* One rule (spec/web-control.md rule 6): a press counts only if, for CTL_REST_MS before it, the pack was not active, the debounced button was up, and no contact touched during that rest.
 * A self-test counts as activity. busy_t is the one timer, restarted by any of these; once the rest is over, a bounce at the start of a press doesn't restart it. What the press may do is settled when it goes down */
void ctl_button(ctl_t *c, const ctl_in_t *in) {
    const bool act = c->core && c->core->state != PC_READY && c->core->state != PC_FAULT;   /* before the core runs: an open in this same tick counts as active */
    const bool stop = act || in->jobs != c->jobs; c->jobs = in->jobs;   /* a self-test or a precharge retry holds this task up: nobody watched the button, so it counts as activity */
    if (in->now_ms - c->busy_t >= CTL_REST_MS) c->busy = false;
    if (stop || in->held || (c->busy && in->btn_down)) { c->busy = true; c->busy_t = in->now_ms; }
    if (stop || (in->btn_down && c->up)) { c->may = !c->busy; c->flt = c->may ? faults(c) : 0; }
    c->up = !in->btn_down;
    if (in->ev != BTN_NONE) c->lng = in->ev == BTN_LONG ? c->flt : 0;
}
static void result(ctl_t *c, bool ok, const char *why) { c->res.set = true; c->res.ok = ok; c->res.why = why; }
ctl_out_t ctl_tick(ctl_t *c, const ctl_in_t *in, const ctl_io_t *io) {
    wc_cmd_t w = WC_NONE; bool ota = false, open = false;
    view(c, in);                                                     /* first: a request is judged against this tick's state, not the last one's */
    ctl_button(c, in);
    const bool got = io->lock(io->ctx, false);
    if (got) {
        if (c->res.set) { wc_done(c->wc, c->res.ok, c->res.why); c->res.set = false; }
        open = c->wc->phase == WC_PENDING && c->wc->cmd == WC_OPEN;   /* confirmed, not yet acted on: nothing closes in this tick (review 3 m2) */
        w = wc_step(c->wc, &c->view, in->now_ms); if (w != WC_NONE) { c->a = c->wc->a; c->b = c->wc->b; }
    }
    if (in->ev != BTN_NONE || in->now_ms - c->kept_t >= WC_PEND_MS) c->kept = false;   /* any newer event drops a waiting close */
    const bool again = c->kept && !in->btn_down;                     /* only ever a close, never while the button is down again */
    const bool no = open || (in->ev == BTN_SHORT && !c->may);
    const wc_req_t q = wc_requests(w, again ? BTN_SHORT : in->ev, in->held, in->idle_off, c->core->state, in->off_pending, in->ota_unverified, in->ota_busy);
    bool go = q.close && !no && ctl_close_allowed(c->h, c->r);
    if (in->ev != BTN_NONE) c->kept_t = in->now_ms;
    if (in->ev != BTN_NONE || again) c->kept = go && !got;           /* no close without the mark, and the tick never waits for the lock */
    if (go) { ota = got && !io->close_begin(io->ctx); go = got && !ota; }   /* marked under the lock, before anything is driven (review 2 m3) */
    if (got) io->unlock(io->ctx);
    io->core(io->ctx, go, q.off, w != WC_NONE);
    ctl_out_t o = {.web = w, .off = q.off, .src = w == WC_CLOSE || w == WC_OPEN ? "web" : in->idle_off ? "auto-off" : "button"};
    o.closing = go && c->core->state != PC_READY && c->core->state != PC_FAULT;
    if (w == WC_CLOSE) result(c, o.closing, o.closing ? "closing: precharge started" : ota ? wc_ref_name(WC_R_OTA) : c->core->why);   /* core->why: the guard's own reason */
    if (w == WC_OPEN) result(c, q.off, q.off ? "opening" : wc_ref_name(WC_R_NOT_CLOSED));
    if (w >= WC_CLEAR) { c->todo = w; c->clr_t = in->now_ms; c->clr_epoch = c->view.epoch; }
    return o;
}

/* runtime-safety.md §7, for both latches. Everything that can refuse comes before the first thing that changes */
static bool clear(ctl_t *c, uint8_t inputs, st_cmd_t k, const ctl_io_t *io, const char **why) {
    const bool core = c->core && c->core->state == PC_FAULT, st = c->r->latched;
    if ((core && c->core->fault == E_X2) || (st && c->r->fault == E_X2)) { *why = wc_ref_name(WC_R_X2); return false; }
    if (c->core && !core && c->core->state != PC_READY) { *why = wc_ref_name(WC_R_ACTIVE); return false; }
    const st_req_t q = st_selftest_allowed(inputs, k); if (q != ST_REQ_OK) { *why = st_req_name(q); return false; }   /* outputs commanded off and read back off: the self-test must be able to run next */
    if ((core && c->core->fault == E_BQ) || (st && c->r->fault == E_BQ)) {
        st_sample_t s; memset(&s, 0, sizeof s); const bool ok = c->h->sample(c->h->ctx, &s);
        if (!wc_requal(ok, s.cell_mv)) { *why = wc_ref_name(WC_R_CELLS); return false; }
    }
    if (!io->claim(io->ctx)) { *why = wc_ref_name(WC_R_OTA); return false; }   /* claimed before anything is cleared: an update can't slip in and block the self-test (review 1 m2) */
    if (!st_clear_checked(c->h, c->r, true)) { io->release(io->ctx); *why = wc_ref_name(WC_R_CELLS); return false; }   /* its own fresh E_BQ sample */
    if (core) pc_clear(c->core);
    io->alarm_clear(io->ctx);
    *why = "fault cleared, self-test running"; return true;
}
bool ctl_clears(ctl_t *c, const ctl_in_t *in, uint8_t inputs, st_cmd_t k, const ctl_io_t *io) {
    bool done = false; const char *why = "";
    const uint32_t l = c->lng; c->lng = 0;
    if (l && l == faults(c)) { done = clear(c, inputs, k, io, &why); io->say(io->ctx, "button", done, why); }
    if (c->todo != WC_NONE) {                                                    /* everything is checked again here; a button event in this pass wins */
        const wc_cmd_t q = c->todo; c->todo = WC_NONE; view(c, in);
        wc_ref_t w = wc_still(&c->view, c->clr_epoch, q, c->clr_t, in->now_ms); if (w == WC_OK) w = wc_numbers(&c->view, q, c->a, c->b);
        why = wc_ref_name(w);
        const bool ok = !done && w == WC_OK && (q == WC_CLEAR ? clear(c, inputs, k, io, &why) : io->act(io->ctx, q, c->a, c->b, &why));
        io->lock(io->ctx, true); wc_done(c->wc, ok, why); io->unlock(io->ctx);   /* answered only now, with the job claimed */
        io->say(io->ctx, "web", ok, why); done |= ok && q == WC_CLEAR;
    }
    return done;
}

bool ctl_retry(const st_hal_t *h, st_report_t *r, const ctl_io_t *io) {
    if (!st_retry_needed(r) || !io->claim(io->ctx)) return false;
    const bool ran = st_retry_precharge(h, r); io->release(io->ctx); return ran;   /* it checks the need again itself */
}

bool ctl_field(const char *b, const char *key, char *o, size_t n) {
    const size_t kl = strlen(key);
    for (const char *p = b; p; p = strchr(p, '&') ? strchr(p, '&') + 1 : NULL)
        if (!strncmp(p, key, kl) && p[kl] == '=') { p += kl + 1; const size_t l = strcspn(p, "&"); if (!l || l >= n) return false; memcpy(o, p, l); o[l] = 0; return true; }
    return false;
}
static int answer(char *o, size_t n, int st, const char *key, const char *text) { snprintf(o, n, "{\"ok\":%s,\"%s\":\"%s\"}", st < 300 ? "true" : "false", key, text); return st; }   /* text: our own constants, no quotes in them */
int ctl_http(const ctl_http_t *q, bool confirm, size_t len, char *o, size_t n) {
    char body[CTL_BODY_MAX + 1], cmd[8], arg[WC_SEEN_LEN], code[WC_CODE_LEN + 1] = ""; const char *why = "";
    if (!q->on) return answer(o, n, 403, "refused", "website control is off: this build has no website password");
    if (!q->authed || !q->authed(q->ctx)) return answer(o, n, 401, "refused", "password missing, wrong or locked out (5 wrong: 60 s)");
    if (len > CTL_BODY_MAX) return answer(o, n, 400, "refused", wc_ref_name(WC_R_BAD));
    for (size_t got = 0; got < len;) { const int r = q->recv(q->ctx, body + got, len - got); if (r <= 0) return 0; got += (size_t)r; }
    body[len] = 0;
    if (!ctl_field(body, "cmd", cmd, sizeof cmd) || !ctl_field(body, confirm ? "code" : "seen", arg, sizeof arg)) return answer(o, n, 400, "refused", wc_ref_name(WC_R_BAD));
    if (confirm) { const int r = q->confirm(cmd, arg, &why); return r == 0 ? answer(o, n, 200, "note", why) : r == 2 ? answer(o, n, 202, "note", why) : answer(o, n, 409, "refused", why); }
    uint32_t a = 0, b = 0;
    if (!strcmp(cmd, "step")) { char y[12]; if (!ctl_field(body, "a", y, sizeof y) || !wc_milli(y, &b)) return answer(o, n, 400, "refused", wc_ref_name(WC_R_BAD)); }
    if (!strcmp(cmd, "unlock")) { char x[12], y[12]; if (!ctl_field(body, "mv", x, sizeof x) || !ctl_field(body, "a", y, sizeof y) || !wc_milli(x, &a) || !wc_milli(y, &b)) return answer(o, n, 400, "refused", "type the millivolts and the amperes as plain numbers, such as 4.05 and 10"); }
    if (q->arm(cmd, arg, a, b, code, &why)) return answer(o, n, 409, "refused", why);
    snprintf(o, n, "{\"ok\":true,\"code\":\"%s\",\"valid_s\":%u}", code, (unsigned)(WC_ARM_MS / 1000)); return 200;
}
