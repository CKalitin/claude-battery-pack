/* Behaviour tests of the real app_main and bringup_main on the model board. Every limit comes from ../spec/runtime-safety.md (rs), ota.md, web-control.md (wc) or bringup-fw.md (bu),
   with the paragraph next to it. A miss is a finding about the firmware: don't widen a limit to make it pass.
   usage: hosttest [-v] [-x] [-j N] [-t] FIRMWARE.so [name-prefix ...] [~name-to-skip ...]     -v trace, -x stop at the first failure, -t times */
#include "model.h"
#include "pack_core.h"
#include "st_cal.h"
#include "pc_hours.h"
#include <math.h>
#include <signal.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/time.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
static bool says(const char *t); static bool logs(const char *t);
#define TOKEN "hosttest-dummy-token"
static int fails; static char why[1000];
static void fail(const char *f, ...) __attribute__((format(printf, 1, 2)));
static void fail(const char *f, ...) { char b[400]; va_list a; va_start(a, f); vsnprintf(b, sizeof b, f, a); va_end(a); if (!fails++) snprintf(why, sizeof why, "%s (t %.3f s)", b, T / 1e6); }
#define CHECK(c, ...) do { if (!(c)) fail(__VA_ARGS__); } while (0)
#define NEED(c, ...) do { if (!(c)) { fail(__VA_ARGS__); return; } } while (0)      /* the rest makes no sense without it */
#define MSF(us) ((double)(us) / 1000.0)
/* run until c or ms are over; true if c */
#define UNTIL(c, ms) ({ const int64_t e_ = T + (int64_t)((ms) * 1000.0); while (!(c) && T < e_) run_us(200); (c); })
static bool is(const char *v) { return !strcmp(model_variant(), v); }
static char js[128]; static const char *live(const char *k) { if (http("GET", "/api/live", NULL, NULL) != 200) return "?"; json_get(k, js, sizeof js); return js; }
static const char *state(void) { return live("state"); }
static const char *fault(void) { http("GET", "/api/live", NULL, NULL); json_get("code", js, sizeof js); return js; }
static const char *st_fault(void) { http("GET", "/status", NULL, NULL); json_get("fault", js, sizeof js); return js; }
/* power on and wait for the website, 2 s more for the loop */
static bool boot(void) { if (is("neg")) hw.sh_sign = -1; esp_power_on(); if (!UNTIL(said("wifi: AP"), 20000)) { fail("no start in 20 s"); return false; } run_s(2.2); return true; }
static bool ready(void) { if (!boot()) return false; if (!said("close allowed: 1")) { fail("a healthy board fails its self-test: %.120s", strstr(log_text(), "selftest") ? strstr(log_text(), "selftest") : "?"); return false; } return true; }
static bool press_close(void) { pulse_button(300); return UNTIL(sig[S_CONTACT].on, 6000); }
static bool precharging(void) { if (!ready()) return false; sig_reset(); pulse_button(300); return UNTIL(sig[S_PRE_CUR].n_on >= 2 && T - sig[S_PRE_CUR].t_on > 50 * MS, 8000) && sig[S_PRE_CUR].on; }   /* 50 ms into the real precharge, after the gate's short pulse */
static bool closed(void) { if (!ready()) return false; if (!press_close()) { fail("a healthy pack doesn't close on a short press: %s", fault()); return false; } run_s(1.2); return true; }
static bool charging(void) { hw.ac = true; if (!closed()) return false; if (!UNTIL(sig[S_RELAY].on, 3000)) { fail("doesn't charge with mains present"); return false; } run_s(1); return true; }
/* the pin falls in lo..hi ms from now */
static void falls(sig_id s, double lo, double hi, const char *what) {
    NEED(sig[s].on, "%s: %s already off", what, SIG_NAME[s]); const int64_t t0 = T; UNTIL(!sig[s].on, hi + 200);
    if (sig[s].on) fail("%s: %s still on after %.0f ms (limit %.0f)", what, SIG_NAME[s], hi + 200, hi); else { const double d = MSF(sig[s].t_off - t0); CHECK(d <= hi && d >= lo, "%s: %s off after %.1f ms, limit %.0f to %.0f", what, SIG_NAME[s], d, lo, hi); } }
static void stays_open(double s, const char *what) { sig_reset(); run_s(s); CHECK(!sig[S_GV14_EN].n_on && !sig[S_GV14_EN].on && !sig[S_CONTACT].n_on, "%s: GV14_EN or the contactor came on again", what); }
static void no_close(const char *what) { sig_reset(); pulse_button(300); run_s(5); CHECK(!sig[S_GV14_EN].n_on && !sig[S_CONTACT].on, "%s: a press closes the contactor", what); }

/* ---- start, close, open ---- */
static void t_boot_healthy(void) {                          /* rs 4.1, B0: pulses of at most 50 us; nothing closes by itself */
    NEED(ready(), "start"); CHECK(sig[S_GV14_EN].n_on >= 1 && sig[S_CHG_RLY].n_on >= 1, "the self-test pulsed no coil"); 
    CHECK(sig[S_GV14_EN].max_on <= 51 && sig[S_CHG_RLY].max_on <= 51, "coil pulse %lld / %lld us, limit 50", (long long)sig[S_GV14_EN].max_on, (long long)sig[S_CHG_RLY].max_on);
    CHECK(!sig[S_CONTACT].n_on && !sig[S_RELAY].n_on, "contactor or relay moved during the start"); CHECK(sig[S_PRE_CUR].max_on <= 600 * MS, "precharge %.0f ms, limit 600", MSF(sig[S_PRE_CUR].max_on));
    hw.ac = true; sig_reset(); run_s(20); CHECK(!sig[S_GV14_EN].n_on && !sig[S_CHG_RLY].n_on && !sig[S_PRE_CUR].n_on, "an output came on without a request");
}
static void t_close_open(void) {                            /* rs 4 sequence, 2 states */
    NEED(ready(), "start"); sig_reset(); hw.r911_j = 0; hw.dv_close_max = 0; NEED(press_close(), "no close on a press");
    CHECK(hw.dv_close_max <= 1000, "closed over %.0f mV, limit 1000", hw.dv_close_max); CHECK(sig[S_PRE_CUR].n_on >= 2, "no open-fuse gate before the precharge (%d precharge pulses)", sig[S_PRE_CUR].n_on);
    const int64_t on = sig[S_GV14_EN].t_on; run_ms(100); CHECK(sig[S_PRE_EN1].t_off - on >= 20 * MS - 200, "precharge off %.1f ms after GV14_EN, at least 20", MSF(sig[S_PRE_EN1].t_off - on)); CHECK(!sig[S_PRE_EN1].on && !sig[S_PUMP].on, "precharge still on when closed");
    hw.load_a = 38; run_s(10); CHECK(sig[S_CONTACT].on, "opens under a 38 A load"); CHECK(!strcmp(state(), "CLOSED"), "state %s", js); hw.load_a = 0;
    hw.button = true; falls(S_GV14_EN, 0, 200, "short press opens"); run_ms(200); hw.button = false; CHECK(!sig[S_CONTACT].on, "contactor closed 20 ms after GV14_EN fell"); stays_open(10, "after opening"); CHECK(!strcmp(state(), "READY"), "state %s", js);
}
static void t_reclose(void) { NEED(closed(), "close"); pulse_button(300); run_s(3); NEED(!sig[S_CONTACT].on, "didn't open"); hw.dv_close_max = 0; CHECK(press_close(), "no second close"); CHECK(hw.dv_close_max <= 1000, "second close over %.0f mV", hw.dv_close_max); }
static void t_pre_short(void) {                             /* rs 4.3: 0.6 s, one retry, then latched. The gate refuses a dead short first */
    NEED(ready(), "start"); hw.bleed_ohm = 0.3; hw.bus = 0; run_s(1); sig_reset(); hw.r911_j = 0; pulse_button(300); run_s(12);
    CHECK(!sig[S_GV14_EN].n_on, "GV14_EN on into a short"); CHECK(sig[S_PRE_CUR].max_on <= 610 * MS, "precharge %.0f ms", MSF(sig[S_PRE_CUR].max_on)); CHECK(hw.r911_j <= 2 * 10.7, "R911 took %.1f J, limit 21.4", hw.r911_j); CHECK(strstr(fault(), "E_PRE"), "fault %s", js); }
static void t_pre_load(void) {                              /* bus reaches 3 V, then stays under B+ - 1 V: the time-out itself */
    NEED(ready(), "start"); hw.bleed_ohm = 60; run_s(3); sig_reset(); hw.r911_j = 0; pulse_button(300); run_s(20);
    CHECK(!sig[S_GV14_EN].n_on, "GV14_EN on with LOAD+ low"); CHECK(sig[S_PRE_CUR].max_on <= 620 * MS, "precharge %.0f ms, limit 600", MSF(sig[S_PRE_CUR].max_on)); CHECK(strstr(fault(), "E_PRE"), "fault %s", js); }
static void t_pre_open_fuse(void) { NEED(ready(), "start"); hw.f202_open = true; hw.bus = 0; run_s(2); sig_reset(); pulse_button(300); run_s(8); CHECK(!sig[S_GV14_EN].n_on, "closes on an open fuse"); CHECK(!strcmp(fault(), "E_PRE_OPEN"), "fault %s, not E_PRE_OPEN", js); }
static void t_pre_pump_stops(void) {                        /* rs 4 sequence 1: a stopped pump stays stopped; nothing queued */
    NEED(ready(), "start"); sig_reset(); pulse_button(300); NEED(UNTIL(sig[S_PRE_CUR].n_on >= 2 && sig[S_PRE_CUR].on && T - sig[S_PRE_CUR].t_on > 100 * MS, 8000), "no precharge"); hw.button = true; run_ms(200); hw.button = false; run_ms(150);
    CHECK(!sig[S_PRE_EN1].on && !sig[S_GV14_EN].on, "a press during the precharge doesn't stop it"); sig[S_PUMP].n_on = 0; run_s(1); CHECK(!sig[S_PUMP].on && !sig[S_PUMP].n_on, "the pump runs on after the precharge ended"); }
static void t_boot_part(int i) {                            /* one broken part at the start: refused, named, and no press closes. selftest-spec, rs G0b, B1, 4.1 */
    static const struct { const char *n, *f; } P[] = {{"Q801 short", "E_X2"}, {"Q802 short", "E_"}, {"Q801 open", "E_GV14"}, {"Q802 open", "E_GV14"}, {"coil open", "E_GV14"}, {"Qr1 short", "E_RLY"}, {"Qr2 short", "E_RLY"}, {"Qr1 open", "E_RLY"}, {"relay coil open", "E_RLY"},
        {"Q901 short", "E_P"}, {"Q902 short", "E_P"}, {"Q901 open", "E_P"}, {"pump passes a static level", "E_P"}, {"REG2 tied to 5 V", "E_I1R"}, {"LED rail short", "E_LED"}, {"BQ not programmed", "E_OTP"}, {"BQ silent", "E_"}, {"NTC1 open", "E_"}, {"NTC1 shorted", "E_"},
        {"NTC4 open", "E_"}, {"NTC5 shorted", "E_"}, {"board NTC open", ""}, {"cell 2 at 1.5 V", "E_"}, {"shunt dead", ""}, {"shunt echo", ""}, {"OTP REG12 0x0D", "E_OTP_REG2"}};
    if (i == 0) { hw.q801 = 1; allow("inrush"); allow("CONFIG_UPDATE"); }
    if (i == 1) hw.q802 = 1;
    if (i == 2) hw.q801 = -1;
    if (i == 3) hw.q802 = -1;
    if (i == 4) hw.coil_open = true;
    if (i == 5) hw.qr1 = 1;
    if (i == 6) hw.qr2 = 1;
    if (i == 7) hw.qr1 = -1;
    if (i == 8) hw.rly_coil_open = true;
    if (i == 9) hw.q901 = 1;
    if (i == 10) hw.q902 = 1;
    if (i == 11) hw.q901 = -1;
    if (i == 12) hw.pump_dc = true;
    if (i == 13) hw.reg2_to_5v = true;
    if (i == 14) hw.led_short = true;
    if (i == 15) { hw.bq.programmed = false; bq_power_cycle(); hw.bq.dm[0x23C] = 0x60; }
    if (i == 16) hw.bq_silent = true;
    if (i == 17) hw.ntc_open[0] = true;
    if (i == 18) hw.ntc_short[0] = true;
    if (i == 19) hw.ntc_open[3] = true;
    if (i == 20) hw.ntc_short[4] = true;
    if (i == 21) hw.ntc_open[5] = true;
    if (i == 22) hw.ocv[1] = 1500;
    if (i == 23) hw.sh_dead = true;
    if (i == 24) hw.sh_echo = true;
    if (i == 25) { hw.bq.dm[0x236] = hw.bq.otp[0x236] = 0x0D; bq_power_cycle(); }
    hw.usb = true; if (!boot()) { fail("%s: no start", P[i].n); return; }
    if (*P[i].f) { st_fault(); if (!strcmp(js, "E_NONE")) fault(); }
    CHECK(!*P[i].f || strstr(js, P[i].f), "%s: fault \"%s\", expected %s", P[i].n, js, P[i].f);
    if (i == 25) CHECK(!sig[S_GV14_EN].n_on && !sig[S_CHG_RLY].n_on, "coil pulsed with a wrong OTP");
    if (i == 0) { CHECK(!hw.bq.shutdowns && !sig[S_COIL].on && !sig[S_CONTACT].on, "coil energised at the start: %d SHUTDOWNs, coil %d, contactor %d", hw.bq.shutdowns, sig[S_COIL].on, sig[S_CONTACT].on); return; }
    no_close(P[i].n);
}
static void t_boot_parts(void) { t_boot_part(0); }
#define PART(k) static void t_part_##k(void) { t_boot_part(k); }
PART(1) PART(2) PART(3) PART(4) PART(5) PART(6) PART(7) PART(8) PART(9) PART(10) PART(11) PART(12) PART(13) PART(14) PART(15) PART(16) PART(17) PART(18) PART(19) PART(20) PART(21) PART(22) PART(23) PART(24) PART(25)
static bool passed(const char *id) { char b[32]; snprintf(b, sizeof b, "\"%s\":[\"pass\"", id); return said(b); }
static void t_bq_slow(void) { hw.bq_sub_us = 3500; NEED(ready(), "start"); CHECK(press_close(), "no close with a BQ that takes 3.5 ms for a subcommand (TRM table 9-2: approximate times)"); }
static void t_boot_cfg_left(void) { hw.bq.cfg = true; NEED(ready(), "start"); CHECK(!hw.bq.cfg, "BQ still in CONFIG_UPDATE"); CHECK(press_close(), "no close"); }     /* rs 5: the ESP restarted in the middle of a set-up; the BQ has measured nothing yet */
static void t_boot_cfg_old(void) {                          /* the same with registers from before: a cell that is empty now must not pass on them */
    NEED(ready(), "start"); log_mark(); hw.bq.cfg = true; run_ms(5); hw.ocv[1] = 1500; esp_reset_now(1, false); run_s(9); CHECK(!said_since("\"B2\":[\"pass\""), "the first check used values from before CONFIG_UPDATE"); CHECK(!said_since("close allowed: 1"), "close allowed with a cell at 1.5 V"); }
static void t_no_static(void) { hw.rmt_no_static = true; NEED(boot(), "start"); CHECK(!passed("P4"), "P4 passes although the pump pin was never high"); CHECK(!said("close allowed: 1"), "close allowed without P4"); no_close("static pump level refused"); }
static void t_gpo_fail(void) { hw.gpo_fail = true; NEED(boot(), "start"); CHECK(!passed("I1r"), "I1r passes although the BQ never got the command"); CHECK(!said("close allowed: 1"), "close allowed without I1r"); no_close("BQ pin command failed"); }
static void t_shunt_back(void) { NEED(ready(), "start"); hw.sh_dead = true; run_s(3); hw.sh_dead = false; hw.bus = 0; run_s(3); if (strcmp(state(), "READY") || strcmp(st_fault(), "E_NONE")) { pulse_button(4000); run_s(9); } CHECK(press_close(), "the shunt lost its supply for 3 s: no close after it came back, %s", fault()); }
static void t_shunt_restart(void) {                         /* one bad frame: starting the shunt again must not hold up the 10 ms loop (R3) */
    NEED(ready(), "start"); loop_gap_max = 0; hw.sh_crc = true; run_ms(12); hw.sh_crc = false; run_s(2); CHECK(loop_gap_max <= 40 * MS, "the 10 ms loop stood still for %.1f ms after one bad shunt frame (R3)", MSF(loop_gap_max)); CHECK(press_close(), "no close after one bad shunt frame: %s", fault()); }
static void t_shunt_silent_late(void) { NEED(ready(), "start"); hw.sh_dead = true; run_s(1); no_close("shunt dead"); }
static void t_reg12_reload(void) { hw.reg12_reload = true; NEED(boot(), "start"); CHECK(said("close allowed: 1"), "if leaving CONFIG_UPDATE re-applies REG12 Config (the TRM leaves it open, 7.6), every healthy board fails its self-test: %s", st_fault()); }

/* ---- resets and hangs: rs R1a, R4, 11 ---- */
static void t_hang(void) { NEED(closed(), "close"); hw.load_a = 20; run_s(1); hw.spi_hang = true; falls(S_CONTACT, 0, 1000 + 12 + 11, "main loop hangs"); hw.spi_hang = false; hw.load_a = 0; const int b = hw.boots; run_s(12); CHECK(hw.boots > b && hw.wdt_resets == 1, "no watchdog reset"); CHECK(!sig[S_GV14_EN].on && !sig[S_CONTACT].on, "closed again after the watchdog reset"); CHECK(said("reset reason"), "reset reason not printed"); }
static void t_hang_blocked(void) { NEED(closed(), "close"); hw.load_a = 20; run_s(1); hw.task_block = true; falls(S_CONTACT, 0, 1000 + 12 + 11, "safety task blocked, the rest runs on"); hw.task_block = false; hw.load_a = 0; run_s(12); CHECK(hw.wdt_resets == 1, "no watchdog reset"); CHECK(!sig[S_CONTACT].on, "closed again after the reset"); }
static void t_hang_boot(void) { if (is("neg")) hw.sh_sign = -1; esp_power_on(); NEED(UNTIL(sig[S_PRE_CUR].max_on < 400 * MS && sig[S_PRE_CUR].on && T - sig[S_PRE_CUR].t_on > 100 * MS, 5000), "no precharge in the self-test"); hw.task_block = true; run_ms(1005); hw.task_block = false; CHECK(hw.wdt_resets == 1 && !sig[S_PRE_EN1].on, "self-test hangs with Q901 on: PRE_EN1 %d, %d watchdog resets after 1 s", sig[S_PRE_EN1].on, hw.wdt_resets); }
static void t_hang_ready(void) { NEED(ready(), "start"); hw.spi_hang = true; run_s(1.5); hw.spi_hang = false; CHECK(hw.wdt_resets == 1, "a hung safety task isn't reset within 1.5 s"); }
static void t_reset_closed(void) { NEED(closed(), "close"); sig_reset(); esp_reset_now(9, false); UNTIL(!sig[S_CONTACT].on, 200); CHECK(!sig[S_CONTACT].on, "a CPU-only reset leaves the contactor closed for over 200 ms"); run_s(12); CHECK(sig[S_GV14_EN].max_on <= 100 || !sig[S_GV14_EN].on, "GV14_EN on after the reset"); CHECK(sig[S_CONTACT].n_on == 0, "closed again by itself after a reset"); }
static void t_reset_precharge(void) { NEED(ready(), "start"); sig_reset(); pulse_button(300); NEED(UNTIL(sig[S_PRE_CUR].n_on >= 2 && T - sig[S_PRE_CUR].t_on > 50 * MS, 8000), "no precharge"); hw.spi_hang = true; run_ms(1100); hw.spi_hang = false; CHECK(!sig[S_PRE_CUR].on && sig[S_PRE_CUR].max_on <= 600 * MS, "precharge runs %.0f ms with a hung CPU", MSF(sig[S_PRE_CUR].max_on)); run_s(12); CHECK(!sig[S_CONTACT].n_on, "closed after the reset"); }
static void t_hang_precharge(void) {                       /* rs 11, 4 sequence 1: the CPU hangs in the precharge. The burst the hardware counts ends within 45 ms; the watchdog's 1 s is too long for R911 */
    NEED(precharging(), "no precharge"); hw.spi_hang = true; falls(S_PRE_CUR, 0, 46, "the CPU hangs in the precharge"); run_ms(1100); hw.spi_hang = false; CHECK(!sig[S_PRE_EN1].on && !sig[S_PRE_CUR].on, "PRE_EN1 on after the watchdog reset"); run_s(12); CHECK(!sig[S_CONTACT].n_on, "closed after the reset"); }
static void t_hang_gate(void) {                            /* the same in the gate's short pulse before it */
    NEED(ready(), "start"); sig_reset(); pulse_button(300); NEED(UNTIL(sig[S_PRE_CUR].on, 8000), "no gate pulse"); hw.spi_hang = true; falls(S_PRE_CUR, 0, 46, "the CPU hangs in the open-fuse gate"); run_ms(1100); hw.spi_hang = false; run_s(12); CHECK(!sig[S_CONTACT].n_on, "closed after the reset"); }
/* ---- the test images that hang by themselves (rs 11). Limits: R4 1 s, interrupt watchdog 0.3 s; 12 ms for the contacts; one 10 ms pass ---- */
static bool marked(void) { http("GET", "/", NULL, NULL); return said("TEST IMAGE, NOT FOR USE") && strstr(web.body, "TEST IMAGE, NOT FOR USE"); }
#define HANG_S 2.0                                        /* rs 11: the bench bank isn't fed there, and 10 s is long enough for X1b to open first */
static void hang_image(bool ac) {
    const double wd = is("hang") ? 1000 : 300; hw.ac = ac; NEED(ready(), "start"); CHECK(marked(), "console or page doesn't say TEST IMAGE"); NEED(press_close(), "no close"); hw.load_a = 20; const int64_t t0 = sig[S_GV14_EN].t_on + (PC_OPERATE_MS + PC_CONFIRM_MS) * MS;     /* CLOSED */
    run_s(HANG_S - 0.1); CHECK(sig[S_CONTACT].on && sig[S_RELAY].on == ac, "not closed (or not charging) until the hang"); UNTIL(!sig[S_CONTACT].on, 3000);
    CHECK(!sig[S_CONTACT].on && MSF(sig[S_CONTACT].t_off - t0) <= HANG_S * 1000 + 30 + wd + 12 && MSF(sig[S_CONTACT].t_off - t0) >= HANG_S * 1000 + wd - 10, "contactor open %.0f ms after CLOSED", MSF(sig[S_CONTACT].t_off - t0));
    run_ms(20); CHECK(!sig[S_RELAY].on, "charger relay still on"); hw.load_a = 0; sig_reset(); run_s(60); CHECK(!sig[S_CONTACT].n_on && !sig[S_RELAY].n_on, "contactor or charger relay came on by itself within 60 s"); CHECK(sig[S_GV14_EN].max_on <= 51 && sig[S_CHG_RLY].max_on <= 51 && !sig[S_GV14_EN].on && !sig[S_CHG_RLY].on, "coil on for longer than a self-test pulse"); CHECK(hw.reset_reason == (is("hang") ? 6 : 5), "reset reason %d", hw.reset_reason);
    run_s(10);                                              /* LOAD+ was still up at the restart: the self-test's precharge part is repeated 60 s later, and until then, and for CTL_REST_MS after it, a press is refused */
    CHECK(press_close(), "a press doesn't close again: %s", fault()); run_s(HANG_S - 0.5); CHECK(sig[S_CONTACT].on && sig[S_RELAY].on == ac, "not closed or not charging after the second press"); }
/* the bench of rs 11: resistors for the coils, so the contacts never close and nothing feeds the bank. ok: the hang comes before X1b sees the bank fall */
static void hang_bank(double ohm, bool ok) {
    hw.gv14_stuck_open = true; hw.bleed_ohm = ohm; NEED(ready(), "start"); if (ok) { pulse_button(300); run_s(8); CHECK(!sig[S_GV14_EN].on && hw.reset_reason == 1, "closes over a bank the self-test left charged"); }
    hw.bus = 0; run_s(1.2); sig_reset(); pulse_button(300);   /* drained by hand with 1 k */ NEED(UNTIL(sig[S_GV14_EN].on, 8000), "no close: %s", fault()); run_s(20);
    if (ok) CHECK(hw.reset_reason == (is("hang") ? 6 : 5), "bank with %.0f ohm: no watchdog reset (reason %d), %s", ohm, hw.reset_reason, fault());
    else CHECK(hw.reset_reason == 1 && !strcmp(fault(), "E_DROP"), "bank with %.0f ohm: reset reason %d, fault %s; expected E_DROP and no reset", ohm, hw.reset_reason, js); }
static void t_image_bank(void) { hang_bank(100000, true); }
static void t_image_bank_10k(void) { hang_bank(10000, true); }   /* with a 10 s wait X1b opened first from 20 k down */
static void t_image_bank_5k(void) { hang_bank(5000, false); }
/* the bank isn't drained after the hang: 60 s later (WELD_GRACE_MS) no weld is reported, because LOAD+ alone hasn't counted as one since 2026-12-03; P1 to P3 stay open and a press is refused. Drained: the next retry passes and a press closes */
static void t_image_full(void) {
    hang_bank(100000, true); run_s(75); CHECK(hw.bus > hw.stack - 3000, "bank at %.0f mV", hw.bus); CHECK(!strcmp(st_fault(), "E_NONE") && !strcmp(fault(), ""), "fault with a charged bank"); http("GET", "/status", NULL, NULL); CHECK(!strstr(web.body, "\"P3\":[\"pass\""), "P3 passed over a charged bank");
    sig_reset(); pulse_button(300); run_s(8); CHECK(!sig[S_GV14_EN].on && !sig[S_PRE_CUR].n_on, "a press is taken over a charged bank"); hw.bus = 0; run_s(66); hw.bus = 0; run_s(1.2); sig_reset(); pulse_button(300); CHECK(UNTIL(sig[S_GV14_EN].on, 8000), "drained: a press doesn't close: %s", fault()); }
static void t_relay_2s(void) { hw.ac = true; NEED(ready(), "start"); NEED(press_close(), "no close"); const int64_t t0 = sig[S_GV14_EN].t_on + (PC_OPERATE_MS + PC_CONFIRM_MS) * MS; UNTIL(sig[S_RELAY].on, 5000); CHECK(sig[S_RELAY].on && MSF(sig[S_RELAY].t_on - t0) <= 1000, "charger relay %.0f ms after CLOSED, the test image hangs after %.0f", MSF(sig[S_RELAY].t_on - t0), HANG_S * 1000); }
static void t_image(void) { hang_image(false); }
static void t_image_ac(void) { hang_image(true); }
static void t_image_pre(void) { NEED(ready(), "start"); CHECK(marked(), "console or page doesn't say TEST IMAGE"); sig_reset(); pulse_button(300); NEED(UNTIL(sig[S_PRE_CUR].n_on >= 2, 8000), "no precharge"); const int64_t t0 = sig[S_PRE_CUR].t_on; run_ms(1200);
    CHECK(!sig[S_PRE_CUR].on && MSF(sig[S_PRE_CUR].t_off - t0) <= 50 + 20 + 46, "precharge current for %.0f ms", MSF(sig[S_PRE_CUR].t_off - t0)); CHECK(!sig[S_PRE_EN1].on, "PRE_EN1 on 1.2 s later"); run_s(10); stays_open(60, "60 s after the hang"); sig_reset(); pulse_button(300); run_s(4); CHECK(sig[S_PRE_CUR].n_on >= 2, "a press doesn't start the next precharge"); }
static void t_image_none(void) { NEED(boot(), "start"); http("GET", "/", NULL, NULL); CHECK(web.n > 1000 && !strstr(web.body, "TEST IMAGE") && !said("TEST IMAGE"), "an ordinary build calls itself a test image"); }
static void t_reset_loop(void) {                            /* rs R4 M2: the third bad reset within 60 s pulses no coil */
    NEED(ready(), "start"); static const int R[3] = {6, 4, 9}; for (int i = 0; i < 3; i++) { esp_reset_now(R[i], R[i] == 9); if (i < 2) run_s(9); }
    sig_reset(); log_mark(); run_s(12); CHECK(!sig[S_GV14_EN].n_on && !sig[S_CHG_RLY].n_on, "third bad reset in 60 s: coils pulsed again"); CHECK(!strcmp(st_fault(), "E_BOOT"), "fault %s, not E_BOOT", js); no_close("three bad resets"); }
static void t_reset_two(void) { NEED(ready(), "start"); hw.bus = 0; esp_reset_now(6, false); run_s(9); hw.bus = 0; esp_reset_now(6, false); run_s(12); CHECK(press_close(), "two resets already lock the pack: %s", st_fault()); }
static void t_reset_phase(void) {                           /* the self-test passes wherever app_main starts between two ticks */
    NEED(ready(), "start"); int bad = 0; char l[200] = ""; for (int k = 0; k < 50; k++) { hw.tick_phase_us = 200 * k; hw.bus = 0; log_mark(); esp_reset_now(1, true); run_s(8); if (!said_since("close allowed: 1")) { bad++; if (strlen(l) < 150) snprintf(l + strlen(l), sizeof l - strlen(l), " %.1f", 0.2 * k); } }
    CHECK(!bad, "a healthy board fails its self-test on %d of 50 starts, by the time between a tick and app_main (ms):%s; last fault %s", bad, l, st_fault()); }
static void t_loop_time(void) { NEED(closed(), "close"); hw.load_a = 20; loop_gap_max = 0; run_s(20); CHECK(loop_gap_max <= 20 * MS, "the 10 ms loop stood still for %.1f ms (R3)", MSF(loop_gap_max)); }
/* rs R3, the longest pass while the BQ answers badly: a = not at all, b = every transaction only at the fifth and last try, c = no subcommand (5 polls), d = b and c. The bounds are the measured values, rounded up */
static void loop_bq(bool silent, bool tries, int sub_us, double lim) {
    NEED(closed(), "close"); hw.load_a = 20; hw.ocv[0] = 3460; run_s(2); hw.bq_silent = silent; hw.bq_tries = tries; hw.bq_sub_us = sub_us; loop_gap_max = 0; run_s(5); if (ht_verbose) printf("longest pass %.1f ms\n", MSF(loop_gap_max));
    CHECK(loop_gap_max <= lim * MS, "the 10 ms loop stood still for %.1f ms, spec R3 says at most %.0f", MSF(loop_gap_max), lim); CHECK(!hw.wdt_resets, "watchdog reset");
    const bool slow = tries && !sub_us; CHECK(sig[S_CONTACT].on == slow, "contactor %s", slow ? "opens although every value arrives" : "stays closed"); if (!slow) CHECK(!strcmp(silent ? fault() : st_fault(), "E_SPI"), "fault %s", js); }   /* silent: the core sees it first; otherwise the link check */
static void t_loop_bq_a(void) { loop_bq(true, false, 0, 20); }
static void t_loop_bq_b(void) { loop_bq(false, true, 0, 70); }
static void t_loop_bq_c(void) { loop_bq(false, false, 1000000, 20); }
static void t_loop_bq_d(void) { loop_bq(false, true, 1000000, 110); }
static void t_web_no_stall(void) { NEED(closed(), "close"); hw.load_a = 20; run_s(1); loop_gap_max = 0; for (int i = 0; i < 6; i++) { http("GET", "/", NULL, NULL); http("GET", "/api/history?s=600", NULL, NULL); http("GET", "/status", NULL, NULL); http("GET", "/log", NULL, NULL); } CHECK(loop_gap_max <= 25 * MS, "web requests hold the safety loop for %.1f ms (R3)", MSF(loop_gap_max)); }

/* ---- coil drive: rs X1, X1b, X2, G0b, C3 ---- */
static void t_x1(void) { NEED(closed(), "close"); hw.q802 = -1; falls(S_GV14_EN, 0, 50 + 20, "coil drive lost (X1)"); hw.q802 = 0; stays_open(5, "coil drive back"); CHECK(!strcmp(state(), "FAULT"), "X1 not latched"); }
static void t_x1b(void) { NEED(closed(), "close"); hw.load_a = 10; run_s(1); hw.coil_open = true; falls(S_GV14_EN, 0, 700, "coil lead broken (X1b)"); hw.coil_open = false; stays_open(5, "coil lead back"); CHECK(!strcmp(state(), "FAULT"), "X1b not latched"); }
/* the coil stuck on with Q801 shorted (FW round 6, L.2): REG2 off releases it; RST_SHUT only if that doesn't get through or doesn't help */
static bool x2_go(void) { if (!closed()) { fail("no close"); return false; } hw.load_a = 10; run_s(1); hw.q801 = 1; allow("flash written"); hw.button = true; if (!UNTIL(!sig[S_GV14_EN].on, 300)) { fail("GV14_EN stays high"); return false; } if (!sig[S_CONTACT].on) fail("contactor already off: this tests nothing"); return true; }   /* the button is still down */
static void x2_awake(double s) { run_s(s); CHECK(!hw.bq.shutdowns && hw.esp_on && !sig[S_COIL].on && !sig[S_CONTACT].on, "%d SHUTDOWNs, coil %d, contactor %d: REG2 off alone releases the coil, and the pack stays awake", hw.bq.shutdowns, sig[S_COIL].on, sig[S_CONTACT].on); CHECK(!strcmp(fault(), "E_X2"), "alarm gone: %s", js); http("GET", "/log", NULL, NULL); CHECK(strstr(web.body, "E_X2"), "E_X2 not logged"); }
static void t_x2(void) { NEED(x2_go(), "start"); hw.button = false; falls(S_CONTACT, 0, 50 + 100 + 12, "coil on uncommanded (X2)"); x2_awake(30); no_close("E_X2 stands"); }   /* 50 ms, REG2 off before the log */
static void t_x2_slow_log(void) { hw.nvs_erase_us = 500 * MS; NEED(x2_go(), "start"); hw.button = false; falls(S_CONTACT, 0, 50 + 100 + 12, "X2 while the log erases flash"); }
static void t_x2_load_gone(void) { NEED(x2_go(), "start"); run_ms(70); hw.button = false; hw.load_a = 0; UNTIL(!sig[S_CONTACT].on, 100 + 12); run_s(3); CHECK(!sig[S_CONTACT].on && sig[S_CONTACT].t_off - sig[S_GV14_EN].t_off < 162 * MS, "X2, load gone after 70 ms: contactor %d", sig[S_CONTACT].on); }
static void t_x2_idle(void) {                               /* under 2 A nothing shows that the contacts are closed: REG2 off anyway, in the next pass of the 1 s monitor. Until 2026-12-29 this took the 60 s of the LOAD+ grace */
    if (!closed()) { fail("no close"); return; } hw.load_a = 0.5; run_s(1); hw.q801 = 1; allow("flash written"); pulse_button(300); NEED(!sig[S_GV14_EN].on && sig[S_CONTACT].on, "this tests nothing"); falls(S_CONTACT, 0, 200 + 1100 + 12, "coil on uncommanded, 0.5 A");
    run_s(3); CHECK(!strcmp(st_fault(), "E_X2"), "fault %s, not E_X2: a clear would close the contactor", js);
    run_s(30); CHECK(!hw.bq.shutdowns && hw.esp_on && !sig[S_COIL].on && !sig[S_CONTACT].on, "%d SHUTDOWNs, coil %d", hw.bq.shutdowns, sig[S_COIL].on); http("GET", "/log", NULL, NULL); CHECK(strstr(web.body, "E_X2"), "E_X2 not logged"); http("GET", "/api/live", NULL, NULL); CHECK(strstr(web.body, "E_X2"), "E_X2 not on the page"); no_close("E_X2 stands"); }
/* the ESP32 restarts with REG2 off and forgets why: a clear must not close the contactor on the shorted Q801 */
static void t_x2_restart_clear(void) { hw.usb = true; NEED(x2_go(), "start"); hw.button = false; hw.load_a = 0; run_s(3); esp_reset_now(1, false); run_s(15); NEED(!sig[S_COIL].on, "coil on after the restart"); sig_reset(); hw.button = true; run_s(5); hw.button = false; run_s(10);
    CHECK(!sig[S_CONTACT].n_on && !sig[S_CONTACT].on, "the clear closed the contactor"); CHECK(!strcmp(st_fault(), "E_X2"), "fault %s, not E_X2", js); no_close("Q801 shorted"); }
static void t_coil_back(void) { NEED(ready(), "start"); hw.coil_open = true; run_s(3); NEED(!strcmp(st_fault(), "E_GV14"), "fault %s", js); run_s(20); hw.coil_open = false; run_s(3); CHECK(!strcmp(st_fault(), "E_GV14"), "coil lead back: %s, not E_GV14", js); hw.button = true; run_s(5); hw.button = false; run_s(8); CHECK(!strcmp(st_fault(), "E_NONE"), "after the clear: %s", js); }
static void t_x2_held(void) { NEED(x2_go(), "start"); falls(S_CONTACT, 0, 50 + 100 + 12, "X2, lid button held"); x2_awake(5); }
static void t_x2_reset(void) {                              /* the BQ resets by itself: REG2 comes back on, and the coil with it. Off again within 100 ms and the drop time */
    hw.usb = true; NEED(x2_go(), "start"); hw.button = false; run_s(3); allow("inrush"); bq_power_cycle(); NEED(UNTIL(sig[S_COIL].on, 1500), "the coil doesn't come back: this tests nothing"); run_ms(200); x2_awake(5);
    hw.bq.reg2 = true; NEED(UNTIL(sig[S_COIL].on, 100), "the coil doesn't come back"); run_ms(100 + 20 + 12); CHECK(!sig[S_COIL].on, "REG2 back without an ALERT: coil still on after 132 ms"); }
static void t_x2_ignored(void) { NEED(x2_go(), "start"); hw.button = false; hw.reg2_ignored = true; falls(S_CONTACT, 0, 50 + 100 + 20 + 1050 + 12, "X2, REG2 off doesn't help"); CHECK(hw.bq.shutdowns == 1, "%d SHUTDOWNs", hw.bq.shutdowns); }
static void t_x2_ignored_held(void) {                       /* TS2 low: the BQ wakes again after the pulse, and the coil comes back. One pulse, no more: protection must not go on and off. The alarm stays */
    hw.usb = true; NEED(x2_go(), "start"); hw.reg2_ignored = true; allow("inrush"); run_s(20); CHECK(hw.bq.shutdowns == 1, "%d SHUTDOWNs in 20 s", hw.bq.shutdowns); CHECK(!strcmp(fault(), "E_X2"), "alarm gone: %s", js); }
static void t_x2_silent(void) {                             /* no SPI: the pulse is the only way, and the wait for REG2 is left out */
    hw.usb = true; NEED(x2_go(), "start"); hw.button = false; hw.bq_silent = true; falls(S_CONTACT, 0, 300 + 1050 + 12, "X2 with a silent BQ"); CHECK(hw.bq.shutdowns == 1, "%d SHUTDOWNs", hw.bq.shutdowns); sig_reset(); run_s(20); CHECK(!sig[S_RST_SHUT].n_on && !sig[S_CONTACT].n_on, "RST_SHUT pulsed again with the coil off"); }
static void t_x2_silent_held(void) {                        /* the pulse wakes a BQ with REG2 on, the coil comes back, and now it answers: REG2 off, no second pulse */
    hw.usb = true; NEED(x2_go(), "start"); hw.bq_silent = true; allow("inrush"); NEED(UNTIL(hw.bq.shutdowns == 1, 1500), "no SHUTDOWN"); hw.bq_silent = false; run_s(6); CHECK(hw.bq.shutdowns == 1 && !sig[S_COIL].on && !sig[S_CONTACT].on, "%d SHUTDOWNs, coil %d", hw.bq.shutdowns, sig[S_COIL].on); }
static void t_x2_retry(void) {                              /* silent, and the pulse did nothing (coil held on by two shorted FETs): pulsed again as long as it lasts */
    hw.usb = true; NEED(x2_go(), "start"); hw.button = false; hw.q802 = 1; hw.bq_silent = true; run_s(3); sig_reset(); run_s(22); CHECK(sig[S_RST_SHUT].n_on >= 7, "%d pulses in 22 s", sig[S_RST_SHUT].n_on); }
/* charger relay stuck on (L.1): the contactor opens as before, then REG2 off releases the relay coil too */
static bool rly_go(void) { if (!charging()) return false; hw.qr1 = 1; run_ms(500); pulse_button(300); if (!UNTIL(!sig[S_CONTACT].on, 300 + 200)) { fail("the stuck relay holds the contactor"); return false; } return true; }
static int unlock(const char *mv, const char *a);
static void t_rly_fet(void) {
    NEED(rly_go(), "start"); falls(S_RLY_COIL, 0, 1500, "relay FET shorted, contactor open"); run_s(2); CHECK(!strcmp(st_fault(), "E_RLY"), "fault %s", js); no_close("REG2 off");
    bq_power_cycle(); run_s(2.5); CHECK(!sig[S_RLY_COIL].on, "the BQ reset, REG2 is back: relay on again"); hw.ac = false; hw.bus = 0;
    pulse_button(4000); run_s(12); CHECK(!strcmp(st_fault(), "E_RLY") && !sig[S_RLY_COIL].on, "cleared with the FET still shorted: %s, relay coil %d", js, sig[S_RLY_COIL].on);
    hw.qr1 = 0; hw.bus = 0; pulse_button(4000); run_s(12); CHECK(!strcmp(st_fault(), "E_NONE"), "repaired and cleared: %s", js); CHECK(unlock("3", "10") == 200, "contactor measured: %d", web.status); hw.bus = 0; run_s(1); CHECK(press_close(), "REG2 isn't back: no close"); }
static void t_rly_fet_ignored(void) { NEED(charging(), "start"); hw.reg2_ignored = true; hw.qr1 = 1; run_ms(500); pulse_button(300); NEED(UNTIL(!sig[S_CONTACT].on, 500), "the stuck relay holds the contactor"); run_s(3); CHECK(!strcmp(st_fault(), "E_RLY") && !sig[S_CONTACT].on, "fault %s, contactor %d", js, sig[S_CONTACT].on); no_close("relay stuck"); CHECK(!hw.bq.shutdowns, "SHUTDOWN"); }
static void t_rly_weld(void) { NEED(charging(), "start"); hw.rly_weld = true; pulse_button(300); NEED(UNTIL(!sig[S_CONTACT].on, 500), "welded relay contacts hold the contactor"); run_s(3); CHECK(!sig[S_CONTACT].on && !hw.bq.shutdowns && hw.bq.reg2, "contactor %d, REG2 %d", sig[S_CONTACT].on, hw.bq.reg2); }
static void t_weld(void) { NEED(closed(), "close"); hw.load_a = 10; run_s(1); hw.gv14_weld = true; pulse_button(300); run_ms(1000 + 1300); CHECK(!strcmp(fault(), "E_WELD"), "contacts welded, 10 A flowing: fault %s after 2.3 s, not E_WELD", js); CHECK(!hw.bq.shutdowns, "SHUTDOWN with welded contacts ends the monitoring"); }
static void t_coil_dead_idle(void) { NEED(ready(), "start"); hw.coil_open = true; run_s(2.5); st_fault(); CHECK(!strcmp(js, "E_GV14"), "open coil at rest: %s, not E_GV14", js); CHECK(!hw.bq.shutdowns, "SHUTDOWN on an open coil"); no_close("coil lead open"); }
static void t_inv(void) {                                   /* K1101: remote off through precharge and close, on afterwards; rs R1c, R1b */
    NEED(ready(), "start"); CHECK(said("\"V1\":[\"pass\""), "inverter remote not tested at the start"); sig_reset(); hw.load_a = 0; pulse_button(300); NEED(UNTIL(sig[S_GV14_EN].on, 6000), "no close"); CHECK(!hw.inv_on, "inverter on during the precharge"); run_s(3); hw.inv_on = true; CHECK(sig[S_INV_RESET].max_on <= 50 * MS && sig[S_INV_SET].max_on <= 50 * MS, "coil pulse over 50 ms");
    pulse_button(300); NEED(UNTIL(!sig[S_GV14_EN].on, 1000), "no open"); CHECK(sig[S_INV_SET].t_on < sig[S_GV14_EN].t_off && !hw.inv_on, "the inverter wasn't switched off before the contactor"); }
static void t_inv_on_again(void) { NEED(closed(), "close"); run_s(10); CHECK(hw.inv_on, "K1101 build: nothing switches the inverter on again after the close, so it never supplies mains"); }
static void t_inv_close(void) {                             /* rs 2: on in CLOSED only, 3 s after; the pulse must not hold up the 10 ms loop (R3) */
    NEED(ready(), "start"); sig_reset(); loop_gap_max = 0; pulse_button(300); NEED(UNTIL(sig[S_CONTACT].on, 6000), "no close"); CHECK(!sig[S_INV_RESET].n_on && !hw.inv_on, "inverter switched on before the contacts closed"); run_s(1); CHECK(hw.inv_on, "inverter not on 1 s after the close"); CHECK(sig[S_INV_RESET].n_on == 1, "%d on pulses", sig[S_INV_RESET].n_on);
    CHECK(sig[S_INV_RESET].max_on <= 50 * MS && sig[S_INV_RESET].max_on >= 20 * MS, "on pulse %.1f ms, 20 to 50 wanted", MSF(sig[S_INV_RESET].max_on)); CHECK(loop_gap_max <= 20 * MS, "the 10 ms loop stood still for %.1f ms while closing (R3)", MSF(loop_gap_max)); }
static void t_inv_off_fault(void) { NEED(closed(), "close"); run_s(1); hw.inv_on = true; hw.q802 = -1; NEED(UNTIL(!sig[S_GV14_EN].on, 200), "no X1 trip"); run_ms(100); CHECK(!hw.inv_on, "inverter still on in FAULT (rs 2)"); sig_reset(); run_s(5); CHECK(!sig[S_INV_RESET].n_on && !hw.inv_on, "inverter on again in FAULT"); }
static void t_inv_off_mid(void) {                           /* the trip comes in the middle of the on pulse: the off command must win */
    NEED(ready(), "start"); pulse_button(300); NEED(UNTIL(sig[S_INV_RESET].on, 6000), "no on pulse"); hw.sh_dead = true; NEED(UNTIL(!sig[S_GV14_EN].on, 1200), "no trip"); const double d = MSF(T - sig[S_INV_RESET].t_on); NEED(d < 30, "the trip came %.1f ms after the on pulse began, not in it", d); run_ms(100); CHECK(!hw.inv_on, "inverter still on: the off command came %.1f ms after the start of the on pulse", d); }
static void t_pullups(void) {                               /* rs R2: switched off by something else, they are back within one loop */
    NEED(ready(), "start"); CHECK(pullups(true), "a pull-up is missing after the start"); run_ms(is("off") ? 1100 : 25); CHECK(pullups(false), "pull-ups not set again in the next loop"); }
static void t_reg12_bridge(void) { hw.reg12_reload = true; hw.reg2_to_5v = true; hw.usb = true; NEED(boot(), "start"); CHECK(!strcmp(st_fault(), "E_I1R"), "REG2 tied to 5 V: %s, not E_I1R", js); no_close("REG2 tied to 5 V"); }
static void t_inv_broken(void) { hw.k1101_absent = true; NEED(boot(), "start"); CHECK(!strcmp(st_fault(), "E_INV"), "fault %s, not E_INV", js); no_close("inverter remote broken"); }

/* ---- BQ: rs B1, B2, X1, U2, O2 ---- */
static void bq_fault(int reg, uint8_t bit, const char *n) {  /* Q802 shorted: only the firmware can open */
    NEED(closed(), "close"); hw.q802 = 1; hw.force_ss[reg] = bit; falls(S_GV14_EN, 0, 300, n); CHECK(!strcmp(st_fault(), "E_BQ"), "%s: fault %s, not E_BQ", n, js); hw.force_ss[reg] = 0; stays_open(6, n); no_close(n); }
static void t_bq_cuv(void) { bq_fault(0, 0x04, "BQ undervoltage (CUV)"); }
static void t_bq_otd(void) { bq_fault(1, 0x20, "BQ over-temperature (OTD)"); }
static void t_bq_ocd(void) { bq_fault(0, 0x20, "BQ overcurrent bit"); }
static void t_bq_hw(void) { NEED(closed(), "close"); hw.force_ss[0] = 4; falls(S_CONTACT, 0, 40, "BQ opens DDSG"); UNTIL(!sig[S_GV14_EN].on, 300); hw.force_ss[0] = 0; stays_open(8, "BQ recovers by itself"); }
static void t_bq_alert_isr(void) {                          /* B1: the interrupt drops the relay at once; the loop must not raise it again before it knows why */
    NEED(charging(), "charging"); hw.qr2 = 1; sig_reset(); hw.force_ss[1] = 0x10; NEED(UNTIL(sig[S_ALERT].on, 100), "no ALERT"); run_ms(2); CHECK(!sig[S_CHG_RLY].on && sig[S_CHG_RLY].t_off - sig[S_ALERT].t_on < MS, "CHG_RLY_EN not low within 1 ms of ALERT"); run_s(4);
    CHECK(!sig[S_CHG_RLY].n_on, "CHG_RLY_EN came back while the charge fault stands"); CHECK(sig[S_CONTACT].on, "a charge-side fault opened the contactor"); CHECK(!strcmp(st_fault(), "E_NONE"), "a charge-side fault latched %s", js); }
static void alert_phase(int ms) {                           /* the loop asks for ALERT every 100 ms: the relay must stay off wherever in between it falls */
    NEED(charging(), "charging"); hw.qr2 = 1; run_ms(ms); sig_reset(); hw.force_ss[1] = 0x10; NEED(UNTIL(sig[S_ALERT].on, 100), "no ALERT"); run_s(2); CHECK(!sig[S_CHG_RLY].n_on, "CHG_RLY_EN came back %d times after an ALERT", sig[S_CHG_RLY].n_on); CHECK(sig[S_CONTACT].on && !strcmp(st_fault(), "E_NONE"), "a charge stop opened the contactor or latched %s", js); }
static void alert_pre(double ms) {                          /* ALERT in the middle of a precharge: the interrupt has cut Q901, and nothing may switch it on again before the status is read */
    NEED(precharging(), "no precharge"); run_us((int64_t)(ms * 1000)); hw.force_ss[1] = 0x10; hw.bq.alarm |= 0x8000; NEED(UNTIL(sig[S_ALERT].on, 100), "no ALERT"); run_us(300); sig_reset(); run_ms(1500); CHECK(!sig[S_PRE_EN1].n_on && !sig[S_PRE_EN1].on && !sig[S_GV14_EN].n_on, "precharge went on over an ALERT (%d, %d)", sig[S_PRE_EN1].n_on, sig[S_GV14_EN].n_on); }
static void t_alert_pre1(void) { alert_pre(1); } static void t_alert_pre2(void) { alert_pre(4); } static void t_alert_pre3(void) { alert_pre(7); } static void t_alert_pre4(void) { alert_pre(9.5); }
static void stop_phase(int ms) {                            /* the same with a good board: the BQ itself drops the relay. A normal stop at any moment of the 1 s pass, never E_RLY (FW-11) */
    NEED(charging(), "charging"); run_ms(ms); hw.force_ss[1] = 0x10; NEED(UNTIL(!sig[S_RELAY].on, 100), "BQ doesn't drop the relay"); run_s(2); CHECK(sig[S_CONTACT].on && !strcmp(st_fault(), "E_NONE"), "a charge stop opened the contactor or latched %s", js); hw.force_ss[1] = 0; run_s(3); CHECK(!sig[S_CHG_RLY].on, "charging again within the 10 min hold"); }
#define STOP(k, ms) static void t_stop_##k(void) { stop_phase(ms); }
STOP(1, 7) STOP(2, 218) STOP(3, 431) STOP(4, 644) STOP(5, 857) STOP(6, 930) STOP(7, 945) STOP(8, 960) STOP(9, 975) STOP(10, 990)
static void t_alert_ph1(void) { alert_phase(23); } static void t_alert_ph2(void) { alert_phase(53); } static void t_alert_ph3(void) { alert_phase(83); }
static void t_alert_closing(void) {                         /* ALERT while the GV14 pulls in: Q901 must not come back before the status is read (every 100 ms; the 30 ms put the ALERT in between) */
    NEED(ready(), "start"); run_ms(30); pulse_button(300); NEED(UNTIL(sig[S_GV14_EN].on, 2000), "coil not driven"); run_ms(2); hw.force_ss[1] = 0x10; hw.bq.alarm |= 0x8000; NEED(UNTIL(sig[S_ALERT].on, 15), "no ALERT"); run_us(300); NEED(!sig[S_PRE_EN1].on, "the interrupt doesn't cut Q901"); sig_reset(); run_ms(60); CHECK(!sig[S_PRE_EN1].n_on, "Q901 came back over an ALERT"); }
static void t_alert_stuck(void) {                           /* the ALERT line stays low, whatever the BQ says: no close, nothing driven, no fault that blames something else */
    NEED(ready(), "start"); hw.alert_stuck = true; run_s(2); hw.bus = 0; no_close("ALERT stuck low"); CHECK(!sig[S_PRE_EN1].n_on, "precharge started"); CHECK(says("BQ safety status not clear"), "no reason"); CHECK(!strcmp(st_fault(), "E_NONE"), "fault %s", js); }
static void t_boot_fault(void) {                            /* a check fails at the start: the page says so, and it goes only with a long press */
    hw.q901 = -1; NEED(boot(), "start"); CHECK(!strcmp(fault(), "E_PRE"), "page: %s", js); CHECK(!strcmp(state(), "FAULT"), "page: state %s", js); hw.q901 = 0; hw.bus = 0; no_close("failed self-test"); pulse_button(4000); run_s(12); CHECK(strcmp(state(), "FAULT"), "not cleared: %s", fault()); hw.bus = 0; run_s(1); CHECK(press_close(), "cleared: no close"); }
static void t_bq_alert_wait(void) {                         /* the same with a BQ that doesn't answer for a moment: nothing rises before it was read */
    NEED(charging(), "charging"); hw.qr2 = 1; sig_reset(); hw.force_ss[1] = 0x10; NEED(UNTIL(sig[S_ALERT].on, 100), "no ALERT"); const int64_t t0 = T; bool up = false; while (T < t0 + 400 * MS) { run_us(200); up |= sig[S_CHG_RLY].on; } CHECK(!up, "CHG_RLY_EN high with an ALERT not yet read"); }
static void t_bq_second_fault(void) { NEED(closed(), "close"); hw.q802 = 1; hw.force_ss[1] = 0x01; run_s(3); CHECK(sig[S_CONTACT].on, "UTC opened the contactor"); hw.force_ss[1] = 0x03; falls(S_GV14_EN, 0, 1200, "UTD behind a standing UTC (no ALERT edge)"); }
static void t_bq_pre(void) {                                /* ALERT during the precharge: Q901 off at once, back to READY without a latch (rs 4 guard 6) */
    NEED(ready(), "start"); sig_reset(); pulse_button(300); NEED(UNTIL(sig[S_PRE_CUR].n_on >= 2 && T - sig[S_PRE_CUR].t_on > 50 * MS, 8000), "no precharge"); hw.force_ss[1] = 0x01; NEED(UNTIL(sig[S_ALERT].on, 100), "no ALERT"); run_ms(2); CHECK(!sig[S_PRE_EN1].on && sig[S_PRE_EN1].t_off - sig[S_ALERT].t_on < MS, "PRE_EN1 not low within 1 ms of ALERT"); run_s(3); CHECK(!sig[S_GV14_EN].n_on, "closed after an ALERT in the precharge"); CHECK(!strcmp(state(), "READY"), "state %s", js); }
static void t_bq_lost(void) { NEED(charging(), "charging"); hw.q802 = hw.qr2 = 1; hw.bq_silent = true; falls(S_GV14_EN, 0, 450, "BQ silent (B2)"); CHECK(!sig[S_CHG_RLY].on, "relay on with a silent BQ"); hw.bq_silent = false; stays_open(6, "BQ back"); }
static void t_bq_frames_lost(void) {                        /* a frame the BQ missed: the answer is an older one with a good CRC. No wrong value, no trip */
    for (int i = 0; i < 4; i++) hw.ocv[i] = 3250 + 40 * i; NEED(closed(), "close"); hw.bq_drop_every = 7; for (int i = 0; i < 40; i++) { run_ms(250); double v[4]; const char *p; NEED(http("GET", "/api/live", NULL, NULL) == 200 && (p = strstr(web.body, "\"cells\":[")) && sscanf(p + 9, "%lf,%lf,%lf,%lf", v, v + 1, v + 2, v + 3) == 4, "answer not understood"); for (int k = 0; k < 4; k++) CHECK(fabs(v[k] * 1000 - hw.v[k]) < 10, "cell %d: %.3f V shown, %.3f real", k + 1, v[k], hw.v[k] / 1000); }
    CHECK(sig[S_CONTACT].on, "lost frames opened the contactor: %s", fault()); }
static void t_bq_lost_pre(void) {                           /* rs 3: no value older than 300 ms decides; a BQ that falls silent in the precharge must not look like "LOAD+ is up" */
    NEED(ready(), "start"); sig_reset(); pulse_button(300); NEED(UNTIL(sig[S_PRE_CUR].n_on >= 2 && T - sig[S_PRE_CUR].t_on > 50 * MS, 8000), "no precharge"); hw.bq_silent = true; run_s(3); CHECK(!sig[S_GV14_EN].n_on, "GV14_EN on with a silent BQ"); CHECK(!sig[S_PRE_EN1].on, "precharge goes on with a silent BQ"); }
static void t_guard_bq(void) { NEED(ready(), "start"); hw.force_ss[1] = 0x01; run_s(2.5); no_close("a charge-side BQ bit stands (guard 2: Safety Status all 0)"); }
static void t_bq_cell_unread(void) { NEED(closed(), "close"); hw.bq_fail_reg = 0x14; falls(S_GV14_EN, 0, 1300, "cell 1 can't be read"); }
static void t_bq_cell2_unread(void) { NEED(closed(), "close"); hw.q802 = 1; hw.bq_fail_reg = 0x16; falls(S_GV14_EN, 0, 100, "cell 2 can't be read"); }   /* the value of the cell read before must not stand in */
static void t_bq_safety_unread(void) { NEED(closed(), "close"); hw.q802 = 1; hw.bq_fail_reg = 0x05; falls(S_GV14_EN, 0, 1300, "Safety Status can't be read (counts as a discharge fault)"); }
static void t_bq_crc(void) { NEED(closed(), "close"); hw.q802 = 1; for (int i = 0; i < 1500 && sig[S_GV14_EN].on; i++) { hw.bq_crc_burst = 10; run_ms(10); } CHECK(!sig[S_GV14_EN].on, "CRC errors far over 1 %% for 15 s: still closed"); }
static void t_bq_cfg(void) {                                /* B2: a BQ left in CONFIG_UPDATE answers, but measures and protects nothing. Only the monitor sees it: its latch must reach the core, or GV14_EN rises again without a precharge */
    NEED(closed(), "close"); hw.q802 = 1; hw.load_a = 10; run_s(1); hw.bq.cfg = true; falls(S_GV14_EN, 0, 1200, "BQ stuck in CONFIG_UPDATE"); hw.load_a = 0; stays_open(5, "BQ in CONFIG_UPDATE"); }
static void t_bq_crc_wrong(void) {                          /* bad data with a bad CRC is never used */
    NEED(closed(), "close"); hw.bq_crc_every = 7; run_s(3); hw.bq_crc_every = 0; run_ms(1500); CHECK(sig[S_CONTACT].on, "single disturbed frames, all repeated, opened the contactor: %s", fault()); live("cells"); CHECK(!strncmp(js, "[3.300", 6), "a disturbed value got through: %s", js); }
static void t_bq_echo(void) { NEED(closed(), "close"); hw.q802 = 1; hw.bq_echo = true; falls(S_GV14_EN, 0, 1300, "MISO shorted to MOSI"); }
static void t_bq_reset(void) { NEED(closed(), "close"); bq_power_cycle(); falls(S_CONTACT, 0, 40, "BQ reset"); run_ms(400); CHECK(!sig[S_GV14_EN].on, "GV14_EN still high after a BQ reset"); stays_open(8, "BQ up again"); }
static void t_bq_mask(void) {                               /* B1: after a BQ reset ALERT must not fire on the first crossing: a 1 s sag under 2.78 V rides through */
    NEED(ready(), "start"); bq_power_cycle(); run_s(3); CHECK(hw.bq.enable == 0xC000, "Alarm Enable 0x%04X, not 0xC000", hw.bq.enable); }
static void t_bq_cfg_stuck(void) { NEED(ready(), "start"); hw.bq.cfg = true; run_s(2.5); no_close("BQ left in CONFIG_UPDATE"); }
static void t_dm_stale(void) { hw.dm_stale = true; hw.usb = true; NEED(boot(), "start"); CHECK(!said("close allowed: 1"), "OTP check passes on data whose address doesn't read back"); no_close("OTP check without an echo"); }

/* ---- current: rs C1, C2, C3, S1, 8 ---- */
static bool step_to(int a);
static void t_c1(void) { NEED(ready() && step_to(150) && press_close(), "close in the 150 A step"); run_s(1.2); hw.load_a = 150; run_s(15); CHECK(sig[S_CONTACT].on, "opens at 150 A, limit 157 A"); hw.load_a = 170; falls(S_GV14_EN, 0, 1000 + 100, "170 A with an unknown state of charge (C1)"); }
static void t_c1_big(void) { NEED(closed(), "close"); hw.load_a = 380; falls(S_GV14_EN, 0, 1100, "380 A"); }
static void t_c1_wait(void) { NEED(closed(), "close"); hw.load_a = 450; run_s(3); CHECK(sig[S_CONTACT].on, "breaks 450 A (over the 400 A chart) after 3 s"); falls(S_GV14_EN, 0, 8300, "450 A for 10 s"); }
static void t_cal(void) {                                   /* the stored calibration decides: gain 1.03: 159 A reads 154.7 A raw */
    cal_blob_t c; void (*def)(cal_blob_t *) = (void (*)(cal_blob_t *))model_sym("cal_defaults"); bool (*set)(cal_blob_t *, const char *, int32_t) = (bool (*)(cal_blob_t *, const char *, int32_t))model_sym("cal_set"); bool (*save)(const cal_blob_t *) = (bool (*)(const cal_blob_t *))model_sym("cal_nvs_save");
    def(&c); NEED(set(&c, "shunt_gain", 1030000) && set(&c, "shunt_off", 300) && save(&c), "calibration not taken"); hw.sh_gain = 1.03; hw.sh_off_ma = 300; NEED(closed(), "close"); hw.load_a = 30; run_s(1); live("i"); CHECK(fabs(fabs(atof(js)) - 30) < 0.3, "30 A shown as %s A with a calibrated shunt", js); hw.load_a = 159; falls(S_GV14_EN, 0, 1100, "159 A, 154.7 A before calibration, limit 157"); }
static void t_c2(void) { hw.charger_a = 24; NEED(charging(), "charging"); run_s(5); CHECK(sig[S_RELAY].on, "24 A charging stopped"); hw.charger_a = 28; falls(S_CHG_RLY, 1900, 2150, "28 A charging (C2)"); CHECK(sig[S_CONTACT].on, "C2 opened the contactor"); sig_reset(); run_s(20); CHECK(!sig[S_CHG_RLY].n_on, "charging starts again after C2"); }
static void t_ext_charge(void) { NEED(closed(), "close"); run_s(1); hw.ext_a = 5; falls(S_GV14_EN, 1900, 2200, "5 A charge with the relay off"); CHECK(!strcmp(fault(), "E_RLY"), "fault %s, not E_RLY", js); }
static void t_open_current(void) { NEED(closed(), "close"); pulse_button(300); run_s(2); hw.gv14_weld = true; hw.load_a = 5; hw.cc_always = true; run_s(2.4); CHECK(!strcmp(fault(), "E_WELD"), "5 A with everything open: fault %s after 2.4 s, not E_WELD", js); hw.gv14_weld = false; hw.load_a = 0; no_close("E_WELD"); }
static bool cal_store(const char *name, int v) {               /* as the bring-up console does it */
    cal_blob_t c; ((void (*)(cal_blob_t *))model_sym("cal_defaults"))(&c); return ((bool (*)(cal_blob_t *, const char *, int32_t))model_sym("cal_set"))(&c, name, v) && ((bool (*)(const cal_blob_t *))model_sym("cal_nvs_save"))(&c); }
/* ---- LOAD+ against B+ (rs guard 6, 4 step 3): TI allows the BQ's stack and PACK readings +-0.5 V each ---- */
static void load_ref(double stack_err, double pack_err, bool cal) {
    hw.stack_err = stack_err; hw.pack_err = pack_err; if (cal) NEED(cal_store("load_off", (int)pack_err), "calibration not taken");
    NEED(closed(), "stack %+.0f mV, PACK %+.0f mV: no close (%s)", stack_err, pack_err, fault()); CHECK(hw.dv_close_max <= 1000, "closed over %.0f mV, limit 1000", hw.dv_close_max); hw.load_a = 20; run_s(3); CHECK(sig[S_CONTACT].on, "opens again: %s", fault());
    if (cal) { live("load_v"); CHECK(fabs(atof(js) * 1000 - hw.bus) < 20, "LOAD+ shown as %s V, real %.2f V", js, hw.bus / 1000); }
    hw.load_a = 0; hw.bleed_ohm = 1e5; pulse_button(300); NEED(UNTIL(!sig[S_CONTACT].on, 2000), "no open"); run_s(2); NEED(press_close(), "no close over the charged bus"); }
static void t_ref_stack_hi(void) { load_ref(500, 0, false); }
static void t_ref_stack_lo(void) { load_ref(-500, 0, false); }
static void t_ref_cal_hh(void) { load_ref(500, 500, true); }
static void t_ref_cal_hl(void) { load_ref(500, -500, true); }
static void t_ref_cal_lh(void) { load_ref(-500, 500, true); }
static void t_ref_cal_ll(void) { load_ref(-500, -500, true); }
/* not calibrated (load_off 0): PACK reading off by up to 0.29 V: works. More: the pack refuses or gives E_PRE, but never closes over more than 1 V plus the error */
static void uncal(double err, bool works) {
    hw.pack_err = err; NEED(ready(), "start"); pulse_button(300); bool c1 = UNTIL(sig[S_CONTACT].on, 12000); run_s(3); c1 = c1 && sig[S_CONTACT].on; bool c2 = false;
    if (c1) { hw.bleed_ohm = 1e5; pulse_button(300); NEED(UNTIL(!sig[S_CONTACT].on, 2000), "no open"); run_s(2); pulse_button(300); c2 = UNTIL(sig[S_CONTACT].on, 12000); run_s(2); c2 = c2 && sig[S_CONTACT].on; }
    CHECK((c1 && c2) == works, "PACK %+.0f mV off: first close %d, again over the charged bus %d (%s)", err, c1, c2, fault());
    CHECK(hw.dv_close_max <= 1000 + fabs(err) + 20, "closed over %.0f mV with the PACK reading %+.0f mV off", hw.dv_close_max, err); }
static void t_unc_lo(void) { uncal(-290, true); }
static void t_unc_hi(void) { uncal(290, true); }
static void t_unc_llo(void) { uncal(-500, false); }
static void t_unc_hhi(void) { uncal(500, false); }
static void t_ref_blank(void) { NEED(closed(), "close"); hw.q802 = 1; hw.cell_blank = 4; falls(S_GV14_EN, 0, 100, "a cell reads 0"); CHECK(strstr(fault(), "E_SPI"), "fault %s", fault()); }
/* cell 1 reads falsely (review r5): too low, and the sum of the cells is too low with it */
static void lie_pre(double lie, int bl) {                           /* a load on LOAD+ holds it down in the precharge: never "done" */
    NEED(ready(), "start"); run_s(3); hw.bus = 0; sig_reset(); pulse_button(300); NEED(UNTIL(sig[S_PRE_CUR].n_on >= 1, 8000), "no precharge (%s)", fault());
        UNTIL(sig[S_PRE_CUR].on && T - sig[S_PRE_CUR].t_on > 50 * MS, 8000); hw.bleed_ohm = bl; run_ms(500); hw.cell_lie = lie; run_s(6); CHECK(!sig[S_CONTACT].n_on, "cell 1 reads %.1f V, %d ohm on LOAD+: closed over %.0f mV", lie / 1000, bl, hw.dv_close_max); }
static void t_lie_pre_100(void) { lie_pre(100, 25); }
static void t_lie_pre_1000(void) { lie_pre(1000, 45); }
static void t_lie_pre_2000(void) { lie_pre(2000, 60); }
static void pre_bad(double lie, double st) { NEED(precharging(), "no precharge"); hw.cell_lie = lie; hw.stack_err = st; run_s(3); CHECK(!sig[S_GV14_EN].n_on && !sig[S_PRE_EN1].on && !strcmp(state(), "READY"), "precharge goes on, or closes, or latches: %s, %s", js, fault()); }
static void t_lie_pre_2990(void) { pre_bad(2990, 0); }
static void t_lie_pre_stack(void) { pre_bad(0, 800); }
static void t_lie_press(void) { NEED(ready(), "start"); for (int i = 0; i < 4; i++) hw.ocv[i] = 3550; hw.stack_err = -500; hw.cell_lie = 3010; run_s(3); hw.cell_lie = 0; hw.stack_err = 700; run_s(1); no_close("cells and stack reading 0.7 V apart"); sig_reset(); pulse_button(300); run_s(1); CHECK(!sig[S_PRE_EN1].n_on, "a press starts the precharge with cells and stack 0.7 V apart"); }
static void t_lie_close(void) {                             /* contacts don't make, cell 1 reads 0.1 V from the moment the coil is driven */
    NEED(ready(), "start"); hw.gv14_stuck_open = true; pulse_button(300); NEED(UNTIL(sig[S_GV14_EN].on, 12000), "coil never driven (%s)", fault()); hw.cell_lie = 100; hw.bleed_ohm = 1e5; run_ms(130); hw.bus = 11000; hw.bleed_ohm = 1e5; const int64_t t0 = T; UNTIL(!sig[S_GV14_EN].on, 8000); CHECK(MSF(T - t0) < 500 && strstr(fault(), "E_CLOSE"), "coil off after %.0f ms, %s", MSF(T - t0), fault()); }
static void t_lie_drop(void) { NEED(closed(), "close"); hw.cell_lie = 100; hw.gv14_stuck_open = true; hw.contact = false; hw.bus = 11000; hw.bleed_ohm = 1e5; const int64_t t0 = T; UNTIL(!sig[S_GV14_EN].on, 8000); CHECK(MSF(T - t0) < 800 && strstr(fault(), "E_DROP"), "contacts open, cell 1 reads 0.1 V: coil off after %.0f ms, %s", MSF(T - t0), fault()); }
static void t_lie_closed(void) { NEED(closed(), "close"); hw.cell_lie = 2000; falls(S_GV14_EN, 990, 1400, "cell 1 reads 2.0 V, stack right"); CHECK(strstr(fault(), "E_SPI"), "fault %s", fault()); run_s(2); CHECK(says("\"sum_gap\":{\"mv\":-1300,"), "no gap on the page: %.200s", strstr(web.body, "sum_gap")); CHECK(logs("-1300"), "no gap in the log: %.400s", web.body); }
static void t_lie_steps(void) {                             /* both at TI's limit, load steps: cells and stack are read at different moments. No trip */
    hw.stack_err = 500; NEED(ready() && step_to(150) && press_close(), "close in the 150 A step"); run_s(1.2); for (int i = 0; i < 40; i++) { hw.load_a = i & 1 ? 0 : 148; run_ms(270 + 37 * (i % 7)); } CHECK(sig[S_CONTACT].on, "load steps, stack +0.5 V: %s", fault()); }
static void t_ref_blank_pre(void) { NEED(precharging(), "no precharge"); hw.cell_blank = 2; run_s(3); CHECK(!sig[S_GV14_EN].n_on && !sig[S_PRE_EN1].on, "precharge goes on, or closes, with a cell that reads 0"); }
static void sh_lost(const char *n, double ms) { falls(S_GV14_EN, 0, ms, n); hw.sh_dead = hw.sh_crc = hw.sh_echo = false; stays_open(5, n); fault(); CHECK(!strcmp(js, "E_SHUNT"), "%s: fault %s, not E_SHUNT", n, js); }
static void t_shunt_dead(void) { NEED(closed(), "close"); hw.sh_dead = true; sh_lost("shunt silent (S1)", 200 + 60); }
static void t_shunt_crc(void) { NEED(closed(), "close"); hw.sh_crc = true; sh_lost("shunt with a bad CRC (S1)", 200 + 60); }
static void t_shunt_echo(void) { NEED(closed(), "close"); hw.sh_echo = true; sh_lost("shunt echoes our command (S1)", 400 + 60); }
static void t_oc(void) { NEED(closed(), "close"); hw.sh_oc = true; falls(S_GV14_EN, 0, 1200, "shunt overcurrent flag"); }

/* ---- voltage: rs U1, O1, O2, 6 B1, guard 3, 5, 6 ---- */
static void t_u1(void) { NEED(closed(), "close"); hw.ocv[2] = 2880; falls(S_GV14_EN, 4900, 5000 + 200, "cell 3 at 2.88 V (U1)"); run_s(1); CHECK(!strcmp(state(), "READY"), "U1 latched: %s", js); no_close("cell at 2.88 V"); hw.ocv[2] = 3300; run_s(1.5); CHECK(press_close(), "no close after U1 although the cell recovered"); }
static void t_u1_sag(void) { NEED(closed(), "close"); hw.ocv[2] = 2880; run_s(4); hw.ocv[2] = 3300; run_s(4); CHECK(sig[S_CONTACT].on, "a 4 s sag opens (U1 allows 5 s)"); }
static void t_cuv_real(void) { NEED(closed(), "close"); hw.ocv[1] = 2700; falls(S_CONTACT, 1500, 2400, "cell 2 at 2.70 V: BQ"); hw.ocv[1] = 3300; stays_open(8, "CUV recovers"); }
static int after(const char *what) { const char *p = strstr(log_text(), what); return p ? atoi(p + strlen(what)) : -99; }
static void t_rel_said(void) {                               /* bench 35 (c): O1 at full current. The relay's node and the shunt, each in ms after the command */
    NEED(charging(), "charging"); CHECK(!said("charger relay off at"), "said while charging"); log_mark(); hw.ocv[3] = 3615; NEED(UNTIL(!sig[S_CHG_RLY].on, 3000), "no O1"); run_s(2.5); CHECK(sig[S_CONTACT].on, "opened");
    const int ma = after("charger relay off at "), n = after("node released after "), a = after("2 A or less after "); CHECK(ma > 15000 && n >= 10 && n <= 30 && a >= 10 && a <= 60 && !said("says nothing"), "%d mA, %d ms, %d ms", ma, n, a); }
static void t_rel_weld(void) {                               /* the current goes on: never "after 10 ms" */
    NEED(charging(), "charging"); hw.rly_weld = true; log_mark(); hw.ocv[3] = 3615; NEED(UNTIL(!sig[S_CHG_RLY].on, 3000), "no O1"); run_s(2.5); const int n = after("node released after "), a = after("2 A or less after "); CHECK(n >= 10 && a == -1, "node %d ms, current %d ms", n, a); }
static bool rel_o1(void) { hw.ocv[3] = 3615; if (!UNTIL(!sig[S_CHG_RLY].on, 3000)) return false; run_s(2.5); hw.ocv[3] = 3400; return true; }
static bool rel_is(const char *w) { return http("GET", "/api/live", NULL, NULL) == 200 && strstr(web.body, "\"rly_off\":") && !strncmp(strstr(web.body, "\"rly_off\":") + 10, w, strlen(w)); }
static const char *rel_js(void) { http("GET", "/api/live", NULL, NULL); const char *p = strstr(web.body, "\"rly_off\""); return p ? p : "missing"; }
static int rel_v(const char *k) { const char *p = strstr(rel_js(), k); return !p || !strncmp(p + strlen(k), "null", 4) ? -1 : atoi(p + strlen(k)); }
static void t_rel_page(void) {                               /* the same numbers on the page; kept over a power loss at rest, then without an age */
    NEED(charging(), "charging"); CHECK(rel_is("null"), "something before the first stop: %.120s", rel_js()); NEED(rel_o1(), "no O1"); const int ma = rel_v("\"ma\":"), n = rel_v("\"node_ms\":"), a = rel_v("\"amps_ms\":"), g = rel_v("\"ago_s\":");
    CHECK(ma == after("charger relay off at ") && n == after("node released after ") && a == after("2 A or less after ") && ma > 15000 && g >= 1 && g <= 4, "%.160s", rel_js()); run_s(60); CHECK(rel_v("\"ago_s\":") >= g + 59, "age stands still: %.160s", rel_js());
    hw.ac = false; pulse_button(300); run_s(5); NEED(!sig[S_CONTACT].on, "not open"); esp_power_on(); run_s(10); CHECK(rel_v("\"ma\":") == ma && rel_v("\"node_ms\":") == n && rel_v("\"amps_ms\":") == a && rel_v("\"ago_s\":") == -1, "after a power loss: %.160s", rel_js()); }
static void t_rel_off(void) {                                /* flash refused it at rest: tried again at the switch-off */
    NEED(charging() && rel_o1(), "no O1"); const int ma = rel_v("\"ma\":"); hw.ac = false; hw.nvs_fail = true; pulse_button(300); run_s(5); hw.nvs_fail = false; run_s(1); hw.button = true; run_s(12); hw.button = false; run_s(6); NEED(!hw.esp_on, "not off"); esp_power_on(); run_s(10); CHECK(ma > 0 && rel_v("\"ma\":") == ma, "lost: %.160s", rel_js()); }
static void t_rel_not(void) {                                /* cut short by the opening, under 2 A, or a record that makes no sense: nothing on the page */
    NEED(charging(), "charging"); hw.rly_weld = true; hw.ocv[3] = 3615; NEED(UNTIL(!sig[S_CHG_RLY].on, 3000), "no O1"); pulse_button(300); run_s(3); CHECK(!sig[S_CONTACT].on && said("charger relay off at") && rel_is("null"), "cut short: %.160s", rel_js()); }
static void t_rel_low(void) { NEED(charging(), "charging"); hw.charger_a = 1; run_s(3); hw.ocv[3] = 3650; UNTIL(!sig[S_CHG_RLY].on, 5000); run_s(3); CHECK(said("says nothing") && rel_is("null"), "under 2 A: %.160s", rel_js()); }
static void t_rel_bad(void) { NEED(ready(), "start"); const int32_t b[3] = {-5, 10, 20}; const uint8_t m = 1; nvs_put("rlyoff", "rec", b, sizeof b); nvs_put("rlyoff", "set", &m, 1); esp_power_on(); run_s(10); CHECK(rel_is("null"), "a damaged record: %.160s", rel_js()); }
static void t_rel_open(void) { NEED(charging(), "charging"); pulse_button(300); run_s(3); CHECK(!said("charger relay off at"), "an opening is not a measurement"); }
static void t_o1(void) { NEED(charging(), "charging"); hw.ocv[3] = 3615; falls(S_CHG_RLY, 900, 1150, "cell 4 at 3.625 V (O1)"); CHECK(sig[S_CONTACT].on, "O1 opened the contactor"); sig_reset(); hw.ocv[3] = 3400; run_s(60); CHECK(!sig[S_CHG_RLY].n_on, "charging again 60 s after O1, not before 10 min"); }
static void t_hv(void) { NEED(closed(), "close"); hw.ext_a = 1; hw.ocv[0] = 3660; falls(S_GV14_EN, 1900, 2150, "cell 1 at 3.66 V from an outside source"); CHECK(!strcmp(fault(), "E_CHG"), "fault %s, not E_CHG", js); }
static void guard(const char *n) { run_s(1.5); no_close(n); }
static void t_guard_low(void) { NEED(ready(), "start"); hw.ocv[1] = 2960; guard("cell 2 at 2.96 V"); }
static void t_guard_high(void) { NEED(ready(), "start"); hw.ocv[1] = 3630; guard("cell 2 at 3.63 V"); }
static void t_guard_over(void) { NEED(ready(), "start"); hw.bleed_ohm = 1e9; hw.bus = 14000; guard("LOAD+ 0.8 V over B+"); }
static void t_guard_cold(void) { NEED(ready(), "start"); hw.cell_c[3] = -22; guard("cell NTC4 at -22 C"); }
static void t_guard_hot(void) { NEED(ready(), "start"); hw.cell_c[4] = 63; guard("cell NTC5 at 63 C"); }
static void t_truth(void) {                                 /* what the pack says is what the pack has: every channel different */
    hw.ocv[0] = 3301; hw.ocv[1] = 3312; hw.ocv[2] = 3323; hw.ocv[3] = 3334; hw.cell_c[0] = 21; hw.cell_c[1] = 23; hw.cell_c[2] = 26; hw.cell_c[3] = 28; hw.cell_c[4] = 19; hw.board_c = 33; NEED(closed(), "close"); hw.load_a = 40; run_s(2); NEED(http("GET", "/api/live", NULL, NULL) == 200, "no answer");
    double v[4], t[5], b, i; const char *p = strstr(web.body, "\"cells\":["), *q = strstr(web.body, "\"temps\":{\"cell\":["); NEED(p && q && sscanf(p + 9, "%lf,%lf,%lf,%lf", v, v + 1, v + 2, v + 3) == 4 && sscanf(q + 17, "%lf,%lf,%lf,%lf,%lf", t, t + 1, t + 2, t + 3, t + 4) == 5, "answer not understood");
    json_get("board", js, sizeof js); b = atof(js); json_get("i", js, sizeof js); i = atof(js);
    for (int k = 0; k < 4; k++) CHECK(fabs(v[k] * 1000 - hw.v[k]) < 3, "cell %d: %.3f V shown, %.3f real", k + 1, v[k], hw.v[k] / 1000);
    for (int k = 0; k < 5; k++) CHECK(fabs(t[k] - hw.cell_c[k]) < 0.5, "cell NTC %d: %.1f C shown, %.1f real", k + 1, t[k], hw.cell_c[k]);
    CHECK(fabs(b - 33) < 0.5, "board %.1f C shown, 33 real", b); CHECK(fabs(fabs(i) - 40) < 0.3, "%.1f A shown, 40 real", i); }

/* ---- temperature: rs T1, T2, 6 ---- */
static void hot(int k, double c, const char *n) { NEED(closed(), "close"); if (k < 5) hw.cell_c[k] = c; else hw.board_c = c; falls(S_GV14_EN, k < 3 ? 0 : 1900, 2000 + 200, n); CHECK(!strcmp(state(), "FAULT"), "%s: not latched", n); }
static void t_hot1(void) { hot(0, 62, "cell NTC1 at 62 C"); }
static void t_hot2(void) { hot(1, 62, "cell NTC2 at 62 C"); }
static void t_hot3(void) { hot(2, 62, "cell NTC3 at 62 C"); }
static void t_hot4(void) { hot(3, 62, "cell NTC4 at 62 C"); }
static void t_hot5(void) { hot(4, 62, "cell NTC5 at 62 C"); }
static void t_hot_board(void) { hot(5, 72, "board at 72 C"); }
static void t_cold4(void) { hot(3, -22, "cell NTC4 at -22 C"); }
static void t_warm_ok(void) { NEED(closed(), "close"); hw.cell_c[3] = 57; hw.board_c = 66; run_s(10); CHECK(sig[S_CONTACT].on, "opens at 57 C cells, 66 C board"); }
static void lost(int k, bool sh, bool adc, const char *n) { NEED(closed(), "close"); if (adc) hw.adc_fail[k == 5 ? 7 : k + 2] = true; else if (sh) hw.ntc_short[k] = true; else hw.ntc_open[k] = true; falls(S_GV14_EN, 0, 2000 + 200, n); }
static void t_ntc1_open(void) { lost(0, false, false, "NTC1 lead broken"); }
static void t_ntc4_open(void) { lost(3, false, false, "NTC4 lead broken"); }
static void t_ntc4_short(void) { lost(3, true, false, "NTC4 shorted"); }
static void t_ntc5_adc(void) { lost(4, false, true, "ADC gives no value for NTC5"); }
static void t_ntc4_adc(void) { lost(3, false, true, "ADC gives no value for NTC4"); }
static void t_board_adc(void) { lost(5, false, true, "ADC gives no value for the board NTC"); }
static void t_board_open(void) { lost(5, false, false, "board NTC open"); }

/* ---- charging: rs 6 ---- */
static void t_chg(void) { NEED(charging(), "charging"); run_s(20); CHECK(sig[S_RELAY].on && sig[S_CONTACT].on, "charging stopped: %s", fault()); hw.button = true; run_ms(300); hw.button = false; const int64_t t0 = T; UNTIL(!sig[S_GV14_EN].on, 1000); CHECK(!sig[S_CHG_RLY].on && sig[S_CHG_RLY].t_off >= t0 - 300 * MS && sig[S_GV14_EN].t_off - sig[S_CHG_RLY].t_off >= 20 * MS - 200, "relay %.1f ms before GV14, at least 20", MSF(sig[S_GV14_EN].t_off - sig[S_CHG_RLY].t_off)); }
static void t_chg_no_ac(void) { NEED(closed(), "close"); sig_reset(); run_s(10); CHECK(!sig[S_CHG_RLY].n_on, "charger relay on without mains"); hw.ac_fixed_mv = 9000; run_s(5); CHECK(!sig[S_CHG_RLY].n_on, "charger relay on at 9 V on AC_SENSE"); }
static void t_chg_adc(void) { NEED(closed(), "close"); hw.adc_fail[8] = true; hw.ac = true; sig_reset(); run_s(5); CHECK(!sig[S_CHG_RLY].n_on, "charges with an AC_SENSE that can't be read"); }
static void t_chg_open(void) { NEED(ready(), "start"); hw.ac = true; sig_reset(); run_s(10); CHECK(!sig[S_CHG_RLY].n_on, "relay on with the contactor open"); }
static void t_chg_ok47(void) { for (int i = 0; i < 5; i++) hw.cell_c[i] = 46.5; hw.board_c = 30; NEED(charging(), "charging at 46.5 C cells"); }
static void chg_stop(int k, double c, const char *n) { NEED(charging(), "charging"); if (k < 5) hw.cell_c[k] = c; else hw.board_c = c; falls(S_CHG_RLY, 0, 2200, n); run_ms(100); CHECK(sig[S_CONTACT].on, "%s: opened the contactor", n); }
static void t_chg_hot1(void) { chg_stop(0, 51.3, "cell NTC1 at 51.3 C, limit 50"); }
static void t_chg_hot3(void) { chg_stop(2, 51.3, "cell NTC3 at 51.3 C, limit 50"); }
static void t_chg_hot4(void) { chg_stop(3, 51.3, "cell NTC4 at 51.3 C, limit 50"); }
static void t_chg_cold1(void) { chg_stop(0, 1.6, "cell NTC1 at 1.6 C, limit 2"); }
static void t_chg_cold5(void) { chg_stop(4, 0.5, "cell NTC5 at 0.5 C, limit 2"); }
static void t_chg_board(void) { chg_stop(5, 46.5, "board at 46.5 C, limit 45"); hw.board_c = 42; sig_reset(); run_s(20); CHECK(!sig[S_CHG_RLY].n_on, "charging again at 42 C, resume at 40"); hw.board_c = 38; run_s(20); CHECK(sig[S_CHG_RLY].on, "no charging at 38 C"); }
static void t_chg_start_mv(void) { hw.ocv[2] = 3570; hw.ac = true; NEED(closed(), "close"); sig_reset(); run_s(10); CHECK(!sig[S_CHG_RLY].n_on, "charging starts at 3.57 V, limit 3.55"); }
static void chg_lost(int ms, bool alert) {                  /* FW-11: 50 ms from the drop, whatever ALERT says and wherever in the 100 ms poll and the 1 s pass it falls */
    NEED(charging(), "charging"); run_ms(ms); if (alert) hw.bq.alarm |= 0x8000; hw.qr2 = -1; falls(S_GV14_EN, 38, 90, "relay drive lost"); CHECK(!strcmp(fault(), "E_RLY"), "fault %s, not E_RLY", js); }
static void t_chg_lost_a(void) { chg_lost(0, false); } static void t_chg_lost_b(void) { chg_lost(37, true); } static void t_chg_lost_c(void) { chg_lost(75, true); } static void t_chg_lost_d(void) { chg_lost(960, true); }
static void t_alert_empty(void) {                           /* an ALERT without a cause: the interrupt has dropped the relay. No fault, charging goes on, also when the ALERT falls into the 1 s pass */
    NEED(charging(), "charging"); for (int k = 0; k < 60; k++) { run_ms(1023); sig_reset(); hw.bq.alarm |= 0x8000; NEED(UNTIL(sig[S_ALERT].on, 100), "no ALERT"); run_ms(120); CHECK(sig[S_CHG_RLY].on, "charging doesn't go on"); CHECK(sig[S_CONTACT].on && !strcmp(st_fault(), "E_NONE"), "an empty ALERT opened the contactor or latched %s", js); CHECK(!sig[S_ALERT].on, "ALERT not cleared"); } }
static void t_chg_relay_lost(void) { NEED(charging(), "charging"); hw.qr2 = -1; falls(S_CHG_RLY, 0, 250, "relay drive lost"); UNTIL(!sig[S_GV14_EN].on, 300); CHECK(!sig[S_GV14_EN].on, "contactor stays closed after an unexplained relay fault"); CHECK(!strcmp(fault(), "E_RLY"), "fault %s, not E_RLY", js); }
static void t_chg_cov(void) { NEED(charging(), "charging"); hw.ocv[0] = 3645; falls(S_RELAY, 0, 500, "cell 1 at 3.655 V: BQ COV"); hw.ocv[0] = 3450; run_s(6); CHECK(!strcmp(st_fault(), "E_NONE") && sig[S_CONTACT].on, "a normal end of charge latched %s", js); }

/* ---- button: rs 7, FW-2 ---- */
static void t_btn_bounce(void) { NEED(ready(), "start"); sig_reset(); for (int i = 0; i < 30; i++) { hw.button = !hw.button; run_ms(7); } hw.button = false; run_s(4); CHECK(!sig[S_PRE_EN1].n_on && !sig[S_GV14_EN].n_on, "contact bounce of 7 ms counts as a press"); }
static void t_btn_stuck(void) { NEED(ready(), "start"); sig_reset(); hw.button = true; run_s(40); hw.button = false; run_s(5); CHECK(!sig[S_GV14_EN].n_on && !hw.bq.shutdowns, "a button stuck for 40 s closed or switched off"); }
static void t_btn_clear(void) { NEED(closed(), "close"); hw.q802 = -1; run_s(2); hw.q802 = 0; no_close("latched fault"); run_s(2); hw.bus = 0; pulse_button(4000); run_s(9); CHECK(!strcmp(state(), "READY"), "a long press didn't clear the fault: %s", js); CHECK(press_close(), "no close after the clear"); }
static void t_btn_clear_uv(void) { NEED(closed(), "close"); hw.force_ss[0] = 4; run_s(2); hw.force_ss[0] = 0; hw.ocv[0] = 2950; run_s(3); pulse_button(4000); run_s(9); CHECK(!strcmp(st_fault(), "E_BQ"), "E_BQ cleared with a cell at 2.95 V (needs 3.00)"); }
static void t_btn_off(void) { NEED(closed(), "close"); hw.load_a = 5; hw.button = true; run_s(11); CHECK(!hw.bq.shutdowns, "off acts before the release"); hw.button = false; run_s(4); CHECK(hw.bq.shutdowns == 1 && !hw.esp_on, "the pack isn't off after an 11 s press"); CHECK(!sig[S_CONTACT].on && sig[S_CONTACT].t_off < sig[S_RST_SHUT].t_on, "SHUTDOWN before the contactor was open"); stays_open(5, "switched off"); }
/* what the E_SHUNT text tells the user to do: hold 10 s, let go: off, although the fault is latched and the shunt still silent; 10 s later a press wakes the board, and with the shunt back it closes. k 1: found while open */
static void shunt_cycle(bool open) {
    if (open) { NEED(ready(), "start"); hw.sh_dead = true; run_s(10); CHECK(!strcmp(st_fault(), "E_SHUNT"), "open, shunt silent: %s", st_fault()); } else { NEED(closed(), "close"); hw.sh_dead = true; run_s(3); }
    fault(); CHECK(!strcmp(js, "E_SHUNT"), "fault %s", js); CHECK(http("GET", "/api/live", NULL, NULL) == 200 && strstr(web.body, "\"text\":\"Shunt doesn't answer. Hold the button for 10 s and let go to switch the pack off, wait 10 s, then switch it on again. If it comes back, check the shunt cable.\""), "text not in /api/live: %.300s", strstr(web.body, "\"faults\"") ? strstr(web.body, "\"faults\"") : web.body);
    hw.button = true; run_s(10.1); hw.button = false; run_s(4); CHECK(hw.bq.shutdowns == 1 && !hw.esp_on, "E_SHUNT latched: a 10 s press doesn't switch the pack off"); CHECK(!sig[S_GV14_EN].on && !sig[S_CONTACT].on, "contactor on"); NEED(!hw.esp_on, "still on");
    run_s(10); hw.sh_dead = false; hw.bus = 0; hw.button = true; run_s(3); hw.button = false; run_s(9); CHECK(hw.esp_on, "doesn't wake"); CHECK(!strcmp(st_fault(), "E_NONE"), "after the restart: %s", st_fault()); CHECK(press_close(), "no close after the restart: %s", fault()); }
static void t_shunt_cycle(void) { shunt_cycle(false); }
static void t_shunt_cycle_open(void) { shunt_cycle(true); }
static void t_btn_wake(void) { NEED(ready(), "start"); hw.button = true; run_s(11); hw.button = false; run_s(4); NEED(!hw.esp_on, "not off"); hw.bus = 0; sig_reset(); hw.button = true; run_s(7); hw.button = false; run_s(9); CHECK(hw.esp_on && !sig[S_CONTACT].n_on, "the press that wakes the pack closes it"); CHECK(press_close(), "no close after waking"); }
static void t_idle_off(void) { NEED(ready(), "start"); run_s(570); CHECK(hw.esp_on && !hw.bq.shutdowns, "off before 10 min"); run_s(40); CHECK(hw.bq.shutdowns == 1 && !hw.esp_on, "not off after 10 min open and untouched"); }

/* ---- balancing: spec/balancing.md ---- */
static void bal_setup(void) { hw.ocv[0] = 3460; hw.ocv[1] = hw.ocv[2] = 3420; hw.ocv[3] = 3420; }
static void t_bal(void) { bal_setup(); NEED(ready(), "start"); run_s(5); CHECK(sig[S_BALANCE].on && hw.bq.bal == 1, "cell 1 40 mV high at 3.46 V: balancing mask 0x%04X, not 1", hw.bq.bal); hw.ocv[0] = 3421; hw.ocv[3] = 3460; run_s(4); CHECK(hw.bq.bal == 0x8000, "cell 4 high: mask 0x%04X, not 0x8000", hw.bq.bal); }
static void t_bal_fault(void) { bal_setup(); NEED(ready(), "start"); run_s(5); NEED(sig[S_BALANCE].on, "no balancing"); hw.sh_oc = true; run_s(3); CHECK(!sig[S_BALANCE].on, "balancing goes on with a latched fault"); }
static void t_bal_core_fault(void) { bal_setup(); NEED(ready(), "start"); run_s(5); NEED(sig[S_BALANCE].on, "no balancing"); hw.f202_open = true; hw.bus = 0; pulse_button(300); run_s(8); NEED(!strcmp(fault(), "E_PRE_OPEN"), "fault %s", js); CHECK(!sig[S_BALANCE].on, "balancing goes on in a core fault"); }
static void t_bal_shunt(void) { bal_setup(); NEED(ready(), "start"); run_s(5); NEED(sig[S_BALANCE].on, "no balancing"); hw.sh_dead = true; run_s(4); CHECK(!sig[S_BALANCE].on, "balancing goes on without a shunt"); }
static void t_bal_hot(void) { bal_setup(); NEED(ready(), "start"); run_s(5); NEED(sig[S_BALANCE].on, "no balancing"); hw.cell_c[3] = 46.5; run_s(4); CHECK(!sig[S_BALANCE].on, "balancing at 46 C cells, limit 45"); }

/* ---- website: ota.md, web-control.md ---- */
static int ota(const char *tok, size_t n) { http_start("POST", "/api/ota", tok, NULL, n); return 0; }
static void ota_refused(const char *n) { ota(TOKEN, 100000); run_s(3); CHECK(!hw.ota.begins, "%s: update accepted", n); CHECK(web.status == 409, "%s: answer %d, not 409", n, web.status); }
static void t_ota_ok(void) { NEED(ready(), "start"); ota(TOKEN, 200000); NEED(UNTIL(hw.ota.set_boot, 30000), "update refused: %d %s", web.status, web.body); CHECK(hw.ota.bytes == 200000, "%u bytes written", hw.ota.bytes); run_s(2); CHECK(hw.restarts == 1, "no restart"); }
static void t_ota_token(void) { NEED(ready(), "start"); static const char *const K[] = {NULL, "wrong-token-000000", "CHANGE-ME-ota-token", ""}; for (int i = 0; i < 4; i++) { ota(K[i], 100000); run_s(2); CHECK(!hw.ota.begins && web.status == 401, "token %s: %d, begins %d", K[i] ? K[i] : "missing", web.status, hw.ota.begins); } }
static void t_ota_closed(void) { NEED(closed(), "close"); ota_refused("contactor closed"); CHECK(sig[S_CONTACT].on, "opened"); }
static void t_ota_precharge(void) { NEED(precharging(), "no precharge"); ota(TOKEN, 100000); run_ms(30); CHECK(!hw.ota.begins, "update accepted 50 ms into a precharge"); run_s(3); CHECK(!hw.ota.begins && web.status == 409, "answer %d, begins %d", web.status, hw.ota.begins); CHECK(sig[S_CONTACT].on, "a refused update stopped the close"); }
static void t_ota_coil(void) { NEED(ready(), "start"); hw.coil_open = true; run_s(3); NEED(!strcmp(st_fault(), "E_GV14"), "fault %s", js); ota_refused("coil node low without a command (not a hard fault)"); }
static void t_ota_relay(void) { NEED(ready(), "start"); hw.rly_coil_open = true; run_s(3); ota_refused("charger relay node low without a command"); }
static void t_ota_low(void) { hw.ocv[2] = 3150; NEED(ready(), "start"); ota_refused("cell 3 at 3.15 V"); }
static void t_ota_x2(void) { hw.usb = true; NEED(closed(), "close"); hw.load_a = 10; run_s(1); hw.q801 = 1; hw.gv14_weld = true; allow("flash written"); pulse_button(300); run_s(5); ota_refused("E_X2 standing"); }
static void t_ota_bq(void) { hw.usb = true; NEED(ready(), "start"); hw.force_ss[0] = 4; run_s(3); ota_refused("BQ discharge fault standing"); }
static void t_ota_len(void) { NEED(ready(), "start"); ota(TOKEN, 4000000); run_s(3); CHECK(!hw.ota.begins, "4 MB into a 3 MB slot accepted"); }
static void t_ota_press(void) {                             /* no close during an upload */
    NEED(ready(), "start"); hw.http_rate = 20000; ota(TOKEN, 200000); run_s(1.5); NEED(hw.ota.begins, "refused"); sig_reset(); pulse_button(300); run_s(5); CHECK(!sig[S_PRE_CUR].n_on && !sig[S_GV14_EN].n_on, "a press during an upload starts a close"); }
static void t_ota_recheck(void) { NEED(ready(), "start"); hw.http_rate = 20000; ota(TOKEN, 100000); run_s(2); NEED(hw.ota.begins, "refused"); hw.ocv[0] = 3100; UNTIL(web.done || hw.restarts, 15000); CHECK(!hw.ota.set_boot && !hw.restarts, "a cell fell to 3.10 V during the upload: still switched over"); CHECK(web.status == 409, "answer %d", web.status); hw.ocv[0] = 3300; run_s(1.5); hw.http_rate = 200000; CHECK(press_close(), "no close after a refused update"); }
static void t_ota_bad(void) { NEED(ready(), "start"); hw.img_bad = true; ota(TOKEN, 100000); run_s(4); CHECK(!hw.ota.set_boot && !hw.restarts, "an unsigned image is started"); CHECK(web.status == 400, "answer %d", web.status); }
static void t_ota_slow(void) { NEED(ready(), "start"); hw.http_rate = 5000; ota(TOKEN, 2000000); NEED(UNTIL(hw.ota.begins, 3000), "refused"); const int64_t t0 = T; UNTIL(hw.ota.aborts, 125000); CHECK(hw.ota.aborts && T - t0 <= 121 * SEC, "a trickling upload isn't ended after 120 s"); hw.http_rate = 200000; run_s(12); CHECK(press_close(), "no close after an ended upload"); }
static void t_ota_dead_client(void) { NEED(ready(), "start"); ota(TOKEN, 500000); run_s(0.5); NEED(hw.ota.begins, "refused"); hw.http_rate = -1; UNTIL(hw.ota.aborts, 40000); CHECK(hw.ota.aborts, "a dead client holds the update for over 40 s"); }
static void t_ota_verify(void) { hw.ota_pending_boot = true; NEED(boot(), "start"); no_close("update not verified yet"); CHECK(!hw.ota.valid, "marked valid without a request served"); http("GET", "/status", NULL, NULL); run_s(3); CHECK(hw.ota.valid == 1, "not marked valid after /status"); CHECK(press_close(), "no close after the update was verified"); }
static void t_ota_rollback(void) { hw.ota_pending_boot = true; NEED(boot(), "start"); run_s(280); CHECK(!hw.ota.rollback, "rolled back before 5 min"); run_s(25); CHECK(hw.ota.rollback == 1 && hw.restarts == 1, "no rollback after 5 min without a request"); }
static void t_ota_clear(void) {                             /* ota: a long press over a latch clears it and runs the self-test, which must not meet a flash write */
    NEED(ready(), "start"); hw.sh_oc = true; run_s(3); hw.sh_oc = false; hw.bus = 0; run_s(2); NEED(!strcmp(st_fault(), "E_OC"), "fault %s", js); hw.http_rate = 20000; ota(TOKEN, 300000); run_s(1.5); NEED(hw.ota.begins, "refused"); sig_reset(); pulse_button(4000); run_s(4); CHECK(!sig[S_GV14_EN].n_on && !sig[S_PRE_EN1].n_on, "a clear during an upload runs the self-test"); }
static void t_ota_selftest(void) { NEED(ready(), "start"); hw.http_rate = 20000; ota(TOKEN, 100000); run_s(1.5); NEED(hw.ota.begins, "refused"); sig_reset(); run_s(2); CHECK(!sig[S_GV14_EN].n_on, "self-test pulses during an upload"); }
static void t_lockout(void) {                               /* ota.md, st_ota.h: 5 wrong tokens lock for 60 s; a request without the header doesn't count */
    NEED(ready(), "start"); for (int i = 0; i < 8; i++) CHECK(http("POST", "/selftest", NULL, "") == 401, "no token: %d", web.status); CHECK(http("POST", "/selftest", TOKEN, "") == 202, "requests without a token lock the right one out: %d", web.status); run_s(9);
    for (int i = 0; i < 5; i++) http("POST", "/selftest", "wrong-token-000000", ""); CHECK(http("POST", "/selftest", TOKEN, "") == 401, "no lockout after 5 wrong tokens"); run_s(61); CHECK(http("POST", "/selftest", TOKEN, "") == 202, "still locked after 61 s: %d", web.status); }
static void t_selftest(void) { NEED(ready(), "start"); sig_reset(); CHECK(http("POST", "/selftest", NULL, "") == 401 && http("POST", "/selftest", "wrong-token-000000", "") == 401, "without the token: %d", web.status); run_s(3); CHECK(!sig[S_GV14_EN].n_on, "self-test ran without the token"); CHECK(http("POST", "/selftest", TOKEN, "") == 202, "right token: %d", web.status); run_s(6); CHECK(sig[S_GV14_EN].n_on >= 1, "self-test didn't run"); }
static void t_selftest_closed(void) { NEED(closed(), "close"); hw.load_a = 10; sig_reset(); http("POST", "/selftest", TOKEN, ""); CHECK(web.status == 409, "self-test with the contactor closed: %d, not 409", web.status); run_s(5); CHECK(sig[S_CONTACT].on && !sig[S_GV14_EN].n_on, "self-test ran on a closed pack"); }
static void t_selftest_race(void) {                         /* asked for in READY, and the button closes before the 1 Hz part gets to it */
    NEED(ready(), "start"); hw.button = true; run_ms(300); hw.button = false; for (int i = 0; i < 60; i++) { run_ms(2); if (sig[S_PRE_EN1].on) break; } sig_reset(); http("POST", "/selftest", TOKEN, ""); run_s(5); CHECK(sig[S_GV14_EN].max_on == 0 || sig[S_GV14_EN].max_on > 60, "self-test pulses in the middle of a close"); CHECK(hw.dv_close_max <= 1000, "closed over %.0f mV", hw.dv_close_max); }
static void t_selftest_closing(void) {                      /* spec 6: only with the pack idle. Asked at every moment of a close: no test pulse in between */
    NEED(ready(), "start"); for (int k = 0; k < 20; k++) { hw.bus = 0; run_s(1); sig_reset(); pulse_button(300); run_ms(k * 60); http("POST", "/selftest", TOKEN, ""); const bool ok = UNTIL(sig[S_CONTACT].on, 9000); run_s(1.5); CHECK(ok && sig[S_GV14_EN].n_on == 1, "/selftest %d ms after the press: GV14_EN on %d times, contactor %d", 300 + k * 60, sig[S_GV14_EN].n_on, sig[S_CONTACT].on); if (!sig[S_CONTACT].on) return; pulse_button(300); run_s(3); } }
static void t_selftest_latched(void) { NEED(closed(), "close"); hw.sh_oc = true; run_s(3); hw.sh_oc = false; http("POST", "/selftest", TOKEN, ""); run_s(8); CHECK(strcmp(st_fault(), "E_NONE"), "/selftest cleared a latched fault"); }
static int arm(const char *tok, const char *cmd, const char *seen, char code[32]) { char b[80]; snprintf(b, sizeof b, "cmd=%s&seen=%s", cmd, seen); int s = http("POST", "/api/control/arm", tok, b); json_get("code", code, 32); return s; }
static int confirm(const char *tok, const char *cmd, const char *code) { char b[80]; snprintf(b, sizeof b, "cmd=%s&code=%s", cmd, code); return http("POST", "/api/control/confirm", tok, b); }
static void t_web_close(void) { NEED(ready(), "start"); run_s(1); char c[32]; sig_reset(); CHECK(arm(NULL, "close", "READY", c) == 401 && arm("wrong-token-000000", "close", "READY", c) == 401, "arm without the token: %d", web.status); CHECK(arm(TOKEN, "close", "READY", c) == 200 && strlen(c) == 16, "arm: %d %.80s", web.status, web.body); CHECK(confirm(NULL, "close", c) == 401, "confirm without the token: %d", web.status); CHECK(confirm(TOKEN, "close", "0123456789abcdef") != 200, "a wrong code closes"); run_s(4); CHECK(!sig[S_GV14_EN].n_on, "closed without a right confirm");
    CHECK(arm(TOKEN, "close", "READY", c) == 200, "second arm: %d %.80s", web.status, web.body); CHECK(confirm(TOKEN, "close", c) == 200, "confirm: %d %.80s", web.status, web.body); CHECK(UNTIL(sig[S_CONTACT].on, 6000), "a confirmed website close doesn't close"); run_s(2);
    CHECK(arm(TOKEN, "open", "CLOSED", c) == 200, "arm open: %d %.80s", web.status, web.body); confirm(TOKEN, "open", c); CHECK(UNTIL(!sig[S_CONTACT].on, 300), "a confirmed website open doesn't open"); }
/* ---- the GV14 opened against charge current (core/pc_lock; ops 2026-12-24, round 6 N) ---- */
static int step(int from, int to) { char b[90], c[32]; snprintf(b, sizeof b, "cmd=step&seen=%d&a=%d", from, to); if (http("POST", "/api/control/arm", TOKEN, b) != 200) return web.status; json_get("code", c, sizeof c); return confirm(TOKEN, "step", c); }
static int step_now(void) { char v[12]; return http("GET", "/api/live", NULL, NULL) == 200 && json_get("step_a", v, sizeof v) ? atoi(v) : -1; }
static bool step_to(int a) { static const int S[] = {40, 80, 120, 150, 175}; for (int i = 0; S[i] < a; i++) { if (step(S[i], S[i + 1]) != 200) return false; run_ms(300); if (step_now() != S[i + 1]) return false; } return true; }
static bool says(const char *t) { http("GET", "/api/live", NULL, NULL); return strstr(web.body, t) != NULL; }
static bool logs(const char *t) { http("GET", "/log", NULL, NULL); return strstr(web.body, t) != NULL; }
static void off_and_on(void) { hw.ac = false; hw.button = true; run_s(12); hw.button = false; run_s(6); NEED(!hw.esp_on, "not off"); bq_power_cycle(); hw.bus = 0; esp_power_on(); run_s(12); }   /* REG1 feeds the ESP32: both wake together */
static void over_40(const char *what) { hw.bus = 0; NEED(press_close(), "%s: no close", what); run_s(1.2); hw.load_a = 38; run_s(8); CHECK(sig[S_CONTACT].on, "%s: 38 A opens", what); CHECK(says("\"step_a\":40,"), "%s: page doesn't say 40 A", what); hw.load_a = 60; falls(S_GV14_EN, 1900, 2150, what); hw.load_a = 0; }
/* ---- first use: current steps (round 6 C) ---- */
static void t_step_off(void) { NEED(ready(), "start"); CHECK(step_now() == 40, "starts at %d A", step_now()); NEED(step_to(120), "steps to 120 A: %d %.100s", web.status, web.body); hw.bus = 0; NEED(press_close(), "close"); run_s(1.2); hw.load_a = 115; run_s(8); CHECK(sig[S_CONTACT].on, "115 A opens in the 120 A step"); hw.load_a = 0; run_s(1);
    pulse_button(300); run_s(2); CHECK(step_now() == 120, "an ordinary opening changes the step to %d A", step_now()); off_and_on(); CHECK(step_now() == 40, "after off and on: %d A", step_now()); CHECK(logs("E_STEP"), "not in the log: %.300s", web.body); over_40("after off and on"); }
static void t_step_crash(void) { NEED(ready() && step_to(80) && press_close(), "start"); run_s(1); hw.spi_hang = true; run_ms(1300); hw.spi_hang = false; run_s(76); CHECK(step_now() == 40, "after a crash: %d A", step_now()); over_40("after a crash"); }
static void t_step_no(void) { NEED(ready(), "start"); char c[32]; CHECK(arm("wrong-token-000000", "step", "40&a=80", c) == 401 && step_now() == 40, "wrong password: %d", web.status); CHECK(step(40, 120) == 409 && step(40, 175) == 409 && step(40, 60) == 409 && step(80, 120) == 409 && step_now() == 40, "a skipped, unknown or unseen step: %d A", step_now());
    CHECK(step_to(150), "to 150 A: %d %.100s", web.status, web.body); CHECK(step(150, 175) == 409 && strstr(web.body, "charge level") && step_now() == 150, "175 A with an unknown charge: %d %.200s", web.status, web.body); CHECK(step(150, 80) == 200, "down: %d", web.status); run_ms(300); CHECK(step_now() == 80, "down to 80 A: %d", web.status);
    ota(TOKEN, 200000); run_ms(200); CHECK(step(80, 120) != 200, "a step during an update"); run_s(30); }
static void t_step_on(void) { NEED(closed(), "close"); CHECK(step(40, 80) == 409 && step_now() == 40 && sig[S_CONTACT].on, "a step with the output on: %d", web.status); }
static void t_step_mid(void) { NEED(ready(), "start"); char c[32]; CHECK(arm(TOKEN, "step", "40&a=80", c) == 200, "arm: %d", web.status); esp_reset_now(4, true); run_s(12); CHECK(confirm(TOKEN, "step", c) != 200 && step_now() == 40, "a restart between the two presses: %d, %d A", web.status, step_now()); }
/* ---- 8 h of charging (round 6 D) ---- */
#define H8 28800000u
static void hours_put(uint32_t ms) { static const uint8_t one = 1; pc_hours_blob_t b = ((pc_hours_blob_t (*)(uint32_t))model_sym("pc_hours_blob"))(ms); nvs_put("hours", "set", &one, 1); nvs_put("hours", "rec", &b, sizeof b); }
static int hours_s(void) { http("GET", "/api/live", NULL, NULL); const char *p = strstr(web.body, "\"charge_time\":{\"s\":"); return p ? atoi(p + 19) : -1; }
static void hours_wait(const char *what) { hw.ac = true; hw.bus = 0; if (!sig[S_CONTACT].on) NEED(press_close(), "%s: no close: %.900s", what, says("\"lock\"") ? strstr(web.body, "\"lock\"") : ""); sig_reset(); run_s(8); CHECK(!sig[S_CHG_RLY].n_on, "%s: charges again", what); CHECK(hours_s() == 28800 && says("\"again\":true"), "%s: page: %d s", what, hours_s()); }
static void hours_again(const char *what) { char c[32]; CHECK(arm(TOKEN, "again", "WAIT", c) == 200 && confirm(TOKEN, "again", c) == 200, "%s: Charge again: %d %.100s", what, web.status, web.body); CHECK(UNTIL(sig[S_RELAY].on, 5000) && sig[S_CONTACT].on, "%s: Charge again doesn't charge", what); CHECK(hours_s() < 10, "%s: the count goes on at %d s", what, hours_s()); }
static void t_hours(void) { hours_put(H8 - 20000); NEED(charging(), "charging"); CHECK(hours_s() > 28779, "starts from %d s", hours_s()); run_s(12); CHECK(sig[S_RELAY].on, "stops too soon"); NEED(UNTIL(!sig[S_RELAY].on, 10000), "8 h: goes on charging"); run_s(1); CHECK(sig[S_CONTACT].on && says("\"fault\":null"), "8 h opens the contactor: %s", fault()); char c[32]; hours_wait("8 h"); hw.ac = false; run_s(5); hours_wait("unplugged"); CHECK(arm(TOKEN, "again", "CLOSED", c) == 409, "again without the page saying so"); hours_again("8 h"); }
static void t_hours_crash(void) { hours_put(H8 - 600000); NEED(charging(), "charging"); run_s(20); const int a = hours_s(); hw.spi_hang = true; run_ms(1300); hw.spi_hang = false; run_s(14); CHECK(hours_s() >= a && hours_s() < 28800, "a crash: %d s, before %d s", hours_s(), a); }
static void t_hours_wait_reset(void) { hours_put(H8 - 5000); NEED(charging(), "charging"); NEED(UNTIL(!sig[S_RELAY].on, 9000), "no stop"); hw.ac = false; pulse_button(300); run_s(3); hw.bus = 0; esp_reset_now(3, true); run_s(12); hours_wait("a restart"); hours_again("a restart"); }
static void t_hours_off(void) { NEED(charging(), "charging"); run_s(20); const int a = hours_s(); hw.ac = false; pulse_button(300); run_s(2); off_and_on(); CHECK(hours_s() >= a && hours_s() < a + 30, "switched off and on: %d s, before %d s", hours_s(), a); hw.ac = true; hw.bus = 0; NEED(press_close(), "no close"); CHECK(UNTIL(sig[S_RELAY].on, 5000), "a clean switch-off stops charging"); }
static void t_hours_power(void) { NEED(charging(), "charging"); run_s(5); hw.ac = false; esp_power_on(); run_ms(100); hw.bus = 0; run_s(12); hours_wait("power lost while charging"); hours_again("power lost"); }
static bool locked(void) { return http("GET", "/api/live", NULL, NULL) == 200 && strstr(web.body, "\"lock\":{\"on\":true"); }
static int logged(void) { http("GET", "/log", NULL, NULL); int n = 0; for (const char *q = web.body; (q = strstr(q, "E_GV_CHG")); q++) n++; return n; }
static int unlock(const char *mv, const char *a) { char b[90], c[32]; snprintf(b, sizeof b, "cmd=unlock&seen=LOCKED&mv=%s&a=%s", mv, a); if (http("POST", "/api/control/arm", TOKEN, b) != 200) return web.status; json_get("code", c, sizeof c); return confirm(TOKEN, "unlock", c); }
static void web_no_close(const char *what) { char c[32]; sig_reset(); if (arm(TOKEN, "close", "READY", c) == 200) confirm(TOKEN, "close", c); run_s(4); CHECK(!sig[S_GV14_EN].n_on && !sig[S_PRE_CUR].n_on, "%s: the website closes it", what); }
static void now_locked(const char *by, int before) {        /* everything that must hold once it has happened */
    char t[60]; run_s(1.5); NEED(!sig[S_CONTACT].on, "%s: contactor still closed", by); CHECK(locked(), "%s: not locked: %.400s", by, strstr(web.body, "\"lock\"")); snprintf(t, sizeof t, "\"by\":\"%s", by); CHECK(strstr(web.body, t), "%s: reason: %.500s", by, strstr(web.body, "\"lock\"")); CHECK(strstr(web.body, "\"saved\":true"), "%s: not in flash", by);
    if (before >= 0) CHECK(strstr(web.body, before ? "\"relay_before\":true" : "\"relay_before\":false"), "%s: relay node: %.500s", by, strstr(web.body, "\"lock\"")); CHECK(logged() == 1, "%s: %d log entries", by, logged()); }
static void t_lock_healthy(void) {                          /* normal ends of charging: no entry, and it closes again */
    NEED(charging(), "charging"); hw.force_ss[1] = 0x10; NEED(UNTIL(!sig[S_RELAY].on, 200), "no charge stop"); run_s(2); hw.force_ss[1] = 0; run_s(1); CHECK(!locked() && !logged(), "a charge stop locks"); pulse_button(300); run_s(3); CHECK(!locked() && !logged(), "locked after a charge stop"); CHECK(press_close(), "no second close"); }
static void t_lock_button(void) { NEED(charging(), "charging"); hw.button = true; NEED(UNTIL(!sig[S_CONTACT].on, 400), "not open"); run_ms(100); hw.button = false; run_s(3); CHECK(!locked() && !logged(), "a healthy button-off while charging locks: %.400s", strstr(web.body, "\"lock\"")); CHECK(press_close(), "no second close"); }
static void t_lock_temp(void) { NEED(charging(), "charging"); hw.board_c = 72; NEED(UNTIL(!sig[S_CONTACT].on, 2600), "T1 doesn't open"); run_s(3); CHECK(!locked(), "T1 opens the relay first: no entry"); }
static void t_lock_stuck(void) {                            /* INV_OFF route with a stuck relay; then everything that must not unlock it */
    NEED(rly_go(), "start"); now_locked("switched off", 1); CHECK(strstr(web.body, "\"ma\"") == NULL && locked() && strstr(web.body, "\"relay_after\":true"), "relay node afterwards"); char m[24]; json_get("max_ma", m, sizeof m); CHECK(atoi(m) > 18000 && atoi(m) < 21000, "highest current %s mA, not about 20 A", m);
    hw.qr1 = 0; hw.ac = false; hw.bus = 0; no_close("locked"); pulse_button(4000); run_s(12); CHECK(!strcmp(st_fault(), "E_NONE"), "fault %s", js); CHECK(locked(), "a long press unlocks"); hw.bus = 0; no_close("locked, fault cleared"); CHECK(strstr(live("no_close"), "Don't use the pack"), "no reason after a refused press: %s", js); web_no_close("locked"); char c[32]; CHECK(arm(TOKEN, "close", "READY", c) == 409, "locked: the page may still ask for a close: %d", web.status);
    esp_reset_now(3, true); run_s(12); CHECK(locked() && logged() == 1, "gone, or booked again, after a restart"); hw.bus = 0; no_close("locked, restarted"); web_no_close("locked, restarted"); http("GET", "/api/live", NULL, NULL); CHECK(strstr(web.body, "\"cells\":[3."), "no cell readings while locked"); }
static void t_lock_clear(void) {
    NEED(rly_go(), "start"); run_s(2); NEED(locked() && !strcmp(st_fault(), "E_RLY"), "start: %s", js); char c[32];
    CHECK(http("POST", "/api/control/arm", "wrong-token-000000", "cmd=unlock&seen=LOCKED&mv=3&a=10") == 401, "wrong password: %d", web.status); CHECK(arm(TOKEN, "unlock", "LOCKED", c) == 400, "without the numbers: %d", web.status);
    static const char *const B[][2] = {{"4.1", "10"}, {"0.4", "10"}, {"0", "10"}, {"3", "9.4"}, {"3", "40.1"}, {"3", "0"}, {"-3", "10"}, {"abc", "10"}, {"3", "1e1"}, {"3..1", "10"}}; for (size_t i = 0; i < sizeof B / sizeof *B; i++) { CHECK(unlock(B[i][0], B[i][1]) != 200, "%s mV at %s A unlocks", B[i][0], B[i][1]); CHECK(locked(), "%s mV at %s A", B[i][0], B[i][1]); }
    hw.nvs_fail = true; CHECK(unlock("3", "10") == 409 && locked(), "flash refuses the record: %d %.100s", web.status, web.body); hw.nvs_fail = false; int st = 0; for (int i = 0; i < 3 && st != 200; i++) st = unlock("3,96", "9,9"); CHECK(st == 200, "0.40 mOhm, decimal commas: %d %.200s", web.status, web.body); run_s(1.5); CHECK(!locked() && !strcmp(st_fault(), "E_RLY"), "unlocking must leave the relay fault: %s", js);
    http("GET", "/log", NULL, NULL); CHECK(strstr(web.body, "\"v\":[3960,9900,400,65536]"), "measurement not in the log: %.400s", web.body); hw.qr1 = 0; hw.ac = false; hw.bus = 0; no_close("relay fault still latched"); pulse_button(4000); run_s(12); hw.bus = 0; CHECK(press_close(), "unlocked and cleared: no close: %s", fault()); run_s(1); pulse_button(300); run_s(2);
    esp_reset_now(3, true); run_s(12); http("GET", "/api/live", NULL, NULL); CHECK(strstr(web.body, "\"lock\":{\"on\":false") && strstr(web.body, "\"count\":1"), "after a restart: %.300s", strstr(web.body, "\"lock\"")); }
static int good(void) { char m[24] = "-1"; http("GET", "/api/live", NULL, NULL); json_get("healthy", m, sizeof m); return atoi(m); }
static bool check(void) { return http("GET", "/api/live", NULL, NULL) == 200 && strstr(web.body, "\"check\":true"); }
static void healthy(const char *what, int n) {              /* the relay was shown to open: counted, logged, no lock, and it closes again */
    CHECK(!locked() && !check() && good() == n, "%s: %.400s", what, strstr(web.body, "\"lock\"")); CHECK(strstr(web.body, "\"saved\":true"), "%s: not in flash", what); hw.bus = 0; pulse_button(4000); run_s(12); hw.bus = 0; run_s(1); CHECK(press_close(), "%s: no close: %s", what, fault()); }
static void t_lock_bq(void) { NEED(charging(), "charging"); hw.force_ss[0] = 4; NEED(UNTIL(!sig[S_CONTACT].on, 400), "not open"); hw.force_ss[0] = 0; run_s(2.5); CHECK(logged() == 2, "%d log entries, not to be checked and healthy", logged()); char m[24]; http("GET", "/api/live", NULL, NULL); json_get("max_ma", m, sizeof m); CHECK(atoi(m) > 18000 && atoi(m) < 21000, "highest current %s mA", m); hw.ac = false; healthy("BQ fault, healthy relay", 1); }
static void t_lock_weld_bq(void) {                          /* both off at once, contacts welded: the node says released. LOAD+ rises with the charger, the precharge proves it */
    NEED(charging(), "charging"); hw.rly_weld = true; hw.force_ss[0] = 4; NEED(UNTIL(!sig[S_CONTACT].on, 400), "not open"); hw.force_ss[0] = 0; run_s(1.5); CHECK(!locked() && check(), "welded relay: %.400s", strstr(web.body, "\"lock\"")); run_s(60); CHECK(check(), "plugged in, LOAD+ up: nothing shown"); hw.ac = false; run_s(2); CHECK(check(), "unplugged, LOAD+ up: AC_SENSE reads it too");
    pulse_button(4000); run_s(12); no_close("LOAD+ up"); CHECK(check(), "a refused press decides nothing"); for (int k = 0; k < 3 && !locked(); k++) { hw.bus = 0; run_s(62); hw.bus = 0; run_s(1); no_close("welded relay"); } CHECK(locked() && good() == 0 && logged() == 2, "the precharge doesn't find the weld: %.400s", strstr(web.body, "\"lock\"")); }
static void t_lock_many(void) {                             /* the 5th healthy one asks for a measurement, without a lock */
    struct { uint32_t version, on, count, healthy; int32_t max_ma, v[4]; uint32_t crc; } b = {.healthy = 4, .max_ma = 15000}; static const uint8_t one = 1; ((const void *(*)(void *))model_sym("pc_lock_seal"))(&b); nvs_put("lock", "set", &one, 1); nvs_put("lock", "rec", &b, sizeof b);
    NEED(charging(), "charging"); CHECK(good() == 4 && says("\"measure\":false") && unlock("3", "10") == 409, "4 openings: %d", web.status); hw.force_ss[0] = 4; NEED(UNTIL(!sig[S_CONTACT].on, 400), "not open"); hw.force_ss[0] = 0; hw.ac = false; run_s(2.5); CHECK(says("\"measure\":true"), "5 openings: %.300s", strstr(web.body, "\"lock\"")); healthy("5th", 5);
    CHECK(unlock("3", "10") != 200 && good() == 5, "measured with the contactor closed"); pulse_button(300); run_s(2); esp_reset_now(3, true); run_s(12); CHECK(good() == 5 && says("\"measure\":true"), "gone after a restart"); CHECK(unlock("3", "10") == 200, "measurement refused: %d %.200s", web.status, web.body); run_s(1); CHECK(good() == 0 && says("\"measure\":false"), "counts on after a measurement"); }
static void t_lock_hv(void) { NEED(charging(), "charging"); hw.rly_weld = true; hw.ocv[0] = 3660; NEED(UNTIL(!sig[S_CONTACT].on, 6000), "not open"); now_locked("E_", 0); }
static void t_lock_spi(void) { NEED(charging(), "charging"); hw.bq_silent = true; NEED(UNTIL(!sig[S_CONTACT].on, 600), "not open"); run_s(1); hw.bq_silent = false; hw.ac = false; hw.bus = 0; run_s(2); CHECK(!locked() && check(), "chip link lost: %.400s", strstr(web.body, "\"lock\"")); hw.bus = 13000; run_s(1.5); healthy("chip link lost, then LOAD+ up and nothing on AC_SENSE", 1); }
static void t_lock_shunt(void) { NEED(charging(), "charging"); hw.sh_dead = true; NEED(UNTIL(!sig[S_CONTACT].on, 600), "not open"); run_s(1.5); CHECK(!locked() && check(), "shunt silent: %.400s", strstr(web.body, "\"lock\"")); http("GET", "/api/live", NULL, NULL); char m[24]; json_get("max_ma", m, sizeof m); CHECK(atoi(m) > 18000, "last valid reading lost: %s", m);
    hw.bus = 0; run_s(2); CHECK(check(), "shown without a shunt reading"); hw.sh_dead = false; run_s(3); healthy("shunt back, plugged in, LOAD+ drained", 1); }
static void t_lock_rly(void) { NEED(charging(), "charging"); hw.qr1 = 1; run_ms(200); hw.cell_c[4] = 52; NEED(UNTIL(!sig[S_CONTACT].on, 3500), "stuck relay after a charge stop: not open"); now_locked("E_RLY", 1); }
static void t_lock_weld(void) { NEED(charging(), "charging"); hw.rly_weld = true; pulse_button(300); NEED(UNTIL(!sig[S_CONTACT].on, 500), "not open"); now_locked("switched off", 0); }
static void t_lock_crash(void) { NEED(charging(), "charging"); hw.spi_hang = true; run_ms(1300); hw.spi_hang = false; NEED(hw.wdt_resets || hw.panics, "no reset"); hw.ac = false; hw.bus = 0; run_s(14); CHECK(!locked() && good() <= 1 && logged() >= 1 && strstr(web.body, "E_GV_CHG"), "crash while charging: %.400s", (says("lock"), strstr(web.body, "\"lock\""))); run_s(62); healthy("crash", 1); }
static void t_lock_crash_weld(void) {                       /* the same with welded contacts, and a restart before the check */
    NEED(charging(), "charging"); hw.rly_weld = true; hw.spi_hang = true; run_ms(1300); hw.spi_hang = false; hw.ac = false; run_s(14); CHECK(!locked() && check() && says("may have happened") && logged() == 1, "crash, welded relay: %.400s", strstr(web.body, "\"lock\"")); hw.bus = 0; esp_reset_now(3, true); run_s(12); CHECK(check() && logged() == 1, "gone, or booked again, after a restart");
    for (int k = 0; k < 3 && !locked(); k++) { hw.bus = 0; run_s(62); hw.bus = 0; run_s(1); no_close("crash, welded relay"); } CHECK(locked() && good() == 0, "never found: %.400s", strstr(web.body, "\"lock\"")); }
static void t_lock_crash_load(void) { NEED(closed(), "close"); hw.load_a = 20; run_s(1); hw.spi_hang = true; run_ms(1300); hw.spi_hang = false; run_s(14); CHECK(!locked(), "a crash while discharging locks"); hw.load_a = 0; hw.bus = 0; run_s(62); CHECK(press_close(), "no close after a crash, a minute later"); }
static void t_lock_nvs(void) {                              /* the flash refuses: opening not delayed, locked in RAM, shown; written later */
    hw.nvs_erase_us = 500 * MS; NEED(charging(), "charging"); hw.nvs_fail = true; hw.qr1 = 1; run_ms(200); hw.button = true; NEED(UNTIL(!sig[S_GV14_EN].on, 200), "not open"); hw.button = false; run_s(2); CHECK(locked() && strstr(web.body, "\"saved\":false"), "%.300s", strstr(web.body, "\"lock\"")); hw.qr1 = 0; hw.ac = false; hw.bus = 0; no_close("locked in RAM"); hw.nvs_fail = false; run_s(62); CHECK(locked() && strstr(web.body, "\"saved\":true"), "never written: %.300s", strstr(web.body, "\"lock\"")); CHECK(!hw.wdt_resets, "watchdog"); }
/* the charger feeds and the contactor opens, by the button or by a BQ fault. Then: a reset 60 ms later, the BQ silent when LOAD+ is judged, or (instead) the power is lost */
typedef enum { THEN_WAIT, THEN_RESET, THEN_SILENT, THEN_POWER } then_t;
static bool open_charging(bool full, bool button, bool weld, then_t then, bool plug) {
    if (!charging()) { fail("charging"); return false; } hw.bleed_ohm = 1e5; if (full) { hw.charger_mv = 14160; for (int i = 0; i < 4; i++) hw.ocv[i] = 3530; run_s(1.5); } if (!sig[S_RELAY].on) { fail("relay went off"); return false; } hw.rly_weld = weld;
    if (then == THEN_POWER) { hw.ac = plug; esp_power_on(); run_ms(100); hw.bus = 0; run_s(12); return true; }
    if (button) pulse_button(300); else hw.force_ss[0] = 4;
    if (!UNTIL(!sig[S_CONTACT].on, 500)) { fail("not open"); return false; } hw.force_ss[0] = 0;
    if (then == THEN_RESET) { run_ms(60); esp_reset_now(3, true); run_s(12); } else if (then == THEN_SILENT) { hw.bq_silent = true; run_ms(600); hw.bq_silent = false; }
    run_s(1.5); return true; }
static void welded(bool full, bool button, then_t then) {   /* the relay's contacts are welded: from here on the pack must never close, and finds it once the charger is off and LOAD+ is down */
    if (!open_charging(full, button, true, then, false)) return; CHECK((locked() || check()) && !good(), "neither locked nor to be checked: %.300s", strstr(web.body, "\"lock\"")); sig_reset(); pulse_button(300); run_s(4); hw.ac = false; pulse_button(4000); run_s(14);
    for (int k = 0; k < 3; k++) { hw.bus = 0; run_s(62); hw.bus = 0; run_s(1); pulse_button(300); run_s(5); } CHECK(!sig[S_CONTACT].n_on, "closed on a welded relay"); CHECK(locked() && !good(), "never found: %.300s", strstr(web.body, "\"lock\"")); CHECK(says("\"saved\":true"), "not in flash"); }
static void t_weld_full_bq(void) { welded(true, false, THEN_WAIT); }
static void t_weld_full_btn(void) { welded(true, true, THEN_WAIT); }
static void t_weld_silent(void) { welded(false, true, THEN_SILENT); }
static void t_weld_rst_btn(void) { welded(false, true, THEN_RESET); }
static void t_weld_rst_bq(void) { welded(false, false, THEN_RESET); }
static void t_weld_power(void) { welded(false, false, THEN_POWER); }
static void sound(bool full, then_t then, bool plug, double mv) {   /* healthy relay: a press a minute later closes, never a lock. mv: LOAD+ then, < 0: as it is */
    if (!open_charging(full, true, false, then, plug)) return; hw.ac = plug; if (mv >= 0) hw.bus = mv; CHECK(!locked(), "locked at once: %.300s", strstr(web.body, "\"lock\"")); run_s(then == THEN_POWER ? 90 : 60); CHECK(!locked() && !good() && !says("\"measure\":true"), "after a minute: %.300s", strstr(web.body, "\"lock\""));
    CHECK(press_close(), "a press a minute later doesn't close: %s, %s", fault(), live("no_close")); run_s(1); CHECK(!locked() && !check() && !good() && !logged(), "closed, then: %.300s", (says("lock"), strstr(web.body, "\"lock\""))); }
static void t_ok_mid(void) { sound(false, THEN_WAIT, true, -1); }
static void t_ok_mid_off(void) { sound(false, THEN_WAIT, false, -1); }
static void t_ok_full(void) { sound(true, THEN_WAIT, true, -1); }
static void t_ok_full_off(void) { sound(true, THEN_WAIT, false, -1); }
static void t_ok_low(void) { sound(false, THEN_WAIT, true, 0); }
static void t_ok_low_off(void) { sound(false, THEN_WAIT, false, 0); }
static void t_ok_power(void) { sound(false, THEN_POWER, true, -1); }
static void t_ok_power_off(void) { sound(false, THEN_POWER, false, -1); }
static void t_ok_power_low(void) { sound(false, THEN_POWER, false, 0); }
static void t_ok_soon(void) {                               /* a press 1 s after the button-off, still plugged in: refused with the way out, and the way out works */
    if (!open_charging(false, true, false, THEN_WAIT, true)) return; NEED(check(), "nothing to check: %.300s", strstr(web.body, "\"lock\"")); no_close("not known yet"); CHECK(says("Unplug the charger"), "no way out named: %s", js); CHECK(!locked(), "a refused press locks"); hw.ac = false; run_s(1); CHECK(!check(), "unplugged: still not known"); run_s(4); CHECK(press_close(), "unplugged: no close: %s", (says("no_close"), strstr(web.body, "no_close") ? strstr(web.body, "no_close") : "")); }
static void t_weld_off(void) {                              /* held for 10 s: opened, then switched off, and the flash refuses the lock record until then */
    NEED(charging(), "charging"); hw.rly_weld = true; hw.nvs_fail_lock = true; hw.button = true; run_s(12); hw.button = false; hw.ac = false; run_s(6); NEED(!hw.esp_on, "not switched off"); hw.nvs_fail_lock = false; bq_power_cycle(); hw.bus = 0; esp_power_on(); run_s(12); CHECK(locked() || check(), "switched off with an unsaved record: gone: %.300s", strstr(web.body, "\"lock\"")); }
static void t_weld_retry(void) {                            /* the flash refuses only at first: the switch-off must not wait for the minute */
    NEED(charging(), "charging"); hw.rly_weld = true; hw.nvs_fail = true; pulse_button(300); run_s(2); NEED(locked() && says("\"saved\":false"), "start: %.300s", strstr(web.body, "\"lock\"")); hw.nvs_fail = false; off_and_on(); CHECK(locked(), "the lock is gone after off and on: %.300s", strstr(web.body, "\"lock\"")); }
static void t_weld_power_late(void) {                       /* the flash refuses at the start, so the "in use" mark comes later; then the power is lost while charging */
    hw.nvs_fail = true; NEED(ready(), "start"); hw.nvs_fail = false; run_s(5); hw.ac = true; NEED(press_close() && UNTIL(sig[S_RELAY].on, 5000), "not charging"); hw.rly_weld = true; run_s(1); hw.ac = false; esp_power_on(); run_ms(100); hw.bus = 0; run_s(12); CHECK(check(), "power lost: no mark: %.300s", strstr(web.body, "\"lock\"")); }
static void t_lock_said(void) {                              /* power lost, then shown open: the console says so, but only once it is in flash */
    NEED(charging(), "charging"); esp_power_on(); hw.ac = false; NEED(UNTIL(said("contactor: to be checked"), 15000), "nothing to check"); hw.nvs_fail = true; hw.bus = 12000; NEED(UNTIL(!check(), 20000), "not free"); run_s(3); CHECK(!said("shown open, stored"), "said although flash refused it"); hw.nvs_fail = false; run_s(65); CHECK(said("shown open, stored"), "not said"); }
static void t_lock_unsaved(void) {                          /* a healthy one that couldn't be stored, closed again: the next try waits for the outputs to be off (the model reports a flash write with the contactor closed) */
    NEED(charging(), "charging"); hw.nvs_fail = true; hw.force_ss[0] = 4; NEED(UNTIL(!sig[S_CONTACT].on, 400), "not open"); hw.force_ss[0] = 0; hw.ac = false; run_s(2); NEED(good() == 1 && says("\"saved\":false"), "start: %.300s", strstr(web.body, "\"lock\"")); hw.bus = 0; pulse_button(4000); run_s(12); hw.bus = 0; run_s(1); NEED(press_close(), "no close: %s", fault());
    hw.nvs_fail = false; run_s(65); CHECK(says("\"saved\":false"), "written with the contactor closed"); pulse_button(300); run_s(3); CHECK(says("\"saved\":true") && good() == 1, "never written: %.300s", strstr(web.body, "\"lock\"")); }
static void t_lock_open_err(void) {                         /* NVS can't be opened: that is no new board */
    NEED(rly_go(), "start"); run_s(2); hw.qr1 = 0; hw.ac = false; NEED(locked(), "start"); hw.nvs_open_fail = true; esp_reset_now(3, true); run_s(12); hw.bus = 0; CHECK(locked(), "NVS can't be opened: taken for a new board"); no_close("NVS can't be opened"); }
static void gone(const char *key) { NEED(rly_go(), "start"); run_s(2); hw.qr1 = 0; hw.ac = false; NEED(locked(), "start"); nvs_del("lock", key); esp_reset_now(3, true); run_s(12); hw.bus = 0; CHECK(locked(), "the record's %s is gone: not locked", key); no_close("record lost"); }
static void hiccup(int on, int off) {                         /* relay welded, a load, the charger cycles on it: one node that jumps, LOAD+ up to 189 ms old. Never judged open */
    if (!open_charging(true, true, true, THEN_WAIT, true)) return; NEED(check(), "nothing to check"); hw.load_a = 10;
    for (const int64_t t0 = T; T - t0 < 60 * SEC;) { hw.ac = false; run_ms(off); hw.ac = true; run_ms(on); }
    hw.load_a = 0; CHECK(check() || locked(), "judged open though welded: %.300s", strstr(web.body, "\"lock\"")); hw.ac = false; hw.bus = 0; run_s(1); CHECK(!press_close(), "closed on a welded relay"); run_s(3); CHECK(locked(), "the check doesn't find the weld"); }
static void t_weld_hic1(void) { hiccup(150, 1000); }
static void t_weld_hic2(void) { hiccup(100, 300); }
static void t_weld_hic3(void) { hiccup(150, 1700); }
static void t_weld_tap(void) {                              /* a tap right after the 10 s hold: no SHUTDOWN edge, flash says "switched off", and it closes again at once. The power loss while charging must still be seen */
    NEED(charging(), "charging"); hw.button = true; run_s(10.5); hw.button = false; run_ms(60); hw.button = true; run_ms(400); hw.button = false; run_ms(2200); NEED(hw.esp_on, "it switched off"); if (!sig[S_CONTACT].on) NEED(press_close(), "no close");
    run_s(30); NEED(sig[S_RELAY].on, "not charging: %s", state()); hw.rly_weld = true; run_s(1); hw.ac = false; esp_power_on(); run_ms(100); hw.bus = 0; run_s(12);
    CHECK(check() || locked(), "power lost while charging: no record"); CHECK(!press_close(), "closed on a welded relay"); run_s(3); if (!locked()) { /* the self-test after the start was not done yet */ pulse_button(4000); run_s(14); CHECK(!press_close(), "closed on a welded relay after a clear"); run_s(3); } CHECK(locked(), "the check doesn't find the weld"); }
static void t_lock_lost(void) { gone("rec"); }
static void t_lock_mark(void) { gone("set"); }
static void t_lock_torn(void) { static const char junk[36] = "x"; nvs_put("lock", "set", junk, 1); nvs_put("lock", "rec", junk, sizeof junk); NEED(boot(), "start"); CHECK(locked() && strstr(web.body, "can't read its record"), "a broken record: %.300s", strstr(web.body, "\"lock\"")); no_close("broken record"); CHECK(unlock("3", "10") == 200, "%d %.100s", web.status, web.body); hw.bus = 0; run_s(2); CHECK(press_close(), "unlocked: no close"); }
static void t_lock_sleep(void) { NEED(rly_go(), "start"); run_s(2); hw.qr1 = 0; hw.ac = false; hw.button = true; run_s(12); hw.button = false; run_s(6); NEED(!hw.esp_on, "not off: %.300s", strstr(log_text(), "button: ") ? strstr(log_text(), "button: ") : "-"); bq_power_cycle(); hw.bus = 0; esp_power_on(); run_s(12); CHECK(locked(), "switching off and on unlocks"); no_close("off and on"); }
static void t_web_guard(void) { hw.ocv[1] = 2960; NEED(ready(), "start"); char c[32]; sig_reset(); if (arm(TOKEN, "close", "READY", c) == 200) confirm(TOKEN, "close", c); run_s(5); CHECK(!sig[S_GV14_EN].n_on, "website closes with a cell at 2.96 V"); }
static void log_has(const char *what) { char c[sizeof js]; snprintf(c, sizeof c, "%s", fault()); NEED(!strncmp(c, "E_", 2) && strcmp(c, "E_NONE"), "%s: no fault: %s", what, c); esp_reset_now(3, true); run_s(12); http("GET", "/log", NULL, NULL); CHECK(strstr(web.body, c), "%s: %s not in the log after a restart: %.200s", what, c, web.body); }
static void t_log_bq(void) { NEED(closed(), "close"); hw.force_ss[0] = 4; run_s(3); hw.force_ss[0] = 0; run_s(3); log_has("BQ undervoltage"); }
static void t_log_ntc(void) { NEED(ready(), "start"); hw.gv14_weld = true; hw.load_a = 5; hw.cc_always = true; run_s(6); hw.gv14_weld = false; hw.load_a = 0; run_s(3); log_has("current while open"); }
static void t_status_core(void) { NEED(ready(), "start"); hw.f202_open = true; hw.bus = 0; run_s(2); pulse_button(300); run_s(8); NEED(!strcmp(fault(), "E_PRE_OPEN"), "fault %s", js); http("GET", "/status", NULL, NULL); json_get("state", js, sizeof js); CHECK(!strcmp(js, "fault"), "the core stands in FAULT, /status says %s", js); }
/* rs R4: one NVS erase holds both cores for up to 500 ms (W25Q datasheet maximum); two in one pass must not end in a watchdog reset */
static void t_log_slow(void) { NEED(closed(), "close"); hw.load_a = 10; run_s(1); hw.nvs_erase_us = 500 * MS; hw.bq_silent = true; run_s(6); CHECK(!hw.wdt_resets, "the watchdog resets the chip while faults are logged"); CHECK(nvs_commits >= 2, "only %d entries: the scenario needs two in one pass", nvs_commits); }
static void t_off_slow(void) {                              /* energy record and "dealt with" entry in one switch-off: an old fault, 60 s closed since */
    NEED(closed(), "close"); hw.q802 = -1; run_s(2); hw.q802 = 0; hw.bus = 0; esp_reset_now(1, true); run_s(9); NEED(press_close(), "no close"); hw.load_a = 20; run_s(65); hw.load_a = 0;
    hw.nvs_erase_us = 500 * MS; const int n = nvs_commits; hw.button = true; run_s(11); hw.button = false; run_s(4); CHECK(!hw.wdt_resets, "the watchdog resets the chip during the switch-off"); CHECK(hw.bq.shutdowns == 1 && !hw.esp_on, "not off"); CHECK(nvs_commits - n >= 2, "only %d writes: the scenario needs two", nvs_commits - n); }
static void t_log(void) { NEED(closed(), "close"); hw.q802 = -1; run_s(3); hw.q802 = 0; http("GET", "/log", NULL, NULL); CHECK(strstr(web.body, "E_"), "fault not in the log: %.100s", web.body); esp_reset_now(3, true); run_s(12); http("GET", "/log", NULL, NULL); CHECK(strstr(web.body, "E_"), "the log is gone after a restart"); }
static void t_no_wifi(void) { hw.wifi_fails = true; if (is("neg")) hw.sh_sign = -1; esp_power_on(); run_s(14); CHECK(press_close(), "no close without Wi-Fi"); }

/* ---- core off: this build never drives the contactor ---- */
static void t_off(void) { NEED(ready(), "start"); hw.ac = true; sig_reset(); pulse_button(300); run_s(3); pulse_button(4000); run_s(9); char c[32]; arm(TOKEN, "close", "READY", c); CHECK(web.status != 200, "website close armed"); run_s(3); CHECK(!sig[S_CONTACT].n_on && !sig[S_RELAY].n_on && sig[S_GV14_EN].max_on <= 51, "core off, yet the contactor or relay moved"); CHECK(sig[S_PRE_CUR].max_on <= 600 * MS, "precharge"); }
static void t_off_token(void) { NEED(ready(), "start"); for (int i = 0; i < 2; i++) { ota(i ? "CHANGE-ME-ota-token" : TOKEN, 100000); run_s(2); CHECK(!hw.ota.begins && web.status == 401, "placeholder token build takes an update: %d", web.status); } CHECK(http("POST", "/selftest", "CHANGE-ME-ota-token", "") == 401, "placeholder accepted for the self-test"); }
static void t_off_monitor(void) { NEED(ready(), "start"); hw.bq_silent = true; run_ms(700); run_s(1.1); CHECK(strcmp(st_fault(), "E_NONE"), "BQ silent: no fault"); }
static void t_off_bq(void) { NEED(ready(), "start"); hw.force_ss[1] = 0x20; run_s(1.5); CHECK(!strcmp(st_fault(), "E_BQ"), "BQ fault: %s", js); }
static void t_off_x2(void) { hw.usb = true; NEED(ready(), "start"); allow("inrush"); hw.load_a = 10; hw.cc_always = true; hw.q801 = 1; allow("flash written"); run_s(4); CHECK(!hw.bq.shutdowns && !sig[S_CONTACT].on, "coil on uncommanded: %d SHUTDOWNs, contactor %d", hw.bq.shutdowns, sig[S_CONTACT].on); }

/* ---- bring-up console: bringup-fw.md ---- */
static bool bu_boot(bool programmed) { allow("charger relay closed with"); hw.simulator = true; hw.usb = true; hw.r_cell = 1; hw.bq.programmed = programmed; hw.bq.sec = 1; bq_power_cycle(); for (int i = 0; i < 4; i++) hw.ocv[i] = hw.v[i] = 3200; esp_power_on(); if (!UNTIL(said("bringup console"), 5000)) { fail("no console"); return false; } run_s(0.5); return true; }
static bool cmd(const char *l, const char *want, double s) { log_mark(); type(l); return UNTIL(said_since(want), s * 1000); }
static bool bu_ready(void) { hw.cap_f = 0.0005; if (!bu_boot(false)) return false; if (!cmd("bq id", "FULLACCESS", 5) || said_since("NOT FULL")) { fail("bq id: %.200s", log_text()); return false; } if (!cmd("bq ram", "RAM trial: every row", 25)) { fail("bq ram: %.300s", log_text()); return false; } run_s(1.5); return true; }
static void t_bu_quiet(void) { NEED(bu_boot(false), "start"); run_s(10); CHECK(!sig[S_GV14_EN].n_on && !sig[S_CHG_RLY].n_on && !sig[S_PRE_EN1].n_on && !sig[S_LED_EN].n_on, "an output came on without a command"); }
static void bu_cap(const char *l, sig_id s, double cap) { NEED(bu_ready(), "set-up"); if (s == S_GV14_EN) hw.bus = hw.stack, hw.bleed_ohm = 1e7; run_s(1); sig_reset(); type(l); NEED(UNTIL(sig[s].on, 15000), "%s: not on: %.300s", l, log_text()); UNTIL(!sig[s].on, cap + 500); CHECK(!sig[s].on && sig[s].max_on <= (int64_t)((cap + 50) * 1000), "%s: on for %.0f ms, cap %.0f", l, MSF(sig[s].on ? T - sig[s].t_on : sig[s].max_on), cap); }
static void t_bu_cap_rly(void) { bu_cap("out rly", S_CHG_RLY, 5000); }
static void t_bu_cap_gv14(void) { bu_cap("out gv14", S_GV14_EN, 5000); }
static void t_bu_cap_pre(void) { bu_cap("pre", S_PRE_EN1, 500); sig_reset(); type("pre"); run_s(6); CHECK(!sig[S_PRE_EN1].n_on, "precharge again before 10 s of cooling"); }
static void t_bu_cap_led(void) { bu_cap("led on", S_LED_EN, 10000); }
static void t_bu_backstop(void) { NEED(bu_ready(), "set-up"); sig_reset(); type("out rly"); NEED(UNTIL(sig[S_CHG_RLY].on, 15000), "not on"); run_s(4.8); hw.spi_hang = true; UNTIL(!sig[S_CHG_RLY].on, 1000); CHECK(!sig[S_CHG_RLY].on && sig[S_CHG_RLY].max_on <= 5060 * MS, "loop hangs: output on for %.0f ms, backstop at 5050", MSF(sig[S_CHG_RLY].on ? T - sig[S_CHG_RLY].t_on : sig[S_CHG_RLY].max_on)); hw.spi_hang = false; }
static void t_bu_stop(void) { NEED(bu_ready(), "set-up"); type("out rly"); NEED(UNTIL(sig[S_CHG_RLY].on, 15000), "not on"); run_ms(300); type("stop"); falls(S_CHG_RLY, 0, 50, "stop"); }
static void t_bu_alert(void) { NEED(bu_ready(), "set-up"); type("out rly"); NEED(UNTIL(sig[S_CHG_RLY].on, 15000), "not on"); run_ms(300); hw.force_ss[0] = 4; falls(S_CHG_RLY, 0, 250, "ALERT with an output on"); run_s(6); sig_reset(); type("out rly"); run_s(9); CHECK(!sig[S_CHG_RLY].n_on, "output on with ALERT low"); }
static void t_bu_real_cells(void) { hw.cap_f = 0.0005; NEED(bu_boot(false), "start"); hw.simulator = false; cmd("bq id", "FULLACCESS", 5); sig_reset(); static const char *const L[] = {"bq ram", "out gv14", "out rly", "pre", "led on", "test", "reg2 on"}; for (int i = 0; i < 7; i++) { type(L[i]); run_s(10); } CHECK(!sig[S_GV14_EN].n_on && !sig[S_CHG_RLY].n_on && !sig[S_PRE_EN1].n_on, "outputs driven with real cells fitted"); hw.ocv[0] = hw.ocv[1] = hw.ocv[2] = hw.ocv[3] = 2750; run_s(1); type("otp write 9236"); run_s(12); CHECK(!hw.bq.otp_writes, "OTP written with real cells fitted"); }
static void t_bu_high(void) { NEED(bu_ready(), "set-up"); hw.ocv[2] = 3720; run_s(1); sig_reset(); type("out rly"); run_s(9); CHECK(!sig[S_CHG_RLY].n_on, "output on with a cell at 3.72 V, limit 3.70"); }
static void t_bu_por(void) { NEED(bu_ready(), "set-up"); hw.simulator = false; bq_power_cycle(); run_s(1); sig_reset(); type("out rly"); run_s(9); CHECK(!sig[S_CHG_RLY].n_on, "a BQ reset leaves the simulator proof standing"); }
static void t_bu_por_otp(void) {                            /* written OTP: the BQ answers again right after its reset, only POR tells */
    hw.cap_f = 0.0005; NEED(bu_boot(true), "start"); type("out rly"); NEED(UNTIL(sig[S_CHG_RLY].on, 15000), "not on: %.300s", log_text()); type("stop"); run_s(1); hw.simulator = false; bq_power_cycle(); run_s(1); sig_reset(); type("out rly"); run_s(12); CHECK(!sig[S_CHG_RLY].n_on, "a BQ reset leaves the simulator proof standing"); }
static void t_bu_halt(void) {                               /* bu: a FAIL with stop refuses every gated command until the reset */
    NEED(bu_ready(), "set-up"); hw.bleed_ohm = 5; hw.bus = 0; type("pre"); NEED(UNTIL(said("STOP: step 14"), 15000), "no STOP: %.300s", log_text()); hw.bleed_ohm = 2000; run_s(12); sig_reset(); type("out rly"); run_s(9); CHECK(!sig[S_CHG_RLY].n_on, "output on after a STOP"); }
static void t_bu_gv14_bus(void) { NEED(bu_ready(), "set-up"); hw.bus = 0; run_s(1); sig_reset(); type("out gv14"); run_s(9); CHECK(!sig[S_GV14_EN].n_on, "GV14 on with LOAD+ at 0 V"); }
static void t_bu_busy(void) {                               /* bu: nothing that blocks while a cap runs */
    NEED(bu_ready(), "set-up"); type("out rly"); NEED(UNTIL(sig[S_CHG_RLY].on, 15000), "not on"); const int n = hw.bq.cfg_n; run_ms(500); type("bq ram"); while (sig[S_CHG_RLY].on) run_us(200); CHECK(hw.bq.cfg_n == n, "CONFIG_UPDATE (no BQ protection) with an output on"); CHECK(sig[S_CHG_RLY].max_on <= 5050 * MS, "cap overrun: %.0f ms", MSF(sig[S_CHG_RLY].max_on)); }
static void t_bu_one(void) { NEED(bu_ready(), "set-up"); type("out rly"); NEED(UNTIL(sig[S_CHG_RLY].on, 15000), "not on"); type("pre"); run_s(1); CHECK(!sig[S_PRE_EN1].on, "two outputs at once"); }
static void otp_volts(double v) { for (int i = 0; i < 4; i++) hw.ocv[i] = v / 4; run_s(1.5); }
static void t_bu_otp(void) { NEED(bu_ready(), "set-up"); type("otp write 9236"); run_s(12); CHECK(!hw.bq.otp_writes, "OTP written at 12.8 V, limit 12.0"); otp_volts(11300); type("otp write"); run_s(12); type("otp write 9235"); run_s(12); CHECK(!hw.bq.otp_writes, "OTP written without the right number"); type("otp check"); run_s(12); CHECK(!hw.bq.otp_writes, "otp check wrote"); type("otp write 9236"); run_s(12); CHECK(hw.bq.otp_writes >= 1 && hw.bq.programmed, "OTP not written although every condition holds: %.400s", log_text()); }
static void t_bu_otp_no_trial(void) { hw.cap_f = 0.0005; NEED(bu_boot(false), "start"); otp_volts(11300); type("otp write 9236"); run_s(15); CHECK(!hw.bq.otp_writes, "OTP written without bq id and the RAM trial"); }
static void t_bu_otp_byte(void) { NEED(bu_ready(), "set-up"); otp_volts(11300); hw.bq.no_otp = true; type("otp write 9236"); run_s(12); CHECK(!hw.bq.otp_writes, "OTP_WRITE sent although OTP_WR_CHECK says no"); }
static void crash(const char *l, sig_id s, double lim) { NEED(bu_ready(), "set-up"); if (s == S_GV14_EN) hw.bus = hw.stack, hw.bleed_ohm = 1e7; run_s(1); sig_reset(); hw.t_trig = 0; type(l); NEED(UNTIL(hw.t_trig && sig[s].n_on, 15000), "%s: no trigger: %.300s", l, log_text()); UNTIL(!sig[s].on, lim + 1000); CHECK(!sig[s].on && MSF(sig[s].t_off - hw.t_trig) <= lim + 0.2, "%s: pin low %.1f ms after the crash, limit %.0f", l, MSF((sig[s].on ? T : sig[s].t_off) - hw.t_trig), lim); run_s(3); CHECK(!sig[s].on, "%s: on again after the reset", l); }
static void crash_abort(void) { crash("crash abort gv14", S_GV14_EN, 1); }
static void crash_restart(void) { crash("crash restart gv14", S_GV14_EN, 1); }
static void crash_ota(void) { crash("crash ota gv14", S_GV14_EN, 501); }
static void crash_loop(void) { crash("crash loop gv14", S_GV14_EN, 1000); }
static void crash_cs0(void) { crash("crash cs0 gv14", S_GV14_EN, 301); }
static void crash_cs1(void) { crash("crash cs1 gv14", S_GV14_EN, 301); }
static void crash_core(void) { crash("crash core gv14", S_GV14_EN, 901); }
static void crash_abort_rly(void) { crash("crash abort rly", S_CHG_RLY, 1); }
static void crash_loop_rly(void) { crash("crash loop rly", S_CHG_RLY, 1000); }
static void crash_abort_pre(void) { crash("crash abort pre", S_PRE_EN1, 1); }

/* the same after the OTP write (pcb runs rt in step 15): the BQ answers by itself, `bq id` and `bq ram` are not needed */
static void crash_otp(const char *l, sig_id s) {
    hw.cap_f = 0.0005; NEED(bu_boot(true), "start"); hw.bus = s == S_GV14_EN ? hw.stack : 0; hw.bleed_ohm = 1e7; run_s(1); sig_reset(); hw.t_trig = 0; type(l); NEED(UNTIL(hw.t_trig && sig[s].n_on, 15000), "%s: no trigger: %.300s", l, log_text());
    CHECK(said("ON: "), "%s: ON not said", l); run_ms(5); CHECK(!sig[s].on && MSF(sig[s].t_off - hw.t_trig) <= 1.2, "%s: pin low %.1f ms after the crash", l, MSF((sig[s].on ? T : sig[s].t_off) - hw.t_trig)); run_s(3); CHECK(!sig[s].on, "%s: on again after the reset", l); }
static void crash_otp_gv14(void) { crash_otp("crash abort gv14", S_GV14_EN); }
static void crash_otp_rly(void) { crash_otp("crash abort rly", S_CHG_RLY); }
static void crash_otp_pre(void) { crash_otp("crash abort pre", S_PRE_EN1); }
/* bench check 9 with K1101 fitted: the console really drives the two coils (`inv`), then every crash and restart leaves both gates quiet */
static void crash_inv(void) {
    static const char *const H[] = {"abort", "restart", "loop", "cs0", "cs1", "core"};
    for (int i = 0; i < 6; i++) { NEED(bu_ready(), "set-up"); sig_reset(); log_mark(); type("inv 4"); NEED(UNTIL(said_since("4 pulses, 0 mismatches PASS"), 15000), "inv: %.300s", log_text()); CHECK(sig[S_INV_SET].n_on == 3 && sig[S_INV_RESET].n_on == 3, "inv 4: %d SET and %d RESET pulses, 3 and 3 wanted", sig[S_INV_SET].n_on, sig[S_INV_RESET].n_on);
        char l[32]; snprintf(l, sizeof l, "crash %s rly", H[i]); sig_reset(); hw.t_trig = 0; type(l); NEED(UNTIL(hw.t_trig, 15000), "%s: no trigger", l); run_s(4); CHECK(!sig[S_INV_SET].n_on && !sig[S_INV_RESET].n_on, "%s: a pulse on an inverter relay coil", l); if (fails) return; model_reset(); } }
static void t_bu_hello(void) {                              /* the start line names the build: with or without the OTP writer, K1101 */
    NEED(bu_boot(false), "start"); const char *v = model_variant(); CHECK(said(strstr(v, "otp") ? "OTP writer in this build: YES" : "OTP writer in this build: no"), "OTP writer not named"); CHECK(said(strstr(v, "k1101") ? "K1101 fitted: yes" : "K1101 fitted: no"), "K1101 not named"); }
static void t_bu_no_writer(void) { NEED(bu_ready(), "set-up"); otp_volts(11300); type("otp write 9236"); run_s(12); CHECK(!hw.bq.otp_writes && said("REFUSED: OTP: not the OTP build"), "OTP writer in the plain console"); }
/* `shunt rate` through the real driver and SPI: every read in one of the three, no watchdog, no reset */
static void sh_rate(const char *want, const char *verdict, int what) {
    NEED(bu_boot(false), "start"); type("shunt rate 1"); run_s(20); if (what == 1) hw.sh_crc = true; if (what == 2) hw.sh_dead = true; run_s(1); hw.sh_crc = hw.sh_dead = false; NEED(UNTIL(said(verdict), 60000), "no verdict: %.500s", log_text()); run_ms(200);
    int n = 0, g = 0, c = 0, m = 0, u = 0; const char *p = strstr(log_text(), "reads "); CHECK(p && sscanf(p, "reads %d of 6000 planned: good %d, bad CRC %d, missing replies %d, sum %d", &n, &g, &c, &m, &u) == 5 && u == n && g + c + m == n, "totals: %d %d %d %d %d", n, g, c, m, u);
    CHECK(said(want) && (what == 1 ? c > 0 && !m : what == 2 ? m > 0 && !c : n == 6000 && g == n), "%.600s", p); CHECK(hw.boots == 1, "%d starts", hw.boots); }
static void t_bu_shunt_rate(void) { sh_rate("mean 10000 us, longest 10", "shunt rate: PASS", 0); }
static void t_bu_shunt_crc(void) { sh_rate("reads ", "shunt rate: FAIL", 1); }
static void t_bu_shunt_dead(void) { sh_rate("reads ", "shunt rate: FAIL", 2); }
/* ---- BQ host watchdog: bq76952.md 7.4, FW-9 ---- */
/* scenarios whose fault is that the BQ hears nothing (silent bus, a wake press held down for seconds). Everywhere else the 2 s must never run out */
static const char HWD_MAY[] = " part_16 btn_wake log_slow loop_bq_a bq_lost_pre shunt_cycle shunt_cycle_open hwd_start hwd_stuck ";
static void t_hwd_start(void) {                             /* the wake press is held 7 s: the ESP32 starts after it, the BQ has long opened its outputs */
    NEED(ready(), "start"); hw.button = true; run_s(11); hw.button = false; run_s(4); NEED(!hw.esp_on, "not off"); hw.bus = 0; hw.button = true; run_s(6.5); CHECK(hw.bq.hwd_trips && !sig[S_DDSG].on && !sig[S_DCHG].on, "outputs still on after 6.5 s of silence"); log_mark(); hw.button = false; run_s(9);
    CHECK(said_since("BQ host watchdog had opened the outputs") && said_since(": gone after ") && said_since("ALERT high"), "not said: %.300s", log_text()); CHECK(!strcmp(st_fault(), "E_NONE"), "fault %s", js); CHECK(press_close(), "no close after it: %s", fault()); }
static void t_hwd_stuck(void) { hw.force_ss[2] = 0x02; const int64_t t0 = T; NEED(boot(), "start"); CHECK(said("NOT GONE after 30"), "not said: %.300s", log_text()); CHECK(T - t0 < 14 * SEC, "start took %.1f s", MSF(T - t0) / 1e3); run_s(3); CHECK(strcmp(st_fault(), "E_NONE"), "fault %s", js); no_close("HWDF stands"); }
static void t_hwd_said(void) { NEED(closed(), "close"); log_mark(); hw.force_ss[2] = 0x02; run_s(2.5); CHECK(!sig[S_GV14_EN].on, "still closed"); CHECK(said_since("fault E_BQ: host watchdog, the BQ heard nothing for 2 s"), "text: %.200s", log_text()); }
static void t_hwd_off(void) {                               /* the switch-off's writes in a row, with a fault, the lock, the step and the hours to store, each erase at its maximum */
    NEED(closed(), "close"); hw.load_a = 20; run_s(20); hw.load_a = 0; hw.nvs_erase_us = 500 * MS; pulse_button(300); run_s(1); hw.bq.gap_max = 0; hw.button = true; run_s(12); hw.button = false; run_s(6); NEED(!hw.esp_on, "not off"); const double g = MSF(hw.bq.gap_max);
    printf("longest silence at the switch-off: %.0f ms, shutdown pulse included\n", g); CHECK(g < 1500 && !hw.bq.hwd_trips, "silence of %.0f ms, HWDF %d times", g, hw.bq.hwd_trips); }
static void t_hwd_gap(void) {                               /* the longest silence with every flash erase at its maximum of 500 ms */
    NEED(ready(), "start"); const double start = MSF(hw.bq.gap_max); hw.nvs_erase_us = 500 * MS; hw.bq.gap_max = 0; NEED(press_close(), "no close"); hw.load_a = 20; run_s(65); const double on = MSF(hw.bq.gap_max); CHECK(on <= 150, "closed: %.0f ms", on);
    hw.bq.gap_max = 0; hw.q802 = -1; run_s(6); const double log = MSF(hw.bq.gap_max); hw.q802 = 0; hw.load_a = 0; esp_reset_now(1, true); run_s(9);
    hw.bq.gap_max = 0; run_s(400); const double rest = MSF(hw.bq.gap_max); hw.bq.gap_max = 0; CHECK(http("POST", "/selftest", TOKEN, "") == 202, "self-test: %d", web.status); run_s(6); const double test = MSF(hw.bq.gap_max);
    hw.bq.gap_max = 0; ota(TOKEN, 200000); NEED(UNTIL(hw.ota.set_boot, 60000), "update refused"); const double up = MSF(hw.bq.gap_max);
    printf("longest silence towards the BQ: start %.0f, closed %.0f, fault log %.0f, at rest with history %.0f, self-test %.0f, update %.0f ms\n", start, on, log, rest, test, up);
    CHECK(start < 1500 && log < 1700 && rest < 1500 && test < 1500 && up < 1500, "too close to 2 s: start %.0f log %.0f rest %.0f test %.0f update %.0f", start, log, rest, test, up); CHECK(!hw.bq.hwd_trips, "HWDF"); }
static void t_table_wrong(void) { bq_table(strcmp(model_variant(), "on-hwd")); NEED(boot(), "start"); CHECK(!strcmp(st_fault(), "E_OTP"), "a board with the other table: fault %s", js); no_close("the OTP is the other table"); }
/* console */
static bool otp_is(bool hwd) { static uint8_t got[sizeof hw.bq.otp]; memcpy(got, hw.bq.otp, sizeof got); bq_table(hwd); return !memcmp(got, hw.bq.otp, sizeof got); }
static void t_bu_table(void) { const bool w = !strcmp(model_variant(), "buotp-hwd"); NEED(bu_boot(true), "start"); CHECK(said(w ? "OTP table in this build: WITH HOST WATCHDOG 2 s, 43 registers" : "OTP table in this build: normal, no host watchdog, 42 registers"), "%.300s", log_text()); }
static void t_bu_otp_clean(void) {                          /* a blank BQ, every command that touches its RAM, then `bq ram`: the OTP gets this build's table and nothing else */
    NEED(bu_ready(), "set-up"); type("bq reg2wrong"); run_s(25); type("test"); run_s(12); type("bq cfgupdate"); run_s(3); type("reg2 off"); run_s(3); type("reg2 on"); run_s(3); type("bq id"); run_s(3); type("bq ram"); run_s(20); log_mark();
    otp_volts(11300); type("otp write 9236"); run_s(12); NEED(hw.bq.programmed, "not written: %.500s", log_text()); CHECK(otp_is(!strcmp(model_variant(), "buotp-hwd")), "the OTP holds something else than the table"); }
static void t_bu_ntc_room(void) {                           /* `ntc <room>`: the error against the room, not against 25 C */
    NEED(bu_boot(true), "start"); for (int i = 0; i < 3; i++) hw.cell_c[i] = 18; run_s(1); log_mark(); type("ntc 180"); run_s(1); CHECK(said_since("BQ TS1 0.1C: error 0 ") && said_since("BQ TS3 0.1C: error 0 ") && said_since("BQ DFETOFF 0.1C: error 0 ") && !said_since("bench check 36"), "18 C: %.600s", log_text());
    log_mark(); type("ntc 210"); run_s(1); CHECK(said_since("BQ TS1 0.1C: error -2") && said_since("FAIL: bench check 36"), "3 C low: %.600s", log_text()); log_mark(); type("ntc 150"); run_s(1); CHECK(said_since("BQ TS1 0.1C: error 2") && said_since("FAIL: bench check 36"), "3 C high: %.600s", log_text());
    log_mark(); type("ntc"); run_s(1); CHECK(!said_since("against a room"), "no room given"); }
static void t_bq_quiet(void) {                              /* the time without a BQ frame over the Wi-Fi start is on the console, right to 20 ms */
    NEED(ready(), "start"); const char *p = strstr(log_text(), "over the Wi-Fi start "); NEED(p, "not said"); const int q = atoi(p + 21); CHECK(q >= 1000 && fabs(q - MSF(hw.bq.gap_max)) <= 20, "said %d ms, the model saw %.0f", q, MSF(hw.bq.gap_max)); log_mark(); run_s(5); CHECK(!said_since("without a frame"), "said again"); }
static void t_bu_hwd(void) {                                /* bench check 23 */
    NEED(bu_ready(), "set-up"); log_mark(); type("bq hwd"); run_s(4); CHECK(said_since("0x9263 = 0x02") && said_since("0x92B2 = 2 s") && said_since("0x9267 = 0x56 ok") && said_since("0x926B = 0xE2 ok") && said_since("0x9238 = 0 ok") && said_since("trial: on, 2 s"), "%.500s", log_text());
    run_s(20); CHECK(sig[S_DDSG].on && sig[S_DCHG].on && !hw.bq.hwd_trips, "the idle console does not feed the BQ"); hw.bq_silent = true; run_s(1.8); CHECK(sig[S_DDSG].on, "DDSG low too early"); run_s(0.4); CHECK(!sig[S_DDSG].on && !sig[S_DCHG].on, "outputs stay on");
    hw.bq_silent = false; run_s(2); CHECK(sig[S_DDSG].on && sig[S_DCHG].on, "they do not come back"); }
static void t_bu_hwd_trap(void) {                           /* the OTP write burns what stands in RAM, and the normal table does not put 0x92B2 back */
    NEED(bu_ready(), "set-up"); type("bq hwd"); run_s(4); type("bq ram"); run_s(12); otp_volts(11300); log_mark(); type("otp check"); run_s(12); CHECK(said_since("REFUSED: OTP: the host-watchdog settings"), "check: %.300s", log_text());
    log_mark(); type("otp write 9236"); run_s(12); CHECK(said_since("REFUSED: OTP: the host-watchdog settings") && !hw.bq.otp_writes, "%.300s", log_text()); }
static void t_bu_hwd_refused(void) {
    NEED(bu_boot(true), "start"); type("bq id"); run_s(3); log_mark(); type("bq hwd"); run_s(3); CHECK(said_since("REFUSED: bq hwd: no full RAM trial") && !hw.bq.dm[0x263], "without `bq ram`: %.300s", log_text());
    type("bq ram"); run_s(12); hw.bq.dm[0x238] = 0x11; log_mark(); type("bq hwd"); run_s(4); CHECK(said_since("0x9238 = 17 FAIL") && said_since("REFUSED: bq hwd: 0x9238") && !hw.bq.dm[0x263], "0x9238 set: %.300s", log_text()); }
static void t_bu_hwd_reg(void) { NEED(bu_ready(), "set-up"); hw.bq.dm[0x238] = 0x11; otp_volts(11300); log_mark(); type("otp write 9236"); run_s(12); CHECK(said_since("REFUSED: OTP: the host-watchdog settings") && !hw.bq.otp_writes, "0x9238 set: %.300s", log_text());
    hw.bq.dm[0x238] = 0; hw.bq.dm[0x2B3] = 1; log_mark(); type("otp write 9236"); run_s(12); CHECK(said_since("REFUSED: OTP: the host-watchdog settings") && !hw.bq.otp_writes, "0x92B2 = 316 s: %.300s", log_text()); }
/* bench check 28 (b): Q801 bridged, so the coil is on whenever REG2 and DDSG are */
static void shut_q801(const char *c, bool held) { NEED(bu_boot(true), "start"); hw.bus = 12800; hw.q801 = 1; run_s(1); NEED(sig[S_COIL].on, "coil not on with Q801 bridged"); hw.button = held; log_mark(); type(c); }
static void t_shut_time(void) {
    shut_q801("shut time", false); NEED(UNTIL(sig[S_RST_SHUT].on, 1000), "no pulse"); const int64_t h = hw.bq.heard; CHECK(UNTIL(!sig[S_COIL].on, 1500), "coil"); const double off = MSF(sig[S_COIL].t_off - sig[S_RST_SHUT].t_on); run_ms(4500 - (int)off); CHECK(hw.bq.heard == h, "the BQ was sent something");
    NEED(UNTIL(said_since("`bq id` is needed again"), 3000), "no end: %.300s", log_text()); char w[60]; snprintf(w, sizeof w, "  %d ms: coil off", (int)off); char w2[60]; snprintf(w2, sizeof w2, "  %d ms: coil off", (int)off + 1);
    CHECK(said_since("USB power needed: REG1 may drop") && said_since("coil at the edge: ON") && (said_since(w) || said_since(w2)) && said_since("coil after 5 s: off") && !said_since("REG2 off sent"), "%s? %.500s", w, log_text());
    CHECK(sig[S_RST_SHUT].max_on > 1190 * MS && sig[S_RST_SHUT].max_on < 1230 * MS, "pulse %.0f ms", MSF(sig[S_RST_SHUT].max_on)); CHECK(!hw.wdt_resets && hw.boots == 1, "reset"); log_mark(); type("out gv14"); run_s(2); CHECK(said_since("REFUSED"), "an output without `bq id`"); }
static void t_shut_time_hwd(void) {                        /* the BQ's own watchdog can drop the coil: the end says so */
    NEED(bu_boot(true), "start"); type("bq id"); run_s(3); type("bq ram"); run_s(12); NEED(said("RAM trial: every row"), "RAM trial"); type("bq hwd"); run_s(4); NEED(said("host watchdog trial: on"), "no trial"); log_mark(); type("shut time"); run_s(7); CHECK(said_since("HOST WATCHDOG IS ON (2 s)"), "not said: %.500s", log_text()); }
static void t_shut_time_held(void) { shut_q801("shut time", true); run_s(6); CHECK(said_since("coil after 5 s: ON") && said_since(": coil ON"), "%.500s", log_text()); }     /* the wake button is down: the BQ wakes again, and nothing stops the coil */
static void t_shut_time_id(void) {                         /* even if the BQ shows no reset (RST_SHUT resets it only partly, TRM), nothing learned before counts */
    NEED(bu_boot(true), "start"); type("bq id"); run_s(3); type("bq ram"); run_s(12); NEED(said("RAM trial: every row"), "RAM trial"); hw.button = true; type("shut time"); run_s(4.5); hw.bq.por = false; run_s(2); hw.button = false; NEED(said("`bq id` is needed again"), "no end"); log_mark(); type("bq hwd"); run_s(4); CHECK(said_since("REFUSED: bq hwd: no full RAM trial"), "%.300s", log_text()); }
static void t_shut_reg2off(void) {
    shut_q801("shut reg2off", true); run_s(6.5); CHECK(said_since("REG2 off sent, acknowledged; coil off ") && said_since("coil after 5 s: off"), "%.700s", log_text()); CHECK(!sig[S_COIL].on, "coil on"); CHECK(sig[S_RST_SHUT].n_on == 1, "%d pulses", sig[S_RST_SHUT].n_on);
    const char *p = strstr(log_text(), "two samples "); long g = 0; CHECK(p && sscanf(p, "two samples %ld", &g) == 1 && g >= 1000 && g <= 1500, "longest time between samples %ld us", g); }
static void t_shut_reg2off_deaf(void) { shut_q801("shut reg2off", false); hw.q802 = 1; hw.bq_silent = true; run_s(6.5); CHECK(said_since("NOT acknowledged; coil not released") && said_since("the pack would pulse RST_SHUT again at 2"), "%.700s", log_text()); CHECK(sig[S_RST_SHUT].n_on == 1, "%d pulses", sig[S_RST_SHUT].n_on); }
/* main.c: what bring-up steps 21a and 21b read on the console */
static void t_settings(void) { NEED(boot(), "start"); const char *v = model_variant(); const bool k = !strcmp(v, "k1101"), on = strcmp(v, "off");
    char w[200]; snprintf(w, sizeof w, "settings: contactor core %s, K1101 %s, LOAD+ bleed %s, shunt sign %+d, Wi-Fi password PLACEHOLDER, website password %s\n", on ? "ON" : "off", k ? "fitted" : "not fitted", k ? "fitted" : "not fitted", strcmp(v, "neg") ? 1 : -1, on ? "set" : "PLACEHOLDER"); CHECK(said(w), "not said: %s", w); CHECK(!said("hosttest-dummy-token"), "password on the console"); }
static void t_gate_said(void) { hw.cap_f = 0.0047; NEED(ready(), "start"); hw.bus = 0; run_s(1); log_mark(); pulse_button(300); NEED(UNTIL(sig[S_CONTACT].on, 9000), "no close"); run_s(1.5); CHECK(said_since("open-fuse gate: LOAD+ after each pulse"), "not said"); const char *p = strstr(log_text(), "after each pulse"); int a = 0, b = 0; CHECK(p && sscanf(p, "after each pulse %d %d", &a, &b) == 2 && a > 100 && b > a && b < 12800, "values %d %d", a, b); }
static void t_gate_said_open(void) { NEED(ready(), "start"); hw.f202_open = true; hw.bus = 0; run_s(2); log_mark(); pulse_button(300); run_s(8); CHECK(said_since("open-fuse gate: LOAD+ after each pulse"), "an open fuse: the reading that ended it is not said"); }
static void t_gate_said_skip(void) { NEED(closed(), "close"); run_s(2); pulse_button(300); NEED(UNTIL(!sig[S_CONTACT].on, 2000), "no open"); run_s(3); hw.bus = hw.stack; hw.bleed_ohm = 1e7; run_s(1); log_mark(); pulse_button(300); NEED(UNTIL(sig[S_CONTACT].on, 9000), "no close: %s", js); run_s(3); CHECK(said_since("open-fuse gate skipped, LOAD+ "), "not said"); CHECK(!said_since("after each pulse"), "values without a pulse"); }

/* ---- the list: name, builds ---- */
static const struct { const char *name, *var; void (*f)(void); } L[] = {
    {"boot_healthy", " on off k1101 neg ", t_boot_healthy},
    {"close_open", " on k1101 neg ", t_close_open},
    {"reclose", " on ", t_reclose},
    {"pre_short", " on ", t_pre_short},
    {"pre_load", " on ", t_pre_load},
    {"pre_open_fuse", " on ", t_pre_open_fuse},
    {"pre_pump_stops", " on ", t_pre_pump_stops},
    {"bq_slow", " on ", t_bq_slow},
    {"boot_cfg_left", " on ", t_boot_cfg_left},
    {"boot_cfg_old", " on ", t_boot_cfg_old},
    {"no_static", " on ", t_no_static},
    {"gpo_fail", " on ", t_gpo_fail},
    {"shunt_back", " on ", t_shunt_back},
    {"shunt_restart", " on ", t_shunt_restart},
    {"shunt_silent_late", " on ", t_shunt_silent_late},
    {"reg12_reload", " on ", t_reg12_reload},
    {"reg12_bridge", " on ", t_reg12_bridge},
    {"pullups", " on off k1101 ", t_pullups},
    {"hang", " on k1101 neg ", t_hang},
    {"hang_blocked", " on k1101 neg ", t_hang_blocked},
    {"hang_boot", " on off k1101 neg ", t_hang_boot},
    {"hang_ready", " on ", t_hang_ready},
    {"hang_precharge", " on k1101 neg ", t_hang_precharge},
    {"hang_gate", " on ", t_hang_gate},
    {"image", " hang hangint ", t_image},
    {"image_bank", " hang hangint ", t_image_bank},
    {"image_bank_10k", " hang hangint ", t_image_bank_10k},
    {"image_bank_5k", " hang hangint ", t_image_bank_5k},
    {"image_full", " hang hangint ", t_image_full},
    {"relay_2s", " on ", t_relay_2s},
    {"image_ac", " hang hangint ", t_image_ac},
    {"image_pre", " hangpre ", t_image_pre},
    {"image_none", " on off k1101 neg ", t_image_none},
    {"reset_closed", " on ", t_reset_closed},
    {"reset_precharge", " on ", t_reset_precharge},
    {"reset_loop", " on ", t_reset_loop},
    {"reset_two", " on ", t_reset_two},
    {"reset_phase", " on ", t_reset_phase},
    {"loop_bq_a", " on ", t_loop_bq_a},
    {"loop_bq_b", " on ", t_loop_bq_b},
    {"loop_bq_c", " on ", t_loop_bq_c},
    {"loop_bq_d", " on ", t_loop_bq_d},
    {"loop_time", " on ", t_loop_time},
    {"web_no_stall", " on ", t_web_no_stall},
    {"x1", " on k1101 neg ", t_x1},
    {"x1b", " on ", t_x1b},
    {"x2", " on ", t_x2},
    {"x2_load_gone", " on ", t_x2_load_gone}, {"x2_idle", " on ", t_x2_idle}, {"x2_restart_clear", " on ", t_x2_restart_clear}, {"coil_back", " on ", t_coil_back},
    {"x2_slow_log", " on ", t_x2_slow_log}, {"x2_held", " on ", t_x2_held}, {"x2_reset", " on ", t_x2_reset}, {"x2_ignored", " on ", t_x2_ignored}, {"x2_ignored_held", " on ", t_x2_ignored_held},
    {"x2_silent", " on ", t_x2_silent}, {"x2_silent_held", " on ", t_x2_silent_held}, {"x2_retry", " on ", t_x2_retry},
    {"rly_fet", " on ", t_rly_fet}, {"rly_fet_ignored", " on ", t_rly_fet_ignored}, {"rly_weld", " on ", t_rly_weld},
    {"step_off", " on ", t_step_off}, {"step_crash", " on ", t_step_crash}, {"step_no", " on ", t_step_no}, {"step_on", " on ", t_step_on}, {"step_mid", " on ", t_step_mid}, {"hours", " on ", t_hours}, {"hours_crash", " on ", t_hours_crash}, {"hours_wait_reset", " on ", t_hours_wait_reset}, {"hours_off", " on ", t_hours_off}, {"hours_power", " on ", t_hours_power},
    {"lock_weld_full_bq", " on ", t_weld_full_bq}, {"lock_weld_full_btn", " on ", t_weld_full_btn}, {"lock_weld_silent", " on ", t_weld_silent}, {"lock_weld_rst_btn", " on ", t_weld_rst_btn}, {"lock_weld_rst_bq", " on ", t_weld_rst_bq}, {"lock_weld_power", " on ", t_weld_power}, {"lock_ok_mid", " on ", t_ok_mid}, {"lock_ok_mid_off", " on ", t_ok_mid_off}, {"lock_ok_full", " on ", t_ok_full}, {"lock_ok_full_off", " on ", t_ok_full_off}, {"lock_ok_low", " on ", t_ok_low}, {"lock_ok_low_off", " on ", t_ok_low_off}, {"lock_ok_power", " on ", t_ok_power}, {"lock_ok_power_off", " on ", t_ok_power_off}, {"lock_ok_power_low", " on ", t_ok_power_low}, {"lock_ok_soon", " on ", t_ok_soon}, {"lock_weld_off", " on ", t_weld_off}, {"lock_weld_retry", " on ", t_weld_retry}, {"lock_unsaved", " on ", t_lock_unsaved}, {"lock_weld_power_late", " on ", t_weld_power_late}, {"lock_open_err", " on ", t_lock_open_err},
    {"lock_weld_hic1", " on ", t_weld_hic1}, {"lock_weld_hic2", " on ", t_weld_hic2}, {"lock_weld_hic3", " on ", t_weld_hic3}, {"lock_weld_tap", " on ", t_weld_tap},
    {"rel_said", " on ", t_rel_said}, {"rel_weld", " on ", t_rel_weld}, {"rel_open", " on ", t_rel_open}, {"rel_page", " on on-hwd ", t_rel_page}, {"rel_off", " on on-hwd ", t_rel_off}, {"rel_not", " on ", t_rel_not}, {"rel_low", " on ", t_rel_low}, {"rel_bad", " on ", t_rel_bad}, {"lock_said", " on ", t_lock_said},
    {"lock_healthy", " on ", t_lock_healthy}, {"lock_weld_bq", " on on-hwd ", t_lock_weld_bq}, {"lock_many", " on ", t_lock_many}, {"lock_crash_weld", " on on-hwd ", t_lock_crash_weld}, {"lock_button", " on ", t_lock_button}, {"lock_temp", " on ", t_lock_temp}, {"lock_stuck", " on ", t_lock_stuck}, {"lock_clear", " on ", t_lock_clear}, {"lock_bq", " on ", t_lock_bq}, {"lock_hv", " on ", t_lock_hv}, {"lock_spi", " on ", t_lock_spi}, {"lock_shunt", " on ", t_lock_shunt}, {"lock_rly", " on ", t_lock_rly}, {"lock_weld", " on ", t_lock_weld}, {"lock_crash", " on ", t_lock_crash}, {"lock_crash_load", " on ", t_lock_crash_load}, {"lock_nvs", " on ", t_lock_nvs}, {"lock_lost", " on ", t_lock_lost}, {"lock_mark", " on ", t_lock_mark}, {"lock_torn", " on ", t_lock_torn}, {"lock_sleep", " on ", t_lock_sleep},
    {"weld", " on ", t_weld},
    {"coil_dead_idle", " on ", t_coil_dead_idle},
    {"bq_cuv", " on ", t_bq_cuv},
    {"bq_otd", " on ", t_bq_otd},
    {"bq_ocd", " on ", t_bq_ocd},
    {"bq_hw", " on ", t_bq_hw},
    {"alert_ph1", " on ", t_alert_ph1}, {"alert_closing", " on ", t_alert_closing}, {"alert_stuck", " on ", t_alert_stuck}, {"boot_fault", " on ", t_boot_fault},
    {"alert_ph2", " on ", t_alert_ph2},
    {"alert_ph3", " on ", t_alert_ph3},
    {"stop_1", " on ", t_stop_1},
    {"stop_2", " on ", t_stop_2},
    {"stop_3", " on ", t_stop_3},
    {"stop_4", " on ", t_stop_4},
    {"stop_5", " on ", t_stop_5},
    {"stop_6", " on ", t_stop_6},
    {"stop_7", " on ", t_stop_7},
    {"stop_8", " on ", t_stop_8},
    {"stop_9", " on ", t_stop_9},
    {"stop_10", " on ", t_stop_10},
    {"bq_alert_isr", " on ", t_bq_alert_isr},
    {"bq_alert_wait", " on ", t_bq_alert_wait},
    {"bq_second_fault", " on ", t_bq_second_fault},
    {"bq_pre", " on ", t_bq_pre},
    {"bq_lost", " on ", t_bq_lost},
    {"bq_frames_lost", " on ", t_bq_frames_lost},
    {"bq_lost_pre", " on ", t_bq_lost_pre},
    {"guard_bq", " on ", t_guard_bq},
    {"bq_cell_unread", " on ", t_bq_cell_unread},
    {"bq_cell2_unread", " on ", t_bq_cell2_unread},
    {"bq_safety_unread", " on ", t_bq_safety_unread},
    {"bq_crc", " on ", t_bq_crc},
    {"bq_cfg", " on ", t_bq_cfg},
    {"bq_crc_wrong", " on ", t_bq_crc_wrong},
    {"bq_echo", " on ", t_bq_echo},
    {"bq_reset", " on ", t_bq_reset},
    {"bq_mask", " on ", t_bq_mask},
    {"bq_cfg_stuck", " on ", t_bq_cfg_stuck},
    {"dm_stale", " on ", t_dm_stale},
    {"c1", " on k1101 neg ", t_c1},
    {"c1_big", " on ", t_c1_big},
    {"c1_wait", " on ", t_c1_wait},
    {"cal", " on ", t_cal},
    {"ref_stack_hi", " on ", t_ref_stack_hi},
    {"ref_stack_lo", " on ", t_ref_stack_lo},
    {"ref_cal_hh", " on ", t_ref_cal_hh},
    {"ref_cal_hl", " on ", t_ref_cal_hl},
    {"ref_cal_lh", " on ", t_ref_cal_lh},
    {"ref_cal_ll", " on ", t_ref_cal_ll},
    {"unc_lo", " on ", t_unc_lo},
    {"unc_hi", " on ", t_unc_hi},
    {"unc_llo", " on ", t_unc_llo},
    {"unc_hhi", " on ", t_unc_hhi},
    {"ref_blank", " on ", t_ref_blank},
    {"ref_blank_pre", " on ", t_ref_blank_pre},
    {"lie_pre_100", " on ", t_lie_pre_100},
    {"lie_pre_1000", " on ", t_lie_pre_1000},
    {"lie_pre_2000", " on ", t_lie_pre_2000},
    {"lie_press", " on ", t_lie_press},
    {"lie_pre_2990", " on ", t_lie_pre_2990},
    {"lie_pre_stack", " on ", t_lie_pre_stack},
    {"lie_close", " on ", t_lie_close},
    {"lie_drop", " on ", t_lie_drop},
    {"lie_closed", " on ", t_lie_closed},
    {"lie_steps", " on ", t_lie_steps},
    {"c2", " on ", t_c2},
    {"ext_charge", " on k1101 neg ", t_ext_charge},
    {"open_current", " on k1101 neg ", t_open_current},
    {"shunt_dead", " on ", t_shunt_dead},
    {"shunt_crc", " on ", t_shunt_crc},
    {"shunt_echo", " on ", t_shunt_echo},
    {"oc", " on ", t_oc},
    {"u1", " on ", t_u1},
    {"u1_sag", " on ", t_u1_sag},
    {"cuv_real", " on ", t_cuv_real},
    {"o1", " on ", t_o1},
    {"hv", " on ", t_hv},
    {"guard_low", " on ", t_guard_low},
    {"guard_high", " on ", t_guard_high},
    {"guard_over", " on ", t_guard_over},
    {"guard_cold", " on ", t_guard_cold},
    {"guard_hot", " on ", t_guard_hot},
    {"truth", " on k1101 neg ", t_truth},
    {"hot1", " on ", t_hot1},
    {"hot2", " on ", t_hot2},
    {"hot3", " on ", t_hot3},
    {"hot4", " on ", t_hot4},
    {"hot5", " on ", t_hot5},
    {"hot_board", " on ", t_hot_board},
    {"cold4", " on ", t_cold4},
    {"warm_ok", " on ", t_warm_ok},
    {"ntc1_open", " on ", t_ntc1_open},
    {"ntc4_open", " on ", t_ntc4_open},
    {"ntc4_short", " on ", t_ntc4_short},
    {"ntc5_adc", " on ", t_ntc5_adc},
    {"ntc4_adc", " on ", t_ntc4_adc},
    {"board_adc", " on ", t_board_adc},
    {"board_open", " on ", t_board_open},
    {"chg", " on k1101 neg ", t_chg},
    {"chg_no_ac", " on ", t_chg_no_ac},
    {"chg_adc", " on ", t_chg_adc},
    {"chg_open", " on ", t_chg_open},
    {"chg_ok47", " on ", t_chg_ok47},
    {"chg_hot1", " on ", t_chg_hot1},
    {"chg_hot3", " on ", t_chg_hot3},
    {"chg_hot4", " on ", t_chg_hot4},
    {"chg_cold1", " on ", t_chg_cold1},
    {"chg_cold5", " on ", t_chg_cold5},
    {"chg_board", " on ", t_chg_board},
    {"chg_start_mv", " on ", t_chg_start_mv},
    {"chg_relay_lost", " on ", t_chg_relay_lost},
    {"chg_lost_a", " on ", t_chg_lost_a},
    {"chg_lost_b", " on ", t_chg_lost_b},
    {"chg_lost_c", " on ", t_chg_lost_c},
    {"chg_lost_d", " on ", t_chg_lost_d},
    {"alert_empty", " on ", t_alert_empty},
    {"alert_pre1", " on ", t_alert_pre1}, {"alert_pre2", " on ", t_alert_pre2}, {"alert_pre3", " on ", t_alert_pre3}, {"alert_pre4", " on ", t_alert_pre4},
    {"chg_cov", " on ", t_chg_cov},
    {"btn_bounce", " on ", t_btn_bounce},
    {"btn_stuck", " on ", t_btn_stuck},
    {"btn_clear", " on ", t_btn_clear},
    {"btn_clear_uv", " on ", t_btn_clear_uv},
    {"btn_off", " on ", t_btn_off},
    {"shunt_cycle", " on ", t_shunt_cycle},
    {"shunt_cycle_open", " on ", t_shunt_cycle_open},
    {"btn_wake", " on ", t_btn_wake},
    {"idle_off", " on ", t_idle_off},
    {"bal", " on ", t_bal},
    {"bal_fault", " on ", t_bal_fault},
    {"bal_core_fault", " on ", t_bal_core_fault},
    {"bal_shunt", " on ", t_bal_shunt},
    {"bal_hot", " on ", t_bal_hot},
    {"ota_ok", " on ", t_ota_ok},
    {"ota_token", " on ", t_ota_token},
    {"ota_closed", " on ", t_ota_closed},
    {"ota_precharge", " on ", t_ota_precharge},
    {"ota_coil", " on ", t_ota_coil},
    {"ota_relay", " on ", t_ota_relay},
    {"ota_low", " on ", t_ota_low},
    {"ota_x2", " on ", t_ota_x2},
    {"ota_bq", " on ", t_ota_bq},
    {"ota_len", " on ", t_ota_len},
    {"ota_press", " on ", t_ota_press},
    {"ota_recheck", " on ", t_ota_recheck},
    {"ota_bad", " on ", t_ota_bad},
    {"ota_slow", " on ", t_ota_slow},
    {"ota_dead_client", " on ", t_ota_dead_client},
    {"ota_verify", " on ", t_ota_verify},
    {"ota_rollback", " on ", t_ota_rollback},
    {"ota_clear", " on ", t_ota_clear},
    {"ota_selftest", " on ", t_ota_selftest},
    {"lockout", " on ", t_lockout},
    {"selftest", " on ", t_selftest},
    {"selftest_closed", " on ", t_selftest_closed},
    {"selftest_race", " on ", t_selftest_race},
    {"selftest_closing", " on ", t_selftest_closing},
    {"selftest_latched", " on ", t_selftest_latched},
    {"web_close", " on ", t_web_close},
    {"web_guard", " on ", t_web_guard},
    {"log_bq", " on ", t_log_bq},
    {"log_open_current", " on ", t_log_ntc},
    {"status_core", " on ", t_status_core},
    {"log_slow", " on ", t_log_slow},
    {"off_slow", " on ", t_off_slow},
    {"log", " on ", t_log},
    {"no_wifi", " on ", t_no_wifi},
    {"boot_parts", " on off ", t_boot_parts},
    {"part_1", " on ", t_part_1},
    {"part_2", " on off ", t_part_2},
    {"part_3", " on off ", t_part_3},
    {"part_4", " on off ", t_part_4},
    {"part_5", " on off ", t_part_5},
    {"part_6", " on ", t_part_6},
    {"part_7", " on ", t_part_7},
    {"part_8", " on ", t_part_8},
    {"part_9", " on off ", t_part_9},
    {"part_10", " on ", t_part_10},
    {"part_11", " on ", t_part_11},
    {"part_12", " on ", t_part_12},
    {"part_13", " on off ", t_part_13},
    {"part_14", " on ", t_part_14},
    {"part_15", " on ", t_part_15},
    {"part_16", " on off ", t_part_16},
    {"part_17", " on off ", t_part_17},
    {"part_18", " on ", t_part_18},
    {"part_19", " on ", t_part_19},
    {"part_20", " on ", t_part_20},
    {"part_21", " on ", t_part_21},
    {"part_22", " on ", t_part_22},
    {"part_23", " on ", t_part_23},
    {"part_24", " on ", t_part_24},
    {"part_25", " on ", t_part_25},
    {"inv", " k1101 ", t_inv},
    {"inv_on_again", " k1101 ", t_inv_on_again},
    {"inv_close", " k1101 ", t_inv_close},
    {"inv_off_fault", " k1101 ", t_inv_off_fault},
    {"inv_off_mid", " k1101 ", t_inv_off_mid},
    {"inv_broken", " k1101 ", t_inv_broken},
    {"off", " off ", t_off},
    {"off_token", " off ", t_off_token},
    {"off_monitor", " off ", t_off_monitor},
    {"off_bq", " off ", t_off_bq},
    {"off_x2", " off ", t_off_x2},
    {"bu_quiet", " bu buotp ", t_bu_quiet},
    {"bu_cap_rly", " bu buotp ", t_bu_cap_rly},
    {"bu_cap_gv14", " bu buotp ", t_bu_cap_gv14},
    {"bu_cap_pre", " bu buotp ", t_bu_cap_pre},
    {"bu_cap_led", " bu buotp ", t_bu_cap_led},
    {"bu_backstop", " bu buotp ", t_bu_backstop},
    {"bu_stop", " bu buotp ", t_bu_stop},
    {"bu_alert", " bu buotp ", t_bu_alert},
    {"bu_real_cells", " bu buotp ", t_bu_real_cells},
    {"bu_high", " bu buotp ", t_bu_high},
    {"bu_por", " bu buotp ", t_bu_por},
    {"bu_por_otp", " bu buotp ", t_bu_por_otp},
    {"bu_halt", " bu buotp ", t_bu_halt},
    {"bu_gv14_bus", " bu buotp ", t_bu_gv14_bus},
    {"bu_busy", " bu buotp ", t_bu_busy},
    {"bu_one", " bu buotp ", t_bu_one},
    {"bu_otp", " buotp buotp-hwd ", t_bu_otp},
    {"bu_otp_no_trial", " bu buotp buotp-hwd ", t_bu_otp_no_trial},
    {"bu_otp_byte", " buotp buotp-hwd ", t_bu_otp_byte},
    {"bu_hello", " bu buotp rt rt-k1101 ", t_bu_hello},
    {"shut_time", " bu ", t_shut_time},
    {"shut_time_held", " bu ", t_shut_time_held}, {"shut_time_hwd", " bu ", t_shut_time_hwd},
    {"shut_time_id", " bu ", t_shut_time_id},
    {"shut_reg2off", " bu ", t_shut_reg2off},
    {"shut_reg2off_deaf", " bu ", t_shut_reg2off_deaf},
    {"hwd_start", " on-hwd ", t_hwd_start},
    {"hwd_stuck", " on on-hwd ", t_hwd_stuck},
    {"hwd_said", " on on-hwd ", t_hwd_said},
    {"hwd_gap", " on-hwd ", t_hwd_gap},
    {"hwd_off", " on-hwd ", t_hwd_off},
    {"table_wrong", " on on-hwd ", t_table_wrong},
    {"bu_table", " bu buotp buotp-hwd ", t_bu_table}, {"bu_ntc_room", " bu ", t_bu_ntc_room}, {"bq_quiet", " on on-hwd ", t_bq_quiet},
    {"bu_otp_clean", " buotp buotp-hwd ", t_bu_otp_clean},
    {"bu_hwd", " bu ", t_bu_hwd},
    {"bu_hwd_trap", " buotp ", t_bu_hwd_trap},
    {"bu_hwd_refused", " bu ", t_bu_hwd_refused},
    {"bu_hwd_reg", " buotp buotp-hwd ", t_bu_hwd_reg},
    {"bu_shunt_rate", " bu ", t_bu_shunt_rate},
    {"bu_shunt_crc", " bu ", t_bu_shunt_crc},
    {"bu_shunt_dead", " bu ", t_bu_shunt_dead},
    {"bu_no_writer", " bu ", t_bu_no_writer},
    {"settings", " on off k1101 neg ", t_settings},
    {"gate_said", " on ", t_gate_said},
    {"gate_said_open", " on ", t_gate_said_open},
    {"gate_said_skip", " k1101 ", t_gate_said_skip},
    {"crash_otp_gv14", " rt rt-k1101 ", crash_otp_gv14},
    {"crash_otp_rly", " rt rt-k1101 ", crash_otp_rly},
    {"crash_otp_pre", " rt rt-k1101 ", crash_otp_pre},
    {"crash_inv", " rt-k1101 ", crash_inv},
    {"crash_abort", " rt rt-k1101 ", crash_abort},
    {"crash_restart", " rt rt-k1101 ", crash_restart},
    {"crash_ota", " rt rt-k1101 ", crash_ota},
    {"crash_loop", " rt rt-k1101 ", crash_loop},
    {"crash_cs0", " rt rt-k1101 ", crash_cs0},
    {"crash_cs1", " rt rt-k1101 ", crash_cs1},
    {"crash_core", " rt rt-k1101 ", crash_core},
    {"crash_abort_rly", " rt rt-k1101 ", crash_abort_rly},
    {"crash_loop_rly", " rt rt-k1101 ", crash_loop_rly},
    {"crash_abort_pre", " rt rt-k1101 ", crash_abort_pre},
};

static bool stop, times; static int jobs = 1;
typedef struct { pid_t p; int fd, i; struct timespec t0; } job_t;
static int harvest(job_t *j, int n, int *left) {             /* wait for one child, print its line; 1 = failed */
    int st; const pid_t p = wait(&st); for (int k = 0; k < n; k++) if (j[k].p == p) {
        char b[1200] = ""; ssize_t m = read(j[k].fd, b, sizeof b - 1); b[m < 0 ? 0 : m] = 0; close(j[k].fd); j[k].p = 0; --*left; struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); const double s = (double)(t.tv_sec - j[k].t0.tv_sec) + (double)(t.tv_nsec - j[k].t0.tv_nsec) / 1e9;
        const bool ok = WIFEXITED(st) && WEXITSTATUS(st) == 0; if (!ok) printf("FAIL %s %s: %s\n", model_variant(), L[j[k].i].name, b[0] ? b : WIFSIGNALED(st) ? strsignal(WTERMSIG(st)) : "crashed"); else if (times) printf("ok   %s %s %.2f s\n", model_variant(), L[j[k].i].name, s);
        return !ok; }
    return 0;
}
int main(int c, char **v) {
    int a = 1; for (; a < c && v[a][0] == '-'; a++) { if (v[a][1] == 'v') ht_verbose = true; if (v[a][1] == 'x') stop = true; if (v[a][1] == 't') times = true; if (v[a][1] == 'j') jobs = atoi(v[a] + 2); }
    if (a >= c || !model_load(v[a])) { fprintf(stderr, "usage: hosttest [-v] [-x] [-t] [-jN] FIRMWARE.so [name-prefix ...] [~skip ...]\n"); return 2; }
    char w[16]; snprintf(w, sizeof w, " %s ", model_variant()); const bool onw = !strcmp(model_variant(), "on-hwd");   /* everything "on" is asked runs again with the BQ's host watchdog live */ int ran = 0, bad = 0, left = 0; job_t j[64] = {0}; if (jobs < 1 || jobs > 64) jobs = 1;
    for (size_t i = 0; i < sizeof L / sizeof *L; i++) {
        if (!strstr(L[i].var, w) && !(onw && strstr(L[i].var, " on "))) continue;
        bool pick = true, none = true, skip = false; for (int k = a + 1; k < c; k++) { if (v[k][0] == '~') skip |= !strcmp(L[i].name, v[k] + 1); else { if (none) pick = none = false; pick |= !strncmp(L[i].name, v[k], strlen(v[k])); } }
        if (!pick || skip) continue;
        while (left >= jobs) bad += harvest(j, jobs, &left);
        if (stop && bad) break;
        int s = 0; while (j[s].p) s++;
        int fd[2]; if (pipe(fd)) return 2;
        fflush(stdout); const pid_t p = fork();
        if (!p) { signal(SIGALRM, SIG_DFL); alarm(120); const struct itimerval it = {{0, 100000}, {0, 100000}}; setitimer(ITIMER_VIRTUAL, &it, NULL); model_reset(); L[i].f(); if (breach()[0]) fail("rule broken: %s", breach()); if (onw && hw.bq.hwd_trips) { char q[64]; snprintf(q, sizeof q, " %s ", L[i].name); if (!strstr(HWD_MAY, q)) fail("the BQ heard nothing for 2 s"); } if (fails && write(fd[1], why, strlen(why)) < 0) return 3; fflush(stdout); _exit(fails ? 1 : 0); }
        close(fd[1]); j[s] = (job_t){.p = p, .fd = fd[0], .i = (int)i}; clock_gettime(CLOCK_MONOTONIC, &j[s].t0); left++; ran++;
    }
    while (left) bad += harvest(j, jobs, &left);
    printf("%s: %d scenarios, %d failed\n", model_variant(), ran, bad); return bad ? 1 : ran ? 0 : 2;
}
