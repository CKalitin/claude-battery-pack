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
    v = ready(); T(wc_check(&v, WC_NONE) == WC_R_BAD && wc_check(&v, (wc_cmd_t)(WC_AGAIN + 1)) == WC_R_BAD, "unknown command");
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
    /* an open ignores the counter (review 2 M2) */
    { wc_view_t a = v; a.cls = WC_S_CLOSING; w = armed(&a, WC_OPEN, "PRECHARGE", 0); wc_update(&a, closed(), true); wc_step(&w, &a, 10); T(wc_confirm(&w, WC_OPEN, K, 10) == WC_OK, "open: closing became closed, the code lives"); wc_update(&a, closed(), true); T(wc_step(&w, &a, 20) == WC_OPEN, "open: a button event does not drop the request");
      a = closed(); w = armed(&a, WC_OPEN, "CLOSED", 0); a.off_pending = true; wc_step(&w, &a, 10); T(wc_confirm(&w, WC_OPEN, K, 10) == WC_R_OFF, "open: the rules still hold"); }
    /* armed or asked after the tick read its clock, before it had the lock (review 2 m1) */
    for (int i = 0; i < 2; i++) { const uint32_t b = i ? 0u : 5000u; w = armed(&v, WC_CLOSE, "READY", b); wc_step(&w, &v, b - 1); T(w.armed == WC_CLOSE && wc_confirm(&w, WC_CLOSE, K, b) == WC_OK && wc_step(&w, &v, b - 1) == WC_CLOSE, "1 ms ahead of the tick: age 0, also at the wrap");
      w = armed(&v, WC_CLOSE, "READY", b); wc_step(&w, &v, b - WC_SKEW_MS); T(w.armed == WC_CLOSE, "500 ms ahead: age 0"); wc_step(&w, &v, b - WC_SKEW_MS - 1); T(w.armed == WC_NONE, "501 ms ahead: not skew, erased"); }
    w = armed(&v, WC_CLOSE, "READY", 0); T(wc_confirm(&w, WC_CLOSE, K, WC_VIEW_MS) == WC_R_BUSY, "main loop busy: refused, not kept");
    w = armed(&v, WC_CLOSE, "READY", 0); w.v.ota_busy = true; T(wc_confirm(&w, WC_CLOSE, K, 0) == WC_R_OTA && w.phase == WC_IDLE, "an update that just started: refused");
    w = armed(&v, WC_CLOSE, "READY", 0); wc_cancel(&w); T(wc_confirm(&w, WC_CLOSE, K, 0) == WC_R_CODE, "cancel drops the code");
}
static void pend(void) {
    { const wc_view_t v0 = faulted(E_PRE); wc_t w0 = pending(&v0, WC_CLEAR, "E_PRE-none", 0); wc_view_t v1 = v0; v1.epoch++; T(wc_step(&w0, &v1, 10) == WC_NONE && !strcmp(w0.why, wc_ref_name(WC_R_CHANGED)), "clear: something changed since the confirm, the same fault or not: refused"); }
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
#define RQ(w, e, i, s, o, u, b) wc_requests(w, e, h, i, s, o, u, b)
    int bad = 0; bool h = false;
    for (int s = PC_READY; s <= PC_FAULT; s++) for (int e = BTN_NONE; e <= BTN_OFF; e++) for (int m = 0; m < 32; m++) {   /* h: the button is down (debounced) */
        const bool i = m & 1, o = m & 2, u = m & 4, b = m & 8, act = s >= PC_PRE_GATE && s <= PC_CLOSED; h = m & 16; const wc_req_t q = RQ(WC_NONE, (st_btn_ev_t)e, i, (pc_state_t)s, o || i, u, b);
        bad += q.close != (e == BTN_SHORT && s == PC_READY && !(o || i) && !u && !b); bad += q.off != ((h || i) && act);   /* down opens; the release never does */
        const wc_req_t c = RQ(WC_CLOSE, BTN_NONE, i, (pc_state_t)s, o, u, b), sh = RQ(WC_NONE, BTN_SHORT, i, (pc_state_t)s, o, u, b); bad += c.close != sh.close; bad += c.off != ((h || i) && act);   /* web close = short press in READY, never an open */
        const wc_req_t p = RQ(WC_OPEN, BTN_NONE, i, (pc_state_t)s, o, u, b); bad += p.close; bad += p.off != act;
        const wc_req_t l = RQ(WC_CLEAR, BTN_NONE, false, (pc_state_t)s, o, u, b); bad += l.close || l.off != (h && act);                 /* a clear never closes or opens */
        if (e != BTN_NONE) for (int w = WC_CLOSE; w <= WC_CLEAR; w++) { const wc_req_t x = RQ((wc_cmd_t)w, (st_btn_ev_t)e, i, (pc_state_t)s, o || i, u, b); bad += x.close != q.close || x.off != (w == WC_OPEN ? act : q.off); }   /* the button wins, except that nothing cancels an open (review 2 M2) */
    }
    h = false; T(!RQ(WC_CLOSE, BTN_NONE, true, PC_READY, false, false, false).close && !RQ(WC_NONE, BTN_SHORT, true, PC_READY, false, false, false).close, "an auto-off starting in this tick blocks a close on its own");
    T(bad == 0, "requests: a button that is down opens, a short press closes, web equal to a press, clear moves nothing, button wins");
}
/* the real 10 ms order (core/pc_ctl.c ctl_tick, as main.c calls it) and the real core */
static pc_t core; static wc_t ex; static pc_in_t in; static wc_cmd_t took; static pc_out_t out; static ctl_t ct; static st_report_t rep; static const st_hal_t hal0;
static bool busy; static bool lk(void *c, bool w) { (void)c; return w || !busy; } static void ul(void *c) { (void)c; }
static void corefn(void *c, bool cl, bool off, bool web) { (void)c; (void)web; in.close_press = cl; in.off_press = off; out = pc_step(&core, &in); in.x2_low = out.outs & OUT_GV14_EN; }
static bool cb(void *c) { (void)c; return true; }
static const ctl_io_t IO = {.close_begin = cb, .lock = lk, .unlock = ul, .core = corefn};
static uint32_t jobs; static bool dn, hd, idle_off, busy;   /* the button as main.c reports it (raw or debounced; debounced); an auto-off; the lock taken */
static pc_out_t tick(st_btn_ev_t e) {
    in.now_ms += 10; ctl_in_t ci = {.now_ms = in.now_ms, .ev = e, .btn_down = dn, .held = hd, .jobs = jobs, .idle_off = idle_off, .sample_ok = true, .cell_mv = {in.cell_mv[0], in.cell_mv[1], in.cell_mv[2], in.cell_mv[3]}};
    took = ctl_tick(&ct, &ci, &IO).web; return out;
}
static void reset(void) {
    pc_init(&core); memset(&ex, 0, sizeof ex); memset(&rep, 0, sizeof rep); for (int i = 0; i < ST_COUNT; i++) rep.r[i] = ST_PASS;
    ct = (ctl_t){.h = &hal0, .r = &rep, .core = &core, .wc = &ex};
    in = (pc_in_t){.now_ms = 100000, .sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .load_mv = 0, .shunt_ok = true, .cell_dc = {250, 250, 250, 250, 250}, .board_dc = 300, .step_a = 175, .soc_pct = -1, .selftest_ok = true, .k1101_fitted = false};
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
/* re-check N1, N2: the real debounce (st_button.c) in main.c's order, the real tick and the real core. Times in ms, 10 ms ticks */
static st_btn_t sb; static st_btn_ev_t sev;   /* the last tick's button event */
static pc_out_t lid(bool raw) { const st_btn_ev_t e = sev = st_btn_step(&sb, raw, in.now_ms + 10); dn = raw || sb.stable; hd = sb.stable; if (core.state == PC_READY || core.state == PC_FAULT) in.load_mv = 0; if (core.state == PC_PRE_WAIT) in.load_mv = 8000; if (core.state == PC_PRECHARGE) in.load_mv = 13000; return tick(e); }
static void boot(bool down) { dn = hd = idle_off = busy = false; reset(); ct = (ctl_t){.h = &hal0, .r = &rep, .core = &core, .wc = &ex}; st_btn_init(&sb, down, in.now_ms); }   /* no tick has run yet */
static void fresh(bool closed) {
    boot(false); for (int i = 0; i < 5; i++) lid(false);
    if (closed) { ask(WC_CLOSE, "READY"); for (int i = 0; i < 400 && core.state != PC_CLOSED; i++) lid(false); for (int i = 0; i < 10; i++) lid(false); const char *why; T(core.state == PC_CLOSED && wc_poll(&ex, in.now_ms, &why) == WC_ACCEPTED, "closed to start with"); }
}
static bool quiet(int ms) { bool q = true; for (int i = 0; i < ms; i += 10) q &= !lid(false).outs && (core.state == PC_READY || core.state == PC_FAULT); return q; }
static bool closes(void) { for (int i = 0; i < 25; i++) lid(true); for (int i = 0; i < 400 && core.state != PC_CLOSED; i++) lid(false); return core.state == PC_CLOSED; }
/* how: 0 website open, 1 auto-off, 2 low cell (U1), 3 over-current (C1), 4 a trip that latches, cleared during the press. `at`: when the press starts, from the moment the cause is given (0..3: opens itself, 4: trips) */
static void opens_mid_press(int how, int len, int at, bool bounce) {
    fresh(true); bool stop = false; int last = -100000, from = -100000; const int lead = how == 2 ? 5100 : 1600;   /* U1 waits 5 s: its cell drops early so that it opens near 0 */
    for (int ms = -lead; ms < at + len + 100 || ms < 100; ms += 10) {
        const bool idle = core.state == PC_READY || core.state == PC_FAULT; stop |= idle; if (!idle && from == -100000) last = ms;
        if (how == 2) in.cell_mv[1] = ms >= -5000 && !stop ? 2890 : 3300;
        if (how == 3) in.current_ma = ms >= 0 && !stop ? 390000 : 0;
        if (how == 4 && ms == 0 && !idle) in.shunt_ok = false;
        if (how == 4 && idle) { in.shunt_ok = true; if (core.state == PC_FAULT) pc_clear(&core); }
        idle_off = how == 1 && ms == 0;
        if (how == 0 && ms == 0) { const bool on = core.state == PC_CLOSED; T(ask(WC_OPEN, "x") || !on, "open asked, unless the press has opened it already"); }
        const bool raw = ms >= at && ms < at + len && !(bounce && ms == at + 10); if (raw && from == -100000) { from = ms; if (!idle) last = ms; }   /* the press starts at its first contact, whatever the code makes of it */
        lid(raw);
    }
    const bool run = core.state != PC_READY && core.state != PC_FAULT;
    const bool may = from - last >= 1000;
    if (run != may) printf("cause %d, press %d ms at %d, bounce %d: ", how, len, at, bounce);
    T(run == may, "a press closes only when it started 1 s or more after the pack was last active");
    if (!run) { T(quiet(2000) && core.state == PC_READY, "and it stays open"); if (!closes()) printf("cause %d, press %d ms at %d, state %d: ", how, len, at, core.state); T(core.state == PC_CLOSED, "until a new press"); }
}
static void lid_button(void) {
    const int len[] = {60, 250, 1400};   /* 60: with the bounce, 40 ms of contact, just over the debounce */
    for (int how = 0; how <= 4; how++) for (int l = 0; l < 3; l++) for (int at = -(len[l] + 60); at <= 1500; at += how == 0 || (at >= 960 && at < 1050) ? 10 : 30) for (int b = 0; b < 2; b++) opens_mid_press(how, len[l], at, b);
    /* D3, D6: the wake press never closes, however long it is held; the next press does, once the button has been up for 1 s (and 40 ms for the debounce) */
    for (int hold = 10; hold <= 12000; hold = hold * 3 + 10) { boot(true); for (int i = 0; i < hold; i += 10) { T(!lid(true).outs, "held since the wake"); T(sev == BTN_NONE, "no event"); } { bool ev = false; for (int i = 0; i < 1040; i += 10) { T(quiet(10), "the wake press never closes"); ev |= sev != BTN_NONE; } T(!ev, "its release is no event either: it must not switch the pack off again"); } T(closes(), "the second press does"); }
    for (int l = 0; l < 3; l++) { boot(false); for (int i = 0; i < len[l]; i += 10) lid(true); T(quiet(1040), "down at the first tick, start not seen: no close"); T(closes(), "the next one does"); }
    /* N2: two short presses, the lock busy from before the first release until `until` ms after it */
    for (int gap = 40; gap <= 880; gap += 20) for (int until = 0; until <= 1000; until += 10) {
        fresh(false); bool drove = false;
        for (int ms = 0; ms < 100; ms += 10) lid(true);
        busy = true; for (int i = 0; i < 4; i++) lid(false);   /* released: the event has come and found the lock busy */
        for (int ms = 0; ms < 2500; ms += 10) { busy = ms < until; lid(ms >= gap && ms < gap + 50); drove |= core.state != PC_READY; if (core.state == PC_CLOSED) break; }
        const int ev2 = gap + 50 + 30;   /* the second event */
        T(core.state == PC_READY, "two short presses within 1 s end open");   /* later, the second is a press of its own: test_ctl.c exact() */
        if (until >= ev2 + 10) T(!drove, "second press while the first waits: nothing is ever driven"); }
}
/* review 3 M2: a press opens as soon as it is debounced, whatever its length, from every state that has something to open, and its release never closes */
static bool reach(pc_state_t s) {
    fresh(false); ask(WC_CLOSE, "READY"); const bool opening = s == PC_INV_OFF || s == PC_OPENING; in.k1101_fitted = s == PC_INV_OFF;
    for (int i = 0; i < 400 && core.state != (opening ? PC_CLOSED : s); i++) lid(false);
    if (opening) { for (int i = 0; i < 10; i++) lid(false); idle_off = true; for (int i = 0; i < 400 && core.state != s; i++) { lid(false); idle_off = false; } }
    return core.state == s;
}
static void holds(void) {
    const int len[] = {50, 1600, 2900, 3100, 5000, 9900, 15000, 31000};
    for (int s = PC_PRE_GATE; s <= PC_OPENING; s++) for (int l = 0; l < 8; l++) {
        T(reach((pc_state_t)s), "the state is reached"); int first = -1; bool again = false;
        for (int ms = 0; ms < len[l] + 2000; ms += 10) {
            lid(ms < len[l]); const bool act = core.state >= PC_PRE_GATE && core.state <= PC_CLOSED; if (!act && first < 0) first = ms; again |= act && first >= 0; }
        T(first >= 0 && first <= 40, "opens within 40 ms of going down"); T(!again && core.state == PC_READY && !out.outs, "and never closes again, not on the release either"); T(closes(), "until a new press"); }
    /* someone holds the button in alarm while a trip latches: d ms from the trip to the press */
    for (int l = 3; l < 6; l++) for (int d = -60; d <= 1200; d += 10) {
        fresh(true); for (int ms = -100; ms < d + len[l] + 100; ms += 10) { in.shunt_ok = !(ms >= 0 && ms < 50); lid(ms >= d && ms < d + len[l]); }
        const bool fault = core.state == PC_FAULT; T(fault || d <= -30, "tripped, unless the press had opened it before"); T((ct.lng != 0) == (fault && d >= 1000), "a long press may clear only a fault it started with, 1 s after the trip"); T(core.state == PC_READY || fault, "and never closes"); }
}
/* review 4 M1: once the pack has opened, nothing closes it until the button has been up for 1 s: tap series, and holds whose contact is lost for a moment */
static bool contact(int ms, bool raw, bool *open) { bool ok = true; for (int i = 0; i < ms; i += 10) { lid(raw); if (ct.lng && core.state == PC_FAULT) { pc_clear(&core); ct.lng = 0; } const bool act = core.state >= PC_PRE_GATE && core.state <= PC_CLOSED; *open |= !act; ok &= !(*open && act); } return ok; }
static void after(bool ok, bool open, const char *what) {
    T(ok && open && core.state == PC_READY && !out.outs, what); T(contact(900, false, &open) && contact(200, true, &open) && contact(900, false, &open), "0.9 s up is not enough"); T(quiet(140) && closes(), "over 1 s up is"); }
static void rested(bool fault) { fresh(false); if (fault) { core.state = PC_FAULT; core.fault = E_PRE; } quiet(5000); }
static void taps(void) {
    const int d[] = {50, 150, 300, 600}, h1[] = {300, 1000, 1100, 2000, 5000, 9500, 10300}, gap[] = {10, 20, 30, 40, 60, 100, 500};
    for (int s = PC_PRE_GATE; s <= PC_OPENING; s++) {
        for (int k = 2; k <= 8; k++) for (int a = 0; a < 4; a++) for (int b = 0; b < 4; b++) { bool open = false, ok = true; T(reach((pc_state_t)s), "reached"); for (int i = 0; i < k; i++) { ok &= contact(d[a], true, &open); if (i < k - 1) ok &= contact(d[b], false, &open); } ok &= contact(100, false, &open); after(ok, open, "a tap series on an active pack ends open"); }
        for (int a = 0; a < 7; a++) for (int g = 0; g < 7; g++) for (int b = 0; b < 2; b++) { bool open = false; T(reach((pc_state_t)s), "reached"); bool ok = contact(h1[a], true, &open); ok &= contact(gap[g], false, &open); ok &= contact(b ? 800 : 300, true, &open); ok &= contact(100, false, &open); after(ok, open, "a hold with a contact gap ends open"); }
    }
    /* re-check 2 M1: the same from a pack at rest, open or in FAULT (whose latch goes as soon as a long press is seen, without the self-test's own pause). A hold drives nothing; the first tap in READY closes, all later ones only open */
    for (int x = 0; x < 2; x++) {
        for (int a = x ? 0 : 3; a < 7; a++) for (int g = 0; g < 7; g++) for (int b = 0; b < 2; b++) { rested(x); bool open = true, ok = contact(h1[a], true, &open); ok &= contact(gap[g], false, &open); ok &= contact(b ? 800 : 300, true, &open); ok &= contact(100, false, &open);
            const int len = gap[g] > 30 ? h1[a] : h1[a] + gap[g] + (b ? 800 : 300);   /* a gap of up to 30 ms isn't seen by the debounce */
            T((core.state == PC_FAULT) == (x && !(len >= 3000 && len < 10000)), "only the 3 to 10 s class clears a fault"); if (core.state == PC_FAULT) pc_clear(&core); after(ok, open, "a hold with a contact gap never closes a pack at rest"); }
        /* in READY the first part of a hold is a short press when contact is lost within 1.5 s: a close starts, and the held button opens it again */
        for (int a = 0; !x && a < 3; a++) for (int g = 3; g < 7; g++) for (int b = 0; b < 2; b++) { rested(false); bool started = false, closed = false; for (int ms = 0, up = h1[a] + gap[g], end = up + (b ? 800 : 300); ms < end + 100; ms += 10) { lid(ms < h1[a] || (ms >= up && ms < end)); started |= core.state == PC_PRE_GATE; closed |= core.state == PC_CLOSED; }
            T(started && !closed, "a contact lost early in a hold starts a close, which never reaches CLOSED"); after(true, true, "and it ends open"); }
        for (int k = 2; k <= 8; k++) for (int a = 0; a < 4; a++) for (int b = 0; b < 4; b++) { rested(x); int starts = 0; for (int ms = 0, len = k * (d[a] + d[b]) - d[b] + 100; ms < len; ms += 10) { const bool was = core.state == PC_READY || core.state == PC_FAULT; lid(ms / (d[a] + d[b]) < k && ms % (d[a] + d[b]) < d[a]); starts += was && core.state != PC_READY && core.state != PC_FAULT; }
            T(starts == !x, "a tap series closes once at most, never in FAULT"); if (x) pc_clear(&core); after(true, true, "and ends open"); }
    }
    /* review 4 m1: a self-test (4 s without a tick); the button goes down `d0` ms after its start and is let go 300 ms after that or after the self-test's end. The self-test counts as activity: 1 s of rest after it (re-check 3 m1) */
    for (int d0 = -200; d0 <= 5200; d0 += d0 >= 4900 && d0 < 5100 ? 10 : 100) { fresh(false); const bool before = d0 < 0; if (before) for (int i = d0; i < 0; i += 10) lid(true); in.now_ms += 4000; jobs++; for (int ms = 4000; ms < 4300 || ms < d0 + 300; ms += 10) lid(ms >= d0); bool open = true; const bool ok = contact(2000, false, &open);
        T((core.state == PC_CLOSED || !ok) == (d0 >= 5000), "a press that began before or during a self-test, or within 1 s after it, never closes"); if (core.state == PC_READY) T(closes(), "the next one does"); }
}
/* rule 6 checked against the trace alone, for random contacts, openings, trips, self-tests and uneven ticks: going back from the press's first contact there must be 1 s without any contact before
 * anything active or debounced, or a self-test. The code runs a timer forwards instead */
static void trace(void) {
    enum { N = 20000 }; static bool any[N], bar[N], hel[N]; static uint32_t at[N]; uint32_t x = 1; int yes = 0, no = 0;
#define RND(k) ((int)((x = x * 1103515245u + 12345u) >> 16) % (k))
    for (int run = 0; run < 10; run++) {
        fresh(false); bool raw = false; int left = 200;
        for (int i = 0; i < N; i++) {
            if (left-- <= 0) { raw = !raw; const int c = RND(4); left = c == 0 ? RND(4) : c == 1 ? RND(12) : raw ? 4 + RND(c == 2 ? 60 : 1100) : 60 + RND(80); }
            const bool ready = core.state == PC_READY; bar[i] = !ready && core.state != PC_FAULT; if (RND(100) == 0) in.now_ms += 10u * (uint32_t)RND(150); if (!bar[i] && RND(400) == 0) { bar[i] = true; jobs++; in.now_ms += 1000u + 10u * (uint32_t)RND(800); if (RND(2)) raw = !raw; } idle_off = core.state == PC_CLOSED && RND(300) == 0; in.shunt_ok = RND(900) != 0; if (core.state == PC_FAULT && RND(100) == 0) pc_clear(&core);
            lid(raw); at[i] = in.now_ms; hel[i] = hd; any[i] = dn; if (sev != BTN_SHORT) { T(!in.close_press, "only a short press closes"); continue; }
            int j = i; while (j > 0 && !any[j - 1]) j--; while (j > 0 && any[j - 1]) j--;   /* back over the release, then to the first contact */
            bool ok = ready; for (int k = j; k <= i; k++) ok &= !bar[k]; uint32_t next = at[j]; for (int k = j; ok && k-- > 0;) if (any[k] || bar[k]) { if (next - at[k] >= 1000) break; ok = !bar[k] && !hel[k]; next = at[k]; }
            T(in.close_press == ok, "a short press closes when the trace allows it, and only then"); if (ok) yes++; else no++;
        } }
    T(yes > 100 && no > 100, "both kinds were seen");
}
static bool held(void *c) { (void)c; return true; }
static void no_override(void) {   /* ctl_close_allowed(): B31 can't be switched on by a held lid button during a web close */
    st_report_t r; memset(&r, 0, sizeof r); for (int i = 0; i < ST_COUNT; i++) r.r[i] = ST_PASS;
    r.r[ST_P1] = r.r[ST_P2] = r.r[ST_P3] = r.r[ST_P4] = ST_NOT_TESTED; st_hal_t h; memset(&h, 0, sizeof h); h.button_held = held;
    T(st_close_allowed(&h, &r), "with a held button the B31 override would apply"); T(!ctl_close_allowed(&h, &r) && !r.override_used, "the shared gate hides the button");
}
static wc_ref_t um(wc_view_t v, uint32_t uv, uint32_t ma) { wc_t w; memset(&w, 0, sizeof w); wc_step(&w, &v, 1000); return wc_arm_v(&w, WC_UNLOCK, "LOCKED", uv, ma, K, 1000); }
static void lock(void) {                                             /* the contactor's lock (core/pc_lock, round 6 N) */
    wc_view_t v = ready(); T(wc_check(&v, WC_UNLOCK) == WC_R_NOT_LOCKED, "nothing locked: no unlock"); v.locked = v.measure = true;
    T(wc_check(&v, WC_CLOSE) == WC_R_LOCK && wc_check(&v, WC_UNLOCK) == WC_OK, "locked: no close, unlock may be asked");
    v.cls = WC_S_FAULT; v.core_fault = E_RLY; T(wc_check(&v, WC_UNLOCK) == WC_OK && wc_check(&v, WC_CLEAR) == WC_OK && wc_check(&v, WC_CLOSE) == WC_R_LOCK, "with a fault: both may be asked, each for itself");
    for (int k = WC_S_CLOSING; k <= WC_S_OPENING; k++) { v = ready(); v.locked = v.measure = true; v.cls = (wc_cls_t)k; T(wc_check(&v, WC_UNLOCK) == WC_R_ACTIVE, "no unlock with the contactor in use"); }
    v = closed(); v.locked = v.measure = true; T(wc_check(&v, WC_OPEN) == WC_OK, "locked while closed: open still works");
    v = ready(); v.locked = v.measure = true; v.ota_busy = true; T(wc_check(&v, WC_UNLOCK) == WC_R_OTA, "update running"); v.ota_busy = false; v.off_pending = true; T(wc_check(&v, WC_UNLOCK) == WC_R_OFF, "switching off"); v.off_pending = false; v.job = true; T(wc_check(&v, WC_UNLOCK) == WC_R_JOB, "self-test"); v.job = false;
    T(wc_cmd_parse("unlock") == WC_UNLOCK, "its name");
    T(um(v, 4000, 10000) == WC_OK && um(v, 500, 10000) == WC_OK && um(v, 4001, 10000) == WC_R_OHMS && um(v, 499, 10000) == WC_R_METER && um(v, 0, 10000) == WC_R_METER && um(v, 3000, 9499) == WC_R_AMPS && um(v, 3000, 9500) == WC_OK && um(v, 3000, 40000) == WC_OK && um(v, 3000, 40001) == WC_R_AMPS, "0.05 to 0.40 mOhm at 9.5 to 40 A, judged before a code is given");
    wc_t w; memset(&w, 0, sizeof w); wc_step(&w, &v, 1000); T(wc_arm_v(&w, WC_UNLOCK, "READY", 3000, 10000, K, 1000) == WC_R_SEEN && wc_arm_v(&w, WC_UNLOCK, NULL, 3000, 10000, K, 1000) == WC_R_SEEN, "the page must have shown the lock"); T(wc_arm(&w, WC_UNLOCK, "LOCKED", K, 1000) != WC_OK, "no numbers: no code");
    T(wc_arm_v(&w, WC_UNLOCK, "LOCKED", 3000, 10000, K, 1000) == WC_OK && wc_confirm(&w, WC_CLOSE, K, 1000) == WC_R_CODE && wc_confirm(&w, WC_UNLOCK, K, 1000) == WC_OK && wc_step(&w, &v, 1010) == WC_UNLOCK && w.a == 3000 && w.b == 10000, "armed, confirmed, taken, with its numbers");
    wc_view_t x = {0}; wc_update(&x, ready(), false); const uint32_t e = x.epoch; wc_view_t l = ready(); l.locked = true; wc_update(&x, l, false); T(x.epoch == e + 1, "a lock kills an armed close"); l.measure = true; wc_update(&x, l, false); T(x.epoch == e + 2, "so does a measurement coming due"); { wc_view_t y = ready(); y.measure = true; T(wc_check(&y, WC_UNLOCK) == WC_OK && wc_check(&y, WC_CLOSE) == WC_OK, "due after five healthy openings: taken without a lock, closing goes on"); y.measure = false; y.locked = true; T(wc_check(&y, WC_UNLOCK) == WC_R_NOT_LOCKED, "nothing due: refused"); }
    uint32_t q = 7; static const struct { const char *s; uint32_t v; } G[] = {{"4", 4000}, {"4.05", 4050}, {"4,05", 4050}, {"0.4", 400}, {"10", 10000}, {"999999.999", 999999999}, {"0", 0}, {"04.5", 4500}};
    for (size_t i = 0; i < sizeof G / sizeof *G; i++) T(wc_milli(G[i].s, &q) && q == G[i].v, "a plain number");
    q = 7;
    static const char *const B[] = {"", ".", ".5", "4.", "4.0505", "-4", "+4", " 4", "4 ", "4e1", "4.0.5", "4,0,5", "1000000", "0x4", "nan"}; for (size_t i = 0; i < sizeof B / sizeof *B; i++) T(!wc_milli(B[i], &q) && q == 7, "not a plain number");
    T(!wc_milli(NULL, &q), "none");
}
static wc_ref_t sm(wc_view_t v, int from, uint32_t ma) { v.step_a = from; return wc_numbers(&v, WC_STEP, 0, ma); }
static void step_again(void) {                                       /* first-use step and "charge again" (round 6 C, D) */
    wc_view_t v = ready(); v.step_a = 40; v.soc_pct = 50; v.t_min_dc = 200; static const int S[] = {40, 80, 120, 150, 175};
    for (int i = 0; i < 5; i++) for (int k = 0; k < 5; k++) T((sm(v, S[i], (uint32_t)S[k] * 1000) == WC_OK) == (k != i && k <= i + 1), "one step up or any step down");
    T(sm(v, 40, 0) == WC_R_STEP && sm(v, 40, 60000) == WC_R_STEP && sm(v, 40, 80001) == WC_R_STEP && sm(v, 175, 300000) == WC_R_STEP && sm(v, 40, 4294967295u) == WC_R_STEP, "nothing else is a step");
    wc_view_t q = v; q.soc_pct = -1; T(sm(q, 150, 175000) == WC_R_TOP && sm(q, 120, 150000) == WC_OK, "175 A: charge level known"); q.soc_pct = 19; T(sm(q, 150, 175000) == WC_R_TOP, "19 %"); q.soc_pct = 20; T(sm(q, 150, 175000) == WC_OK, "20 %"); q.t_min_dc = -1; T(sm(q, 150, 175000) == WC_R_TOP, "-0.1 C"); q.t_min_dc = 0; T(sm(q, 150, 175000) == WC_OK, "0 C"); q.t_min_dc = PC_T_BAD; T(sm(q, 150, 175000) == WC_R_TOP, "a sensor missing");
    T(wc_check(&v, WC_STEP) == WC_OK && wc_check(&v, WC_AGAIN) == WC_R_NOT_WAIT, "ready"); for (int k = WC_S_CLOSING; k <= WC_S_OPENING; k++) { q = v; q.cls = (wc_cls_t)k; q.again = true; T(wc_check(&q, WC_STEP) == WC_R_ACTIVE && wc_check(&q, WC_AGAIN) == WC_OK, "output on: no step, but charge again"); }
    q = v; q.cls = WC_S_FAULT; q.core_fault = E_OC; q.again = true; T(wc_check(&q, WC_STEP) == WC_R_FAULT && wc_check(&q, WC_AGAIN) == WC_R_FAULT, "fault: neither"); q = v; q.again = q.ota_busy = true; T(wc_check(&q, WC_STEP) == WC_R_OTA && wc_check(&q, WC_AGAIN) == WC_R_OTA, "update: neither"); q.ota_busy = false; q.locked = true; T(wc_check(&q, WC_STEP) == WC_OK, "the lock doesn't matter to a step");
    T(wc_cmd_parse("step") == WC_STEP && wc_cmd_parse("again") == WC_AGAIN, "names");
    wc_t w; memset(&w, 0, sizeof w); wc_step(&w, &v, 1000); T(wc_arm_v(&w, WC_STEP, "READY", 0, 80000, K, 1000) == WC_R_SEEN && wc_arm_v(&w, WC_STEP, "80", 0, 80000, K, 1000) == WC_R_SEEN && wc_arm_v(&w, WC_STEP, "40", 0, 120000, K, 1000) == WC_R_STEP, "the page must have shown the present step; none skipped");
    T(wc_arm_v(&w, WC_STEP, "40", 0, 80000, K, 1000) == WC_OK, "armed"); { wc_view_t y = v; y.step_a = 80; wc_view_t x = v; wc_update(&x, y, false); T(x.epoch == v.epoch + 1, "a step kills an armed close"); y = v; y.again = true; x = v; wc_update(&x, y, false); T(x.epoch == v.epoch + 1, "so does the 8 h stop"); }
    T(wc_confirm(&w, WC_STEP, K, 1000) == WC_OK && wc_step(&w, &v, 1010) == WC_STEP && w.b == 80000, "taken"); q = v; q.again = true; memset(&w, 0, sizeof w); wc_step(&w, &q, 1000); T(wc_arm(&w, WC_AGAIN, "READY", K, 1000) == WC_R_SEEN && wc_arm(&w, WC_AGAIN, "WAIT", K, 1000) == WC_OK, "again: the page must have shown the wait");
}
int main(void) { rules(); text(); lock(); step_again(); counter(); codes(); pend(); merge(); with_core(); lid_button(); holds(); taps(); trace(); no_override(); printf("webctl: %d checks, %d failures\n", n, f); return f != 0; }
