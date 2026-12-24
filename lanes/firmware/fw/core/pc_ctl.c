#include "pc_ctl.h"
#include <stdio.h>
#include <string.h>
bool ctl_close_allowed(const st_hal_t *h, st_report_t *r) { st_hal_t nb = *h; nb.button_held = NULL; return st_close_allowed(&nb, r); }

static void view(ctl_t *c, const ctl_in_t *in) {
    int mn = 0; if (in->sample_ok) { mn = in->cell_mv[0]; for (int i = 1; i < 4; i++) if (in->cell_mv[i] < mn) mn = in->cell_mv[i]; }
    wc_view_t n; memset(&n, 0, sizeof n);
    n.cls = wc_class(c->core->state); n.core_fault = c->core->state == PC_FAULT ? c->core->fault : E_NONE; n.st_latched = c->r->latched; n.st_fault = c->r->latched ? c->r->fault : E_NONE;
    n.ota_busy = in->ota_busy; n.ota_unverified = in->ota_unverified; n.off_pending = in->off_pending; n.job = in->job; n.jobs = in->jobs; n.btn_down = in->btn_down;
    n.close_ok = ctl_close_allowed(c->h, c->r); n.min_cell_mv = mn;
    wc_update(&c->view, n, in->ev != BTN_NONE);
}
static void result(ctl_t *c, bool ok, const char *why) { c->res.set = true; c->res.ok = ok; c->res.why = why; }
ctl_out_t ctl_tick(ctl_t *c, const ctl_in_t *in, const ctl_io_t *io) {
    wc_cmd_t w = WC_NONE;
    view(c, in);                                                     /* first: a request is judged against this tick's state, not the last one's */
    if (io->lock(io->ctx, false)) {
        if (c->res.set) { wc_done(c->wc, c->res.ok, c->res.why); c->res.set = false; }
        w = wc_step(c->wc, &c->view, in->now_ms); io->unlock(io->ctx);
    }
    const wc_req_t q = wc_requests(w, in->ev, in->idle_off, c->core->state, in->off_pending, in->ota_unverified, in->ota_busy);
    io->core(io->ctx, q.close && ctl_close_allowed(c->h, c->r), q.off, w != WC_NONE);
    ctl_out_t o = {.web = w, .off = q.off, .src = w == WC_CLOSE || w == WC_OPEN ? "web" : in->idle_off ? "auto-off" : "button"};
    o.closing = q.close && c->core->state != PC_READY && c->core->state != PC_FAULT;
    if (w == WC_CLOSE) result(c, o.closing, o.closing ? "closing: precharge started" : c->core->why);   /* core->why: the guard's own reason */
    if (w == WC_OPEN) result(c, q.off, q.off ? "opening" : wc_ref_name(WC_R_NOT_CLOSED));
    if (w == WC_CLEAR) { c->clr = true; c->clr_t = in->now_ms; c->clr_epoch = c->view.epoch; }
    return o;
}

/* runtime-safety.md §7, for both latches. Everything that can refuse comes before the first thing that changes */
static bool clear(ctl_t *c, uint8_t inputs, st_cmd_t k, const ctl_io_t *io, const char **why) {
    const bool core = c->core && c->core->state == PC_FAULT, st = c->r->latched;
    if (!st && !core) { *why = wc_ref_name(WC_R_NO_FAULT); return false; }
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
bool ctl_clears(ctl_t *c, const ctl_in_t *in, bool long_press, uint8_t inputs, st_cmd_t k, const ctl_io_t *io) {
    bool done = false; const char *why = "";
    if (long_press) { done = clear(c, inputs, k, io, &why); io->say(io->ctx, "button", done, why); }
    if (c->clr) {                                                    /* everything is checked again here; a button event in this pass wins */
        c->clr = false; view(c, in);
        const wc_ref_t w = wc_still(&c->view, c->clr_epoch, WC_CLEAR, c->clr_t, in->now_ms); why = wc_ref_name(w);
        const bool ok = !done && w == WC_OK && clear(c, inputs, k, io, &why);
        io->lock(io->ctx, true); wc_done(c->wc, ok, why); io->unlock(io->ctx);   /* answered only now, with the job claimed */
        io->say(io->ctx, "web", ok, why); done |= ok;
    }
    return done;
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
    if (q->arm(cmd, arg, code, &why)) return answer(o, n, 409, "refused", why);
    snprintf(o, n, "{\"ok\":true,\"code\":\"%s\",\"valid_s\":%u}", code, (unsigned)(WC_ARM_MS / 1000)); return 200;
}
