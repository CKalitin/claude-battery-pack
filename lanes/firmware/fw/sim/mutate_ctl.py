"""Mutation check for core/pc_ctl.c: each change must make test_ctl fail. The first four are review 1's M1 edits. python3 mutate_ctl.py"""
import os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(H, "..", "core"); L = os.path.join(H, "..", "selftest")
S = open(os.path.join(C, "pc_ctl.c")).read()
V = "    view(c, in);                                                     /* first"; X = "w = wc_step(c->wc, &c->view, in->now_ms); io->unlock(io->ctx);\n    }\n"
M = [("    if (!q->authed || !q->authed(q->ctx)) return", "    if (0) return"), ("nb.button_held = NULL;", ""), ("(core && c->core->fault == E_BQ) || ", ""), ("VIEW AFTER TICK", None),
     # close gate and order
     ("io->core(io->ctx, q.close && ctl_close_allowed(c->h, c->r)", "io->core(io->ctx, q.close"), ("io->core(io->ctx, q.close && ctl_close_allowed(c->h, c->r)", "io->core(io->ctx, q.close && st_close_allowed(c->h, c->r)"), ("n.close_ok = ctl_close_allowed(c->h, c->r)", "n.close_ok = true"),
     ("n.btn_down = in->btn_down;", ""), ("n.off_pending = in->off_pending;", ""), ("n.job = in->job;", ""), ("n.jobs = in->jobs;", ""), ("n.ota_busy = in->ota_busy;", ""), ("n.ota_unverified = in->ota_unverified;", ""),
     ("n.st_latched = c->r->latched;", ""), ("n.st_fault = c->r->latched ? c->r->fault : E_NONE;", ""), ("c->core->state == PC_FAULT ? c->core->fault : E_NONE; n", "E_NONE; n"), ("if (in->sample_ok) { mn", "{ mn"), ("for (int i = 1; i < 4; i++) if (in->cell_mv[i] < mn)", "for (int i = 1; i < 3; i++) if (in->cell_mv[i] < mn)"),
     ("wc_update(&c->view, n, in->ev != BTN_NONE);", "wc_update(&c->view, n, false);"), ("if (io->lock(io->ctx, false)) {", "if (io->lock(io->ctx, true)) {"), ("c->res.set = false; }", "}"), ("if (c->res.set) { wc_done(c->wc, c->res.ok, c->res.why);", "if (c->res.set) {"),
     ("q.off, w != WC_NONE)", "q.off, false)"), ("q.off, w != WC_NONE)", "q.off, true)"), ("in->idle_off ? \"auto-off\" : ", ""), ("w == WC_CLOSE || w == WC_OPEN ? \"web\" : ", ""), ("if (w == WC_CLEAR) {", "if (0) {"), ("in->idle_off, c->core->state, in->off_pending,", "in->idle_off, c->core->state, false,"), ("in->ota_unverified, in->ota_busy);", "false, in->ota_busy);"), ("in->ota_unverified, in->ota_busy);", "in->ota_unverified, false);"),
     # clear
     ("if (!st && !core) {", "if (0) {"), ("(core && c->core->fault == E_X2) || ", ""), (" || (st && c->r->fault == E_X2)", ""), ("if (c->core && !core && c->core->state != PC_READY)", "if (0)"), ("if (q != ST_REQ_OK) {", "if (0) {"), (" || (st && c->r->fault == E_BQ)", " || (st && 0)"),
     ("if (!wc_requal(ok, s.cell_mv))", "if (!wc_requal(true, s.cell_mv))"), ("if (!io->claim(io->ctx)) {", "if (0) {"), ("if (!io->claim(io->ctx)) {", "if (io->claim(io->ctx), 0) {"), ("{ io->release(io->ctx); *why", "{ *why"), ("if (!st_clear_checked(c->h, c->r, true)) {", "if (!st_clear(c->r, true)) {"), ("if (core) pc_clear(c->core);", ""), ("    io->alarm_clear(io->ctx);\n", ""),
     ("    if (!io->claim(io->ctx))", "    if (core) pc_clear(c->core);\n    if (!io->claim(io->ctx))"), ("    if (!io->claim(io->ctx))", "    io->alarm_clear(io->ctx);\n    if (!io->claim(io->ctx))"),
     ("if (long_press) {", "{"), ("c->clr = false; view(c, in);", "view(c, in);"), ("c->clr = false; view(c, in);", "c->clr = false;"), ("!done && w == WC_OK && ", "!done && "), ("done |= ok;", ""), ("c->clr_t = in->now_ms;", "c->clr_t = 0;"), ("c->clr_epoch = c->view.epoch;", ""),
     ("        const bool ok = !done", "        wc_done(c->wc, true, why); const bool ok = !done"), ("wc_done(c->wc, ok, why); io->unlock", "io->unlock"), ("io->lock(io->ctx, true); wc_done", "wc_done"),
     # HTTP
     ("if (!q->on) return", "if (0) return"), ("!q->authed || ", ""), ("len > CTL_BODY_MAX", "len > CTL_BODY_MAX + 1"), ("len > CTL_BODY_MAX", "len > 90"), ("if (r <= 0) return 0;", "if (r <= 0) break;"), ("body[len] = 0;", ""), ("!ctl_field(body, \"cmd\", cmd, sizeof cmd) || ", ""), ("confirm ? \"code\" : \"seen\"", "\"seen\""),
     ("if (q->arm(cmd, arg, code, &why)) return", "if (q->arm(cmd, arg, code, &why), 0) return"), ("r == 2 ? answer(o, n, 202", "r == 2 ? answer(o, n, 200"), ("r == 0 ? answer(o, n, 200, \"note\", why)", "r != 2 ? answer(o, n, 200, \"note\", why)"), ("st < 300", "st < 500"), ("if (!l || l >= n) return false;", "if (l >= n) return false;"), ("l >= n) return false;", "l > n + 99) return false;"), ("&& p[kl] == '='", ""), ("!strncmp(p, key, kl)", "strstr(p, key)")]
def src(a, b):
    if b is None:   # the reviewer's fourth edit: the view taken after the web request
        i = S.index(V); j = S.index("\n", i) + 1; line = S[i:j]; t = S[:i] + S[j:]; assert X in t; return t.replace(X, X + line, 1)
    return S.replace(a, b, 1) if a in S else None
def run(s):   # None = does not build, else True when the test passes
    d = tempfile.mkdtemp()
    try:
        os.makedirs(d + "/sim"); shutil.copytree(C, d + "/core"); shutil.copytree(L, d + "/selftest", ignore=shutil.ignore_patterns("test_*", "*.py")); shutil.copy(os.path.join(H, "test_ctl.c"), d + "/sim"); open(d + "/core/pc_ctl.c", "w").write(s)
        fs = ["sim/test_ctl.c", "core/pc_ctl.c", "core/pc_webctl.c", "core/pack_core.c", "selftest/st_web.c", "selftest/selftest.c", "selftest/st_boot_aux.c", "core/pc_temp.c"]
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
