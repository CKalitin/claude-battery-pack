/* core/pc_ctl.c: the code main.c and web.c call. Close gate, 10 ms order, the clear with both latches, and the HTTP request gate (spec/web-control.md, review 1). */
#include <stdio.h>
#include <string.h>
#include "../core/pc_ctl.h"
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
static const ctl_io_t IO = {.lock = lk, .unlock = ul, .core = corefn, .claim = claimfn, .release = rel, .alarm_clear = al, .say = say};
static const st_cmd_t K0;
#define OPEN_IN (IN_SNS_GV14 | IN_SNS_RLY)
static void reset(void) {
    pc_init(&core); memset(&ex, 0, sizeof ex); memset(&rep, 0, sizeof rep); for (int i = 0; i < ST_COUNT; i++) rep.r[i] = ST_PASS;
    memset(&hal, 0, sizeof hal); hal.button_held = hb; hal.sample = hs; ct = (ctl_t){.h = &hal, .r = &rep, .core = &core, .wc = &ex};
    held = false; smp_ok = lock_ok = claim_ok = true; for (int i = 0; i < 4; i++) cell[i] = 3300;
    samples = claims = releases = alarms = says = 0; t = 1000; memset(&ci, 0, sizeof ci); ci.sample_ok = true; for (int i = 0; i < 4; i++) ci.cell_mv[i] = 3300;
}
static ctl_out_t tick(st_btn_ev_t e) { t += 10; ci.now_ms = t; ci.ev = e; const ctl_out_t o = ctl_tick(&ct, &ci, &IO); ci.ev = BTN_NONE; return o; }
static bool ask(wc_cmd_t c, const char *seen) { return wc_arm(&ex, c, seen, K, t) == WC_OK && wc_confirm(&ex, c, K, t) == WC_OK; }
static void flt(st_code_t c, st_code_t s) { if (c != E_NONE) { core.state = PC_FAULT; core.fault = c; } if (s != E_NONE) { rep.latched = true; rep.fault = s; } }
static bool still(st_code_t c, st_code_t s) { return (c == E_NONE ? core.state == PC_READY : core.state == PC_FAULT && core.fault == c) && (s == E_NONE ? !rep.latched : rep.latched && rep.fault == s); }

static void gate(void) {
    reset(); T(ctl_close_allowed(&hal, &rep), "all passed: allowed");
    rep.r[ST_P1] = rep.r[ST_P2] = rep.r[ST_P3] = rep.r[ST_P4] = ST_NOT_TESTED; held = true;
    T(!ctl_close_allowed(&hal, &rep) && !rep.override_used && hal.button_held == hb, "untested precharge and a held button: refused, override not used, hal untouched");
    tick(BTN_SHORT); T(!core_close && core.state == PC_READY && !rep.override_used, "button close with the button down again: the override can't apply (B31)");
    T(!ask(WC_CLOSE, "READY"), "website close: not even armed");
    reset(); T(ask(WC_CLOSE, "READY") == false, "nothing before the first tick"); tick(BTN_NONE); T(ask(WC_CLOSE, "READY"), "asked"); rep.latched = true; rep.fault = E_SPI;
    T(tick(BTN_NONE).web == WC_NONE && !core_close, "a latch between request and tick blocks it");
    reset(); rep.latched = true; tick(BTN_SHORT); T(!core_close, "button close over a latch: the gate stops it before the core");
    reset(); T(tick(BTN_SHORT).closing && core_close && core.state == PC_PRE_GATE, "all good: the button closes");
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
    reset(); tick(BTN_NONE); ask(WC_CLOSE, "READY"); lock_ok = false; o = tick(BTN_NONE); T(o.web == WC_NONE && !core_close, "lock busy: the core still ticks, the request waits"); lock_ok = true; T(tick(BTN_NONE).web == WC_CLOSE, "taken in the next tick");
    reset(); core.state = PC_CLOSED; tick(BTN_NONE); ask(WC_OPEN, "x"); o = tick(BTN_NONE); T(o.off && core_off && !core_close && !strcmp(o.src, "web"), "website open");
    reset(); core.state = PC_CLOSED; ci.idle_off = true; o = tick(BTN_NONE); T(o.off && !core_web && !strcmp(o.src, "auto-off"), "auto-off named"); reset(); core.state = PC_CLOSED; o = tick(BTN_SHORT); T(o.off && !core_web && !strcmp(o.src, "button"), "button named");
    const struct { bool ctl_in_t_ota, unv, off; } b[3] = {{true, false, false}, {false, true, false}, {false, false, true}};
    for (int i = 0; i < 3; i++) { reset(); ci.ota_busy = b[i].ctl_in_t_ota; ci.ota_unverified = b[i].unv; ci.off_pending = b[i].off; tick(BTN_SHORT); T(!core_close, "update, unverified image or pending off: no button close"); T(!ask(WC_CLOSE, "READY"), "nor a website close"); }
    reset(); ci.job = true; tick(BTN_NONE); T(!ask(WC_CLOSE, "READY"), "job running: refused"); reset(); tick(BTN_NONE); wc_arm(&ex, WC_CLOSE, "READY", K, t); ci.jobs++; tick(BTN_NONE); T(wc_confirm(&ex, WC_CLOSE, K, t) == WC_R_CHANGED, "a job that ran in between kills the code");
    reset(); core.state = PC_FAULT; core.fault = E_BQ; ci.cell_mv[3] = 2999; tick(BTN_NONE); T(wc_check(&ex.v, WC_CLEAR) == WC_R_CELLS, "lowest cell reaches the view"); ci.cell_mv[3] = 3000; tick(BTN_NONE); T(wc_check(&ex.v, WC_CLEAR) == WC_OK, "3.000 V"); ci.sample_ok = false; tick(BTN_NONE); T(wc_check(&ex.v, WC_CLEAR) == WC_R_CELLS, "no sample");
    T(bad_order == 0, "the core never runs with the lock held");
}
static bool btn(uint8_t in, st_cmd_t k) { ci.now_ms = t; ci.ev = BTN_LONG; const bool r = ctl_clears(&ct, &ci, true, in, k, &IO); ci.ev = BTN_NONE; return r; }
static bool web(const char *seen) { tick(BTN_NONE); if (!ask(WC_CLEAR, seen)) return false; if (tick(BTN_NONE).web != WC_CLEAR) return false; return ctl_clears(&ct, &ci, false, OPEN_IN, K0, &IO); }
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
            T(!ctl_clears(&ct, &ci, false, OPEN_IN, K0, &IO) && still(cs[i][0], cs[i][1]) && !claims, "website: the same, from a fresh sample"); }
        else { reset(); flt(cs[i][0], cs[i][1]); cell[0] = 2500; T(btn(OPEN_IN, K0), "the 3.00 V rule is for E_BQ only"); }
    }
    const st_code_t x[][2] = {{E_X2, E_NONE}, {E_NONE, E_X2}, {E_X2, E_SPI}, {E_PRE, E_X2}};
    for (int i = 0; i < 4; i++) { reset(); flt(x[i][0], x[i][1]); T(!btn(OPEN_IN, K0) && still(x[i][0], x[i][1]) && !claims && strstr(said, "E_X2"), "E_X2 in either latch: never"); }
    reset(); T(!btn(OPEN_IN, K0) && !claims && strstr(said, "no fault"), "nothing latched");
    reset(); rep.latched = true; rep.fault = E_SPI; core.state = PC_OPENING; T(!btn(OPEN_IN, K0) && rep.latched && !claims, "contactor in use: refused, whatever the outputs read");
    /* between tick and clear */
    reset(); flt(E_PRE, E_NONE); tick(BTN_NONE); ask(WC_CLEAR, "E_PRE-none"); tick(BTN_NONE); ci.ev = BTN_SHORT; T(!ctl_clears(&ct, &ci, false, OPEN_IN, K0, &IO) && still(E_PRE, E_NONE), "a button event in the same pass wins"); ci.ev = BTN_NONE; T(!ctl_clears(&ct, &ci, false, OPEN_IN, K0, &IO), "and the request is gone");
    reset(); flt(E_PRE, E_NONE); tick(BTN_NONE); ask(WC_CLEAR, "E_PRE-none"); tick(BTN_NONE); rep.latched = true; rep.fault = E_BOOT; T(!ctl_clears(&ct, &ci, false, OPEN_IN, K0, &IO) && still(E_PRE, E_BOOT), "a second latch in the same pass: refused");
    reset(); flt(E_PRE, E_NONE); tick(BTN_NONE); ask(WC_CLEAR, "E_PRE-none"); tick(BTN_NONE); ci.now_ms += WC_ACT_MS; T(!ctl_clears(&ct, &ci, false, OPEN_IN, K0, &IO) && still(E_PRE, E_NONE), "1 s later: refused");
    reset(); flt(E_PRE, E_NONE); tick(BTN_NONE); ask(WC_CLEAR, "E_PRE-none"); tick(BTN_NONE); T(btn(OPEN_IN, K0) && claims == 1 && says == 2 && !said_ok, "button and website together: one clear, one claim, the website refused");
    reset(); flt(E_PRE, E_NONE); web("E_PRE-none"); says = 0; T(!ctl_clears(&ct, &ci, false, OPEN_IN, K0, &IO) && says == 0, "a website clear runs once"); wc_poll(&ex, t, &why);
    reset(); core.state = PC_CLOSED; tick(BTN_NONE); ask(WC_OPEN, "x"); tick(BTN_NONE); tick(BTN_NONE); wc_poll(&ex, t, &why); flt(E_PRE, E_NONE); tick(BTN_NONE); ask(WC_CLEAR, "E_PRE-none"); tick(BTN_NONE); tick(BTN_NONE); T(wc_poll(&ex, t, &why) == WC_WAIT, "an earlier command's answer is never given for a clear still to run");
    reset(); ct.core = NULL; ct.wc = NULL; flt(E_NONE, E_SPI); T(btn(OPEN_IN, K0) && !rep.latched, "build without the core: the button clears the self-test latch");
    T(depth == 0, "every lock given back");
}
/* E_BQ recovers for our sample and falls again for st_clear_checked's own */
static int nth; static bool hs2(void *c, st_sample_t *s) { (void)c; memset(s, 0, sizeof *s); for (int i = 0; i < 4; i++) s->cell_mv[i] = nth ? 2900 : 3300; nth++; return true; }
static void relapse(void) { reset(); flt(E_PRE, E_BQ); hal.sample = hs2; nth = 0; T(!btn(OPEN_IN, K0) && still(E_PRE, E_BQ) && claims == 1 && releases == 1 && alarms == 0, "refused after the claim: the job is given back and both latches stay"); }

static char trace[16]; static const char *body; static size_t pos, step; static bool auth_ok; static int arm_r, conf_r; static char g_cmd[16], g_arg[40];
static void tr(char c) { const size_t l = strlen(trace); if (l < sizeof trace - 1) { trace[l] = c; trace[l + 1] = 0; } }
static bool au(void *c) { (void)c; tr('a'); return auth_ok; }
static int rc(void *c, char *b, size_t m) { (void)c; if (!strchr(trace, 'r')) tr('r'); size_t l = strlen(body) - pos; if (l > m) l = m; if (l > step) l = step; b[m] = 'Z'; memcpy(b, body + pos, l);   /* b[m]: the byte after the body is never clean on the target */ pos += l; return (int)l; }
static int ar(const char *c, const char *s, char code[17], const char **w) { tr('A'); snprintf(g_cmd, sizeof g_cmd, "%s", c); snprintf(g_arg, sizeof g_arg, "%s", s); *w = "no"; strcpy(code, "0123456789abcdef"); return arm_r; }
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
    T(H(true, true, "cmd=close&seen=READY") == 400, "confirm without a code");
    arm_r = 1; T(H(true, false, A) == 409 && !strcmp(out, "{\"ok\":false,\"refused\":\"no\"}"), "arm refused: no code given out"); arm_r = 0; conf_r = 1; T(H(true, true, C) == 409 && strstr(out, "\"refused\":\"said\""), "confirm refused"); conf_r = 2; T(H(true, true, C) == 202 && strstr(out, "\"note\""), "result not known: 202"); conf_r = 0;
}
int main(void) { gate(); order(); clears(); relapse(); web_gate(); printf("ctl: %d checks, %d failures\n", n, f); return f != 0; }
