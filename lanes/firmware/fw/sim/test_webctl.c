/* core/pc_webctl.c (spec/web-control.md): rules, one-time codes, timing, replays, and web requests into the real core. */
#include <stdio.h>
#include <string.h>
#include "../core/pc_ctl.h"
static int n, f;
#define T(c, m) do { n++; if (!(c)) { f++; printf("FAIL %s (%s:%d)\n", m, __FILE__, __LINE__); } } while (0)
#define K 0x0123456789abcdefULL
static wc_view_t ready(void) { wc_view_t v; memset(&v, 0, sizeof v); v.close_ok = true; v.min_cell_mv = 3300; return v; }
static wc_view_t closed(void) { wc_view_t v = ready(); v.cls = WC_S_CLOSED; return v; }
static wc_view_t faulted(st_code_t c) { wc_view_t v = ready(); v.cls = WC_S_FAULT; v.core_fault = c; return v; }
static wc_view_t latched(st_code_t c) { wc_view_t v = ready(); v.st_latched = true; v.st_fault = c; return v; }
/* arm at t0, confirm at t1 with a fresh view, both in state v */
static wc_t armed(const wc_view_t *v, wc_cmd_t c, const char *seen, uint32_t t0) { wc_t w; memset(&w, 0, sizeof w); wc_step(&w, v, t0); T(wc_arm(&w, c, seen, K, t0) == WC_OK, "setup: arm"); return w; }
static wc_t pending(const wc_view_t *v, wc_cmd_t c, const char *seen, uint32_t t0) { wc_t w = armed(v, c, seen, t0); T(wc_confirm(&w, c, K, t0) == WC_OK, "setup: confirm"); return w; }

static void rules(void) {
    wc_view_t v = ready();
    T(wc_check(&v, WC_CLOSE) == WC_OK && wc_check(&v, WC_OPEN) == WC_R_NOT_CLOSED && wc_check(&v, WC_CLEAR) == WC_R_NO_FAULT, "READY: only close");
    v = closed(); T(wc_check(&v, WC_CLOSE) == WC_R_NOT_READY && wc_check(&v, WC_OPEN) == WC_OK && wc_check(&v, WC_CLEAR) == WC_R_NO_FAULT, "CLOSED: only open");
    v.cls = WC_S_CLOSING; T(wc_check(&v, WC_CLOSE) == WC_R_NOT_READY && wc_check(&v, WC_OPEN) == WC_OK, "closing: open aborts it");
    v.cls = WC_S_OPENING; T(wc_check(&v, WC_CLOSE) == WC_R_NOT_READY && wc_check(&v, WC_OPEN) == WC_R_NOT_CLOSED, "opening: nothing");
    v = faulted(E_PRE); T(wc_check(&v, WC_CLOSE) == WC_R_FAULT && wc_check(&v, WC_OPEN) == WC_R_NOT_CLOSED && wc_check(&v, WC_CLEAR) == WC_OK, "core fault: only clear");
    v = latched(E_SPI); T(wc_check(&v, WC_CLOSE) == WC_R_FAULT && wc_check(&v, WC_CLEAR) == WC_OK, "self-test latch: only clear");
    v = closed(); v.st_latched = true; v.st_fault = E_SPI; T(wc_check(&v, WC_OPEN) == WC_OK, "closed with a new latch: open still allowed");
    v = faulted(E_X2); T(wc_check(&v, WC_CLEAR) == WC_R_X2, "E_X2 in the core: never");
    v = latched(E_X2); T(wc_check(&v, WC_CLEAR) == WC_R_X2, "E_X2 in the self-test: never");
    v = faulted(E_PRE); v.st_latched = true; v.st_fault = E_X2; T(wc_check(&v, WC_CLEAR) == WC_R_X2, "E_X2 behind another core fault: never");
    v = faulted(E_BQ); v.min_cell_mv = 2999; T(wc_check(&v, WC_CLEAR) == WC_R_CELLS, "core E_BQ at 2.999 V: refused");
    v.min_cell_mv = 3000; T(wc_check(&v, WC_CLEAR) == WC_OK, "core E_BQ at 3.000 V: allowed");
    v = latched(E_BQ); v.min_cell_mv = 0; T(wc_check(&v, WC_CLEAR) == WC_R_CELLS, "self-test E_BQ, no sample: refused");
    v = faulted(E_PRE); v.min_cell_mv = 2900; T(wc_check(&v, WC_CLEAR) == WC_OK, "the 3.00 V rule is for E_BQ only");
    v = ready(); v.close_ok = false; T(wc_check(&v, WC_CLOSE) == WC_R_SELFTEST, "self-test not passed: no close");
    v = ready(); v.ota_unverified = true; T(wc_check(&v, WC_CLOSE) == WC_R_UNVERIFIED, "unverified image: no close");
    const wc_view_t base[3] = {ready(), closed(), faulted(E_PRE)};
    for (int c = WC_CLOSE; c <= WC_CLEAR; c++) {
        v = base[c - 1]; v.ota_busy = true; T(wc_check(&v, (wc_cmd_t)c) == WC_R_OTA, "update running: refused");
        v = base[c - 1]; v.off_pending = true; T(wc_check(&v, (wc_cmd_t)c) == WC_R_OFF, "off pending: refused");
        v = base[c - 1]; v.job = true; T(wc_check(&v, (wc_cmd_t)c) == WC_R_JOB, "self-test running: refused");
    }
    v = ready(); T(wc_check(&v, WC_NONE) == WC_R_BAD && wc_check(&v, (wc_cmd_t)9) == WC_R_BAD, "unknown command");
    for (int r = 0; r < WC_R_COUNT; r++) { const char *s = wc_ref_name((wc_ref_t)r); T(s[0] != '?' && !strchr(s, '"') && !strchr(s, '\\'), "every reason named, safe inside JSON"); }
    v = faulted(E_PRE); v.st_latched = true; v.st_fault = E_SPI; { char s[WC_SEEN_LEN]; wc_seen(&v, s); T(!strcmp(s, "E_PRE-E_SPI"), "both latches named, the core's first"); }
    { char s[WC_SEEN_LEN]; v = latched(E_SPI); wc_seen(&v, s); T(!strcmp(s, "none-E_SPI"), "the self-test latch alone"); v = faulted(E_PRE); wc_seen(&v, s); T(!strcmp(s, "E_PRE-none"), "the core's alone"); v = ready(); wc_seen(&v, s); T(!strcmp(s, "none-none"), "none");
      size_t mx = 0; for (int i = 0; i < E_COUNT; i++) if (strlen(st_code_name((st_code_t)i)) > mx) mx = strlen(st_code_name((st_code_t)i));
      T(2 * mx + 2 <= WC_SEEN_LEN, "two of the longest codes fit"); }
    v = closed(); v.st_latched = true; v.st_fault = E_SPI; T(wc_check(&v, WC_CLEAR) == WC_R_ACTIVE, "closed with a new latch: no clear until it is open"); v.cls = WC_S_CLOSING; T(wc_check(&v, WC_CLEAR) == WC_R_ACTIVE, "nor while closing"); v.cls = WC_S_OPENING; T(wc_check(&v, WC_CLEAR) == WC_R_ACTIVE, "nor while opening");
    v = ready(); v.btn_down = true; T(wc_check(&v, WC_CLOSE) == WC_R_HELD, "lid button pressed: no close"); v = closed(); v.btn_down = true; T(wc_check(&v, WC_OPEN) == WC_OK, "lid button pressed: open still allowed");
    const wc_cls_t cl[] = {WC_S_READY, WC_S_CLOSING, WC_S_CLOSING, WC_S_CLOSING, WC_S_CLOSING, WC_S_CLOSED, WC_S_OPENING, WC_S_OPENING, WC_S_FAULT}; bool ok = true;
    for (int s = PC_READY; s <= PC_FAULT; s++) ok &= wc_class((pc_state_t)s) == cl[s];
    T(ok && wc_class((pc_state_t)99) == WC_S_FAULT, "every core state has its class; unknown = fault");
    int c4[4] = {3000, 3300, 3300, 3000}; T(wc_requal(true, c4) && !wc_requal(false, c4), "re-qualify: 3.000 V, and only with a good sample");
    for (int i = 0; i < 4; i++) { int d[4] = {3300, 3300, 3300, 3300}; d[i] = 2999; T(!wc_requal(true, d), "re-qualify: any cell under 3.00 V refuses"); }
}
static void text(void) {
    uint64_t c = 0; char o[WC_CODE_LEN + 1];
    T(wc_cmd_parse("close") == WC_CLOSE && wc_cmd_parse("open") == WC_OPEN && wc_cmd_parse("clear") == WC_CLEAR, "commands");
    T(wc_cmd_parse("") == WC_NONE && wc_cmd_parse("CLOSE") == WC_NONE && wc_cmd_parse("close ") == WC_NONE && wc_cmd_parse(NULL) == WC_NONE, "nothing else is a command");
    wc_code_str(K, o); T(!strcmp(o, "0123456789abcdef") && wc_code_parse(o, &c) && c == K, "code round trip");
    wc_code_str(0xf000000000000001ULL, o); T(wc_code_parse(o, &c) && c == 0xf000000000000001ULL, "code round trip, top bit");
    T(!wc_code_parse("0123456789abcde", &c) && !wc_code_parse("0123456789abcdef0", &c) && !wc_code_parse("0123456789ABCDEF", &c) && !wc_code_parse("0123456789abcdeg", &c) && !wc_code_parse("", &c) && !wc_code_parse(NULL, &c), "bad codes refused");
}
static void counter(void) {
    const wc_view_t b = ready(); wc_view_t v; memset(&v, 0, sizeof v); wc_update(&v, b, false); const uint32_t e = v.epoch;
    wc_update(&v, b, false); T(v.epoch == e, "nothing changed: the counter stands");
    wc_update(&v, b, true); T(v.epoch == e + 1, "a lid-button event moves it");
    wc_view_t x[10]; for (int i = 0; i < 10; i++) x[i] = b;
    x[0].cls = WC_S_CLOSED; x[1].core_fault = E_PRE; x[2].st_fault = E_SPI; x[3].st_latched = true; x[4].ota_busy = true; x[5].ota_unverified = true; x[6].off_pending = true; x[7].job = true; x[8].jobs = 1; x[9].btn_down = true;
    for (int i = 0; i < 10; i++) { wc_view_t q = v; wc_update(&q, x[i], false); const uint32_t e1 = q.epoch; wc_update(&q, b, false); T(e1 == v.epoch + 1 && q.epoch == v.epoch + 2, "each state field moves it, there and back"); }
    wc_view_t y = b; y.min_cell_mv = 3100; y.close_ok = false; wc_view_t q = v; wc_update(&q, y, false); T(q.epoch == v.epoch && q.min_cell_mv == 3100 && !q.close_ok, "cell voltage is passed on but is not a state change");
}
static void codes(void) {
    const char *why = ""; wc_view_t v = ready(); wc_t w; memset(&w, 0, sizeof w);
    T(wc_arm(&w, WC_CLOSE, "READY", K, 0) == WC_R_BUSY, "before the first tick: refused");
    wc_step(&w, &v, 1000);
    T(wc_arm(&w, WC_CLOSE, "CLOSED", K, 1000) == WC_R_SEEN && wc_arm(&w, WC_CLOSE, NULL, K, 1000) == WC_R_SEEN && w.armed == WC_NONE, "close: the page must have shown READY");
    T(wc_arm(&w, WC_OPEN, "READY", K, 1000) == WC_R_NOT_CLOSED && w.armed == WC_NONE, "arm meets the rules too");
    T(wc_arm(&w, WC_CLOSE, "READY", K, 1000 + WC_VIEW_MS) == WC_R_BUSY && wc_arm(&w, WC_CLOSE, "READY", K, 1000 + WC_VIEW_MS - 1) == WC_OK, "a view 500 ms old is too old");
    wc_view_t p = faulted(E_PRE); w = armed(&p, WC_CLEAR, "E_PRE-none", 0); T(w.armed == WC_CLEAR, "clear: the exact fault codes");
    T(wc_arm(&w, WC_CLEAR, "E_SPI-none", K, 0) == WC_R_SEEN && wc_arm(&w, WC_CLEAR, "E_PRE", K, 0) == WC_R_SEEN && wc_arm(&w, WC_CLEAR, NULL, K, 0) == WC_R_SEEN, "clear: another code, half of it or none is refused");
    { wc_view_t b = faulted(E_OC); b.st_latched = true; b.st_fault = E_BOOT; memset(&w, 0, sizeof w); wc_step(&w, &b, 0); T(wc_arm(&w, WC_CLEAR, "E_OC-none", K, 0) == WC_R_SEEN && wc_arm(&w, WC_CLEAR, "E_BOOT-none", K, 0) == WC_R_SEEN && wc_arm(&w, WC_CLEAR, "E_OC-E_BOOT", K, 0) == WC_OK, "two latches: both must be named"); }
    { wc_view_t a = ready(), b; wc_update(&a, faulted(E_OC), false); w = armed(&a, WC_CLEAR, "E_OC-none", 0); b = a; wc_view_t t = faulted(E_OC); t.st_latched = true; t.st_fault = E_BOOT; wc_update(&b, t, false); wc_step(&w, &b, 10); T(wc_confirm(&w, WC_CLEAR, K, 10) == WC_R_CHANGED, "a second latch after the question kills the code"); }
    wc_view_t cl = closed(); w = armed(&cl, WC_OPEN, "CHARGING", 0); T(w.armed == WC_OPEN, "open: seen is not compared");
    /* confirm */
    T(wc_confirm(&w, WC_OPEN, K + 1, 0) == WC_R_CODE && w.armed == WC_OPEN && w.phase == WC_IDLE, "wrong code: refused, the armed one stays");
    T(wc_confirm(&w, WC_CLOSE, K, 0) == WC_R_CODE && wc_confirm(&w, WC_NONE, K, 0) == WC_R_BAD, "a code works for its own command only");
    T(wc_confirm(&w, WC_OPEN, K, 0) == WC_OK && w.phase == WC_PENDING, "right code: one request");
    T(wc_confirm(&w, WC_OPEN, K, 0) == WC_R_CODE, "replayed at once: refused");
    T(wc_step(&w, &cl, 10) == WC_OPEN && wc_step(&w, &cl, 20) == WC_NONE, "the tick gets it exactly once");
    wc_done(&w, true, "opening"); T(wc_poll(&w, 30, &why) == WC_ACCEPTED && !strcmp(why, "opening"), "the result comes back");
    T(wc_confirm(&w, WC_OPEN, K, 40) == WC_R_CODE && wc_step(&w, &cl, 50) == WC_NONE, "replayed after it ran: nothing");
    memset(&w, 0, sizeof w); wc_step(&w, &v, 0); T(wc_confirm(&w, WC_CLOSE, 0, 0) == WC_R_CODE && wc_step(&w, &v, 10) == WC_NONE, "nothing armed (also after a reboot): code 0 does nothing");
    /* life of a code */
    w = armed(&v, WC_CLOSE, "READY", 0); wc_step(&w, &v, WC_ARM_MS - 1); T(wc_confirm(&w, WC_CLOSE, K, WC_ARM_MS - 1) == WC_OK, "11.999 s: works");
    w = armed(&v, WC_CLOSE, "READY", 0); wc_step(&w, &v, WC_ARM_MS - 1); T(wc_confirm(&w, WC_CLOSE, K, WC_ARM_MS) == WC_R_CODE, "12 s: too old");
    w = armed(&v, WC_CLOSE, "READY", 0); wc_step(&w, &v, WC_ARM_MS); wc_step(&w, &v, 5); T(wc_confirm(&w, WC_CLOSE, K, 5) == WC_R_CODE, "an old code does not return when the ms counter wraps");
    w = armed(&v, WC_CLOSE, "READY", 0xFFFFFF00u); wc_step(&w, &v, 0x100u); T(wc_confirm(&w, WC_CLOSE, K, 0x100u) == WC_OK && wc_step(&w, &v, 0x10au) == WC_CLOSE, "works across the wrap");
    w = armed(&v, WC_CLOSE, "READY", 0); T(wc_arm(&w, WC_CLOSE, "READY", K + 7, 10) == WC_OK && wc_confirm(&w, WC_CLOSE, K, 10) == WC_R_CODE && wc_confirm(&w, WC_CLOSE, K + 7, 10) == WC_OK, "a new arm replaces the old code");
    /* lid button held (review 1 m1) */
    { wc_view_t a = v, d = v; d.btn_down = true; wc_update(&a, d, false); memset(&w, 0, sizeof w); wc_step(&w, &a, 0); T(wc_arm(&w, WC_CLOSE, "READY", K, 0) == WC_R_HELD, "held at arm: refused");
      w = armed(&v, WC_CLOSE, "READY", 0); w.v.btn_down = true; T(wc_confirm(&w, WC_CLOSE, K, 5) == WC_R_HELD, "held at confirm: refused");
      w = pending(&v, WC_CLOSE, "READY", 0); wc_view_t h = v; h.btn_down = true; T(wc_step(&w, &h, 10) == WC_NONE && !strcmp(w.why, wc_ref_name(WC_R_HELD)), "held when the tick takes it: refused");
      w = armed(&v, WC_CLOSE, "READY", 0); wc_update(&a, v, false); wc_step(&w, &a, 10); T(wc_confirm(&w, WC_CLOSE, K, 10) == WC_R_CHANGED, "pressed and let go between the steps: the code is dead"); }
    /* state changes */
    w = armed(&v, WC_CLOSE, "READY", 0); wc_view_t v2 = v; wc_update(&v2, faulted(E_PRE), false); wc_update(&v2, ready(), false); wc_step(&w, &v2, 10);
    T(wc_confirm(&w, WC_CLOSE, K, 10) == WC_R_CHANGED && wc_step(&w, &v2, 20) == WC_NONE, "READY, FAULT, READY again: the code is dead");
    T(wc_confirm(&w, WC_CLOSE, K, 20) == WC_R_CODE, "and used up");
    w = armed(&v, WC_CLOSE, "READY", 0); T(wc_confirm(&w, WC_CLOSE, K, WC_VIEW_MS) == WC_R_BUSY, "main loop busy: refused, not kept");
    w = armed(&v, WC_CLOSE, "READY", 0); w.v.ota_busy = true; T(wc_confirm(&w, WC_CLOSE, K, 0) == WC_R_OTA && w.phase == WC_IDLE, "an update that just started: refused");
    w = armed(&v, WC_CLOSE, "READY", 0); wc_cancel(&w); T(wc_confirm(&w, WC_CLOSE, K, 0) == WC_R_CODE, "cancel drops the code");
}
static void pend(void) {
    const char *why = ""; const wc_view_t v = ready(); wc_t w = pending(&v, WC_CLOSE, "READY", 0);
    T(wc_poll(&w, WC_PEND_MS - 1, &why) == WC_WAIT && wc_step(&w, &v, WC_PEND_MS - 1) == WC_CLOSE, "299 ms: still taken");
    w = pending(&v, WC_CLOSE, "READY", 0); T(wc_step(&w, &v, WC_PEND_MS) == WC_NONE && wc_poll(&w, WC_PEND_MS, &why) == WC_REFUSED && !strcmp(why, wc_ref_name(WC_R_LATE)), "300 ms: dropped");
    w = pending(&v, WC_CLOSE, "READY", 0); T(wc_poll(&w, WC_PEND_MS, &why) == WC_REFUSED && wc_step(&w, &v, 10) == WC_NONE, "withdrawn by the HTTP task: never runs");
    w = pending(&v, WC_CLOSE, "READY", 0); wc_view_t b = v; wc_update(&b, v, true);
    T(wc_step(&w, &b, 10) == WC_NONE && wc_poll(&w, 10, &why) == WC_REFUSED && !strcmp(why, wc_ref_name(WC_R_CHANGED)), "a lid-button event in the same tick wins");
    w = pending(&v, WC_CLOSE, "READY", 0); b = v; b.close_ok = false; T(wc_step(&w, &b, 10) == WC_NONE && w.phase == WC_DONE && !w.ok, "the rules are checked again in the tick");
    w = pending(&v, WC_CLOSE, "READY", 0); T(wc_arm(&w, WC_CLOSE, "READY", 1, 0) == WC_R_BUSY, "one request at a time");
    wc_cancel(&w); T(wc_step(&w, &v, 10) == WC_NONE && wc_poll(&w, 10, &why) == WC_REFUSED, "cancel drops a request not yet taken");
    w = pending(&v, WC_CLOSE, "READY", 0); wc_done(&w, true, "x"); T(w.phase == WC_PENDING, "a stray result changes nothing");
    wc_step(&w, &v, 200); wc_cancel(&w); T(w.phase == WC_TAKEN, "cancel cannot undo a taken one");
    T(wc_poll(&w, 200 + WC_RES_MS - 1, &why) == WC_WAIT && wc_poll(&w, 200 + WC_RES_MS, &why) == WC_UNKNOWN && w.phase == WC_IDLE, "taken, no result in 3 s: says it does not know");
    wc_done(&w, true, "x"); T(w.phase == WC_IDLE && wc_poll(&w, 0, &why) == WC_REFUSED, "a late result is ignored");
    w = pending(&v, WC_CLOSE, "READY", 0); wc_step(&w, &v, 10); wc_done(&w, false, "cell"); T(wc_poll(&w, 20, &why) == WC_REFUSED && !strcmp(why, "cell") && wc_arm(&w, WC_CLOSE, "READY", 1, 20) == WC_OK, "refused by the core: its reason, then free again");
    /* the second check of a taken clear */
    wc_view_t p = faulted(E_PRE); p.epoch = 7;
    T(wc_still(&p, 7, WC_CLEAR, 0, WC_ACT_MS - 1) == WC_OK && wc_still(&p, 7, WC_CLEAR, 0, WC_ACT_MS) == WC_R_LATE, "clear: at most 1 s after it was taken");
    T(wc_still(&p, 6, WC_CLEAR, 0, 10) == WC_R_CHANGED, "clear: dropped after any change");
    p.off_pending = true; T(wc_still(&p, 7, WC_CLEAR, 0, 10) == WC_R_OFF, "clear: rules checked again");
}
static void merge(void) {
#define RQ(w, e, i, s, o, u, b) wc_requests(w, e, i, s, o, u, b)
    int bad = 0;
    for (int s = PC_READY; s <= PC_FAULT; s++) for (int e = BTN_NONE; e <= BTN_OFF; e++) for (int m = 0; m < 16; m++) {   /* button alone: exactly the expression main.c had before */
        const bool i = m & 1, o = m & 2, u = m & 4, b = m & 8, act = s != PC_READY && s != PC_FAULT; const wc_req_t q = RQ(WC_NONE, (st_btn_ev_t)e, i, (pc_state_t)s, o || i, u, b);
        bad += q.close != (e == BTN_SHORT && s == PC_READY && !(o || i) && !u && !b); bad += q.off != ((e == BTN_SHORT || e == BTN_OFF || i) && act);
        const wc_req_t c = RQ(WC_CLOSE, BTN_NONE, i, (pc_state_t)s, o, u, b), sh = RQ(WC_NONE, BTN_SHORT, i, (pc_state_t)s, o, u, b); bad += c.close != sh.close; bad += c.off != (i && act);   /* web close = short press in READY, never an open */
        const wc_req_t p = RQ(WC_OPEN, BTN_NONE, i, (pc_state_t)s, o, u, b); bad += p.close; bad += p.off != act;
        const wc_req_t l = RQ(WC_CLEAR, BTN_NONE, false, (pc_state_t)s, o, u, b); bad += l.close || l.off;                 /* a clear never closes or opens */
        if (e != BTN_NONE) for (int w = WC_CLOSE; w <= WC_CLEAR; w++) { const wc_req_t x = RQ((wc_cmd_t)w, (st_btn_ev_t)e, i, (pc_state_t)s, o || i, u, b); bad += x.close != q.close || x.off != q.off; }   /* the button wins */
    }
    T(!RQ(WC_CLOSE, BTN_NONE, true, PC_READY, false, false, false).close && !RQ(WC_NONE, BTN_SHORT, true, PC_READY, false, false, false).close, "an auto-off starting in this tick blocks a close on its own");
    T(bad == 0, "requests: button unchanged, web equal to a press, clear moves nothing, button wins");
}
/* the real 10 ms order (core/pc_ctl.c ctl_tick, as main.c calls it) and the real core */
static pc_t core; static wc_t ex; static pc_in_t in; static wc_cmd_t took; static pc_out_t out; static ctl_t ct; static st_report_t rep; static const st_hal_t hal0;
static bool lk(void *c, bool w) { (void)c; (void)w; return true; } static void ul(void *c) { (void)c; }
static void corefn(void *c, bool cl, bool off, bool web) { (void)c; (void)web; in.close_press = cl; in.off_press = off; out = pc_step(&core, &in); in.x2_low = out.outs & OUT_GV14_EN; }
static const ctl_io_t IO = {.lock = lk, .unlock = ul, .core = corefn};
static pc_out_t tick(st_btn_ev_t e) {
    in.now_ms += 10; ctl_in_t ci = {.now_ms = in.now_ms, .ev = e, .sample_ok = true, .cell_mv = {in.cell_mv[0], in.cell_mv[1], in.cell_mv[2], in.cell_mv[3]}};
    took = ctl_tick(&ct, &ci, &IO).web; return out;
}
static void reset(void) {
    pc_init(&core); memset(&ex, 0, sizeof ex); memset(&rep, 0, sizeof rep); for (int i = 0; i < ST_COUNT; i++) rep.r[i] = ST_PASS;
    ct = (ctl_t){.h = &hal0, .r = &rep, .core = &core, .wc = &ex};
    in = (pc_in_t){.now_ms = 100000, .sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .load_mv = 0, .shunt_ok = true, .cell_dc = {250, 250, 250, 250, 250}, .board_dc = 300, .soc_pct = -1, .selftest_ok = true, .k1101_fitted = false};
    tick(BTN_NONE);
}
static bool ask(wc_cmd_t c, const char *seen) { return wc_arm(&ex, c, seen, K, in.now_ms) == WC_OK && wc_confirm(&ex, c, K, in.now_ms) == WC_OK; }
static void with_core(void) {
    const char *why = "";
    reset(); T(ask(WC_CLOSE, "READY"), "core: close asked"); pc_out_t o = tick(BTN_NONE); T(took == WC_CLOSE && core.state == PC_PRE_GATE && o.outs == OUT_Q901 && !(o.outs & OUT_GV14_EN), "web close starts the normal precharge, not the contactor");
    tick(BTN_NONE); T(wc_poll(&ex, in.now_ms, &why) == WC_ACCEPTED && strstr(why, "precharge started"), "answer: closing");
    for (int i = 0; i < 400 && core.state != PC_CLOSED; i++) { if (core.state == PC_PRE_WAIT) in.load_mv = 8000; if (core.state == PC_PRECHARGE) in.load_mv = 13000; tick(BTN_NONE); }
    T(core.state == PC_CLOSED, "and reaches CLOSED");
    for (int i = 0; i < 3000; i++) tick(BTN_NONE);
    T(core.state == PC_CLOSED, "30 s with no web traffic at all: stays closed (Wi-Fi lost)");
    T(ask(WC_OPEN, "CLOSED"), "core: open asked"); tick(BTN_NONE); T(took == WC_OPEN && core.state == PC_OPENING, "web open opens"); tick(BTN_NONE); T(core.state == PC_READY, "back in READY");
    T(wc_poll(&ex, in.now_ms, &why) == WC_ACCEPTED && !strcmp(why, "opening"), "answer: opening"); for (int i = 0; i < 500; i++) { o = tick(BTN_NONE); if (o.outs) break; }
    T(core.state == PC_READY && !o.outs, "and stays open");
    reset(); in.cell_mv[2] = 2990; T(ask(WC_CLOSE, "READY"), "asked with a low cell"); tick(BTN_NONE); T(core.state == PC_READY && strstr(core.why, "3.00"), "the core's guard refuses, with its reason"); tick(BTN_NONE); T(wc_poll(&ex, in.now_ms, &why) == WC_REFUSED && strstr(why, "3.00"), "and the website gets that reason");
    in.cell_mv[2] = 3300; for (int i = 0; i < 500; i++) tick(BTN_NONE);
    T(core.state == PC_READY, "and nothing closes later when the cell recovers");
    reset(); in.selftest_ok = false; ask(WC_CLOSE, "READY"); tick(BTN_NONE); T(core.state == PC_READY, "self-test not passed: the core refuses a web close too");
    reset(); T(ask(WC_CLOSE, "READY"), "asked"); tick(BTN_LONG); T(took == WC_NONE && core.state == PC_READY, "any lid-button event in the same tick drops the web close");
    reset(); core.state = PC_FAULT; core.fault = E_PRE; tick(BTN_NONE); T(!ask(WC_CLOSE, "READY"), "faulted: no close"); T(ask(WC_CLEAR, "E_PRE-none"), "clear asked"); o = tick(BTN_NONE);
    T(took == WC_CLEAR && core.state == PC_FAULT && !o.outs, "a clear is handed to main.c and moves no output"); T(pc_clear(&core), "cleared"); for (int i = 0; i < 500; i++) { o = tick(BTN_NONE); if (o.outs) break; }
    T(core.state == PC_READY && !o.outs, "a clear never closes by itself");
}
static bool held(void *c) { (void)c; return true; }
static void no_override(void) {   /* ctl_close_allowed(): B31 can't be switched on by a held lid button during a web close */
    st_report_t r; memset(&r, 0, sizeof r); for (int i = 0; i < ST_COUNT; i++) r.r[i] = ST_PASS;
    r.r[ST_P1] = r.r[ST_P2] = r.r[ST_P3] = r.r[ST_P4] = ST_NOT_TESTED; st_hal_t h; memset(&h, 0, sizeof h); h.button_held = held;
    T(st_close_allowed(&h, &r), "with a held button the B31 override would apply"); T(!ctl_close_allowed(&h, &r) && !r.override_used, "the shared gate hides the button");
}
int main(void) { rules(); text(); counter(); codes(); pend(); merge(); with_core(); no_override(); printf("webctl: %d checks, %d failures\n", n, f); return f != 0; }
