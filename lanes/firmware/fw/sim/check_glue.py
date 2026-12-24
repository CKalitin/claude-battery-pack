"""Source check for the thin glue the host tests can't run (esp/main/main.c, web.c): it must hand everything to core/pc_ctl.c and add nothing (spec/web-control.md, review 1 M1).
Text patterns only: it catches a dropped or bypassed call, not every possible mistake. python3 check_glue.py"""
import os, re, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "esp", "main")
def clean(p): return re.sub(r"\s+", " ", re.sub(r"/\*.*?\*/", " ", open(os.path.join(D, p)).read(), flags=re.S))
# (text, how often it must appear)
MAIN = [("st_close_allowed(", 1), ('printf("%s\\nclose allowed: %d\\n", buf, st_close_allowed(h, r));', 1), ("pc_step(", 1), (".close_press = close, .off_press = off,", 1), ("close_press", 1), ("core_tick(", 2),
        ("core_tick(t->h, t->r, close, off);", 1), ("ctl_tick(", 1), ("ctl_tick(&s_ctl, &ci, &CTL_IO);", 1), ("ctl_in(e, down || btn.stable, idle_off, off.pending);", 1), ("const bool down = hal_button();", 1), ("wc_step(", 0), ("wc_update(", 0), ("wc_requests(", 0), ("wc_done(", 0),
        ("pc_clear(", 0), ("st_clear", 0), (".latched = ", 0), ("bool cleared = ctl_clears(&s_ctl, &cl, ev == BTN_LONG, in, k, &CTL_IO);", 1), ("ctl_clears(", 1), ("ctl_in(ev, hal_button() || btn.stable, false, off.pending);", 1),
        ("if (cleared || rerun) { hal_bq_balance(0); boot_test(&h, &r, &logged); job_release();", 1), ("if (!cleared && rerun) {", 1), (".claim = io_claim", 1), ("static bool io_claim(void *c) { return job_claim(); }", 1), (".core = ctl_core", 1),
        ("static bool job_claim(void) { xSemaphoreTake(s_mx, portMAX_DELAY); const bool ok = !s_ota_busy; if (ok) { s_job = true; s_jobs++; web_cancel(); } xSemaphoreGive(s_mx); return ok; }", 1),
        ("job_running = s_req || s_job ||", 1), (".btn_down = down, .idle_off = idle_off, .off_pending = off_pending, .ota_unverified = s_ota_pending, .ota_busy = s_ota_busy, .job = s_job, .jobs = s_jobs}", 1)]
WEB = [(".on = web_control_on(), .authed = ctl_authed, .recv = ctl_recv, .arm = bms_ctl_arm, .confirm = bms_ctl_confirm};", 1), ("static bool ctl_authed(void *c) { return authed_req(c); }", 1), ("ctl_http(&io, q->user_ctx != NULL, q->content_len,", 1),
       ("bms_ctl_arm", 2), ("bms_ctl_confirm", 2), ("OUT_", 0), ("const bool bye = st == 400 || st == 401 || st == 403;", 1), ("return bye ? drop_rest(q, DROP_MS) : e;", 1), ("break; } return ESP_FAIL; }", 1), ("return drop_rest(q, authed ? DROP_AUTHED_MS : DROP_MS);", 1),
       ("return q->content_len ? drop_rest(q, DROP_MS) : ESP_OK;", 1), ("return q->content_len ? drop_rest(q, DROP_MS) : e;", 1), ("return q->content_len ? ESP_FAIL : e;", 1), (".method = HTTP_GET, .handler = h_get,", 5), (".method = HTTP_GET", 5),
       ('.uri = "/api/control/arm", .method = HTTP_POST, .handler = h_ctl}', 1), ('.uri = "/api/control/confirm", .method = HTTP_POST, .handler = h_ctl, .user_ctx = (void *)1}', 1)]
def check(s, pats): return [f"{p!r}: {s.count(p)}x, expected {k}x" for p, k in pats if s.count(p) != k]
m, w = clean("main.c"), clean("web.c"); bad = check(m, MAIN) + check(w, WEB)
# the check itself must notice these edits
E = [(m, MAIN, ".close_press = close,", ".close_press = close && st_close_allowed(h, r),"), (m, MAIN, "core_tick(t->h, t->r, close, off);", "core_tick(t->h, t->r, true, off);"), (m, MAIN, "return job_claim();", "return true;"), (m, MAIN, "if (cleared || rerun)", "if (rerun)"), (m, MAIN, "down || btn.stable, idle_off", "false, idle_off"),
     (m, MAIN, "ev == BTN_LONG, in, k", "false, in, k"), (w, WEB, "return authed_req(c);", "return true;"), (w, WEB, ".on = web_control_on()", ".on = true"), (w, WEB, "return bye ? drop_rest(q, DROP_MS) : e;", "return e;"), (w, WEB, "break; } return ESP_FAIL;", "break; } return ESP_OK;"), (w, WEB, ".authed = ctl_authed, ", "")]
for s, p, a, b in E:
    if a not in s or not check(s.replace(a, b, 1), p): bad.append(f"edit not noticed: {a!r}")
for x in bad: print("FAIL", x)
print(f"glue: {len(MAIN) + len(WEB)} patterns, {len(E)} edits, {len(bad)} failures"); sys.exit(bool(bad))
