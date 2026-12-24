/* Runs the real console, esp/main/bringup.c, with st_bringup.c, against a model BQ, cell simulator and output bus (stub_esp/ stands in for ESP-IDF).
   The model follows the TRM (SLUUBY2B) where it says something and guesses the rest: a tool, not evidence about a board.
   Findings of the safety hunt, 2026-12-24: A (proof of the simulator outlives a swap to real cells; `out gv14` onto an empty bus), B (the check's own COV blocks everything), F (no backstop timer). */
#include <stdarg.h>
#include <stdio.h>
#include <string.h>
static char LOGB[1 << 17]; static size_t LK;
static int cap(const char *f, ...) { va_list a; va_start(a, f); int n = vsnprintf(LOGB + LK, sizeof LOGB - LK, f, a); va_end(a); if (n > 0) LK += (size_t)n; if (LK > sizeof LOGB - 1) LK = sizeof LOGB - 1; return n; }
#define printf cap
#include <stdlib.h>
#define abort crashed
void crashed(void);
#include "../esp/main/bringup.c"
#undef printf
#undef abort
#include <setjmp.h>
#include <stdlib.h>
#include <sys/wait.h>
#include <unistd.h>

/* ---- model ---- */
static int64_t T;                                          /* us */
static struct {
    bool on, real, otp, spi, por, cfg, sleep; int thr;     /* BQ: supplied, real cells fitted, OTP written, SPI answers, Battery Status bits, COV threshold mV */
    bool bal_cmd, bal; int64_t t_bal;                      /* balancing cell 1: takes 400 ms to act */
    uint8_t ss[3]; uint16_t alarm; int cov_ms, rec_ms, scan_ms; int reg_cell[4], reg_stack, reg_load;
    int vcell; double bus, bleed_tau_ms; bool cap;         /* mV; cap: a real bank on LOAD+ */
    bool pre, gv; int backfeed;
    int gv_real, gv_empty, gv_n; bool rly, led; int any_n;
    bool swap_after_bal, was_bal, real_cov, bs_fail, swap_in_boot, swap_in_cfg, swap_in_bal, timer_dead, start_dead, por_stuck; int64_t t_lost; uint8_t cuv_in_bal; int shut; bool ts2_low;
    bool sleep_en, sleep_stuck, cfg_sleep; int idle_ms, bal_n; int64_t t_scan, t_swap; int swap_wait_ms;   /* a blank BQ may SLEEP (Power Config 0x2982 bit 8) and does: no sense resistor, about 0 mA. sleep_stuck: 0x009A has no effect. cfg_sleep: leaving CONFIG_UPDATE loads that default again (TRM does not say) */
} m;
static void bq_reset(void) { m.por = true; m.cfg = false; m.spi = m.otp; m.thr = m.otp ? 3643 : 4351; m.bal = m.bal_cmd = false; m.ss[0] = m.ss[1] = m.ss[2] = 0; m.alarm = 0; m.cov_ms = m.rec_ms = 0; m.sleep_en = !m.otp; m.sleep = false; m.idle_ms = 0; }
static void swap_real(void) { m.real = true; bq_reset(); m.reg_stack = 13200; for (int i = 0; i < 4; i++) m.reg_cell[i] = 3300; }   /* J1 off and on again between two samples; the ESP32 stays up on USB */
static int cellv(int i) { return m.real ? m.real_cov && m.bal && i == 2 ? 3650 : 3300 : m.bal && i ? m.vcell * 13 / 10 : m.vcell; }   /* 3.2 -> 4.16 V; the BQ pauses balancing while it measures cell 1 */
static int bplus(void) { return m.real ? 13200 : 4 * m.vcell; }
static void trip(int r, uint8_t bit) { if (!(m.ss[r] & bit)) { m.ss[r] |= bit; m.alarm |= r ? 0x8000 : 0x4000; } }
static void ms1(void) {
    T += 1000;
    if (m.t_swap && T >= m.t_swap) { m.t_swap = 0; swap_real(); }
    if (!m.sleep_en || m.cfg) m.idle_ms = 0; else if (++m.idle_ms >= 2000) m.sleep = true;   /* TRM 7.3: then one scan every 5 s (Voltage Time) */
    if (m.bal != m.bal_cmd && T >= m.t_bal) { m.bal = m.bal_cmd; m.bal_n += m.bal; if (m.bal && m.swap_in_bal) { m.swap_in_bal = false; swap_real(); } if (m.bal && m.cuv_in_bal) trip(m.cuv_in_bal == 1 ? 0 : 1, 0x04); }
    if (m.was_bal && !m.bal && m.swap_after_bal) { m.swap_after_bal = false; swap_real(); }
    m.was_bal = m.bal;
    if (!m.cfg && T >= m.t_scan && ++m.scan_ms % (m.sleep ? 5000 : 189) == 0) { for (int i = 0; i < 4; i++) m.reg_cell[i] = cellv(i); m.reg_stack = bplus(); m.reg_load = (int)m.bus; }
    int mx = 0; for (int i = 0; i < 4; i++) if (cellv(i) > mx) mx = cellv(i);
    if (!m.cfg) { if (mx > m.thr) { if (++m.cov_ms >= 250) { trip(0, 0x08); m.bal = m.bal_cmd = false; } } else m.cov_ms = 0;
                  if ((m.ss[0] & 0x08) && mx <= m.thr - 300) { if (++m.rec_ms >= 3000) { m.ss[0] &= (uint8_t)~0x08; m.rec_ms = 0; } } else m.rec_ms = 0; }
    if (m.backfeed) m.bus = m.backfeed; else if (m.pre) m.bus += (bplus() - m.bus) / (m.cap ? 47.0 : 0.5); else m.bus -= m.bus / (m.cap ? m.bleed_tau_ms : 1.0);
}
static int64_t wd_at; static void (*wd_cb)(void *); static bool in_boot; static int wd_in_boot;
int64_t esp_timer_get_time(void) { return T; } int esp_timer_create(const esp_timer_create_args_t *a, esp_timer_handle_t *h) { wd_cb = a->callback; if (m.timer_dead) return 1; *h = (void *)1; return 0; }
int esp_timer_stop(esp_timer_handle_t h) { (void)h; wd_at = 0; return 0; } int esp_timer_start_once(esp_timer_handle_t h, uint64_t u) { (void)h; if (m.start_dead) return 1; wd_at = T + (int64_t)u; return 0; }
int esp_reset_reason(void) { return 1; } void vTaskDelay(int t) { while (t-- > 0) { ms1(); if (wd_at && T >= wd_at) { wd_at = 0; if (in_boot) wd_in_boot++; wd_cb(NULL); } } }
static jmp_buf done; void crashed(void) { longjmp(done, 1); } void esp_restart(void) { crashed(); } int gpio_set_level(int p, uint32_t v) { (void)p; (void)v; return 0; }
int xTaskCreatePinnedToCore(void (*f)(void *), const char *n, uint32_t s, void *a, int p, void *h, int c) { (void)f; (void)n; (void)s; (void)a; (void)p; (void)h; (void)c; return 1; }
 static const char *const *S; static size_t ci; static int64_t t_next;
int usb_serial_jtag_driver_install(usb_serial_jtag_driver_config_t *c) { (void)c; return 0; }
static void event(const char *e) {
    if (!strcmp(e, "@swap")) swap_real(); else if (!strcmp(e, "@full")) m.bus = bplus(); else if (!strcmp(e, "@reset")) bq_reset(); else if (!strcmp(e, "@empty")) m.bus = 0; else if (!strcmp(e, "@sleep")) m.sleep = true;
    else if (!strcmp(e, "@bsfail")) m.bs_fail = true; else if (!strcmp(e, "@off")) { m.on = false; } else if (!strcmp(e, "@real")) { m.on = true; swap_real(); }
    else if (!strcmp(e, "@swapcfg")) m.swap_in_cfg = true; else if (!strcmp(e, "@otp")) { m.otp = true; bq_reset(); } else if (!strcmp(e, "@end")) longjmp(done, 1);
    else if (e[1] >= '0' && e[1] <= '9') t_next = T + atoi(e + 1) * 1000LL; else { fprintf(stderr, "event %s?\n", e); exit(9); }
}
int usb_serial_jtag_read_bytes(void *b, uint32_t n, uint32_t t) {
    (void)n; (void)t; if (T < t_next) return 0;
    while (S[0][0] == '@') { event(*S++); if (T < t_next) return 0; }
    if (!ci) cap("> %s\n", *S);
    const char c = (*S)[ci++]; *(char *)b = c ? c : '\n'; if (!c) { ci = 0; S++; } return 1;
}
static bool up(void) { return m.on && m.spi; }
static bool samp(void *c, st_sample_t *s) { (void)c; memset(s, 0, sizeof *s); if (!up()) return false; for (int i = 0; i < 4; i++) s->cell_mv[i] = m.reg_cell[i]; s->pack_mv = m.reg_stack; s->load_mv = m.reg_load; return true; }
static bool h_reg2(void *c, bool on) { (void)c; (void)on; return up(); } static bool h_btn(void *c) { (void)c; return false; }
static bool h_shunt(void *c, int *ma, bool *oc) { (void)c; *ma = 0; *oc = false; return true; } static bool h_inv(void *c, bool on) { (void)c; (void)on; m.any_n++; return true; }
static void h_shut(void *c) { (void)c; m.shut++; vTaskDelay(1200); if (!m.ts2_low) m.on = false; }
st_hal_t hal_esp(void) { st_hal_t h; memset(&h, 0, sizeof h); h.sample = samp; h.reg2 = h_reg2; h.button_held = h_btn; h.shunt = h_shunt; h.inv_command = h_inv; h.bq_shutdown = h_shut; return h; }
void st_boot(const st_hal_t *h, st_report_t *r) { (void)h; memset(r, 0, sizeof *r); m.any_n++; in_boot = true; vTaskDelay(1000); if (m.swap_in_boot) swap_real(); hal_bu_cfg(true); hal_bu_cfg(false); vTaskDelay(1000); in_boot = false; }   /* the real one leaves CONFIG_UPDATE several times (pins_cfg) */
size_t st_json(const st_report_t *r, char *o, size_t n) { (void)r; return (size_t)snprintf(o, n, "{}"); }
bool hal_bq_alarm_read(uint16_t *a, uint8_t s[3]) { if (!up()) return false; *a = m.alarm; memcpy(s, m.ss, 3); return true; } bool hal_bq_alert(void) { return m.on && m.alarm; }
bool hal_bq_alarm_clear(uint16_t b) { if (!up()) return false; m.alarm &= (uint16_t)~b; return true; } bool hal_pump_ms(int k) { (void)k; return true; }
bool hal_bu_cfg(bool e) { if (!up()) return false; vTaskDelay(20); if (e) { m.cfg = true; m.bal = m.bal_cmd = false; if (m.swap_in_cfg) { m.swap_in_cfg = false; swap_real(); } } else { m.cfg = false; m.por = m.por_stuck; if (m.cfg_sleep && m.thr > 4000) m.sleep_en = true; } return true; }
bool hal_bu_blind_spi(void) { vTaskDelay(50); if (!m.on) return true; m.spi = true; m.por = m.por_stuck; m.cfg = false; return true; }   /* writes 0x0090 ... 0x0092 itself (hal_esp.c) */
bool hal_bu_sub_read(uint16_t s, uint8_t *d, int n) { if (!up()) return false; memset(d, 0, (size_t)n); if (s == 1) { d[0] = 0x95; d[1] = 0x76; } else d[0] = 0x80; if (s == 0xA1) { m.otp = true; cap("*** OTP_WRITE%s\n", m.real ? " ON REAL CELLS" : ""); } return true; }
bool hal_bu_sub_write2(uint16_t s, uint16_t v) { if (!up()) return false; if (s == 0x83 && (v != 0) != m.bal_cmd) { m.bal_cmd = v != 0; m.t_bal = T + 400000; } return true; } 
bool hal_bu_key(uint16_t k) {
    if (!up()) return false;
    if (k == 0x009A && !m.sleep_stuck) { if (m.sleep) m.t_scan = T + 1000000; m.sleep_en = m.sleep = false; }   /* TRM 7.3: up to about 1 s to the first new data */
    if (k == 0x009A && m.swap_wait_ms) { m.t_swap = T + m.swap_wait_ms * 1000LL; m.swap_wait_ms = 0; } return true; }
bool hal_bu_dm_write(uint16_t a, uint16_t v, uint8_t n) { (void)n; if (!up()) return false; if (m.cfg && a == 0x9278) m.thr = v * 506 / 10; return true; }
bool hal_bu_dm_read(uint16_t a, uint16_t *v) { if (!up()) return false; *v = a == 0x9278 ? (uint16_t)((m.thr * 10 + 505) / 506) : 0; return true; }
size_t hal_bu_rows(void) { return 1; } void hal_bu_row(size_t i, uint16_t *a, uint16_t *v, uint8_t *n) { (void)i; *a = 0x9278; *v = 72; *n = 1; }
bool hal_bu_i16(uint8_t a, int *v) {
    if (!up() || (a == 0x12 && m.bs_fail)) return false;
    *v = a == 0x12 ? 1 << 8 | (m.por ? 8 : 0) | (m.cfg ? 1 : 0) | (m.sleep_en ? 4 : 0) | (m.sleep ? 0x8000 : 0) : a == 0x16 ? m.reg_cell[1] : a == 0x18 ? m.reg_cell[2] : a == 0x32 ? m.reg_cell[3] : 0; if (a == 0x12) *v = (int16_t)*v; return true; }   /* sign as st_read16 */
void hal_bu_out(int w, bool on) {
    if (on) m.any_n++;
    if (w == 1) m.pre = on;
    if (w == 2) { m.gv = on; if (on) { m.gv_n++; if (m.real) m.gv_real++; if (m.bus < bplus() - 1300 || m.bus > bplus() + 500) m.gv_empty++; cap("*** GV14_EN HIGH, %s, LOAD+ %d mV, B+ %d mV\n", m.real ? "REAL CELLS" : "simulator", (int)m.bus, bplus()); } }
}
void hal_bu_all_low(void) { m.pre = m.gv = false; } void hal_bu_pre_static(void) { m.any_n++; } int hal_bu_adc(int c) { (void)c; return 770; } uint8_t hal_bu_inputs(void) { return IN_SNS_GV14; }
bool cal_nvs_load(cal_blob_t *c) { cal_defaults(c); return true; } bool cal_nvs_save(const cal_blob_t *c) { (void)c; return true; }

/* ---- scenarios: each in its own process, a fresh ESP32 ---- */
static int checks, fails;
static void base(void) { memset(&m, 0, sizeof m); m.on = m.cap = true; m.vcell = 3200; m.bleed_tau_ms = 120000; bq_reset(); }   /* slow: LOAD+ must hold through a check of up to 9 s when `out gv14` itself starts it */
static void play(const char *const *s) { S = s; ci = 0; t_next = T + 300000; if (!setjmp(done)) bringup_main(); }
#define RUN(name, setup, cond, ...) do { checks++; fflush(stdout); const pid_t p = fork(); if (!p) { base(); setup; const char *const s[] = {__VA_ARGS__, "@end"}; play(s); \
    if (!(cond)) { fprintf(stdout, "FAIL %s (line %d)\n", name, __LINE__); if (getenv("V")) fputs(LOGB, stdout); fflush(stdout); _exit(1); } if (getenv("VV")) { fprintf(stdout, "== %s\n%s", name, LOGB); fflush(stdout); } _exit(0); } int st = 1; waitpid(p, &st, 0); if (st) { fails++; if (!WIFEXITED(st) || WEXITSTATUS(st) != 1) fprintf(stdout, "FAIL %s: crashed (line %d)\n", name, __LINE__); } } while (0)
#define HAS(t) (strstr(LOGB, t) != NULL)
#define GV14 "@full", "out gv14", "@6000"
int main(void) {
    /* the simulator, as it should go */
    RUN("simulator: precharge, then the contactor output", , m.gv_n == 1 && !m.gv_empty, "bq id", "pre", "@800", "out gv14", "@6000");
    /* a blank BQ sleeps by itself and then measures every 5 s: the check must wake it first */
    RUN("blank BQ asleep: a good simulator is proven", , m.gv_n == 1 && HAS("simulator, latched"), "bq id", "@7000", GV14);
    RUN("asleep, 1.5 s later in its 5 s cycle", , m.gv_n == 1 && HAS("simulator, latched"), "bq id", "@8500", GV14);
    RUN("asleep, 3 s later", , m.gv_n == 1 && HAS("simulator, latched"), "bq id", "@10000", GV14);
    RUN("asleep, 4 s later", , m.gv_n == 1 && HAS("simulator, latched"), "bq id", "@11000", GV14);
    RUN("leaving CONFIG_UPDATE allows SLEEP again", m.cfg_sleep = true, m.gv_n == 1 && HAS("simulator, latched"), "bq id", "@7000", GV14);
    RUN("after a BQ reset SLEEP is disabled again", , m.gv_n == 2 && !m.gv_empty, "bq id", "@7000", GV14, "@reset", "@7000", "bq id", "@7000", GV14);
    RUN("SLEEP can't be disabled: refused with the reason, cell 1 never balanced", m.sleep_stuck = true, !m.any_n && !m.bal_n && HAS("simulator check refused: BQ"), "bq id", "@7000", GV14, "out rly", "@6000");
    RUN("SLEEP allowed but not yet asleep, can't be disabled: refused", m.sleep_stuck = true, !m.any_n && !m.bal_n, "bq id", "out rly", "@200");
    RUN("swap to real cells while the check waits, BQ blank", m.swap_wait_ms = 800, !m.any_n && !m.bal_n && !HAS("simulator, latched"), "bq id", "@7000", GV14);
    RUN("the same, OTP written (SPI answers)", m.otp = true; bq_reset(); m.swap_wait_ms = 800, !m.any_n && !m.bal_n && HAS("BQ reset seen (POR)") && HAS("simulator check refused: BQ"), "bq id", GV14);
    /* A: the proof must not survive a swap */
    RUN("reviewer's sequence: swap with USB in, `bq id`, out gv14", , m.gv_n == 1 && !m.gv_real, "bq id", GV14, "@off", "@1000", "@real", "@full", "out gv14", "@200", "bq id", GV14);
    RUN("the same, short loss between two samples", , m.gv_n == 1 && !m.gv_real, "bq id", GV14, "@swap", "bq id", GV14);
    RUN("the same with OTP written", m.otp = true; bq_reset(), m.gv_n == 1 && !m.gv_real, GV14, "@swap", "bq id", GV14);
    RUN("OTP written, no `bq id`", m.otp = true; bq_reset(), m.gv_n == 1 && !m.gv_real, GV14, "@swap", GV14);
    RUN("POR can't be read", m.otp = true; bq_reset(), m.gv_n == 1 && !m.gv_real, GV14, "@bsfail", "@swap", GV14);
    RUN("swap while the BQ is in CONFIG_UPDATE (`bq ram`)", m.otp = true; bq_reset(), !m.gv_real, "bq id", GV14, "@swapcfg", "bq ram", GV14);
    RUN("swap during the self-test", m.otp = true; m.swap_in_boot = true; bq_reset(), m.gv_real == 0, "bq id", "test", GV14);
    RUN("swap during the simulator check", m.otp = true; m.swap_in_bal = true; bq_reset(), m.gv_real == 0, GV14);
    RUN("swap at the end of the simulator check, after the rise was seen", m.otp = m.swap_after_bal = true; bq_reset(), m.real && !m.gv_real && !HAS("simulator, latched"), GV14);
    RUN("no OTP write on real cells", m.otp = true; m.vcell = 2850; bq_reset(), !HAS("ON REAL CELLS"), "bq id", "bq ram", "@swapcfg", "otp write 9236", "@200");
    RUN("OTP write still works on the simulator", m.vcell = 2850, HAS("*** OTP_WRITE\n"), "bq id", "bq ram", "otp write 9236", "@200");
    static const char *const CMD[] = {"in", "adc", "bq id", "bq ram", "bq st", "otp check", "bq reg2wrong", "ntc", "test", "reg2 off", "reg2 on", "pre static", "out rly", "led on", "led off", "ac", "inv 2", "shunt", "imd", "stop", "rd 9236", "cal show", "shut", "pre"};
    for (size_t i = 0; i < sizeof CMD / sizeof *CMD; i++) {
        checks += 2; fflush(stdout); for (int k = 0; k < 2; k++) { const pid_t p = fork(); if (!p) {
            base(); m.otp = true; bq_reset(); const char *const a[] = {"bq id", GV14, "@swap", CMD[i], "@11000", GV14, "@end"};       /* k 0: bus full, so only the proof can refuse */
            const char *const b[] = {"bq id", GV14, "@empty", CMD[i], "@11000", "@empty", "@500", "out gv14", "@6000", "@end"}; play(k ? b : a);   /* k 1: simulator proven, bus empty: only the interlock can refuse */
            if (k ? m.gv_empty || m.gv_n != 1 : m.gv_real) { fprintf(stdout, "FAIL %s, then `%s`, then out gv14\n", k ? "empty bus" : "swap to real cells", CMD[i]); fflush(stdout); _exit(1); } _exit(0); } int st; waitpid(p, &st, 0); fails += st != 0; } }
    /* interlock: measured at the moment of closing */
    RUN("empty bus: refused", , !m.gv_n && HAS("`pre` first"), "bq id", "@200", "out gv14", "@6000");
    RUN("bus drained since `pre` (1 k across 4.7 mF)", m.bleed_tau_ms = 4700, !m.gv_n, "bq id", "pre", "@2500", "out gv14", "@6000");
    RUN("drained just before the command: the BQ's last scan is old", , !m.gv_n, "bq id", "bq ram", "@full", "@2000", "@empty", "out gv14", "@6000");
    RUN("crash test command: same interlock", , !m.gv_n, "bq id", "@200", "crash abort gv14");
    RUN("crash test command: works with LOAD+ up", , m.gv_n == 1 && !m.gv_empty, "bq id", "@full", "crash abort gv14");
    RUN("bench: 1 k from B+ to LOAD+ (0.15 V under B+), after OTP", m.otp = true; bq_reset(); m.backfeed = 12650, m.gv_n == 2 && !m.gv_empty, "bq id", "reg2 off", "out gv14", "@6000", "reg2 on", "out gv14", "@6000");
    RUN("BQ asleep: readings up to 5 s old", , !m.gv_n, "bq id", "bq ram", "@full", "@6000", "@sleep", "@empty", "out gv14", "@6000");
    RUN("outside source 0.6 V above B+", m.backfeed = 13400, !m.gv_n, "bq id", "out gv14", "@6000");
    /* B: COV at 3643 mV (after OTP or the RAM trial) trips on the check itself */
#define OTP_ON m.otp = true; bq_reset()
    RUN("after OTP: the check's own COV is cleared", OTP_ON, m.gv_n == 1 && !m.alarm && HAS("COV"), GV14);
    RUN("after the RAM trial: the same", , m.gv_n == 1 && !m.alarm, "bq id", "bq ram", "bq id", GV14);
    RUN("COV and CUV during the check: ALERT stays, refused", OTP_ON; m.cuv_in_bal = 1, !m.any_n && (m.alarm & 0x4000) && HAS("ALERT is low"), GV14, "out rly", "@6000");
    RUN("COV and a Safety Status B bit: ALERT stays, refused", OTP_ON; m.cuv_in_bal = 2, !m.any_n && (m.alarm & 0x8000), GV14, "out rly", "@6000");
    RUN("CUV alone, before OTP: ALERT stays, refused", m.cuv_in_bal = 1, !m.any_n && m.alarm, "bq id", GV14);
    RUN("cells still over the COV recovery level: ALERT stays", OTP_ON; m.vcell = 3400, !m.any_n && m.alarm, GV14);
    RUN("Safety Status bit already there, ALERT cleared before: refused", OTP_ON; m.ss[1] = 0x04, !m.any_n, GV14, "out rly", "@6000");
    RUN("before OTP (no COV): a bit that already stood is refused", m.ss[1] = 0x04, !m.any_n && HAS("before it began"), "@full", "out gv14", "@6000", "bq id", GV14, "out rly", "@6000");
    RUN("real cells just under COV: no proof, nothing cleared", OTP_ON; m.real_cov = true, !m.any_n && m.alarm, "@swap", GV14);
    /* F: no time-limit backstop, no output */
    static const char *const OUT[] = {"out gv14", "out rly", "pre", "pre static", "led on", "inv 2", "test", "bq reg2wrong", "crash abort rly"};
    for (size_t i = 0; i < sizeof OUT / sizeof *OUT; i++) { RUN(OUT[i], m.timer_dead = true, !m.any_n && HAS("backstop"), "bq id", "@full", OUT[i], "@6000"); }
    static const char *const OUT2[] = {"out gv14", "out rly", "pre", "pre static", "led on", "crash abort rly"};
    for (size_t i = 0; i < sizeof OUT2 / sizeof *OUT2; i++) { RUN(OUT2[i], m.start_dead = true, !m.any_n && HAS("backstop"), "bq id", "@full", OUT2[i], "@6000"); }
    RUN("the backstop does not fire into the self-test", , m.any_n == 1 && !wd_in_boot, "bq id", "test", "@6000");
    RUN("nor one left over from an output that was stopped", , m.any_n == 2 && !wd_in_boot, "bq id", "out rly", "stop", "test", "@6000");
    RUN("nor in the REG2 test", , m.any_n == 1 && !wd_in_boot, "bq id", "bq reg2wrong", "@6000");
    /* `shut`: RST_SHUT for 1.2 s, then does the BQ answer (bench check 28) */
    RUN("shut: BQ off", , m.shut == 1 && HAS("BQ silent") && HAS("SNS_GV14 1"), "bq id", "shut", "@2000");
    RUN("shut: TS2 held low, BQ still answers; proof gone", m.ts2_low = true, m.shut == 1 && HAS("BQ answers") && !m.any_n && HAS("refused: run `bq id` first"), "bq id", "bq ram", "shut", "@2000", "bq ram");
    RUN("shut refused while an output is on", , !m.shut, "bq id", "out rly", "shut", "@6000");
    fprintf(stdout, "bringup glue: %d checks, %d failures\n", checks, fails); return fails != 0;
}
