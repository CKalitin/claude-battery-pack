"""Mutation check for core/pc_ctl.c: each change must make test_ctl fail. The first four are review 1's M1 edits. python3 mutate_ctl.py"""
import os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(H, "..", "core"); L = os.path.join(H, "..", "selftest")
S = open(os.path.join(C, "pc_ctl.c")).read()
V = "    view(c, in);                                                     /* first"; X = "c->a = c->wc->a; c->b = c->wc->b; }\n    }\n"
M = [("    if (!q->authed || !q->authed(q->ctx)) return", "    if (0) return"), ("nb.button_held = NULL;", ""), ("(core && c->core->fault == E_BQ) || ", ""), ("VIEW AFTER TICK", None),
     # close gate and order
     ("bool go = q.close && !no && ctl_close_allowed(c->h, c->r);", "bool go = q.close && !no;"), ("bool go = q.close && !no && ctl_close_allowed(c->h, c->r);", "bool go = q.close && !no && st_close_allowed(c->h, c->r);"), ("n.close_ok = ctl_close_allowed(c->h, c->r)", "n.close_ok = true"),
     ("n.btn_down = in->btn_down;", ""), ("n.off_pending = in->off_pending;", ""), ("n.job = in->job;", ""), ("n.jobs = in->jobs;", ""), ("n.ota_busy = in->ota_busy;", ""), ("n.ota_unverified = in->ota_unverified;", ""),
     ("n.st_latched = c->r->latched;", ""), ("n.st_fault = c->r->latched ? c->r->fault : E_NONE;", ""), ("c->core->state == PC_FAULT ? c->core->fault : E_NONE; n", "E_NONE; n"), ("if (in->sample_ok) { mn", "{ mn"), ("for (int i = 1; i < 4; i++) if (in->cell_mv[i] < mn)", "for (int i = 1; i < 3; i++) if (in->cell_mv[i] < mn)"),
     ("wc_update(&c->view, n, in->ev != BTN_NONE);", "wc_update(&c->view, n, false);"), ("const bool got = io->lock(io->ctx, false);", "const bool got = io->lock(io->ctx, true);"), ("c->res.set = false; }", "}"), ("if (c->res.set) { wc_done(c->wc, c->res.ok, c->res.why);", "if (c->res.set) {"),
     ("q.off, w != WC_NONE)", "q.off, false)"), ("q.off, w != WC_NONE)", "q.off, true)"), ("in->idle_off ? \"auto-off\" : ", ""), ("w == WC_CLOSE || w == WC_OPEN ? \"web\" : ", ""), ("if (w >= WC_CLEAR) { c->todo", "if (0) { c->todo"), ("in->idle_off, c->core->state, in->off_pending,", "in->idle_off, c->core->state, false,"), ("in->ota_unverified, in->ota_busy);", "false, in->ota_busy);"), ("in->ota_unverified, in->ota_busy);", "in->ota_unverified, false);"),
     # review 2 M1: the reviewer's six
     ("io->core(io->ctx, go, q.off,", "io->core(io->ctx, go, q.off && !in->off_pending,"), ("io->core(io->ctx, go, q.off,", "io->core(io->ctx, go, q.off && c->core->state == PC_CLOSED,"),
     ("io->core(io->ctx, go, q.off,", "io->core(io->ctx, go, q.off && got,"), ("    io->core(io->ctx, go,", "    if (got) io->core(io->ctx, go,"), ("c->todo = WC_NONE; view(c, in);", "c->todo = WC_NONE; { ctl_in_t z = *in; z.btn_down = c->view.btn_down; view(c, &z); }"),
     # review 2 m2, m3
     ("go = got && !ota; }", "}"), ("go = got && !ota; }", "go = got; }"), ("ota = got && !io->close_begin(io->ctx); go = got && !ota;", "go = got;"), ("c->kept = go && !got;", "c->kept = false;"), ("c->kept = go && !got;", "c->kept = q.close && !got;"), ("    if (in->ev != BTN_NONE) c->kept_t", "    if (in->ev != BTN_NONE || again) c->kept_t"), ("if (in->ev != BTN_NONE || in->now_ms - c->kept_t >= WC_PEND_MS) c->kept = false;", "if (in->now_ms - c->kept_t >= WC_PEND_MS) c->kept = false;"),
     ("if (in->ev != BTN_NONE || in->now_ms - c->kept_t >= WC_PEND_MS) c->kept = false;", "if (in->ev != BTN_NONE) c->kept = false;"), ("c->kept_t >= WC_PEND_MS", "c->kept_t > WC_PEND_MS"), ("ota ? wc_ref_name(WC_R_OTA) : ", ""), ("    if (got) io->unlock(io->ctx);\n    io->core(io->ctx, go, q.off, w != WC_NONE);", "    io->core(io->ctx, go, q.off, w != WC_NONE);\n    if (got) io->unlock(io->ctx);"),
     ("!st_retry_needed(r) || !io->claim(io->ctx)", "!io->claim(io->ctx)"), ("!st_retry_needed(r) || !io->claim(io->ctx)", "!st_retry_needed(r) || (io->claim(io->ctx), 0)"), ("st_retry_precharge(h, r); io->release(io->ctx);", "st_retry_precharge(h, r);"),
     # rule 6: what a press may do (one timer)
     ("    ctl_button(c, in);\n    const bool got", "    const bool got"), ("in->ev == BTN_SHORT && !c->may", "0"), ("(in->ev == BTN_SHORT && !c->may)", "!c->may"), ("q.close && !no && ", "q.close && "),
     ("const bool act = c->core && ", "const bool act = "), ("c->core->state != PC_READY && c->core->state != PC_FAULT;   /* before", "c->core->state != PC_READY;   /* before"), ("c->core->state != PC_READY && c->core->state != PC_FAULT;   /* before", "c->core->state == PC_CLOSED;   /* before"),
     ("stop = act || in->jobs != c->jobs;", "stop = act;"), ("stop = act || in->jobs != c->jobs;", "stop = in->jobs != c->jobs;"), (" c->jobs = in->jobs;", ""),
     (">= CTL_REST_MS) c->busy", ">= 0) c->busy"), (">= CTL_REST_MS) c->busy", "> CTL_REST_MS) c->busy"), (">= CTL_REST_MS) c->busy", ">= CTL_REST_MS - 10) c->busy"), ("    if (in->now_ms - c->busy_t >= CTL_REST_MS) c->busy = false;\n", ""), ("in->now_ms - c->busy_t >= CTL_REST_MS", "in->now_ms >= c->busy_t + CTL_REST_MS"),
     ("if (stop || in->held || (c->busy && in->btn_down))", "if (in->held || (c->busy && in->btn_down))"), ("if (stop || in->held || (c->busy && in->btn_down))", "if (act || in->held || (c->busy && in->btn_down))"), ("if (stop || in->held || (c->busy && in->btn_down))", "if (stop || (c->busy && in->btn_down))"), ("if (stop || in->held || (c->busy && in->btn_down))", "if (stop || in->held)"), ("if (stop || in->held || (c->busy && in->btn_down))", "if (stop || in->btn_down)"),
     ("{ c->busy = true; c->busy_t", "{ c->busy_t"), ("c->busy_t = in->now_ms; }", "}"), ("if (stop || (in->btn_down && c->up))", "if (in->btn_down && c->up)"), ("if (stop || (in->btn_down && c->up))", "if (stop || in->btn_down)"),
     ("c->may = !c->busy;", "c->may = true;"), ("c->may = !c->busy;", "c->may = !stop;"), ("c->may = !c->busy;", ""), ("c->flt = c->may ? faults(c) : 0;", "c->flt = faults(c);"), ("c->flt = c->may ? faults(c) : 0;", ""),
     ("c->up = !in->btn_down;", "c->up = true;"), ("c->up = !in->btn_down;", ""),
     ("if (l && l == faults(c))", "if (l && (l & 0xffff) == (faults(c) & 0xffff))"), ("if (l && l == faults(c))", "if (l && l >> 16 == faults(c) >> 16)"), ("in->ev == BTN_LONG ? c->flt : 0;", "in->ev == BTN_LONG || in->ev == BTN_OFF ? c->flt : 0;"),
     ("in->ev == BTN_LONG ? c->flt : 0;", "c->flt;"), ("in->ev == BTN_LONG ? c->flt : 0;", "in->ev == BTN_LONG ? faults(c) : 0;"), ("if (in->ev != BTN_NONE) c->lng = ", "c->lng = "), ("if (in->ev != BTN_NONE) c->lng = ", "if (in->ev == BTN_LONG) c->lng = "),
     ("(c->core && c->core->state == PC_FAULT ? 1u + c->core->fault : 0u) << 16 | ", ""), (" | (c->r->latched ? 1u + c->r->fault : 0u)", ""), ("1u + c->core->fault", "1u"), ("1u + c->r->fault", "1u"),
     ("open = c->wc->phase == WC_PENDING && c->wc->cmd == WC_OPEN;", ""), ("c->wc->phase == WC_PENDING && c->wc->cmd == WC_OPEN;", "c->wc->phase == WC_PENDING;"), ("c->wc->phase == WC_PENDING && c->wc->cmd == WC_OPEN;", "c->wc->cmd == WC_OPEN;"), ("const bool no = open || ", "const bool no = "),
     ("again = c->kept && !in->btn_down;", "again = c->kept;"), ("if (in->ev != BTN_NONE || again) c->kept = go", "c->kept = go"), ("if (in->ev != BTN_NONE || again) c->kept = go", "if (in->ev != BTN_NONE) c->kept = go"),
     ("in->held, in->idle_off, c->core->state", "false, in->idle_off, c->core->state"), ("in->held, in->idle_off, c->core->state", "in->held, false, c->core->state"), ("PRESS AFTER CORE", None),
     # clear
     ("(core && c->core->fault == E_X2) || ", ""), (" || (st && c->r->fault == E_X2)", ""), ("if (c->core && !core && c->core->state != PC_READY)", "if (0)"), ("if (q != ST_REQ_OK) {", "if (0) {"), (" || (st && c->r->fault == E_BQ)", " || (st && 0)"),
     ("if (!wc_requal(ok, s.cell_mv))", "if (!wc_requal(true, s.cell_mv))"), ("if (!io->claim(io->ctx)) {", "if (0) {"), ("if (!io->claim(io->ctx)) {", "if (io->claim(io->ctx), 0) {"), ("{ io->release(io->ctx); *why", "{ *why"), ("if (!st_clear_checked(c->h, c->r, true)) {", "if (!st_clear(c->r, true)) {"), ("if (core) pc_clear(c->core);", ""), ("    io->alarm_clear(io->ctx);\n", ""),
     ("    if (!io->claim(io->ctx))", "    if (core) pc_clear(c->core);\n    if (!io->claim(io->ctx))"), ("    if (!io->claim(io->ctx))", "    io->alarm_clear(io->ctx);\n    if (!io->claim(io->ctx))"),
     ("if (l && l == faults(c)) {", "if (l) {"), ("if (l && l == faults(c)) {", "if (l == faults(c)) {"), ("const uint32_t l = c->lng; c->lng = 0;", "const uint32_t l = c->lng;"), ("c->todo = WC_NONE; view(c, in);", "view(c, in);"), ("c->todo = WC_NONE; view(c, in);", "c->todo = WC_NONE;"), ("!done && w == WC_OK && ", "!done && "), ("done |= ok && q == WC_CLEAR;", ""), ("done |= ok && q == WC_CLEAR;", "done |= ok;"), ("c->clr_t = in->now_ms;", "c->clr_t = 0;"), ("c->clr_epoch = c->view.epoch;", ""),
     ("        const bool ok = !done", "        wc_done(c->wc, true, why); const bool ok = !done"), ("wc_done(c->wc, ok, why); io->unlock", "io->unlock"), ("io->lock(io->ctx, true); wc_done", "wc_done"),
     # HTTP
     ("if (!q->on) return", "if (0) return"), ("!q->authed || ", ""), ("len > CTL_BODY_MAX", "len > CTL_BODY_MAX + 1"), ("len > CTL_BODY_MAX", "len > 90"), ("if (r <= 0) return 0;", "if (r <= 0) break;"), ("body[len] = 0;", ""), ("!ctl_field(body, \"cmd\", cmd, sizeof cmd) || ", ""), ("confirm ? \"code\" : \"seen\"", "\"seen\""),
     ("if (q->arm(cmd, arg, a, b, code, &why)) return", "if (q->arm(cmd, arg, a, b, code, &why), 0) return"), ("r == 2 ? answer(o, n, 202", "r == 2 ? answer(o, n, 200"), ("r == 0 ? answer(o, n, 200, \"note\", why)", "r != 2 ? answer(o, n, 200, \"note\", why)"), ("st < 300", "st < 500"), ("if (!l || l >= n) return false;", "if (l >= n) return false;"), ("l >= n) return false;", "l > n + 99) return false;"), ("&& p[kl] == '='", ""), ("!strncmp(p, key, kl)", "strstr(p, key)")]
def src(a, b):
    if a == "PRESS AFTER CORE":   # the button judged after the core has run in this tick
        P = "    ctl_button(c, in);\n"; Y = "    io->core(io->ctx, go, q.off, w != WC_NONE);\n"; assert P in S and Y in S; return S.replace(P, "", 1).replace(Y, Y + P, 1)
    if b is None:   # the reviewer's fourth edit: the view taken after the web request
        i = S.index(V); j = S.index("\n", i) + 1; line = S[i:j]; t = S[:i] + S[j:]; assert X in t; return t.replace(X, X + line, 1)
    return S.replace(a, b, 1) if a in S else None
M += [("n.step_a = in->step_a;", ""), ("n.again = in->again;", ""), ("n.soc_pct = in->soc_pct;", ""), ("n.t_min_dc = in->t_min_dc;", ""), ("n.locked = in->locked;", ""), ("n.measure = in->measure;", ""), ("if (w == WC_OK) w = wc_numbers(&c->view, q, c->a, c->b);", ""), ("if (w >= WC_CLEAR) { c->todo", "if (w == WC_CLEAR) { c->todo"),
      ("!ctl_field(body, \"a\", y, sizeof y) || !wc_milli(y, &b)", "0")]   # round 6 C, D, N
def run(s):   # None = does not build, else True when the test passes
    d = tempfile.mkdtemp()
    try:
        os.makedirs(d + "/sim"); shutil.copytree(C, d + "/core"); shutil.copytree(L, d + "/selftest", ignore=shutil.ignore_patterns("test_*", "*.py")); shutil.copy(os.path.join(H, "test_ctl.c"), d + "/sim"); open(d + "/core/pc_ctl.c", "w").write(s)
        fs = ["sim/test_ctl.c", "core/pc_ctl.c", "core/pc_webctl.c", "core/pc_lock.c", "core/pack_core.c", "selftest/st_web.c", "selftest/selftest.c", "selftest/st_boot_aux.c", "core/pc_temp.c", "selftest/st_ota.c"]
        if subprocess.run(["gcc", "-std=c99", "-w", "-O1", "-g", "-fsanitize=address,undefined", "-I" + d + "/selftest", "-I" + d + "/core", "-o", d + "/t"] + [d + "/" + f for f in fs] + ["-lm"], capture_output=True).returncode: return None
        try: return subprocess.run([d + "/t"], capture_output=True, timeout=30).returncode == 0
        except subprocess.TimeoutExpired: return False
    finally: shutil.rmtree(d)
assert run(S) is True, "the unchanged code must pass first"
def one(m): s = src(*m); return "NOT FOUND" if s is None else {None: "NO BUILD", True: "SURVIVED", False: ""}[run(s)]
with ThreadPoolExecutor(3) as ex: res = list(ex.map(one, M))
bad = [(r, m[0][:90], m[1]) for r, m in zip(res, M) if r]
for x in bad: print(*x)
print(len(M), "mutants, not killed:", len(bad)); sys.exit(bool(bad))
