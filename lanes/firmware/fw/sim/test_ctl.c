/* core/pc_ctl.c: the code main.c and web.c call. Close gate, 10 ms order, the clear with both latches, and the HTTP request gate (spec/web-control.md, review 1). */
#include <stdio.h>
#include <string.h>
#include "../core/pc_ctl.h"
#include "st_ota.h"
static int n, f;
#define T(c, m) do { n++; if (!(c)) { f++; printf("FAIL %s (%s:%d)\n", m, __FILE__, __LINE__); } } while (0)
#define K 0x0123456789abcdefULL
static pc_t core; static wc_t ex; static st_report_t rep; static ctl_t ct; static ctl_in_t ci;
static bool held, smp_ok, lock_ok, claim_ok, core_close, core_off, core_web; static int cell[4], samples, claims, releases, alarms, says, ticks, bad_order, depth; static uint32_t t;
static bool latched_at_claim, answered_at_claim, said_ok; static const char *said, *said_src; static wc_cls_t seen_cls;
static bool hb(void *c) { (void)c; return held; }
static bool hs(void *c, st_sample_t *s) { (void)c; samples++; memset(s, 0, sizeof *s); for (int i = 0; i < 4; i++) s->cell_mv[i] = cell[i]; return smp_ok; }
static st_hal_t hal;
static bool lk(void *c, bool w) { (void)c; if (!w && !lock_ok) return false; depth++; return true; }
static void ul(void *c) { (void)c; depth--; }
static void corefn(void *c, bool cl, bool off, bool web) { (void)c; ticks++; core_close = cl; core_off = off; core_web = web; seen_cls = ex.v.cls; if (depth) bad_order++; if (cl && core.state == PC_READY) core.state = PC_PRE_GATE; if (off) core.state = PC_OPENING; }
static bool claimfn(void *c) { (void)c; claims++; latched_at_claim = rep.latched || core.state == PC_FAULT; answered_at_claim = ex.phase == WC_DONE; return claim_ok; }
static void rel(void *c) { (void)c; releases++; }
static void al(void *c) { (void)c; alarms++; }
static void say(void *c, const char *s, bool ok, const char *w) { (void)c; says++; said_src = s; said_ok = ok; said = w; }
static wc_cmd_t act_c; static uint32_t act_a, act_b; static int acts; static bool act_ok = true;
static bool actfn(void *c, wc_cmd_t q, uint32_t a, uint32_t b, const char **w) { (void)c; acts++; act_c = q; act_a = a; act_b = b; *w = "did"; return act_ok; }
/* an update that starts at a chosen moment, as bms_ota step 0 does: under the lock, from what is published (review 2 m3) */
static bool ota, mark; static pc_state_t pub; static int ota_at; static bool overlap;
static void ota_try(int at) { if (ota_at != at || depth) return; const ota_ctx_t g = {.authed = true, .core_ready = pub == PC_READY || pub == PC_FAULT, .close_starting = mark, .outputs_off = true, .min_cell_mv = 3300, .image_bytes = 1}; if (ota_guard(&g) == OTA_OK) ota = true; }
static bool cb(void *c) { (void)c; if (depth != 1) bad_order++; if (ota) return false; mark = true; return true; }
static const ctl_io_t IO = {.close_begin = cb, .lock = lk, .unlock = ul, .core = corefn, .claim = claimfn, .release = rel, .alarm_clear = al, .say = say, .act = actfn};
static const st_cmd_t K0;
#define OPEN_IN (IN_SNS_GV14 | IN_SNS_RLY)
static void reset(void) {
    pc_init(&core); memset(&ex, 0, sizeof ex); memset(&rep, 0, sizeof rep); for (int i = 0; i < ST_COUNT; i++) rep.r[i] = ST_PASS;
    memset(&hal, 0, sizeof hal); hal.button_held = hb; hal.sample = hs; ct = (ctl_t){.h = &hal, .r = &rep, .core = &core, .wc = &ex};
    held = false; smp_ok = lock_ok = claim_ok = true; for (int i = 0; i < 4; i++) cell[i] = 3300;
    ota = mark = overlap = false; pub = PC_READY; ota_at = 0; samples = claims = releases = alarms = says = 0; t = 1000; memset(&ci, 0, sizeof ci); ci.sample_ok = true; for (int i = 0; i < 4; i++) ci.cell_mv[i] = 3300;
}
static ctl_out_t tick(st_btn_ev_t e) { t += 10; ci.now_ms = t; ci.ev = e; const ctl_out_t o = ctl_tick(&ct, &ci, &IO); ci.ev = BTN_NONE; return o; }
/* a press that starts now: seen up, then down. The caller's next tick is the release, with the event */
static void down(void) { const bool i = ci.idle_off; ci.idle_off = ci.btn_down = false; tick(BTN_NONE); ci.btn_down = true; tick(BTN_NONE); ci.btn_down = false; ci.idle_off = i; }
static void deb(void) { const bool i = ci.idle_off; ci.idle_off = false; ci.btn_down = ci.held = true; tick(BTN_NONE); ci.btn_down = ci.held = false; ci.idle_off = i; }   /* and long enough to be debounced */
static ctl_out_t press(void) { down(); deb(); return tick(BTN_SHORT); }
static void rest(void) { tick(BTN_NONE); t += CTL_REST_MS; tick(BTN_NONE); }   /* long enough after the pack was active for a press to count again */
static bool ask(wc_cmd_t c, const char *seen) { return wc_arm(&ex, c, seen, K, t) == WC_OK && wc_confirm(&ex, c, K, t) == WC_OK; }
static void flt(st_code_t c, st_code_t s) { if (c != E_NONE) { core.state = PC_FAULT; core.fault = c; } if (s != E_NONE) { rep.latched = true; rep.fault = s; } }
static bool still(st_code_t c, st_code_t s) { return (c == E_NONE ? core.state == PC_READY : core.state == PC_FAULT && core.fault == c) && (s == E_NONE ? !rep.latched : rep.latched && rep.fault == s); }

static void gate(void) {
    reset(); T(ctl_close_allowed(&hal, &rep), "all passed: allowed");
    rep.r[ST_P1] = rep.r[ST_P2] = rep.r[ST_P3] = rep.r[ST_P4] = ST_NOT_TESTED; held = true;
    T(!ctl_close_allowed(&hal, &rep) && !rep.override_used && hal.button_held == hb, "untested precharge and a held button: refused, override not used, hal untouched");
    press(); T(!core_close && core.state == PC_READY && !rep.override_used, "button close with the button down again: the override can't apply (B31)");
    T(!ask(WC_CLOSE, "READY"), "website close: not even armed");
    reset(); T(ask(WC_CLOSE, "READY") == false, "nothing before the first tick"); tick(BTN_NONE); T(ask(WC_CLOSE, "READY"), "asked"); rep.latched = true; rep.fault = E_SPI;
    T(tick(BTN_NONE).web == WC_NONE && !core_close, "a latch between request and tick blocks it");
    reset(); rep.latched = true; press(); T(!core_close, "button close over a latch: the gate stops it before the core");
    reset(); T(press().closing && core_close && core.state == PC_PRE_GATE, "all good: the button closes");
}
static void order(void) {
    const char *why = "";
    reset(); tick(BTN_NONE); T(ticks && seen_cls == WC_S_READY, "view published");
    core.state = PC_CLOSED; tick(BTN_NONE); T(seen_cls == WC_S_CLOSED, "the state of this tick, not the last one's, is what the website sees");
    reset(); tick(BTN_NONE); ask(WC_CLOSE, "READY"); core.state = PC_FAULT; core.fault = E_PRE; T(tick(BTN_NONE).web == WC_NONE, "a fault since the last tick drops the request in this one");
    reset(); tick(BTN_NONE); ask(WC_CLOSE, "READY"); ci.btn_down = true; T(tick(BTN_NONE).web == WC_NONE && !core_close, "lid button pressed in this tick: no close"); T(wc_poll(&ex, t, &why) == WC_REFUSED, "and refused");
    ci.btn_down = false; tick(BTN_NONE); T(!core_close && core.state == PC_READY, "nor after it is let go");
    reset(); ci.btn_down = true; tick(BTN_NONE); T(wc_arm(&ex, WC_CLOSE, "READY", K, t) == WC_R_HELD, "held: can't be armed");
    reset(); tick(BTN_NONE); ask(WC_CLOSE, "READY"); ctl_out_t o = tick(BTN_NONE); T(o.web == WC_CLOSE && o.closing && core_close && core_web && !strcmp(o.src, "web"), "website close: taken, counted as use, named web");
    T(wc_poll(&ex, t, &why) == WC_WAIT, "answer waits for the lock"); lock_ok = false; tick(BTN_NONE); T(wc_poll(&ex, t, &why) == WC_WAIT, "still, when the lock is busy"); lock_ok = true; tick(BTN_NONE); T(wc_poll(&ex, t, &why) == WC_ACCEPTED && !strcmp(why, "closing: precharge started"), "then it comes");
    reset(); tick(BTN_NONE); ask(WC_CLOSE, "READY"); lock_ok = false; { const int k = ticks; o = tick(BTN_NONE); T(ticks == k + 1, "lock busy: the core ticks"); } T(o.web == WC_NONE && !core_close, "lock busy: the core still ticks, the request waits"); lock_ok = true; T(tick(BTN_NONE).web == WC_CLOSE, "taken in the next tick");
    reset(); core.state = PC_CLOSED; tick(BTN_NONE); ask(WC_OPEN, "x"); o = tick(BTN_NONE); T(o.off && core_off && !core_close && !strcmp(o.src, "web"), "website open"); for (int i = 0; i < 3; i++) tick(BTN_NONE); core.state = PC_READY; rest(); press(); T(core_close, "a website open that is done does not block a later press");
    reset(); core.state = PC_CLOSED; ci.idle_off = true; o = tick(BTN_NONE); T(o.off && !core_web && !strcmp(o.src, "auto-off"), "auto-off named"); reset(); core.state = PC_CLOSED; ci.btn_down = ci.held = true; o = tick(BTN_NONE); T(o.off && !core_web && !strcmp(o.src, "button"), "button named");
    const struct { bool ctl_in_t_ota, unv, off; } b[3] = {{true, false, false}, {false, true, false}, {false, false, true}};
    for (int i = 0; i < 3; i++) { reset(); ci.ota_busy = b[i].ctl_in_t_ota; ci.ota_unverified = b[i].unv; ci.off_pending = b[i].off; press(); T(!core_close, "update, unverified image or pending off: no button close"); T(!ask(WC_CLOSE, "READY"), "nor a website close"); }
    reset(); ci.job = true; tick(BTN_NONE); T(!ask(WC_CLOSE, "READY"), "job running: refused"); reset(); tick(BTN_NONE); wc_arm(&ex, WC_CLOSE, "READY", K, t); ci.jobs++; tick(BTN_NONE); T(wc_confirm(&ex, WC_CLOSE, K, t) == WC_R_CHANGED, "a job that ran in between kills the code");
    reset(); core.state = PC_FAULT; core.fault = E_BQ; ci.cell_mv[3] = 2999; tick(BTN_NONE); T(wc_check(&ex.v, WC_CLEAR) == WC_R_CELLS, "lowest cell reaches the view"); ci.cell_mv[3] = 3000; tick(BTN_NONE); T(wc_check(&ex.v, WC_CLEAR) == WC_OK, "3.000 V"); ci.sample_ok = false; tick(BTN_NONE); T(wc_check(&ex.v, WC_CLEAR) == WC_R_CELLS, "no sample");
    T(bad_order == 0, "the core never runs with the lock held");
}
/* review 2 M1: every button event in every core state, with an off pending or not, the lock free or busy, auto-off or not */
static void every(void) {
    for (int s = PC_READY; s <= PC_FAULT; s++) for (int e = BTN_NONE; e <= BTN_OFF; e++) for (int m = 0; m < 32; m++) {
        const bool pend = m & 1, busy = m & 2, idle = m & 4, may = m & 8, hold = m & 16, act = s >= PC_PRE_GATE && s <= PC_CLOSED; reset(); core.state = (pc_state_t)s; if (s == PC_FAULT) core.fault = E_PRE; ci.off_pending = pend; ci.idle_off = idle; lock_ok = !busy;
        const bool off = act && (hold || idle), want = s == PC_READY && e == BTN_SHORT && !pend && !idle && may; if (may) down(); ci.held = hold; const int k = ticks; const ctl_out_t o = tick((st_btn_ev_t)e);
        T(ticks == k + 1, "the core ticks exactly once, whatever the lock"); T(core_off == off && o.off == off, "off reaches the core in every state that has something to open, from a held button, never from its release"); T(core_close == (want && !busy) && o.closing == (want && !busy), "close only from READY, on a short press that started with the pack open, with no off pending");
        ci.idle_off = ci.held = false; lock_ok = true; tick(BTN_NONE); T(ticks == k + 2 && core_close == (want && busy) && !core_off, "a press that met a busy lock closes in the next tick, once"); core.state = PC_READY; tick(BTN_NONE); T(!core_close, "and not again"); }
    /* a website open, together with any button event */
    for (int s = PC_READY; s <= PC_FAULT; s++) for (int e = BTN_NONE; e <= BTN_OFF; e++) { const bool act = s >= PC_PRE_GATE && s <= PC_CLOSED; reset(); core.state = (pc_state_t)s; if (s == PC_FAULT) core.fault = E_PRE; tick(BTN_NONE); if (!act) { T(!ask(WC_OPEN, "x"), "nothing to open"); continue; }
        T(ask(WC_OPEN, "x"), "asked"); const ctl_out_t o = tick((st_btn_ev_t)e); const char *why = ""; T(core_off && !core_close && o.web == WC_OPEN, "a website open is never lost to a button event"); tick(BTN_NONE); T(wc_poll(&ex, t, &why) == WC_ACCEPTED, "and says so"); }
}
static void kept(void) {
    reset(); lock_ok = false; press(); for (int i = 0; i < 28; i++) tick(BTN_NONE); T(!core_close, "busy for 290 ms"); lock_ok = true; tick(BTN_NONE); T(core_close, "then it closes");
    reset(); lock_ok = false; press(); for (int i = 0; i < 29; i++) tick(BTN_NONE); lock_ok = true; tick(BTN_NONE); T(!core_close, "300 ms: the press is dropped");
    for (int e = BTN_LONG; e <= BTN_OFF; e++) { reset(); lock_ok = false; press(); lock_ok = true; tick((st_btn_ev_t)e); T(!core_close, "a newer button event drops it"); tick(BTN_NONE); T(!core_close, "for good"); }
    for (int i = 0; i < 5; i++) { reset(); lock_ok = false; press(); lock_ok = true; if (i == 0) ci.off_pending = true; if (i == 1) ci.ota_busy = true; if (i == 2) rep.latched = true; if (i == 3) ci.idle_off = true; if (i == 4) flt(E_PRE, E_NONE); tick(BTN_NONE); T(!core_close, "all guards again"); ci.off_pending = ci.ota_busy = ci.idle_off = rep.latched = false; core.state = PC_READY; tick(BTN_NONE); T(!core_close, "and it is gone"); }
    reset(); lock_ok = false; press(); lock_ok = true; tick(BTN_NONE); T(core_close, "kept, then closed"); core.state = PC_READY; lock_ok = false; rep.latched = true; press(); rep.latched = false; lock_ok = true; tick(BTN_NONE); T(!core_close, "a press the gate refused is not kept");
    reset(); lock_ok = false; press(); core.state = PC_CLOSED; lock_ok = true; tick(BTN_NONE); T(!core_off && !core_close, "a kept close never turns into an open");
    reset(); lock_ok = false; press(); lock_ok = true; ci.btn_down = true; tick(BTN_NONE); T(!core_close, "a contact while it waits holds it back"); ci.btn_down = false; tick(BTN_NONE); T(core_close, "one too short to be an event only for as long as it lasts");
}
/* re-check N2: the second short press takes the first one back, whether the lock is free again or not */
static void twice(void) {
    for (int gap = 0; gap <= 24; gap += 4) for (int busy = 0; busy < 2; busy++) {
        reset(); lock_ok = false; press(); for (int i = 0; i < gap; i++) tick(BTN_NONE); down(); lock_ok = !busy; tick(BTN_SHORT); T(!core_close && core.state == PC_READY, "second press while the first waits: no close");
        lock_ok = true; for (int i = 0; i < 40; i++) { tick(BTN_NONE); T(!core_close, "and none later"); } rest(); press(); T(core_close, "a third press, 1 s later, closes as usual"); }
    reset(); lock_ok = false; press(); t += CTL_REST_MS; lock_ok = true; press(); T(core_close, "1 s later the next press closes");
    reset(); lock_ok = false; press(); lock_ok = true; ci.btn_down = true; tick(BTN_NONE); T(!core_close, "the button is down again: the waiting close does not start"); ci.btn_down = false; tick(BTN_SHORT); T(!core_close, "and its release takes it back"); for (int i = 0; i < 40; i++) { tick(BTN_NONE); T(!core_close, "for good"); }
}
/* re-check N1: only a press that started with the pack open, and saw it stay open, closes. The real debounce and core are in test_webctl.c */
static void starts(void) {
    for (int s = PC_PRE_GATE; s <= PC_OPENING; s++) { reset(); core.state = (pc_state_t)s; down(); core.state = PC_READY; T(!tick(BTN_SHORT).closing && !core_close, "went down before the pack opened: no close"); lock_ok = true; tick(BTN_NONE); T(!core_close, "nor kept"); press(); T(!core_close, "nor does a press right after"); rest(); press(); T(core_close, "a press 1 s later closes"); }
    reset(); flt(E_PRE, E_NONE); down(); core.state = PC_READY; tick(BTN_SHORT); T(core_close, "a press that started in FAULT may close once it is cleared");
    reset(); down(); ci.btn_down = true; core.state = PC_CLOSED; tick(BTN_NONE); core.state = PC_READY; ci.btn_down = false; tick(BTN_SHORT); T(!core_close, "closed and opened again during the press: no close");
    reset(); ci.btn_down = true; tick(BTN_NONE); ci.btn_down = false; tick(BTN_SHORT); T(!core_close, "down at the first tick after a boot: no close"); tick(BTN_NONE); press(); T(core_close, "the next one closes");
    reset(); core.state = PC_CLOSED; down(); core.state = PC_READY; ci.btn_down = true; t += 1000; tick(BTN_NONE); ci.btn_down = false; tick(BTN_SHORT); T(!core_close, "held across a slow pass of the main loop: still the same press");
    reset(); down(); tick(BTN_NONE); ci.btn_down = true; tick(BTN_NONE); ci.btn_down = false; tick(BTN_SHORT); T(core_close, "a bounce does not spoil a good press");
    for (int g = 0; g <= 1500; g += g >= 970 && g < 1030 ? 10 : 97) { reset(); core.state = PC_CLOSED; tick(BTN_NONE); core.state = PC_READY; const uint32_t a = t; if (g > 10) { t = a + (uint32_t)g - 20; tick(BTN_NONE); } t = a + (uint32_t)g - 10; ci.btn_down = true; tick(BTN_NONE); ci.btn_down = false; tick(BTN_SHORT); T(core_close == (g >= 1000), "a press closes only when it starts 1 s after the pack was last active"); }
    reset(); core.state = PC_CLOSED; tick(BTN_NONE); core.state = PC_READY; rest(); t += 0xFFFFFFFFu - 1500; press(); T(core_close, "49.7 days later the clock has wrapped: still fine");
    reset(); t = 0xFFFFFFFFu - 300; core.state = PC_CLOSED; tick(BTN_NONE); core.state = PC_READY; for (int k = 0; k < 40; k++) tick(BTN_NONE); press(); T(!core_close, "a wrap inside the 1 s: still too soon"); rest(); press(); T(core_close, "then it closes");
}
/* the two timings that only an exact tick shows, with the real core (pack_core.c) under ctl_tick */
static pc_in_t rin; static uint8_t routs;
static void core_real(void *c, bool cl, bool off, bool web) { (void)c; (void)web; rin.now_ms = t; rin.close_press = cl; rin.off_press = off; if (cl) core_close = true; routs = pc_step(&core, &rin).outs; rin.x2_low = routs & OUT_GV14_EN; }
static ctl_out_t rt(bool dn, st_btn_ev_t e) {
    ctl_io_t io = IO; io.core = core_real; rin.load_mv = core.state == PC_READY || core.state == PC_FAULT ? 0 : core.state == PC_PRE_WAIT ? 8000 : core.state == PC_PRECHARGE ? 13000 : rin.load_mv;
    t += 10; ci.now_ms = t; ci.btn_down = dn; ci.ev = e; return ctl_tick(&ct, &ci, &io);
}
static void rreset(void) { reset(); core_close = false; rin = (pc_in_t){.sample_ok = true, .cell_mv = {3300, 3300, 3300, 3300}, .stack_mv = 13200, .shunt_ok = true, .cell_dc = {250, 250, 250, 250, 250}, .board_dc = 300, .step_a = 175, .soc_pct = -1, .selftest_ok = true}; for (int i = 0; i < 5; i++) rt(false, BTN_NONE); }
static void rpress(void) { for (int i = 0; i < 3; i++) rt(true, BTN_NONE); ci.held = true; for (int i = 0; i < 9; i++) rt(true, BTN_NONE); ci.held = false; rt(false, BTN_SHORT); }
static bool rrun(pc_state_t s) { for (int i = 0; i < 400 && core.state != s; i++) rt(false, BTN_NONE); return core.state == s; }
static void exact(void) {
    /* the button goes down d ticks after the tick in which the core itself goes from active to idle (d <= 0: while it was still active) */
    for (int how = 0; how < 2; how++) for (int d = -3; d <= 102; d += d == 3 ? 95 : 1) {   /* 0: a trip from CLOSED, cleared during the press; 1: a BQ alert during precharge goes straight back to READY */
        rreset(); rpress(); T(rrun(how ? PC_PRE_WAIT : PC_CLOSED), "under way"); for (int i = 0; !how && i < 10; i++) rt(false, BTN_NONE);
        core_close = false; const pc_state_t was = core.state; const int last = d < 0 ? 12 : d + 12;
        for (int k = -3; k <= last; k++) {
            if (k == 0) { T(core.state == was, "active until this tick"); if (how) rin.bq_any = true; else rin.shunt_ok = false; }
            rt(k >= d, BTN_NONE); if (k == 0) { T(core.state == (how ? PC_READY : PC_FAULT), "active to idle within one tick"); rin.bq_any = false; rin.shunt_ok = true; }
            if (k == last - 6 && !how) T(pc_clear(&core), "cleared during the press"); }
        rt(false, BTN_SHORT); T(core_close == (d >= 100) && (core.state != PC_READY) == (d >= 100), "a press closes only when it starts 1 s after the tick in which the pack stopped being active"); }
    /* a second short press whose event comes g ms after the first one's (its contact 100 ms earlier), the lock busy until then. The button was last debounced down 10 ms before the first event, so the 1 s is over at g = 1090 */
    for (int g = 260; g <= 1140; g += g == 340 ? 620 : 10) for (int busy = 0; busy < 2; busy++) {
        rreset(); lock_ok = false; rpress(); T(!core_close, "lock busy: kept"); for (int k = 10; k < g; k += 10) rt(k >= g - 100, BTN_NONE);
        lock_ok = !busy; rt(false, BTN_SHORT); T(core_close == (g >= 1090 && !busy), "under 1 s the second press drops the first and does nothing, after it it is a press of its own"); lock_ok = true; rt(false, BTN_NONE); T(core_close == (g >= 1090), "or is kept in its turn"); T(rrun(PC_CLOSED) == (g >= 1090), "through to CLOSED"); }
    /* review 3 m2: a website open still pending in the tick in which a press asks to close. The 1 s rule keeps the two apart in time (the open's view is at most 0.5 s old and it waits 0.3 s), so the state is set by hand */
    for (int busy = 0; busy < 2; busy++) {
        rreset(); for (int i = 0; i < 10; i++) rt(true, BTN_NONE); ex.phase = WC_PENDING; ex.cmd = WC_OPEN; ex.t = t; lock_ok = !busy; rt(false, BTN_SHORT); T(!core_close, "nothing closes while an open is pending, seen or not");
        lock_ok = true; for (int i = 0; i < 40; i++) rt(false, BTN_NONE); T(!core_close && core.state == PC_READY, "nor later"); }
}
/* opening is the safe direction: no harmless change refuses it (review 2 M2). Close and clear still die */
static void open_holds(void) {
    const pc_state_t from[] = {PC_PRE_GATE, PC_PRE_WAIT, PC_PRECHARGE, PC_CLOSING};
    for (int i = 0; i < 4; i++) { reset(); core.state = from[i]; tick(BTN_NONE); T(wc_arm(&ex, WC_OPEN, "x", K, t) == WC_OK, "armed while closing"); core.state = PC_CLOSED; tick(BTN_NONE); T(wc_confirm(&ex, WC_OPEN, K, t) == WC_OK, "confirmed once closed"); tick(BTN_NONE); T(core_off, "opens"); }
    reset(); core.state = PC_PRECHARGE; tick(BTN_NONE); T(ask(WC_OPEN, "x"), "asked"); core.state = PC_CLOSED; tick(BTN_NONE); T(core_off, "closed between confirm and tick: opens");
    reset(); core.state = PC_CLOSED; tick(BTN_NONE); wc_arm(&ex, WC_OPEN, "x", K, t); for (int i = 0; i < 100; i++) { ci.btn_down = i & 1; tick(i % 7 ? BTN_NONE : BTN_LONG); } T(wc_confirm(&ex, WC_OPEN, K, t) == WC_OK, "a chattering button lead does not block the confirm"); ci.btn_down = !ci.btn_down; tick(BTN_LONG); T(core_off, "nor the open");
    reset(); core.state = PC_CLOSED; tick(BTN_NONE); wc_arm(&ex, WC_OPEN, "x", K, t); core.state = PC_READY; tick(BTN_NONE); T(wc_confirm(&ex, WC_OPEN, K, t) == WC_R_NOT_CLOSED, "already open: wc_check still refuses");
    reset(); core.state = PC_CLOSED; tick(BTN_NONE); wc_arm(&ex, WC_OPEN, "x", K, t); t += WC_ARM_MS; tick(BTN_NONE); T(wc_confirm(&ex, WC_OPEN, K, t) == WC_R_CODE, "12 s still ends the code");
    reset(); core.state = PC_CLOSED; tick(BTN_NONE); ask(WC_OPEN, "x"); t += WC_PEND_MS; tick(BTN_NONE); T(!core_off, "300 ms still ends the request");
    reset(); tick(BTN_NONE); wc_arm(&ex, WC_CLOSE, "READY", K, t); ci.btn_down = true; tick(BTN_NONE); ci.btn_down = false; tick(BTN_NONE); T(wc_confirm(&ex, WC_CLOSE, K, t) == WC_R_CHANGED, "close: a button bounce still kills the code");
    reset(); flt(E_PRE, E_NONE); tick(BTN_NONE); wc_arm(&ex, WC_CLEAR, "E_PRE-none", K, t); ci.btn_down = true; tick(BTN_NONE); T(wc_confirm(&ex, WC_CLEAR, K, t) == WC_R_CHANGED, "clear: the same");
    reset(); tick(BTN_NONE); ask(WC_CLOSE, "READY"); ci.btn_down = true; tick(BTN_NONE); T(!core_close, "close: and the request");
}
/* the tick's clock is read before the lock: the HTTP task's may be ahead (review 2 m1) */
static void skew(void) {
    const uint32_t at[] = {5000, 0xFFFFFFFEu, 0xFFFFFFFFu, 0};
    for (int i = 0; i < 4; i++) for (uint32_t d = 1; d <= 499; d += d < 3 ? 1 : 496) {
        reset(); t = at[i] - 10; tick(BTN_NONE); T(wc_arm(&ex, WC_CLOSE, "READY", K, t + d) == WC_OK, "armed after the tick read its clock"); ci.now_ms = t; ctl_tick(&ct, &ci, &IO); T(wc_confirm(&ex, WC_CLOSE, K, t + d) == WC_OK, "the code lives"); ci.now_ms = t; ctl_tick(&ct, &ci, &IO); T(core_close, "and so does the request"); }
    reset(); tick(BTN_NONE); wc_arm(&ex, WC_CLOSE, "READY", K, t); const uint32_t a = t; t = a + WC_ARM_MS - 10; tick(BTN_NONE); T(ex.armed == WC_NONE, "12 s: erased"); t = a - 11; tick(BTN_NONE); T(wc_confirm(&ex, WC_CLOSE, K, a) == WC_R_CODE, "one wrap later (49.7 days), just under its own time: still dead");
    reset(); tick(BTN_NONE); wc_arm(&ex, WC_CLOSE, "READY", K, t); t = t + WC_ARM_MS; tick(BTN_NONE); T(ex.armed == WC_NONE, "over 12 s: erased"); reset(); tick(BTN_NONE); wc_arm(&ex, WC_CLOSE, "READY", K, t); t -= WC_SKEW_MS + 10; tick(BTN_NONE); T(ex.armed == WC_CLOSE, "500 ms ahead: age 0"); t -= 11; tick(BTN_NONE); T(ex.armed == WC_NONE, "501 ms ahead is not skew: erased");
}
/* 1 = before the tick reads its inputs, 2 = after that and before the lock, 3 = right after the lock is given back, 4 = in the core before it publishes, 5 = after */
static bool lk_ota(void *c, bool w) { if (!depth) ota_try(2); return lk(c, w); }
static void ul_ota(void *c) { ul(c); ota_try(3); }
static void core_ota(void *c, bool cl, bool off, bool web) { corefn(c, cl, off, web); const bool act = core.state != PC_READY && core.state != PC_FAULT; ota_try(4); if (lock_ok) { pub = core.state; mark = false; } overlap |= act && ota; ota_try(5); overlap |= act && ota; }
static void updates(void) {
    ctl_io_t io = IO; io.lock = lk_ota; io.unlock = ul_ota; io.core = core_ota;
    for (int web = 0; web < 2; web++) for (int when = 0; when <= 5; when++) for (int busy = 0; busy < 2; busy++) {
        const char *why = ""; reset(); if (web) { tick(BTN_NONE); ask(WC_CLOSE, "READY"); } else down(); ota_at = when; ota_try(1); t += 10; ci.now_ms = t; ci.ota_busy = ota; ci.ev = web ? BTN_NONE : BTN_SHORT; lock_ok = !busy; ctl_tick(&ct, &ci, &io); ci.ev = BTN_NONE;
        for (int i = 0; i < 4; i++) { t += 10; ci.now_ms = t; ci.ota_busy = ota; lock_ok = i > 0; ctl_tick(&ct, &ci, &io); }
        T(!overlap, "an update and a close never run together"); T(ota || core.state == PC_PRE_GATE, "one of them wins"); T(!(when == 0) || core.state == PC_PRE_GATE, "no update: closes"); T(!(when == 1 || when == 2) || (ota && core.state == PC_READY), "the update was first: no close"); T(!(when >= 3 && !busy) || !ota, "the close was first: no update");
        if (web && when == 2 && !busy) { lock_ok = true; T(wc_poll(&ex, t, &why) == WC_REFUSED && strstr(why, "update"), "and the website says why"); } }
    T(bad_order == 0, "marked with the lock held");
}
static int pumps; static void setfn(void *c, uint8_t o, bool on) { (void)c; (void)o; if (on) pumps++; }
static void dl(void *c, int ms) { (void)c; (void)ms; } static uint8_t inp(void *c) { (void)c; return OPEN_IN; }
static void retry(void) {
    reset(); hal.set = setfn; hal.delay_ms = dl; hal.inputs = inp; T(!st_retry_needed(&rep) && !ctl_retry(&hal, &rep, &IO) && claims == 0, "precharge tested: nothing claimed, so no code dies");
    for (int p = ST_P1; p <= ST_P3; p++) { rep.r[p] = ST_NOT_TESTED; }
    rep.r[ST_P4L] = ST_NOT_TESTED; rep.latched = true; T(!ctl_retry(&hal, &rep, &IO) && claims == 0, "latched: nothing claimed");
    rep.latched = false; T(st_retry_needed(&rep), "needed"); claim_ok = false; pumps = 0; T(!ctl_retry(&hal, &rep, &IO) && claims == 1 && releases == 0 && pumps == 0, "an update holds the job: nothing driven"); claim_ok = true; ctl_retry(&hal, &rep, &IO); T(claims == 2 && releases == 1, "claimed, run, given back");
}
static void hold(void) { ctl_in_t h = ci; h.ev = BTN_NONE; h.now_ms = t; h.btn_down = false; ctl_button(&ct, &h); h.btn_down = true; ctl_button(&ct, &h); h.btn_down = false; h.ev = BTN_LONG; ctl_button(&ct, &h); }   /* a whole long press, with what is latched now */
static bool letgo(uint8_t in, st_cmd_t k) { ci.now_ms = t; ci.ev = BTN_LONG; const bool r = ctl_clears(&ct, &ci, in, k, &IO); ci.ev = BTN_NONE; return r; }
static bool btn(uint8_t in, st_cmd_t k) { hold(); return letgo(in, k); }
static bool web(const char *seen) { tick(BTN_NONE); if (!ask(WC_CLEAR, seen)) return false; if (tick(BTN_NONE).web != WC_CLEAR) return false; return ctl_clears(&ct, &ci, OPEN_IN, K0, &IO); }
static void clears(void) {
    const char *why = ""; const st_code_t cs[][2] = {{E_PRE, E_NONE}, {E_NONE, E_SPI}, {E_OC, E_BOOT}, {E_BQ, E_NONE}, {E_NONE, E_BQ}, {E_BQ, E_BQ}}; const char *sn[] = {"E_PRE-none", "none-E_SPI", "E_OC-E_BOOT", "E_BQ-none", "none-E_BQ", "E_BQ-E_BQ"};
    for (int i = 0; i < 6; i++) {
        reset(); flt(cs[i][0], cs[i][1]); T(btn(OPEN_IN, K0) && still(E_NONE, E_NONE) && rep.r[ST_B1a] == ST_NOT_TESTED && !ctl_close_allowed(&hal, &rep), "button: cleared, every check back to not tested, so no close before the self-test");
        T(claims == 1 && latched_at_claim && releases == 0 && alarms == 1 && said_ok && !strcmp(said_src, "button"), "button: job claimed before the fault is wiped, and kept");
        reset(); flt(cs[i][0], cs[i][1]); T(web(sn[i]) && still(E_NONE, E_NONE), "website: cleared"); T(claims == 1 && latched_at_claim && !answered_at_claim && releases == 0 && !strcmp(said_src, "web"), "website: job claimed first, answered after"); T(wc_poll(&ex, t, &why) == WC_ACCEPTED && strstr(why, "self-test"), "website: answer");
        T(core.state == PC_READY && !core_close, "a clear never closes");
        reset(); flt(cs[i][0], cs[i][1]); claim_ok = false; T(!btn(OPEN_IN, K0) && still(cs[i][0], cs[i][1]) && alarms == 0 && releases == 0 && strstr(said, "update"), "button: an update holds the job: refused, the fault stays");
        reset(); flt(cs[i][0], cs[i][1]); claim_ok = false; T(!web(sn[i]) && still(cs[i][0], cs[i][1]) && alarms == 0, "website: the same"); T(wc_poll(&ex, t, &why) == WC_REFUSED && strstr(why, "update"), "website: told why");
        for (int g = 0; g < 6; g++) {   /* an output commanded or read on */
            reset(); flt(cs[i][0], cs[i][1]); st_cmd_t k = K0; uint8_t in = OPEN_IN; if (g == 0) k.gv14 = true; if (g == 1) k.pre = true; if (g == 2) k.chg_rly = true; if (g == 3) in &= (uint8_t)~IN_SNS_GV14; if (g == 4) in &= (uint8_t)~IN_SNS_RLY; if (g == 5) in |= IN_GV14_EN_RB;
            T(!btn(in, k) && still(cs[i][0], cs[i][1]) && !claims, "anything on: refused, the fault stays"); }
        if (i >= 3) for (int q = 0; q < 5; q++) { reset(); flt(cs[i][0], cs[i][1]); if (q < 4) cell[q] = 2999; else smp_ok = false; T(!btn(OPEN_IN, K0) && still(cs[i][0], cs[i][1]) && !claims, "E_BQ, a cell at 2.999 V or no sample: refused"); reset(); flt(cs[i][0], cs[i][1]); tick(BTN_NONE); ask(WC_CLEAR, sn[i]); tick(BTN_NONE); if (q < 4) cell[q] = 2999; else smp_ok = false;
            T(!ctl_clears(&ct, &ci, OPEN_IN, K0, &IO) && still(cs[i][0], cs[i][1]) && !claims, "website: the same, from a fresh sample"); }
        else { reset(); flt(cs[i][0], cs[i][1]); cell[0] = 2500; T(btn(OPEN_IN, K0), "the 3.00 V rule is for E_BQ only"); }
    }
    const st_code_t x[][2] = {{E_X2, E_NONE}, {E_NONE, E_X2}, {E_X2, E_SPI}, {E_PRE, E_X2}};
    for (int i = 0; i < 4; i++) { reset(); flt(x[i][0], x[i][1]); T(!btn(OPEN_IN, K0) && still(x[i][0], x[i][1]) && !claims && strstr(said, "E_X2"), "E_X2 in either latch: never"); }
    reset(); T(!btn(OPEN_IN, K0) && !claims && !says, "nothing latched: a long press does nothing");
    reset(); rep.latched = true; rep.fault = E_SPI; hold(); core.state = PC_OPENING; T(!letgo(OPEN_IN, K0) && rep.latched && !claims, "contactor in use: refused, whatever the outputs read");
    /* between tick and clear */
    reset(); flt(E_PRE, E_NONE); tick(BTN_NONE); ask(WC_CLEAR, "E_PRE-none"); tick(BTN_NONE); ci.ev = BTN_SHORT; T(!ctl_clears(&ct, &ci, OPEN_IN, K0, &IO) && still(E_PRE, E_NONE), "a button event in the same pass wins"); ci.ev = BTN_NONE; T(!ctl_clears(&ct, &ci, OPEN_IN, K0, &IO), "and the request is gone");
    reset(); flt(E_PRE, E_NONE); tick(BTN_NONE); ask(WC_CLEAR, "E_PRE-none"); tick(BTN_NONE); rep.latched = true; rep.fault = E_BOOT; T(!ctl_clears(&ct, &ci, OPEN_IN, K0, &IO) && still(E_PRE, E_BOOT), "a second latch in the same pass: refused");
    reset(); flt(E_PRE, E_NONE); tick(BTN_NONE); ask(WC_CLEAR, "E_PRE-none"); tick(BTN_NONE); ci.now_ms += WC_ACT_MS; T(!ctl_clears(&ct, &ci, OPEN_IN, K0, &IO) && still(E_PRE, E_NONE), "1 s later: refused");
    reset(); flt(E_PRE, E_NONE); tick(BTN_NONE); ask(WC_CLEAR, "E_PRE-none"); tick(BTN_NONE); T(btn(OPEN_IN, K0) && claims == 1 && says == 2 && !said_ok, "button and website together: one clear, one claim, the website refused");
    reset(); flt(E_PRE, E_NONE); web("E_PRE-none"); says = 0; T(!ctl_clears(&ct, &ci, OPEN_IN, K0, &IO) && says == 0, "a website clear runs once"); wc_poll(&ex, t, &why);
    reset(); core.state = PC_CLOSED; tick(BTN_NONE); ask(WC_OPEN, "x"); tick(BTN_NONE); tick(BTN_NONE); wc_poll(&ex, t, &why); flt(E_PRE, E_NONE); tick(BTN_NONE); ask(WC_CLEAR, "E_PRE-none"); tick(BTN_NONE); tick(BTN_NONE); T(wc_poll(&ex, t, &why) == WC_WAIT, "an earlier command's answer is never given for a clear still to run");
    reset(); ct.core = NULL; ct.wc = NULL; flt(E_NONE, E_SPI); T(btn(OPEN_IN, K0) && !rep.latched, "build without the core: the button clears the self-test latch");
    reset(); flt(E_PRE, E_NONE); tick(BTN_NONE); ask(WC_CLEAR, "E_PRE-none"); tick(BTN_NONE); ci.btn_down = true; T(!ctl_clears(&ct, &ci, OPEN_IN, K0, &IO) && still(E_PRE, E_NONE), "lid button pressed since the tick: the clear is refused where it runs");
    T(depth == 0, "every lock given back");
}
/* review 3 M2: a long press clears only the fault it started with, never one that came while someone held the button in alarm */
static void alarm_hold(void) {
    for (int k = 0; k < 8; k++) {
        reset(); core.state = k == 2 || k >= 5 ? PC_READY : PC_CLOSED; tick(BTN_NONE); if (k == 5) flt(E_NONE, E_BQ); if (k == 6 || k == 7) flt(E_PRE, E_NONE);
        if (k == 1) flt(E_PRE, E_NONE);                              /* 1: the trip is there when the button goes down, but only just */
        if (k == 3) { flt(E_PRE, E_NONE); t += CTL_REST_MS - 20; }   /* 3: 990 ms */
        if (k == 4) { flt(E_PRE, E_NONE); t += CTL_REST_MS - 10; }   /* 4: 1 s */
        ci.btn_down = true; tick(BTN_NONE); if (k == 0) flt(E_PRE, E_NONE);   /* 0: it trips in the tick in which the button goes down */
        if (k == 2) flt(E_NONE, E_SPI);                              /* 2: a self-test latch during the press */
        if (k == 5) rep.fault = E_SPI;                               /* 5: another fault than the one it started with */
        if (k == 6) rep.latched = true;                              /* 6: a second fault on top */
        if (k == 7) core.fault = E_OC;                               /* 7: another core fault than the one it started with */
        t += 4000; tick(BTN_NONE); ci.btn_down = false; tick(BTN_LONG); for (int i = 0; i < 50; i++) tick(BTN_NONE);   /* the rest of the main loop's pass */
        const bool ok = letgo(OPEN_IN, K0); T(ok == (k == 4) && claims == (k == 4), "cleared only when this fault was there at the start, 1 s after the pack was active");
        if (!ok) { rest(); ci.btn_down = true; tick(BTN_NONE); ci.btn_down = false; tick(BTN_LONG); T(letgo(OPEN_IN, K0), "a new long press clears it"); } }
    reset(); flt(E_PRE, E_NONE); claim_ok = false; hold(); T(!letgo(OPEN_IN, K0) && says == 1, "refused"); claim_ok = true; T(!letgo(OPEN_IN, K0) && says == 1 && still(E_PRE, E_NONE), "a long press is used once");
    reset(); flt(E_PRE, E_NONE); tick(BTN_NONE); ci.btn_down = true; tick(BTN_NONE); ci.btn_down = false; tick(BTN_LONG); tick(BTN_SHORT); T(!letgo(OPEN_IN, K0) && !claims, "a newer press in the same pass counts instead");
}
/* review 4 m1: a self-test blocks the main task for seconds. k 0: the button went down before it, 1: during it (seen first in the tick after), 2: right after it, 3: after 1 s of rest. Then the release, as a short or a long press */
static void job_press(void) {
    for (int k = 0; k < 4; k++) for (int lg = 0; lg < 2; lg++) {
        reset(); if (lg) flt(E_PRE, E_NONE); tick(BTN_NONE); tick(BTN_NONE); if (k == 0) { ci.btn_down = true; tick(BTN_NONE); }
        t += 4000; ci.jobs++; ci.btn_down = k < 2; tick(BTN_NONE); if (k == 3) rest(); ci.btn_down = true; tick(BTN_NONE); deb(); ci.btn_down = true; tick(BTN_NONE); ci.btn_down = false; tick(lg ? BTN_LONG : BTN_SHORT);
        const bool did = lg ? letgo(OPEN_IN, K0) : core_close; T(did == (k == 3), "a press from before or during a self-test, or within 1 s after it, neither closes nor clears");
        if (!did) for (int w = 0; w < 2; w++) { if (w) rest(); down(); deb(); tick(lg ? BTN_LONG : BTN_SHORT); T((lg ? letgo(OPEN_IN, K0) : core_close) == w, "the next press does, once the button has been up for 1 s"); } }
    /* review 4 m3: only the long class clears */
    reset(); flt(E_PRE, E_NONE); tick(BTN_NONE); ci.btn_down = true; tick(BTN_NONE); ci.btn_down = false; tick(BTN_OFF); T(!letgo(OPEN_IN, K0) && !claims && still(E_PRE, E_NONE), "a 10 to 30 s hold switches off, it clears nothing");
    /* review 4 M1: contact while the rest runs starts it again */
    for (int g = 980; g <= 1010; g += 10) { reset(); core.state = PC_CLOSED; tick(BTN_NONE); core.state = PC_READY; t += 600; ci.btn_down = true; tick(BTN_NONE); const uint32_t a = t; ci.btn_down = false; tick(BTN_NONE); t = a + (uint32_t)g - 10; ci.btn_down = true; tick(BTN_NONE); ci.btn_down = false; tick(BTN_SHORT); T(core_close == (g >= 1000), "1 s with the button up, not 1 s from the opening"); }
    /* re-check 2 M1: a debounced press starts the 1 s from a pack at rest too; a contact too short to be debounced only does so while the 1 s runs */
    for (int k = 0; k < 2; k++) for (int g = 980; g <= 1010; g += 10) { reset(); down(); if (k) deb(); tick(BTN_NONE); const uint32_t a = t - 10; t = a + (uint32_t)g - 10; ci.btn_down = true; tick(BTN_NONE); ci.btn_down = false; tick(BTN_SHORT); T(core_close == (!k || g >= 1000), "1 s with the button up after any press, on a pack at rest as well"); }
}
/* E_BQ recovers for our sample and falls again for st_clear_checked's own */
static int nth; static bool hs2(void *c, st_sample_t *s) { (void)c; memset(s, 0, sizeof *s); for (int i = 0; i < 4; i++) s->cell_mv[i] = nth ? 2900 : 3300; nth++; return true; }
static void relapse(void) { reset(); flt(E_PRE, E_BQ); hal.sample = hs2; nth = 0; T(!btn(OPEN_IN, K0) && still(E_PRE, E_BQ) && claims == 1 && releases == 1 && alarms == 0, "refused after the claim: the job is given back and both latches stay"); }

static char trace[16]; static const char *body; static size_t pos, step; static bool auth_ok; static int arm_r, conf_r; static char g_cmd[16], g_arg[40];
static void tr(char c) { const size_t l = strlen(trace); if (l < sizeof trace - 1) { trace[l] = c; trace[l + 1] = 0; } }
static bool au(void *c) { (void)c; tr('a'); return auth_ok; }
static bool uask(void) { return wc_arm_v(&ex, WC_UNLOCK, "LOCKED", 3000, 10000, K, t) == WC_OK && wc_confirm(&ex, WC_UNLOCK, K, t) == WC_OK; }
static void locked(void) {                                           /* round 6 N */
    const char *why = ""; reset(); ci.locked = ci.measure = true; tick(BTN_NONE); T(!ask(WC_CLOSE, "READY"), "locked: no website close (a button close is refused by the core, which says why)");
    acts = 0; T(uask() && tick(BTN_NONE).web == WC_UNLOCK && !core_close && !core_off && acts == 0, "unlock taken: nothing driven, nothing done inside the 10 ms part");
    T(!ctl_clears(&ct, &ci, OPEN_IN, K0, &IO) && acts == 1 && act_c == WC_UNLOCK && act_a == 3000 && act_b == 10000 && !claims && !alarms, "done at the end of the pass with its numbers; no self-test, nothing cleared"); T(wc_poll(&ex, t, &why) == WC_ACCEPTED && !strcmp(why, "did"), "its own answer"); T(!ctl_clears(&ct, &ci, OPEN_IN, K0, &IO) && acts == 1, "once");
    act_ok = false; T(uask() && tick(BTN_NONE).web == WC_UNLOCK, "again"); ctl_clears(&ct, &ci, OPEN_IN, K0, &IO); T(acts == 2 && wc_poll(&ex, t, &why) == WC_REFUSED, "it could not be stored: refused"); act_ok = true;
    flt(E_RLY, E_OC); tick(BTN_NONE); T(uask() && tick(BTN_NONE).web == WC_UNLOCK && !ctl_clears(&ct, &ci, OPEN_IN, K0, &IO) && acts == 3 && still(E_RLY, E_OC), "unlocking clears no fault"); wc_poll(&ex, t, &why);
    T(ask(WC_CLEAR, "E_RLY-E_OC") && tick(BTN_NONE).web == WC_CLEAR && ctl_clears(&ct, &ci, OPEN_IN, K0, &IO) && acts == 3 && ci.locked, "a clear doesn't unlock"); wc_poll(&ex, t, &why);
    reset(); ci.locked = ci.measure = true; tick(BTN_NONE); T(uask() && tick(BTN_NONE).web == WC_UNLOCK, "taken"); ci.locked = ci.measure = false; ctl_clears(&ct, &ci, OPEN_IN, K0, &IO); T(acts == 3 && wc_poll(&ex, t, &why) == WC_REFUSED, "state changed before it ran: not done");
}

static bool sask(uint32_t ma, const char *seen) { return wc_arm_v(&ex, WC_STEP, seen, 0, ma, K, t) == WC_OK && wc_confirm(&ex, WC_STEP, K, t) == WC_OK; }
static void step_again(void) {
    const char *why = ""; reset(); ci.step_a = 150; ci.soc_pct = 50; ci.t_min_dc = 100; tick(BTN_NONE); acts = 0; act_ok = true;
    T(sask(175000, "150") && tick(BTN_NONE).web == WC_STEP && !core_close && !core_off && !acts, "step: nothing in the 10 ms part"); T(!ctl_clears(&ct, &ci, OPEN_IN, K0, &IO) && acts == 1 && act_c == WC_STEP && act_b == 175000 && !claims, "step: done at the end of the pass"); T(wc_poll(&ex, t, &why) == WC_ACCEPTED, "answered");
    T(sask(175000, "150") && tick(BTN_NONE).web == WC_STEP, "again"); ci.soc_pct = 19; ctl_clears(&ct, &ci, OPEN_IN, K0, &IO); T(acts == 1 && wc_poll(&ex, t, &why) == WC_REFUSED && !strcmp(why, wc_ref_name(WC_R_TOP)), "the numbers are judged once more where it runs");
    ci.soc_pct = 50; tick(BTN_NONE); T(sask(175000, "150") && tick(BTN_NONE).web == WC_STEP, "again"); ci.t_min_dc = -1; ctl_clears(&ct, &ci, OPEN_IN, K0, &IO); T(acts == 1 && wc_poll(&ex, t, &why) == WC_REFUSED, "a cell went under 0 C");
    reset(); ci.step_a = 40; core.state = PC_CLOSED; tick(BTN_NONE); T(!sask(80000, "40"), "output on: no step"); T(!ask(WC_AGAIN, "WAIT"), "not waiting: no charge again"); ci.again = true; tick(BTN_NONE); T(ask(WC_AGAIN, "WAIT") && tick(BTN_NONE).web == WC_AGAIN && !core_off, "charge again while closed: nothing opens"); ctl_clears(&ct, &ci, 0, K0, &IO); T(acts == 2 && act_c == WC_AGAIN && !claims && core.state == PC_CLOSED, "and it runs");
}

static int rc(void *c, char *b, size_t m) { (void)c; if (!strchr(trace, 'r')) tr('r'); size_t l = strlen(body) - pos; if (l > m) l = m; if (l > step) l = step; b[m] = 'Z'; memcpy(b, body + pos, l);   /* b[m]: the byte after the body is never clean on the target */ pos += l; return (int)l; }
static uint32_t g_a, g_b; static int ar(const char *c, const char *s, uint32_t a, uint32_t b, char code[17], const char **w) { tr('A'); g_a = a; g_b = b; snprintf(g_cmd, sizeof g_cmd, "%s", c); snprintf(g_arg, sizeof g_arg, "%s", s); *w = "no"; strcpy(code, "0123456789abcdef"); return arm_r; }
static int co(const char *c, const char *s, const char **w) { tr('C'); snprintf(g_cmd, sizeof g_cmd, "%s", c); snprintf(g_arg, sizeof g_arg, "%s", s); *w = "said"; return conf_r; }
static char out[256];
static int http(bool on, bool conf, const char *b, size_t len) { const ctl_http_t q = {.on = on, .authed = au, .recv = rc, .arm = ar, .confirm = co}; trace[0] = 0; body = b; pos = 0; out[0] = 0; return ctl_http(&q, conf, len, out, sizeof out); }
#define H(on, c, b) http(on, c, b, strlen(b))
static void web_gate(void) {
    auth_ok = true; step = 1000; const char *A = "cmd=clear&seen=E_OC-E_BOOT", *C = "cmd=close&code=0123456789abcdef";
    T(H(true, false, A) == 200 && !strcmp(trace, "arA") && !strcmp(g_cmd, "clear") && !strcmp(g_arg, "E_OC-E_BOOT") && !strcmp(out, "{\"ok\":true,\"code\":\"0123456789abcdef\",\"valid_s\":12}"), "arm: password, body, arm, code");
    T(H(true, true, C) == 200 && !strcmp(trace, "arC") && !strcmp(g_arg, "0123456789abcdef") && !strcmp(out, "{\"ok\":true,\"note\":\"said\"}"), "confirm");
    step = 1; T(H(true, true, C) == 200 && !strcmp(g_cmd, "close"), "a body in single bytes"); step = 1000;
    T(H(false, false, A) == 403 && !strcmp(trace, "") && strstr(out, "\"ok\":false"), "no real password in the build: refused before anything else");
    auth_ok = false; T(H(true, false, A) == 401 && !strcmp(trace, "a") && !strstr(out, "0123"), "wrong password: nothing read, nothing armed"); T(H(true, true, C) == 401 && !strcmp(trace, "a"), "nor confirmed"); T(http(true, false, "", 5000000) == 401, "wrong password comes before the length"); auth_ok = true;
    { const ctl_http_t q = {.on = true, .recv = rc, .arm = ar, .confirm = co}; trace[0] = 0; T(ctl_http(&q, true, 5, out, sizeof out) == 401 && !trace[0], "no password check wired: refused"); }
    T(http(true, false, "", 0) == 400 && !strcmp(trace, "a") && http(true, false, "", 97) == 400 && !strcmp(trace, "a") && http(true, false, "", 5000000) == 400 && !strcmp(trace, "a"), "no body or over 96 bytes: refused unread");
    { char b[98]; memset(b, 'x', 97); b[97] = 0; memcpy(b, "cmd=open&seen=x&", 16); b[96] = 0; T(H(true, false, b) == 200, "96 bytes: fine"); }
    T(http(true, false, "cmd=open", 30) == 0 && !strcmp(trace, "ar"), "body cut short: no answer, nothing asked");
    const char *bad[] = {"seen=READY", "cmd=close", "cmd=&seen=READY", "cmd=close&seen=", "cmd=toolongcmd&seen=x", "xcmd=close&seen=READY", "cmd=close&code=1", "cmd", "&&&", "cmd=close&seen=0123456789012345678901234567890123"};
    for (int i = 0; i < 10; i++) T(H(true, false, bad[i]) == 400 && !strcmp(trace, "ar"), "malformed body: refused");
    T(H(true, false, "cmds=close&cmd=open&seen=x") == 200 && !strcmp(g_cmd, "open"), "a longer key is not our key"); T(H(true, false, "abc=close&cmd=open&seen=x") == 200 && !strcmp(g_cmd, "open"), "another key is not our key");
    T(H(true, false, "cmd=unlock&seen=LOCKED&mv=4.05&a=10") == 200 && g_a == 4050 && g_b == 10000 && !strcmp(g_arg, "LOCKED"), "unlock: millivolts to uV, amperes to mA"); T(H(true, false, A) == 200 && g_a == 0 && g_b == 0, "no numbers for any other command");
    { static const char *const u[] = {"cmd=unlock&seen=LOCKED", "cmd=unlock&seen=LOCKED&mv=4", "cmd=unlock&seen=LOCKED&a=10", "cmd=unlock&seen=LOCKED&mv=&a=10", "cmd=unlock&seen=LOCKED&mv=4&a=x", "cmd=unlock&seen=LOCKED&mv=-4&a=10", "cmd=unlock&seen=LOCKED&mv=4%2C1&a=10"}; for (int i = 0; i < 7; i++) T(H(true, false, u[i]) == 400 && !strcmp(trace, "ar"), "unlock without two plain numbers: refused, nothing armed"); }
    T(H(true, false, "cmd=step&seen=40&a=80") == 200 && g_a == 0 && g_b == 80000 && H(true, false, "cmd=step&seen=40") == 400 && H(true, false, "cmd=step&seen=40&a=80A") == 400 && H(true, false, "cmd=again&seen=WAIT") == 200, "step needs its amperes");
    T(H(true, true, "cmd=close&seen=READY") == 400, "confirm without a code");
    arm_r = 1; T(H(true, false, A) == 409 && !strcmp(out, "{\"ok\":false,\"refused\":\"no\"}"), "arm refused: no code given out"); arm_r = 0; conf_r = 1; T(H(true, true, C) == 409 && strstr(out, "\"refused\":\"said\""), "confirm refused"); conf_r = 2; T(H(true, true, C) == 202 && strstr(out, "\"note\""), "result not known: 202"); conf_r = 0;
}
int main(void) { gate(); order(); every(); kept(); twice(); starts(); exact(); alarm_hold(); job_press(); open_holds(); skew(); updates(); retry(); clears(); relapse(); locked(); step_again(); web_gate(); printf("ctl: %d checks, %d failures\n", n, f); return f != 0; }
