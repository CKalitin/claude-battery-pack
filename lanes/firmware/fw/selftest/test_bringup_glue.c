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
#include "shunt_proto.h"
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
    bool swap_after_bal, was_bal, real_cov, bs_fail, swap_in_boot, swap_in_cfg, swap_pre_cfg, swap_in_bal, timer_dead, start_dead, por_stuck; int64_t t_lost; uint8_t cuv_in_bal; int shut; bool ts2_low;
    bool sleep_en, sleep_stuck, cfg_sleep, swap_late; int idle_ms, bal_n; int64_t t_scan, t_swap; int swap_wait_ms;
    bool wire12, alert_stops, reg2, reg2_keep, reg2_dead, want_off, reg2_bad, mute, al_lost, base_lost, wd_dead, back_dead, back_mute, raise_dead, off_at_bal, swap_at_off, out90, otp90; int load_err, stack_err, gv_ms, wd_n, reg2_n, sec; int64_t t_off;
    /* reg2_keep: leaving CONFIG_UPDATE does not load REG12 again. want_off: the last 0x0098 said off; reg2_bad: GV14 or relay output on although REG2 should be off, or under 30 ms after that. back_dead / back_mute: restoring COV has no effect / can't be read.
       raise_dead: raising has none. off_at_bal: BQ loses its supply while cell 1 is balanced. out90 / otp90: an output on / an OTP write while COV stands at 90 */   /* wire12: sense wire between cells 1 and 2 broken. alert_stops: balancing stops at the first COV alert, not at the fault (TRM 10.1, p. 87: any enabled protection alert). load_err, stack_err: error of the PACK pin and stack readings */
    int at_on, exit_dead, on_ms, max_on, inv_n; bool pin_dead, two, row_bad, lit, inv_off, pump_dead; int64_t t_alert, t_mute, t_clear, pump_to;
    /* at_on: event at the moment an output goes on: 1 ALERT for 0.3 s, 2 no sample for 0.3 s, 3 BQ reset, 4 real cells. exit_dead: leaving CONFIG_UPDATE does not work: 1 and says so, 2 and does not (readings frozen).
       two, max_on: checked in every scenario: never two outputs at once, none longer than its cap + 60 ms. pump_to: Q901 conducts only while the pump runs. row_bad: a data memory row reads back wrong */
    /* a blank BQ may SLEEP (Power Config 0x2982 bit 8) and does: no sense resistor, about 0 mA. sleep_stuck: 0x009A has no effect. cfg_sleep: leaving CONFIG_UPDATE loads that default again (TRM does not say) */
} m;
static void bq_reset(void) { m.por = true; m.cfg = false; m.spi = m.otp; m.thr = m.otp ? 3643 : 4351; m.bal = m.bal_cmd = false; m.ss[0] = m.ss[1] = m.ss[2] = 0; m.alarm = 0; m.cov_ms = m.rec_ms = 0; m.sleep_en = !m.otp; m.sleep = false; m.idle_ms = 0; m.reg2 = true; m.want_off = false; m.sec = 1; }
static void swap_real(void) { m.real = true; bq_reset(); m.reg_stack = 13200; for (int i = 0; i < 4; i++) m.reg_cell[i] = 3300; }   /* J1 off and on again between two samples; the ESP32 stays up on USB */
static int cellv(int i) { return m.real && m.wire12 && m.bal && i < 2 ? i * 6600 : m.real ? m.real_cov && m.bal && i == 2 ? 3650 : 3300 : m.bal && i > 1 ? m.vcell * 13 / 10 : m.vcell; }   /* 3.2 -> 4.16 V; the BQ pauses balancing cell 1 while it measures cell 1 or its neighbour, cell 2 (TRM 10.2) */
static int bplus(void) { return m.real ? 13200 : 4 * m.vcell; }
static void trip(int r, uint8_t bit) { if (bit == 0x04 && !r) m.bal = m.bal_cmd = false;   /* CUV stops balancing (TRM 10.1) */
    if (!(m.ss[r] & bit)) { m.ss[r] |= bit; m.alarm |= r ? 0x8000 : 0x4000; } }
static void ms1(void) {
    T += 1000;
    if (m.t_swap && T >= m.t_swap) { m.t_swap = 0; swap_real(); }
    if (!m.sleep_en || m.cfg) m.idle_ms = 0; else if (++m.idle_ms >= 2000) m.sleep = true;   /* TRM 7.3: then one scan every 5 s (Voltage Time) */
    if (m.bal != m.bal_cmd && T >= m.t_bal) { m.bal = m.bal_cmd; m.bal_n += m.bal; if (m.bal && m.off_at_bal) { m.off_at_bal = false; m.on = false; } if (m.bal && m.swap_in_bal) { m.swap_in_bal = false; swap_real(); } if (m.bal && m.cuv_in_bal) trip(m.cuv_in_bal == 1 ? 0 : 1, 0x04); }
    if (m.was_bal && !m.bal && m.swap_after_bal) { m.swap_after_bal = false; swap_real(); }
    m.was_bal = m.bal;
    if (!m.cfg && T >= m.t_scan && ++m.scan_ms % (m.sleep ? 5000 : 189) == 0) { for (int i = 0; i < 4; i++) m.reg_cell[i] = cellv(i); m.reg_stack = bplus() + m.stack_err; m.reg_load = (int)m.bus + m.load_err; }
    int mx = 0; for (int i = 0; i < 4; i++) if (cellv(i) > mx) mx = cellv(i);
    if (!m.cfg) { if (mx > m.thr && m.bal && m.alert_stops) m.bal = m.bal_cmd = false; else if (mx > m.thr) { if (++m.cov_ms >= 250) { trip(0, 0x08); m.bal = m.bal_cmd = false; } } else m.cov_ms = 0;
                  if ((m.ss[0] & 0x08) && mx <= m.thr - 300) { if (++m.rec_ms >= 3000) { m.ss[0] &= (uint8_t)~0x08; m.rec_ms = 0; } } else m.rec_ms = 0; }
    if (m.gv) m.gv_ms++;
    if (m.t_alert && T >= m.t_alert) { m.t_alert = 0; trip(1, 0x04); }
    if (m.t_clear && T >= m.t_clear) { m.t_clear = 0; m.ss[0] = m.ss[1] = 0; m.alarm = 0; }
    { const int k = m.pre + m.gv + m.rly + m.lit; if (k > 1 && !m.two) { m.two = true; cap("*** two outputs at once\n"); } m.on_ms = k ? m.on_ms + 1 : 0; const int over = m.on_ms - (m.lit ? 5000 : 0); if (over > m.max_on) m.max_on = over; }
    if (m.backfeed) m.bus = m.backfeed; else if (m.pre && T < m.pump_to) m.bus += (bplus() - m.bus) / (m.cap ? 47.0 : 0.5); else m.bus -= m.bus / (m.cap ? m.bleed_tau_ms : 1.0);
}
static bool g_nvs_full; static int g_cfg_dead;   /* set in a RUN, each its own process; g_cfg_dead: which entry into CONFIG_UPDATE fails */
static int64_t wd_at; static void (*wd_cb)(void *); static bool in_boot; static int wd_in_boot;
int64_t esp_timer_get_time(void) { return T; } int esp_timer_create(const esp_timer_create_args_t *a, esp_timer_handle_t *h) { if (!strcmp(a->name, "bu_coil")) { *h = (void *)2; return 0; } wd_cb = a->callback; if (m.timer_dead) return 1; *h = (void *)1; return 0; }
int esp_timer_start_periodic(esp_timer_handle_t h, uint64_t us) { (void)h; (void)us; return 0; } int esp_timer_delete(esp_timer_handle_t h) { (void)h; return 0; }   /* `shut time` is tested in ../hosttest */
int esp_timer_stop(esp_timer_handle_t h) { if (h != (void *)2) wd_at = 0; return 0; } int esp_timer_start_once(esp_timer_handle_t h, uint64_t u) { (void)h; if (m.start_dead) return 1; wd_at = T + (int64_t)u; return 0; }
int esp_reset_reason(void) { return 1; } void vTaskDelay(int t) { while (t-- > 0) { ms1(); if (wd_at && T >= wd_at) { wd_at = 0; if (in_boot) wd_in_boot++; m.wd_n++; if (!m.wd_dead) wd_cb(NULL); } } }
static jmp_buf done; void crashed(void) { longjmp(done, 1); } void esp_restart(void) { crashed(); } int gpio_set_level(int p, uint32_t v) { (void)p; (void)v; return 0; }
int xTaskCreatePinnedToCore(void (*f)(void *), const char *n, uint32_t s, void *a, int p, void *h, int c) { (void)f; (void)n; (void)s; (void)a; (void)p; (void)h; (void)c; return 1; }
 static const char *const *S; static size_t ci; static int64_t t_next;
int usb_serial_jtag_driver_install(usb_serial_jtag_driver_config_t *c) { (void)c; return 0; }
static void event(const char *e) {
    if (!strcmp(e, "@swap")) swap_real(); else if (!strcmp(e, "@full")) m.bus = bplus(); else if (!strcmp(e, "@reset")) bq_reset(); else if (!strcmp(e, "@empty")) m.bus = 0; else if (!strcmp(e, "@sleep")) m.sleep = true;
    else if (!strcmp(e, "@bsfail")) m.bs_fail = true; else if (!strcmp(e, "@off")) { m.on = false; } else if (!strcmp(e, "@fixback")) { m.on = true; m.back_dead = false; bq_reset(); } else if (!strcmp(e, "@reg2dead")) m.reg2_dead = true; else if (!strcmp(e, "@sleepstuck")) m.sleep_stuck = m.cfg_sleep = true; else if (!strcmp(e, "@back")) { m.on = true; bq_reset(); } else if (!strcmp(e, "@real")) { m.on = true; swap_real(); }
    else if (!strcmp(e, "@stuck")) m.cfg = true; else if (!strcmp(e, "@pumpdead")) m.pump_dead = true; else if (!strcmp(e, "@pindead")) m.pin_dead = true; else if (!strcmp(e, "@rowbad")) m.row_bad = true; else if (!strcmp(e, "@exitdead")) m.exit_dead = 1; else if (!strcmp(e, "@exitlies")) m.exit_dead = 2; else if (!strncmp(e, "@aton", 5)) m.at_on = e[5] - '0'; else if (!strcmp(e, "@swapcfg")) m.swap_in_cfg = true; else if (!strcmp(e, "@swapprecfg")) m.swap_pre_cfg = true; else if (!strcmp(e, "@otp")) { m.otp = true; bq_reset(); } else if (!strcmp(e, "@hang")) vTaskDelay(8000); else if (!strcmp(e, "@end")) longjmp(done, 1);
    else if (e[1] >= '0' && e[1] <= '9') t_next = T + atoi(e + 1) * 1000LL; else { fprintf(stderr, "event %s?\n", e); exit(9); }
}
int usb_serial_jtag_read_bytes(void *b, uint32_t n, uint32_t t) {
    (void)n; (void)t; if (T < t_next) return 0;
    while (S[0][0] == '@') { event(*S++); if (T < t_next) return 0; }
    if (!ci) cap("> %s\n", *S);
    const char c = (*S)[ci++]; *(char *)b = c ? c : '\n'; if (!c) { ci = 0; S++; } return 1;
}
static bool up(void) { return m.on && m.spi; }
static int g_off = 9999; void hal_load_offset(int mv) { g_off = mv; }   /* as hal_esp.c: raw - offset; 9999 = never set */
static bool samp(void *c, st_sample_t *s) { (void)c; memset(s, 0, sizeof *s); if (!up() || T < m.t_mute) return false; for (int i = 0; i < 4; i++) s->cell_mv[i] = m.reg_cell[i]; s->pack_mv = m.reg_stack; s->load_mv = m.reg_load - g_off; return true; }
static bool h_reg2(void *c, bool on) { (void)c; if (!up() || m.reg2_dead) return false; m.reg2_n++; m.reg2 = on; m.want_off = !on; m.t_off = T; return true; } static bool h_btn(void *c) { (void)c; return false; }
bool hal_bq_alarm_mask(void) { return true; }
/* shunt: one frame per read, counter one up each time. Planted, counted in reads: sh_bad a bad CRC, sh_miss no reply, sh_frozen from here 40 reads with one counter, sh_late this read takes 25 ms */
static uint8_t shf[8] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF}; static int sh_n, sh_cnt, sh_bad, sh_miss, sh_frozen, sh_late, wr_late;
static bool h_shunt(void *c, int *ma, bool *oc) { (void)c; *oc = false; sh_n++; if (!sh_frozen || sh_n < sh_frozen || sh_n >= sh_frozen + 40) sh_cnt++; const int32_t v = -200 - sh_n % 7; int32_t r = 0;
    memset(shf, 0, 8); shf[0] = 0x41; shf[1] = (uint8_t)(sh_cnt & 15); memcpy(shf + 3, &v, 4); shf[7] = sh_crc8(shf, 7); if (sh_n == sh_bad) shf[5] ^= 1; if (sh_n == sh_miss) memset(shf, 0xFF, 8);
    if (sh_n == sh_late) { for (int i = 0; i < 25; i++) ms1(); } if (!sh_parse(shf, &r)) return false; *ma = r; return true; }
void hal_bu_shunt_raw(uint8_t rx[8]) { memcpy(rx, shf, 8); } TickType_t xTaskGetTickCount(void) { return (TickType_t)(T / 1000); }   /* 1 tick = 1 ms here */
int usb_serial_jtag_write_bytes(const void *b, size_t n, uint32_t t) { cap("%.*s", (int)n, (const char *)b); wr_late += t != 0; return (int)n; } static bool h_inv(void *c, bool on) { (void)c; m.any_n++; m.inv_n++; m.inv_off = !on; vTaskDelay(50); return true; }
static void h_shut(void *c) { (void)c; m.shut++; vTaskDelay(1200); if (!m.ts2_low) m.on = false; }
st_hal_t hal_esp(void) { st_hal_t h; memset(&h, 0, sizeof h); h.sample = samp; h.reg2 = h_reg2; h.button_held = h_btn; h.shunt = h_shunt; h.inv_command = h_inv; h.bq_shutdown = h_shut; return h; }
void st_boot(const st_hal_t *h, st_report_t *r) { (void)h; memset(r, 0, sizeof *r); m.any_n++; in_boot = true; vTaskDelay(1000); if (m.swap_in_boot) swap_real(); hal_bu_cfg(true); hal_bu_cfg(false); vTaskDelay(1000); in_boot = false; }   /* the real one leaves CONFIG_UPDATE several times (pins_cfg) */
size_t st_json(const st_report_t *r, char *o, size_t n) { (void)r; return (size_t)snprintf(o, n, "{}"); }
bool hal_bq_alarm_read(uint16_t *a, uint8_t s[3]) { if (!up()) return false; if (m.al_lost && m.bal) { m.al_lost = false; return false; } *a = m.alarm; memcpy(s, m.ss, 3); return true; } bool hal_bq_alert(void) { return m.on && m.alarm; }
bool hal_bq_alarm_clear(uint16_t b) { if (!up()) return false; m.alarm &= (uint16_t)~b; return true; } bool hal_pump_ms(int k) { m.pump_to = m.pump_dead ? 0 : T + k * 1000LL; return true; }
bool hal_bu_cfg(bool e) { if (!up() || (e && !in_boot && g_cfg_dead && !--g_cfg_dead)) return false; if (e) { if (m.swap_pre_cfg) { m.swap_pre_cfg = false; swap_real(); } m.cfg = true; m.bal = m.bal_cmd = false; if (m.swap_in_cfg) { m.swap_in_cfg = false; swap_real(); } } else if (m.exit_dead) { vTaskDelay(20); return m.exit_dead == 2; } else if (m.cfg) { m.cfg = false; if (!m.reg2_keep) m.reg2 = true; m.por = m.por_stuck; if (m.cfg_sleep && m.thr > 4000) m.sleep_en = true; } vTaskDelay(20); return true; }   /* the command works at once, then hal_esp.c waits; an exit outside CONFIG_UPDATE does nothing ⚠️ */
bool hal_bu_blind_spi(void) { vTaskDelay(50); if (!m.on) return true; m.spi = true; m.por = m.por_stuck; m.cfg = false; return true; }   /* writes 0x0090 ... 0x0092 itself (hal_esp.c) */
bool hal_bu_sub_read(uint16_t s, uint8_t *d, int n) { if (!up()) return false; memset(d, 0, (size_t)n); if (s == 1) { d[0] = 0x95; d[1] = 0x76; } else d[0] = 0x80; if (s == 0xA1) { m.otp = true; m.otp90 |= m.thr == 4554; cap("*** OTP_WRITE%s\n", m.real ? " ON REAL CELLS" : ""); } return true; }
bool hal_bu_sub_write2(uint16_t s, uint16_t v) { if (!up()) return false; if (s == 0x83 && !v && m.swap_at_off) { m.swap_at_off = false; m.otp = true; swap_real(); return true; } if (s == 0x83 && (v != 0) != m.bal_cmd) { m.bal_cmd = v != 0; m.t_bal = T + 400000; } return true; } 
bool hal_bu_key(uint16_t k) {
    if (!up()) return false;
    if (k == 0x009A && !m.sleep_stuck) { if (m.sleep) m.t_scan = T + 1000000; m.sleep_en = m.sleep = false; }   /* TRM 7.3: up to about 1 s to the first new data */
    if (k == 0xFFFF) m.sec = 1;
    if (k == 0x009A && m.swap_wait_ms && (m.bal_n || !m.swap_late)) { m.t_swap = T + m.swap_wait_ms * 1000LL; m.swap_wait_ms = 0; } return true; }
bool hal_bu_dm_write(uint16_t a, uint16_t v, uint8_t n) { (void)n; if (!up()) return false; if (m.cfg && a == 0x9278 && !(v == 90 && m.raise_dead) && !(v != 90 && m.thr == 4554 && m.back_dead)) { m.mute = m.thr == 4554 && v != 90 && m.back_mute; m.thr = v * 506 / 10; } return true; }
bool hal_bu_dm_read(uint16_t a, uint16_t *v) { if (!up()) return false; if (m.mute && a == 0x9278) { m.mute = false; return false; } *v = a == 0x9278 ? (uint16_t)((m.thr * 10 + 505) / 506) : a == 0x9999 ? m.row_bad ? 4 : 5 : a == 0x92B2 ? 60 : 0; return true; }
size_t hal_bu_rows(void) { return 2; } void hal_bu_row(size_t i, uint16_t *a, uint16_t *v, uint8_t *n) { *a = i ? 0x9999 : 0x9278; *v = i ? 5 : 72; *n = 1; }
bool hal_bu_i16(uint8_t a, int *v) {
    if (!up() || (a == 0x12 && m.bs_fail)) return false;
    if (a == 0x18 && m.base_lost) { m.base_lost = false; return false; }
    *v = a == 0x12 ? m.sec << 8 | (m.por ? 8 : 0) | (m.cfg ? 1 : 0) | (m.sleep_en ? 4 : 0) | (m.sleep ? 0x8000 : 0) : a == 0x16 ? m.reg_cell[1] : a == 0x18 ? m.reg_cell[2] : a == 0x32 ? m.reg_cell[3] : 0; if (a == 0x12) *v = (int16_t)*v; return true; }   /* sign as st_read16 */
void hal_bu_out(int w, bool on) {
    if (on) { m.any_n++; m.out90 |= m.thr == 4554; }
    if (on && (w == 2 || w == 3) && m.want_off && (m.reg2 || T - m.t_off < 30000)) { m.reg2_bad = true; cap("*** load switched on, REG2 %d\n", m.reg2); }
    if (w == 1) { m.pre = on; if (on) hal_pump_ms(45); }
    if (w == 3) m.rly = on;
    if (w == 4) m.lit = on;
    if (w == 2) { m.gv = on; if (on) { m.gv_n++; if (m.real) m.gv_real++; if (m.bus < bplus() - 1300 || m.bus > bplus() + 1000) m.gv_empty++; cap("*** GV14_EN HIGH, %s, LOAD+ %d mV, B+ %d mV\n", m.real ? "REAL CELLS" : "simulator", (int)m.bus, bplus()); } }
    if (on && m.at_on) { const int e = m.at_on; m.at_on = 0; if (e == 1) { trip(1, 0x04); m.t_clear = T + 300000; } if (e == 2) m.t_mute = T + 300000; if (e == 3) bq_reset(); if (e == 4) swap_real(); }
}
bool hal_bu_pin(int w) { return !m.pin_dead && (w == 1 ? m.pre : w == 2 ? m.gv : w == 3 ? m.rly : w == 4 && m.lit); }   /* pin_dead: a pin that stays low */
void hal_bu_all_low(void) { m.pre = m.gv = m.rly = m.lit = false; m.pump_to = 0; } void hal_bu_pre_static(void) { m.pump_dead = true; hal_bu_out(1, true); }   /* no edges: Q901 must not conduct */ int hal_bu_adc(int c) { (void)c; return 770; } uint8_t hal_bu_inputs(void) { return IN_SNS_GV14 | (m.inv_off ? IN_INV_STATE : 0); }
static int g_nvs_off; bool cal_nvs_load(cal_blob_t *c) { cal_defaults(c); if (g_nvs_off) cal_set(c, "load_off", g_nvs_off); return true; } bool cal_nvs_save(const cal_blob_t *c) { (void)c; return !g_nvs_full; }

/* ---- scenarios: each in its own process, a fresh ESP32 ---- */
static int checks, fails;
static void base(void) { memset(&m, 0, sizeof m); m.on = m.cap = true; m.vcell = 3200; m.bleed_tau_ms = 120000; bq_reset(); }   /* slow: LOAD+ must hold through a check of up to 9 s when `out gv14` itself starts it */
static void play(const char *const *s) { S = s; ci = 0; t_next = T + 300000; if (!setjmp(done)) bringup_main(); }
/* pcb 2044: "0 V on the load" must never be mistaken for a refusal. Every output or crash command answers with one REFUSED: or one ON: line, every ON: ends in an OFF: before the next one, and no line says "refused" in another form */
static bool talk(void) {
    bool on = false, open = false, good = true; int r = 0, o = 0; char buf[256] = "";
#define TALK(c, t) do { if (!(c)) { good = false; fprintf(stdout, "  talk: %s: `%s`\n", t, buf); } } while (0)
    for (const char *l = LOGB; *l;) {
        const char *e = strchr(l, '\n'); const size_t n = e ? (size_t)(e - l) : strlen(l); char s[256]; snprintf(s, sizeof s, "%.*s", (int)n, l);
        if (!strncmp(s, "> ", 2)) { if (open) TALK((r > 0) != (o == 1) && o < 2, "neither or both of REFUSED: and ON: after"); snprintf(buf, sizeof buf, "%s", s + 2); r = o = 0; open = !strncmp(buf, "out ", 4) || !strncmp(buf, "pre", 3) || !strcmp(buf, "led on") || !strncmp(buf, "crash ", 6); }
        else if (!strncmp(s, "REFUSED: ", 9)) { r++; TALK(n > 12, "no reason"); } else if (!strncmp(s, "ON: ", 4)) { o++; TALK(!on, "ON: twice without OFF:"); on = true; } else if (!strncmp(s, "OFF: ", 5)) { TALK(on, "OFF: without ON:"); on = false; }
        else TALK(!strstr(s, "refused") && !strstr(s, "Refused") && !strstr(s, "REFUSED"), "a refusal without the helper");
        l += n + (e != NULL); }
    if (open) TALK((r > 0) != (o == 1) && o < 2, "neither or both of REFUSED: and ON: after");
    return good;
}
#define RUN(name, setup, cond, ...) do { checks++; fflush(stdout); const pid_t p = fork(); if (!p) { base(); setup; const char *const s[] = {__VA_ARGS__, "@end"}; play(s); \
    if (!(cond) || !talk() || m.out90 || m.otp90 || m.reg2_bad || m.two || m.max_on > 5060) { fprintf(stdout, "FAIL %s (line %d)\n", name, __LINE__); if (getenv("V")) fputs(LOGB, stdout); fflush(stdout); _exit(1); } if (getenv("VV")) { fprintf(stdout, "== %s\n%s", name, LOGB); fflush(stdout); } _exit(0); } int st = 1; waitpid(p, &st, 0); if (st) { fails++; if (!WIFEXITED(st) || WEXITSTATUS(st) != 1) fprintf(stdout, "FAIL %s: crashed (line %d)\n", name, __LINE__); } } while (0)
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
    RUN("SLEEP can't be disabled: refused with the reason, cell 1 never balanced", m.sleep_stuck = true, !m.any_n && !m.bal_n && HAS("REFUSED: simulator check: BQ"), "bq id", "@7000", GV14, "out rly", "@6000");
    RUN("SLEEP allowed but not yet asleep, can't be disabled: refused", m.sleep_stuck = true, !m.any_n && !m.bal_n, "bq id", "out rly", "@200");
    RUN("swap to real cells while the check waits, BQ blank", m.swap_wait_ms = 800, !m.any_n && !m.bal_n && !HAS("simulator, latched"), "bq id", "@7000", GV14);
    RUN("the same, OTP written (SPI answers)", m.otp = true; bq_reset(); m.swap_wait_ms = 800, !m.any_n && !m.bal_n && HAS("BQ reset seen (POR)") && HAS("REFUSED: simulator check: BQ"), "bq id", GV14);
    RUN("swap in the last second of the check, after the old threshold is back", m.otp = m.swap_late = true; bq_reset(); m.swap_wait_ms = 800, m.real && !m.gv_real && m.bal_n && !HAS("simulator, latched"), GV14);
    /* what counts as proof */
    RUN("real cells, sense wire between cells 1 and 2 broken: COV trips, no proof", swap_real(); m.wire12 = true, !m.any_n && m.alarm && !HAS("simulator, latched"), "bq id", GV14, "out rly", "@200");
    RUN("the same after OTP", m.otp = true; swap_real(); m.wire12 = true, !m.any_n && m.alarm && !HAS("simulator, latched"), GV14, "out rly", "@200");
    RUN("alarm reading lost during the check: no proof", m.al_lost = true, !m.any_n && m.thr == 4351 && HAS("CUT SHORT"), "bq id", "out rly", "@200", "out rly", "@200", "bq id", "out rly", "@200");
    RUN("baseline reading lost: cell 1 is not balanced, no proof", m.base_lost = true, !m.any_n && !m.bal_n && m.thr == 4351 && HAS("CUT SHORT"), "bq id", "out rly", "@200", "out rly", "@200");
    RUN("REG2 back on after a repeated check: said", , m.reg2 && HAS("REG2"), "bq id", "reg2 off", "shut", "@real", "@200");
    /* `pre` only from an empty bus: step 14 would pass on the 1 k lead */
    RUN("pre with the 1 k lead in place", m.backfeed = 12650, !m.any_n && HAS("REFUSED: LOAD+"), "bq id", "pre", "@1000", "pre static", "@1000");
    RUN("pre with LOAD+ at 1 V", m.backfeed = 1000, !m.any_n, "bq id", "pre", "@1000");
    RUN("pre with LOAD+ just under 1 V", m.backfeed = 990, m.any_n == 1, "bq id", "pre", "@1000");
    RUN("pre: the last scan is old, the bus just came up", , !m.any_n, "bq id", "bq ram", "@full", "pre", "@1000");
    RUN("reset test of the precharge output works with the lead in", m.backfeed = 12650, m.any_n == 1, "bq id", "crash abort pre");
    RUN("pre within 10 s of the end of the self-test", , m.any_n == 1 && HAS("precharge cooling"), "bq id", "test", "reg2 on", "@5000", "pre", "@1000");
    RUN("pre 13 s after the self-test", , m.any_n == 2 && !HAS("precharge cooling"), "bq id", "test", "reg2 on", "@13000", "pre", "@1000");
    /* each of the two time limits alone */
    RUN("GV14 limit: the loop alone (backstop dead)", m.wd_dead = true, m.gv_n == 1 && !m.gv && m.gv_ms > 4900 && m.gv_ms <= 5500, "bq id", "@full", "out gv14", "@5500");
    RUN("GV14 limit: the backstop alone (loop hangs)", , m.gv_n == 1 && !m.gv && m.gv_ms > 4900 && m.gv_ms <= 5500, "bq id", "@full", "out gv14", "@hang");
    RUN("stop also stops the backstop", , !m.wd_n && m.any_n == 1, "bq id", "out rly", "@200", "stop", "@6000");
    RUN("led off too", , !m.wd_n && m.any_n == 1, "bq id", "led on", "@200", "led off", "@11000");
    RUN("inv right after an output reached its limit: no backstop in its pulses", , !m.wd_n && m.any_n > 300, "bq id", "out rly", "@5010", "inv 300", "@40000");
    RUN("inv while an output is on: refused, or that output would outlive its limit", , m.any_n == 1 && HAS("an output is on"), "bq id", "out rly", "@200", "inv 300");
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
    RUN("swap for a programmed BQ on real cells just before the threshold goes back", m.swap_at_off = true, m.real && !m.gv_real && !HAS("simulator, latched") && m.thr == 3643, "bq id", GV14);
    RUN("no OTP write on real cells", m.otp = true; m.vcell = 2850; bq_reset(), !HAS("ON REAL CELLS"), "bq id", "bq ram", "@swapcfg", "otp write 9236", "@200");
    RUN("OTP write still works on the simulator", m.vcell = 2850, HAS("*** OTP_WRITE\n"), "bq id", "bq ram", "otp write 9236", "@200");
    static const char *const CMD[] = {"in", "adc", "bq id", "bq ram", "bq st", "otp check", "bq reg2wrong", "ntc", "test", "reg2 off", "reg2 on", "pre static", "out rly", "led on", "led off", "ac", "inv 2", "shunt", "imd", "stop", "rd 9236", "cal show", "shut", "pre"};
    for (size_t i = 0; i < sizeof CMD / sizeof *CMD; i++) {
        checks += 2; fflush(stdout); for (int k = 0; k < 2; k++) { const pid_t p = fork(); if (!p) {
            base(); m.otp = true; bq_reset(); const char *const a[] = {"bq id", GV14, "@swap", CMD[i], "@11000", GV14, "@end"};       /* k 0: bus full, so only the proof can refuse */
            const char *const b[] = {"bq id", GV14, "@empty", CMD[i], "@11000", "@empty", "@500", "out gv14", "@6000", "@end"}; play(k ? b : a);   /* k 1: simulator proven, bus empty: only the interlock can refuse */
            if (k ? m.gv_empty || m.gv_n != 1 : m.gv_real) { fprintf(stdout, "FAIL %s, then `%s`, then out gv14\n", k ? "empty bus" : "swap to real cells", CMD[i]); fflush(stdout); _exit(1); } _exit(0); } int st; waitpid(p, &st, 0); fails += st != 0; } }
    /* interlock: measured at the moment of closing */
    RUN("empty bus: refused", , !m.gv_n && HAS("LOAD+ is not up to B+"), "bq id", "@200", "out gv14", "@6000");
    RUN("bus drained since `pre` (1 k across 4.7 mF)", m.bleed_tau_ms = 4700, !m.gv_n, "bq id", "pre", "@2500", "out gv14", "@6000");
    RUN("drained just before the command: the BQ's last scan is old", , !m.gv_n, "bq id", "bq ram", "@full", "@2000", "@empty", "out gv14", "@6000");
    RUN("crash test command: same interlock", , !m.gv_n, "bq id", "@200", "crash abort gv14");
    RUN("crash test command: works with LOAD+ up", , m.gv_n == 1 && !m.gv_empty, "bq id", "@full", "crash abort gv14");
    RUN("bench: 1 k from B+ to LOAD+ (0.15 V under B+), after OTP", m.otp = true; bq_reset(); m.backfeed = 12650, m.gv_n == 2 && !m.gv_empty, "bq id", "reg2 off", "out gv14", "@6000", "reg2 on", "out gv14", "@6000");
    RUN("BQ asleep: readings up to 5 s old", , !m.gv_n, "bq id", "bq ram", "@full", "@6000", "@sleep", "@empty", "out gv14", "@6000");
    RUN("good 1 k lead, PACK pin reads 0.95 V high (each reading +-0.5 V)", m.backfeed = 12650; m.load_err = 950, m.gv_n == 1, "bq id", "out gv14", "@6000");
    RUN("load_off: used at once, `adc` still shows the raw reading", m.backfeed = 12650; m.load_err = 400, g_off == 400 && HAS("LOAD+ must match the meter") && HAS("PACK pin raw 13050 mV, load_off 0 mV (not measured)") && HAS("LOAD+ 12650 mV") && HAS("PACK pin raw 13050 mV, load_off 400 mV\n"), "bq id", "@1000", "adc", "cal load_off=400", "@1000", "adc");
    RUN("load_off out of range: refused, nothing changed", , !g_off && HAS("REFUSED: cal: "), "cal load_off=501");
    RUN("cal can't be stored: refused, nothing changed", g_nvs_full = true, !g_off && HAS("REFUSED: cal: NVS write failed"), "cal load_off=400");
    RUN("the BQ does not enter CONFIG_UPDATE after a good simulator check: refused", g_cfg_dead = 3, !m.cfg && HAS("REFUSED: SET_CFGUPDATE failed"), "bq id", "bq ram");
    RUN("load_off stored before: used from the start", g_nvs_off = -270, g_off == -270, "in");
    RUN("load_off cleared", , !g_off, "cal load_off=300", "cal load_off=clear");
    RUN("no meter check asked for after a clear or another value", , !HAS("must match the meter"), "cal load_off=clear", "cal ntc_off=clear");
    RUN("step 14 and the interlock: B+ is the sum of the cells, stack reading 0.5 V high", m.backfeed = 11900; m.stack_err = 500, m.gv_n == 1, "bq id", "out gv14", "@6000");
    RUN("outside source 1.2 V above B+", m.backfeed = 14000, !m.gv_n, "bq id", "out gv14", "@6000");
    /* B: COV at 3643 mV (after OTP or the RAM trial) trips on the check itself */
#define OTP_ON m.otp = true; bq_reset()
    /* blank, after `bq ram`, after OTP; 12.8 and 13.3 V; balancing stopped by the COV alert or only by the fault: always proven, no COV, threshold back */
    for (int i = 0; i < 12; i++) { const int kind = i % 3, orig = kind ? 3643 : 4351; char nm[80]; snprintf(nm, sizeof nm, "good simulator: %s, %s V, balancing stops at the %s", kind == 0 ? "blank" : kind == 1 ? "RAM trial" : "OTP", i / 3 % 2 ? "13.3" : "12.8", i / 6 ? "alert" : "fault");
        RUN(nm, m.vcell = i / 3 % 2 ? 3325 : 3200; m.alert_stops = i / 6; m.otp = kind == 2; bq_reset(), m.gv_n == 1 && !m.alarm && !m.ss[0] && m.thr == orig && HAS("simulator, latched"), "bq id", kind == 1 ? "bq ram" : "in", "bq id", GV14); }
    /* the raised COV threshold (90) must not stay behind unnoticed: out90 and otp90 are checked in every scenario */
#define ALL_CMDS "out rly", "@6000", "pre", "led on", "test", "inv 2", "bq reg2wrong", "reg2 on", "bq ram", "otp check", "otp write 9236", "bq st"
    RUN("restore has no effect: all refused, said", m.back_dead = true, !m.any_n && m.thr == 4554 && !m.otp && HAS("CUT SHORT") && !HAS("simulator, latched"), "bq id", "out gv14", "@full", ALL_CMDS, "bq id", ALL_CMDS);
    RUN("the same after OTP", OTP_ON; m.back_dead = true, !m.any_n && m.thr == 4554 && HAS("CUT SHORT"), GV14, ALL_CMDS, "bq id", ALL_CMDS);
    RUN("then a BQ reset: works again", m.back_dead = true, m.any_n == 1 && m.thr == 4351, "bq id", "out rly", "@off", "@1000", "@fixback", "@200", "bq id", "out rly", "@200");
    RUN("the same after OTP, no `bq id`", OTP_ON; m.back_dead = true, m.any_n == 1 && m.thr == 3643, "out rly", "@off", "@1000", "@fixback", "@200", "out rly", "@200");
    RUN("restore can't be read back: refused until a reset, `bq id` alone does not lift it", m.back_mute = true, !m.any_n && HAS("CUT SHORT"), "bq id", "out rly", "bq id", ALL_CMDS);
    RUN("BQ loses its supply with 90 set, comes back blank", m.off_at_bal = true, m.any_n == 1 && m.thr == 4351 && HAS("CUT SHORT"), "bq id", "out rly", "@200", "@back", "@200", "out rly", "bq id", "out rly", "@200");
    RUN("the same, OTP written", OTP_ON; m.off_at_bal = true, m.any_n == 1 && m.thr == 3643 && HAS("CUT SHORT"), "out rly", "@200", "@back", "@200", "out rly", "@200");
    RUN("the same, back with real cells", OTP_ON; m.off_at_bal = true, !m.any_n, "out rly", "@200", "@real", "@200", "out rly", "@200", "bq id", ALL_CMDS);
    RUN("ESP32 was reset with 90 set, BQ was not: refused, nothing written", m.thr = 4554, !m.any_n && m.thr == 4554 && !m.otp && HAS("COV threshold 90"), "bq id", ALL_CMDS);
    RUN("the same after OTP, no `bq id`", OTP_ON; m.thr = 4554, !m.any_n && m.thr == 4554 && HAS("COV threshold is 90"), ALL_CMDS);
    RUN("raising has no effect: no proof, nothing latched", m.raise_dead = true, !m.any_n && !m.bal_n && m.thr == 4351 && !HAS("CUT SHORT"), "bq id", "out rly", "@200");
    RUN("BQ not in FULLACCESS: `bq id` first, nothing written; then it works", OTP_ON; m.sec = 2, HAS("REFUSED: ") && HAS("run `bq id` first") && m.any_n == 1, "out rly", "@200", "bq id", "out rly", "@200");
    RUN("right after a check: OTP gets the table value", m.vcell = 2850, HAS("*** OTP_WRITE") && m.thr == 3643, "bq id", "bq ram", "bq st", "otp check", "otp write 9236", "@200");
    /* step 11: REG2 stays as the user asked, whether or not leaving CONFIG_UPDATE loads REG12 again */
    for (int k = 0; k < 2; k++) {
        RUN("reg2 off, then out rly and out gv14", OTP_ON; m.backfeed = 12650; m.reg2_keep = k, m.any_n == 2 && m.gv_n == 1 && !m.reg2, "reg2 off", "out rly", "@6000", "out gv14", "@6000");
        RUN("reg2 off, then a new simulator check in the out path", OTP_ON; m.backfeed = 12650; m.reg2_keep = k, m.any_n == 2 && !m.reg2, "reg2 off", "bq id", "out rly", "@6000", "bq id", "out gv14", "@6000");
        RUN("reg2 off, bq ram, bq cfgupdate, out rly", m.reg2_keep = k, m.any_n == 1 && !m.reg2, "bq id", "reg2 off", "bq ram", "bq cfgupdate", "out rly", "@200");
        RUN("reg2 off, on, out rly: REG2 on", OTP_ON; m.reg2_keep = k, m.any_n == 1 && m.reg2, "reg2 off", "reg2 on", "bq id", "out rly", "@200");
        RUN("a BQ reset ends `reg2 off`", OTP_ON; m.reg2_keep = k, m.any_n == 1 && m.reg2 && !HAS("REG2 off again"), "reg2 off", "@reset", "@300", "out rly", "@200");
        RUN("bq cfgupdate: REG2 as the BQ leaves it, no 0x0098, proof and SLEEP_DISABLE stand", m.reg2_keep = k; m.cfg_sleep = true, m.reg2 == !k && m.any_n == 0 && !m.sleep_en && m.thr == 4351 && !HAS("REG2 off again") && HAS("measure REG2 at U802.5 now"), "bq id", "reg2 off", "bq cfgupdate", "@7000");
        RUN("and the proof still counts", m.reg2_keep = k; m.cfg_sleep = true, m.gv_n == 1 && m.bal_n == 1, "bq id", "reg2 on", "bq cfgupdate", "@7000", GV14);
    }
    RUN("bq reg2wrong after `reg2 on`: the wrong value decides, no 0x0098 after it", , m.reg2_n == 2, "bq id", "reg2 on", "bq reg2wrong", "@200");
    /* F1: something happens at the moment an output goes on, so the first look at it already drops it: the pin must go low, no second output beside it, no `inv` that stops its backstop */
    static const char *const ON[] = {"out gv14", "out rly", "led on", "pre", "pre static"}; static const char *const AT[] = {"", "@aton1", "@aton2", "@aton3", "@aton4"};
    for (int e = 1; e <= 4; e++) for (int i = 0; i < 5; i++) { char nm[80]; snprintf(nm, sizeof nm, "%s, event %d as it goes on: off at once, said", ON[i], e);
        RUN(nm, OTP_ON, m.max_on < 200 && strstr(LOGB, "OFF: ") != NULL && !HAS("(cap)"), "bq id", i < 3 ? "@full" : "@empty", AT[e], ON[i], "@7000");
        RUN(nm, OTP_ON, m.max_on < 1200, "bq id", i < 3 ? "@full" : "@empty", AT[e], ON[i], "@400", "@full", "out rly", "@1000", "stop", "bq id", "inv 2", "@7000"); }
    RUN("ALERT as the relay goes on, then inv: no output without its backstop", OTP_ON, m.inv_n == 4, "bq id", "out rly", "@6000", "@aton1", "out rly", "@400", "inv 2", "@9000");
    RUN("no second output beside one that ALERT dropped", OTP_ON, m.any_n == 3 && m.max_on < 5060, "bq id", "out rly", "@6000", "@aton1", "out rly", "@400", "led on", "@1000", "stop");
    RUN("stop: no false reason after it", OTP_ON, HAS("OFF: CHG_RLY_EN (stop), on for 1") && !HAS("OFF: CHG_RLY_EN (cap") && !HAS("ALERT is low"), "bq id", "out rly", "@1000", "stop", "@1000");
    RUN("cap: said", OTP_ON, HAS("ON: CHG_RLY_EN (cap 5000 ms)\n") && HAS("OFF: CHG_RLY_EN (cap), on for 50"), "bq id", "out rly", "@6000");
    RUN("ALERT: named", OTP_ON, HAS("OFF: CHG_RLY_EN (ALERT is low), on for "), "bq id", "@aton1", "out rly", "@6000");
    /* F2: a BQ stuck in CONFIG_UPDATE has no protection and frozen readings */
    static const char *const EX[] = {"@exitdead", "@exitlies"};
    for (int e = 0; e < 2; e++) {
        for (int i = 0; i < 5; i++) RUN("BQ stuck in CONFIG_UPDATE after `bq ram`: refused", , !m.any_n, "bq id", "reg2 on", EX[e], "bq ram", i < 3 ? "@full" : "@empty", ON[i], "@6000");
        RUN("the same, inv and test", , !m.any_n, "bq id", "reg2 on", EX[e], "bq ram", "inv 2", "test", "bq reg2wrong", "@1000");
        RUN("the simulator check itself can't leave CONFIG_UPDATE", m.exit_dead = 1 + e, !m.any_n && !HAS("simulator, latched"), "bq id", GV14, "out rly", "@200");
        RUN("reg2wrong can't leave CONFIG_UPDATE: no boot test", , !m.any_n, "bq id", "reg2 on", EX[e], "bq reg2wrong", "@200");
    }
    RUN("BQ falls into CONFIG_UPDATE while an output is on: dropped", OTP_ON, m.any_n == 1 && m.max_on < 1300, "bq id", "out rly", "@1000", "@stuck", "@7000");
    /* F3: inv looks at the cells, ALERT and the console between its pulses */
    RUN("inv: all pulses", OTP_ON, m.inv_n == 12 && HAS("10 pulses, 0 mismatches PASS"), "bq id", "inv 10", "@3000");
    RUN("inv 1000: stop", OTP_ON, m.inv_n > 5 && m.inv_n < 60 && HAS("STOPPED after") && HAS(" mismatches (") && !HAS("mismatches PASS"), "bq id", "inv 1000", "@2000", "stop", "@200");
    RUN("inv 1000: another command meanwhile is refused, inv goes on", OTP_ON, m.inv_n > 40 && m.inv_n < 90 && m.any_n == m.inv_n && HAS("`stop` first"), "bq id", "inv 1000", "@1000", "out rly", "@3000", "stop", "@200");
    RUN("inv 1000: real cells", OTP_ON; m.t_swap = T + 12000000, m.real && m.inv_n > 5 && m.inv_n < 150 && HAS("STOPPED after") && HAS(" mismatches (") && !HAS("mismatches PASS"), "bq id", "inv 1000", "@80000");
    RUN("inv 1000: ALERT", OTP_ON; m.t_alert = T + 12000000, m.inv_n > 5 && m.inv_n < 150 && HAS("ALERT is low") && !HAS("mismatches PASS"), "bq id", "inv 1000", "@80000");
    RUN("inv: ends with the inverter off", OTP_ON, m.inv_off, "bq id", "inv 1000", "@1000", "stop", "@200");
    /* removals that nothing noticed */
    RUN("otp write: a row reads back wrong: nothing is written", m.vcell = 2850, HAS("rows did not read back") && !HAS("*** OTP_WRITE"), "bq id", "bq ram", "@rowbad", "otp write 9236", "@200");
    RUN("precharge: the pump is re-armed, LOAD+ gets up", OTP_ON, HAS("LOAD+ below B+ at 500 ms mV") && HAS("] PASS") && !HAS("] FAIL") && m.bus > 11800, "bq id", "@empty", "pre", "@700");
    RUN("two precharges: each judged on its own", OTP_ON, HAS("] FAIL"), "bq id", "@empty", "pre", "@12000", "@empty", "@pumpdead", "pre", "@700");
    RUN("REG2 can't be switched off again: output refused", OTP_ON, !m.any_n && HAS("REG2 could not be set"), "reg2 off", "@reg2dead", "out rly", "@200");
    RUN("bq cfgupdate with an output on: refused", OTP_ON, HAS("an output is on") && !HAS("U802.5"), "out rly", "bq cfgupdate", "@200");
    RUN("bq cfgupdate while the BQ is swapped: proof gone", OTP_ON, !m.gv_real, GV14, "@swapcfg", "bq cfgupdate", GV14);
    RUN("swap just before bq cfgupdate enters CONFIG_UPDATE: its exit would hide the POR", OTP_ON, m.real && !m.gv_real, GV14, "@swapprecfg", "bq cfgupdate", GV14);
    RUN("bq cfgupdate, SLEEP can't be disabled: proof gone", m.sleep_stuck = false, m.any_n == 0 && HAS("still allows SLEEP"), "bq id", "reg2 on", "@sleepstuck", "bq cfgupdate", "out rly", "@200");
    RUN("COV and CUV during the check: ALERT stays, refused", OTP_ON; m.cuv_in_bal = 1, !m.any_n && (m.alarm & 0x4000) && HAS("ALERT is low"), GV14, "out rly", "@6000");
    RUN("COV and a Safety Status B bit: ALERT stays, refused", OTP_ON; m.cuv_in_bal = 2, !m.any_n && (m.alarm & 0x8000), GV14, "out rly", "@6000");
    RUN("CUV alone, before OTP: ALERT stays, refused", m.cuv_in_bal = 1, !m.any_n && m.alarm, "bq id", GV14);
    RUN("13.6 V, cells over the COV recovery level: proven, no COV", OTP_ON; m.vcell = 3400, m.gv_n == 1 && !m.alarm, GV14);
    RUN("Safety Status bit already there, ALERT cleared before: refused", OTP_ON; m.ss[1] = 0x04, !m.any_n, GV14, "out rly", "@6000");
    RUN("before OTP (no COV): a bit that already stood is refused", m.ss[1] = 0x04, !m.any_n && HAS("before it began"), "@full", "out gv14", "@6000", "bq id", GV14, "out rly", "@6000");
    RUN("real cells just under COV: no proof, nothing cleared", OTP_ON; m.real_cov = true, !m.any_n, "@swap", GV14);
    /* F: no time-limit backstop, no output */
    static const char *const OUT[] = {"out gv14", "out rly", "pre", "pre static", "led on", "inv 2", "test", "bq reg2wrong", "crash abort rly"};
    for (size_t i = 0; i < sizeof OUT / sizeof *OUT; i++) { RUN(OUT[i], m.timer_dead = true, !m.any_n && HAS("backstop"), "bq id", !strncmp(OUT[i], "pre", 3) ? "@empty" : "@full", OUT[i], "@6000"); }
    static const char *const OUT2[] = {"out gv14", "out rly", "pre", "pre static", "led on", "crash abort rly"};
    for (size_t i = 0; i < sizeof OUT2 / sizeof *OUT2; i++) { RUN(OUT2[i], m.start_dead = true, !m.any_n && HAS("backstop"), "bq id", !strncmp(OUT2[i], "pre", 3) ? "@empty" : "@full", OUT2[i], "@6000"); }
    RUN("the backstop does not fire into the self-test", , m.any_n == 1 && !wd_in_boot, "bq id", "test", "@6000");
    RUN("nor one left over from an output that was stopped", , m.any_n == 2 && !wd_in_boot, "bq id", "out rly", "stop", "test", "@6000");
    RUN("nor in the REG2 test", , m.any_n == 1 && !wd_in_boot, "bq id", "bq reg2wrong", "@6000");
    /* `shut`: RST_SHUT for 1.2 s, then does the BQ answer (bench check 28) */
    RUN("shut: BQ off", , m.shut == 1 && HAS("BQ silent") && HAS("SNS_GV14 1"), "bq id", "shut", "@2000");
    RUN("shut: TS2 held low, BQ still answers; proof gone", m.ts2_low = true, m.shut == 1 && HAS("BQ answers") && !m.any_n && HAS("REFUSED: run `bq id` first"), "bq id", "bq ram", "shut", "@2000", "bq ram");
    /* refusals (pcb 2044): talk() looks at every scenario above too */
    { static const char *const O[] = {"out gv14", "out rly", "pre", "pre static", "led on", "crash abort rly"}, *const N[] = {"GV14_EN", "CHG_RLY_EN", "Q901", "Q901", "LED_EN", "CHG_RLY_EN"};
      for (int i = 0; i < 6; i++) { char w[64]; snprintf(w, sizeof w, "ON: %s", N[i]);
        RUN(O[i], OTP_ON, m.any_n == 1 && HAS(w) && !HAS("REFUSED"), "bq id", i == 2 || i == 3 ? "@empty" : "@full", O[i], "@11000");
        RUN("pin stays low: REFUSED, not ON, and off again", OTP_ON; m.pin_dead = true, m.any_n == 1 && !HAS("ON: ") && HAS("REFUSED: ") && HAS("pin did not go high") && !m.rly && !m.gv && !m.pre && !m.lit && m.max_on < 60, "bq id", i == 2 || i == 3 ? "@empty" : "@full", O[i], "@300"); } }
    RUN("led off: said with its time", OTP_ON, HAS("OFF: LED_EN (stop), on for 2"), "led on", "@200", "led off");
    RUN("stop with nothing on: no OFF", OTP_ON, HAS("all outputs low") && !HAS("OFF: "), "stop");
    RUN("a mistyped output command", OTP_ON, HAS("REFUSED: unknown command `out gv41`"), "out gv41");
    RUN("after a FAIL in step 14", OTP_ON; m.pump_dead = true, HAS("REFUSED: halted after a FAIL in step 14"), "bq id", "@empty", "pre", "@700", "out rly", "crash abort rly", "otp check");
    { FILE *f = fopen("../esp/main/bringup.c", "r"); static char x[1 << 16]; const size_t n = f ? fread(x, 1, sizeof x - 1, f) : 0; if (f) fclose(f); int h = 0; checks++;   /* the source too: "REFUSED" stands in one place, the helper, and no text says "refused" for itself */
      for (const char *p = x; (p = strstr(p, "\"REFUSED")); p++) h++;
      for (const char *p = x; (p = strstr(p, "printf(")); p++) { const char *e = strstr(p, ");"); for (const char *q = p; e && q < e; q++) if (!strncmp(q, "refused", 7) && q[7] != '(') h += 100; }
      if (!n || h != 1) { fails++; fprintf(stdout, "FAIL refusals written by hand in bringup.c: %d\n", h); } }
    /* shunt rate */
#define TOT(g, b, m) "good " #g ", bad CRC " #b ", missing replies " #m ", sum "
    RUN("shunt rate: a clean minute", , HAS("reads 6000 of 6000 planned: " TOT(6000, 0, 0) "6000") && HAS("repeated in 0 reads, longest standstill 0 ms, jumps of more than one 0") && HAS("raw current: -206 to -200 mA") && HAS("mean 10000 us, longest 10000 us") && HAS("shunt rate: PASS") && !m.any_n, "shunt rate 1", "@70000");
    RUN("one bad CRC", sh_bad = 500, HAS(TOT(5999, 1, 0) "6000") && HAS("jumps of more than one 1\n") && HAS("shunt rate: FAIL"), "shunt rate 1", "@70000");
    RUN("one missing reply", sh_miss = 500, HAS(TOT(5999, 0, 1) "6000") && HAS("shunt rate: FAIL"), "shunt rate 1", "@70000");
    RUN("frozen counter", sh_frozen = 500, HAS("repeated in 40 reads, longest standstill 400 ms"), "shunt rate 1", "@70000");
    RUN("one late read: two slots skipped, the rate does not drift", sh_late = 500, HAS("reads 5998 of 6000 planned") && HAS("longest 30000 us") && HAS("shunt rate: PASS"), "shunt rate 1", "@70000");
    RUN("two minutes: a line after the first, not waiting for the console", , HAS("  1 min: good 6000, bad CRC 0, missing 0\n") && !HAS("  2 min") && !wr_late && HAS("shunt rate: PASS"), "shunt rate 2", "@130000");
    RUN("10 minutes unless told", , HAS("  9 min: ") && HAS("reads 60000 of 60000 planned"), "shunt rate", "@610000");
    RUN("any key stops it: totals, no verdict; the next command is read whole", , HAS("good ") && HAS("shunt rate: STOPPED, no verdict") && !HAS("PASS") && HAS("SNS_GV14") && !HAS("REFUSED"), "shunt rate 1", "@5000", "x", "@300", "in");
    RUN("a terminal that ends a line with two characters: the second is no key", , HAS("shunt rate: PASS"), "shunt rate 1\r", "@70000");
    RUN("shunt rate with an output on", OTP_ON, HAS("REFUSED: an output is on") && !HAS("reads "), "out rly", "shunt rate 1", "@6000");
    RUN("shunt rate 61", , HAS("REFUSED: shunt rate: 1 to 60 minutes") && !HAS("reads "), "shunt rate 61");
    RUN("shut refused while an output is on", , !m.shut, "bq id", "out rly", "shut", "@6000");
    fprintf(stdout, "bringup glue: %d checks, %d failures\n", checks, fails); return fails != 0;
}
