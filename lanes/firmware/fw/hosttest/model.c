/* See model.h and README.md. Order: time and tasks, reset, pins, RMT, timers, buses (BQ, shunt), ADC, flash, web, pack physics, tests' helpers.
   Facts and their sources are at the constants; "guess" marks what no document says. NOT EVIDENCE ABOUT THE BOARD. */
#define _GNU_SOURCE
#define HT_MODEL_C
#include "ht_idf.h"
#undef time
#undef settimeofday
#include "model.h"
#include "../esp/main/pins.h"
#define OTP OTP_N
#include "../esp/main/otp_table.h"
#undef OTP
#undef OTP_TABLE_H
#define OTP OTP_W
#include "../esp/main/otp_table_hwd.h"
#undef OTP
#include <dlfcn.h>
#include <link.h>
#include <math.h>
#include <signal.h>
#include <stdarg.h>
#include <sys/time.h>
#include <ucontext.h>
int64_t T; hw_t hw; line_t sig[S_N]; bool ht_verbose; http_t web; int nvs_commits, flash_ops; int64_t loop_gap_max;
const char *const SIG_NAME[S_N] = {"GV14_EN", "CHG_RLY", "PRE_EN1", "RST_SHUT", "INV_SET", "INV_RESET", "LED_EN", "coil", "contactor", "relay coil", "charger relay", "precharge current", "DDSG", "DCHG", "ALERT", "pump", "balancing"};
static ht_cfg_t *cfg; static void *so;

/* ---- breaches ---- */
static char s_breach[400]; static char s_allow[8][40]; static int n_allow;
void allow(const char *w) { snprintf(s_allow[n_allow++ % 8], 40, "%s", w); }
const char *breach(void) { return s_breach; }
static void bad(const char *f, ...) {
    char b[300]; va_list a; va_start(a, f); vsnprintf(b, sizeof b, f, a); va_end(a);
    for (int i = 0; i < n_allow && i < 8; i++) if (!strncmp(b, s_allow[i], strlen(s_allow[i]))) return;
    if (!s_breach[0]) snprintf(s_breach, sizeof s_breach, "%s (at %.3f s)", b, T / 1e6);
}
/* ---- console ---- */
static char lg[1 << 18]; static size_t lk, lm;
int __wrap_printf(const char *f, ...) __attribute__((format(printf, 1, 2)));
int __wrap_printf(const char *f, ...) {
    char b[8192]; va_list a; va_start(a, f); int n = vsnprintf(b, sizeof b, f, a); va_end(a);
    if (ht_verbose) fprintf(stderr, "%10.3f | %s%s", T / 1e6, b, strchr(b, '\n') ? "" : "\n");
    size_t m = strlen(b); if (lk + m + 1 > sizeof lg) lk = lm = 0;
    memcpy(lg + lk, b, m + 1); lk += m; return n;
}
bool said(const char *s) { return strstr(lg, s); } bool said_since(const char *s) { return strstr(lg + lm, s); } void log_mark(void) { lm = lk; } const char *log_text(void) { return lg + lm; }

/* ---- tasks: coroutines. The highest runnable priority runs; a task gives way in vTaskDelay, a mutex, or when time it uses up wakes a higher one ---- */
struct ht_mutex { int owner; };
typedef struct { ucontext_t c; char *stack; TaskFunction_t f; void *arg; int prio, st; int64_t wake; struct ht_mutex *mx; bool wdt; int64_t fed; } task_t;
enum { TS_NONE, TS_READY, TS_DELAY, TS_MUTEX };
#define NT 6
#define STACK (512 * 1024)
#define TICK (1000000 / CONFIG_FREERTOS_HZ)
static task_t tk[NT]; static int cur = -1; static ucontext_t sched; static int64_t stop_at; static int reset_req = -1; static int crit, in_isr; static struct ht_mutex mxs[16]; static int n_mx;
static void step(int64_t dt); static void main_task(void *a);
static bool can_run(int i) { return tk[i].st == TS_READY || (tk[i].st == TS_DELAY && tk[i].wake <= T) || (tk[i].st == TS_MUTEX && (tk[i].mx->owner < 0 || tk[i].wake <= T)); }
static int best(void) { int b = -1; for (int i = 0; i < NT; i++) if (tk[i].st && can_run(i) && (b < 0 || tk[i].prio > tk[b].prio)) b = i; return b; }
static void yield(void) { swapcontext(&tk[cur].c, &sched); }
static void trampoline(int i) { tk[i].f(tk[i].arg); tk[i].st = TS_NONE; tk[i].wdt = false; for (;;) yield(); }
static int spawn(TaskFunction_t f, void *arg, int prio) {
    for (int i = 0; i < NT; i++) if (tk[i].st == TS_NONE && i != cur) {
        if (!tk[i].stack) tk[i].stack = malloc(STACK);
        getcontext(&tk[i].c); tk[i].c.uc_stack.ss_sp = tk[i].stack; tk[i].c.uc_stack.ss_size = STACK; tk[i].c.uc_link = NULL; makecontext(&tk[i].c, (void (*)(void))trampoline, 1, i);
        tk[i].f = f; tk[i].arg = arg; tk[i].prio = prio; tk[i].st = TS_READY; tk[i].wdt = false; return i; }
    fprintf(stderr, "too many tasks\n"); exit(3);
}
static void busy(int64_t us) {                              /* the running task (or the IDF under it) uses up CPU time */
    if (in_isr) return;
    if (cur < 0) { while (us > 0) { int64_t d = us > 50 ? 50 : us; step(d); us -= d; } return; }
    while (us > 0) {
        if (T >= stop_at) { yield(); continue; }
        const int64_t d = us < stop_at - T ? us : stop_at - T; const int64_t t0 = T; step(d); us -= T - t0;
        if (reset_req >= 0 || !hw.esp_on) for (;;) yield();
        if (!crit) { int b = best(); if (b >= 0 && b != cur && tk[b].prio > tk[cur].prio) { tk[cur].st = TS_READY; yield(); } }
    }
}
void vTaskDelay(TickType_t t) {
    if (crit) bad("vTaskDelay inside a critical section");
    if (cur < 0) return;
    if (!t) { busy(1); return; }
    tk[cur].st = TS_DELAY; tk[cur].wake = (T / TICK + t) * TICK; if (hw.task_block && tk[cur].f == main_task) tk[cur].wake = INT64_MAX;
    yield(); tk[cur].st = TS_READY;
}
TickType_t xTaskGetTickCount(void) { return (TickType_t)(T / TICK); }
void vTaskPrioritySet(TaskHandle_t t, UBaseType_t p) { (void)t; tk[cur].prio = (int)p; } TaskHandle_t xTaskGetCurrentTaskHandle(void) { return cur < 0 ? NULL : &tk[cur]; }
BaseType_t xTaskCreatePinnedToCore(TaskFunction_t f, const char *n, uint32_t s, void *a, UBaseType_t p, TaskHandle_t *h, BaseType_t c) { (void)n; (void)s; (void)c; int i = spawn(f, a, (int)p); if (h) *h = &tk[i]; return pdPASS; }
SemaphoreHandle_t xSemaphoreCreateMutex(void) { mxs[n_mx].owner = -1; return &mxs[n_mx++ % 16]; }
BaseType_t xSemaphoreTake(SemaphoreHandle_t m, TickType_t t) {
    busy(1);
    if (m->owner == cur) { bad("a mutex taken twice by one task"); reset_req = ESP_RST_PANIC; }
    if (m->owner >= 0) { if (!t) return pdFALSE; tk[cur].st = TS_MUTEX; tk[cur].mx = m; tk[cur].wake = t == portMAX_DELAY ? INT64_MAX : (T / TICK + t) * TICK; yield(); tk[cur].st = TS_READY; if (m->owner >= 0) return pdFALSE; }
    m->owner = cur; return pdTRUE;
}
BaseType_t xSemaphoreGive(SemaphoreHandle_t m) { if (m->owner != cur) bad("a mutex given back by another task"); m->owner = -1; busy(1); return pdTRUE; }
static int64_t crit_t;
void ht_critical(int in) { if (in && !crit) crit_t = T; crit = in; }
/* ---- start and reset ---- */
#define PANIC_US 60000                                      /* guess: the panic handler prints for some tens of ms */
#define PRINT_US 50000                                      /* guess: the watchdog's own print, on a USB console nobody reads */
#define START_US 300000                                     /* guess: ROM, bootloader, IDF start */
#define EARLY_US 60000                                      /* guess: from the reset to the ESP_SYSTEM_INIT functions */
static struct { char *p, *copy; size_t n; } seg[4]; static int n_seg; static int64_t t_main = -1, t_early = -1; static int next_reason; static esp_reset_reason_t why;
static int64_t rtc_base; static int64_t boot_t; static int64_t clock_off; static bool clock_set; static int64_t t_esp_off = -1;
void *model_sym(const char *n) { return dlsym(so, n); }
static void *entry(const char *n) { char w[80]; snprintf(w, sizeof w, " %s ", n); if (strstr(cfg->wraps, w)) { snprintf(w, sizeof w, "__wrap_%s", n); return dlsym(so, w); } return dlsym(RTLD_DEFAULT, n); }   /* what the ESP linker makes of --wrap */
static void stuck(int s);
bool model_load(const char *p) {
    so = dlopen(p, RTLD_NOW | RTLD_LOCAL); if (!so) { fprintf(stderr, "%s\n", dlerror()); return false; }
    cfg = dlsym(so, "ht_cfg"); struct link_map *lmap; dlinfo(so, RTLD_DI_LINKMAP, &lmap);
    const ElfW(Ehdr) *eh = (void *)lmap->l_addr; const ElfW(Phdr) *ph = (void *)(lmap->l_addr + eh->e_phoff); uintptr_t ro0 = 0, ro1 = 0;
    for (int i = 0; i < eh->e_phnum; i++) if (ph[i].p_type == PT_GNU_RELRO) { ro0 = ph[i].p_vaddr; ro1 = (ro0 + ph[i].p_memsz + 4095) & ~4095ul; }
    for (int i = 0; i < eh->e_phnum; i++) if (ph[i].p_type == PT_LOAD && (ph[i].p_flags & PF_W)) {
        uintptr_t a = ph[i].p_vaddr, b = a + ph[i].p_memsz; if (a >= (ro0 & ~4095ul) && a < ro1) a = ro1;
        if (b > a) { seg[n_seg].p = (char *)lmap->l_addr + a; seg[n_seg].n = b - a; seg[n_seg].copy = malloc(b - a); memcpy(seg[n_seg].copy, seg[n_seg].p, b - a); n_seg++; } }
    signal(SIGVTALRM, stuck); const struct itimerval it = {{0, 100000}, {0, 100000}}; setitimer(ITIMER_VIRTUAL, &it, NULL); return n_seg > 0;
}
const char *model_variant(void) { return cfg->variant; }
static void ram_fresh(bool power_lost) {
    size_t n = (size_t)(cfg->noinit1 - cfg->noinit0); char *keep = malloc(n); memcpy(keep, cfg->noinit0, n);
    if (power_lost) for (size_t i = 0; i < n; i++) keep[i] = (char)(i * 37 + 11 + (size_t)(T >> 3));
    for (int i = 0; i < n_seg; i++) memcpy(seg[i].p, seg[i].copy, seg[i].n);
    memcpy(cfg->noinit0, keep, n); free(keep);
}
static void periph_reset(void); static void pins_release(void); static void outputs_changed(void);
static void begin_start(int reason, bool power) {
    for (int i = 0; i < NT; i++) { tk[i].st = TS_NONE; tk[i].wdt = false; }
    for (int i = 0; i < 16; i++) mxs[i].owner = -1;
    n_mx = 0; crit = in_isr = 0; cur = -1; reset_req = -1; periph_reset(); if (power) { pins_release(); rtc_base = T; clock_set = false; }
    ram_fresh(power); next_reason = reason; t_early = T + EARLY_US; t_main = T + START_US; t_main += (10 * MS + hw.tick_phase_us - t_main % (10 * MS)) % (10 * MS); hw.boots++; hw.reset_reason = reason; outputs_changed();
}
void esp_power_on(void) { hw.esp_on = true; begin_start(ESP_RST_POWERON, true); }
void esp_reset_now(int reason, bool lose_pins) { if (lose_pins) pins_release(); begin_start(reason, false); }
static void esp_power_off(void) { hw.esp_on = false; for (int i = 0; i < NT; i++) tk[i].st = TS_NONE; periph_reset(); pins_release(); t_main = t_early = -1; outputs_changed(); }
/* the IDF's own ends (IDF 5.5): a panic prints and then restarts; esp_restart runs its shutdown handlers first. Neither touches the GPIOs (esp_restart_noos resets the CPUs and some peripherals) */
static int s_panic_reason;
static void die(int reason) { reset_req = reason; if (cur >= 0) for (;;) yield(); }
static void panic_tail(void) { hw.panics++; int64_t e = T + PANIC_US; in_isr++; while (T < e) step(50); in_isr--; die(s_panic_reason); }
void panicHandler(void *f); void xt_unhandled_exception(void *f); void esp_task_wdt_impl_timeout_triggered(void *c);
void panicHandler(void *f) { (void)f; panic_tail(); } void xt_unhandled_exception(void *f) { (void)f; panic_tail(); }
void esp_task_wdt_impl_timeout_triggered(void *c) { (void)c; __wrap_printf("task_wdt: Task watchdog got triggered.\n"); int64_t e = T + PRINT_US; in_isr++; while (T < e) step(50); in_isr--; }
void esp_restart(void) { hw.restarts++; int64_t e = T + 5000; in_isr++; while (T < e) step(50); in_isr--; die(ESP_RST_SW); for (;;) { } }
void ht_abort(const char *w) { __wrap_printf("panic: %s\n", w); s_panic_reason = ESP_RST_PANIC; crit = 1; ((void (*)(void *))entry("xt_unhandled_exception"))(NULL); for (;;) { } }
static int64_t idle_t;                                      /* the idle task last ran: IDF subscribes it (CONFIG_ESP_TASK_WDT_CHECK_IDLE_TASK_CPU0, default y) */
static void wdt_check(void) {
    if (cur < 0 || !hw.esp_on) idle_t = T;
    if (!cfg->wdt_en || reset_req >= 0 || in_isr) return;
    if (cfg->wdt_idle && T - idle_t > cfg->wdt_ms * MS) { idle_t = T; tk[cur].wdt = true; tk[cur].fed = T - cfg->wdt_ms * MS - 1; }
    for (int i = 0; i < NT; i++) if (tk[i].st && tk[i].wdt && T - tk[i].fed > cfg->wdt_ms * MS) {
        tk[i].fed = T; hw.wdt_resets++; ((void (*)(void *))entry("esp_task_wdt_impl_timeout_triggered"))(NULL);
        if (cfg->wdt_panic) { s_panic_reason = ESP_RST_TASK_WDT; ((void (*)(void *))entry("xt_unhandled_exception"))(NULL); }
        return; }
}
static void int_wdt(void) {                                  /* CONFIG_ESP_INT_WDT_TIMEOUT_MS 300; second stage 600 ms later is a reset by hardware, which releases the pins */
    if (!crit || in_isr || reset_req >= 0 || cur < 0) return;
    if (crit == 1 && T - crit_t > 300 * MS) { s_panic_reason = ESP_RST_INT_WDT; ((void (*)(void *))entry("panicHandler"))(NULL); }
    if (crit == 2 && T - crit_t > 900 * MS) { pins_release(); outputs_changed(); die(ESP_RST_INT_WDT); }
}
/* a task that loops without a call (a crash test): the PC's own timer notices, and time goes on inside its signal handler */
static volatile unsigned calls; static void stuck(int s) { (void)s; static unsigned was; if (cur >= 0 && calls == was) for (;;) busy(100); was = calls; }
static task_t *tsk(TaskHandle_t t) { return t ? t : &tk[cur]; }
esp_err_t esp_task_wdt_add(TaskHandle_t t) { tsk(t)->wdt = true; tsk(t)->fed = T; return ESP_OK; } esp_err_t esp_task_wdt_delete(TaskHandle_t t) { tsk(t)->wdt = false; return ESP_OK; }
esp_err_t esp_task_wdt_reset(void) { if (!tk[cur].wdt) return ESP_ERR_NOT_FOUND; if (T - tk[cur].fed > loop_gap_max) loop_gap_max = T - tk[cur].fed; tk[cur].fed = T; return ESP_OK; }
const char *esp_err_to_name(esp_err_t e) { static char b[16]; snprintf(b, sizeof b, "0x%x", (unsigned)e); return b; }
esp_reset_reason_t esp_reset_reason(void) { return why; }
static void main_task(void *a) { (void)a; ((void (*)(void))dlsym(so, "app_main"))(); }
void run_us(int64_t us) {
    stop_at = T + us;
    while (T < stop_at) {
        if (reset_req >= 0) { const int r = reset_req; begin_start(r, false); }
        if (t_early >= 0 && T >= t_early) { t_early = -1; void (*f)(void) = dlsym(so, "ht_init_safe_off_start"); if (f) f(); outputs_changed(); }
        if (t_main >= 0 && T >= t_main) { t_main = -1; why = next_reason; boot_t = T; spawn(main_task, NULL, 1); }
        const int b = hw.esp_on ? best() : -1;
        if (b >= 0) { cur = b; tk[b].st = tk[b].st == TS_MUTEX || tk[b].st == TS_DELAY ? tk[b].st : TS_READY; swapcontext(&sched, &tk[b].c); cur = -1; continue; }
        int64_t n = stop_at; if (t_early > T && t_early < n) n = t_early;
        if (t_main > T && t_main < n) n = t_main;
        for (int i = 0; i < NT; i++) if (tk[i].st == TS_DELAY || tk[i].st == TS_MUTEX) if (tk[i].wake > T && tk[i].wake < n) n = tk[i].wake;
        while (T < n && reset_req < 0 && best() < 0) step(n - T);
    }
}
void run_ms(int64_t ms) { run_us(ms * MS); } void run_s(double s) { run_us((int64_t)(s * 1e6)); }
int64_t esp_timer_get_time(void) { if (!in_isr) busy(1); return T - boot_t + START_US / 2; } uint64_t esp_rtc_get_time_us(void) { return (uint64_t)(T - rtc_base + 1000); }
void esp_rom_delay_us(uint32_t us) { busy(us); } uint32_t esp_random(void) { static uint32_t x = 2463534242u; x ^= x << 13; x ^= x >> 17; x ^= x << 5; return x; }
time_t ht_time(time_t *t) { (void)t; return clock_set ? (time_t)(clock_off + T / 1000000) : 0; } int ht_settimeofday(const struct timeval *tv, const void *z) { (void)z; clock_set = true; clock_off = tv->tv_sec - T / 1000000; return 0; }

/* ---- pins: latch, output driver, matrix (plain GPIO or an RMT channel), pull-up ---- */
static struct { bool lat, oe, pu, pd; struct ht_rmt *rmt; int intr; gpio_isr_t isr; void *arg; } g[49]; static bool isr_svc; static bool isr_wait;
struct ht_rmt { bool used, en, orphan; int pin; int64_t t0, tend; bool eot, idle; uint32_t hz; int nq; struct { int64_t dur; bool toggles, first, eot; uint32_t p0, p1; } q[16], now; bool run; };
static struct ht_rmt ch[8];
static bool rmt_level(const struct ht_rmt *r) {
    if (!r->run) return r->idle;
    if (!r->now.toggles) return r->now.first;
    const int64_t per = (int64_t)(r->now.p0 + r->now.p1) * 1000000000 / r->hz, x = (T - r->t0) * 1000 % per; return (x < (int64_t)r->now.p0 * 1000000000 / r->hz) == r->now.first;
}
static bool out_level(int p) { return g[p].oe ? g[p].rmt ? rmt_level(g[p].rmt) : g[p].lat : g[p].pu && p != P_GV14_EN ? true : g[p].pu; }   /* released: the board's 100 k pull-downs, or the chip's own pull-up against them */
static bool x2_low(void); static bool ry_low(void); static bool alert_low(void); static bool inv_pin(void); static bool drives(int fault, bool cmd) { return fault > 0 ? true : fault < 0 ? false : cmd; }
int pin(int p) {
    switch (p) {                                            /* inputs: open-drain lines need the chip's pull-up; without it they float, read as 0 */
    case P_SNS_GV14: return x2_low() ? g[p].pu : 0;         /* Q803: X2 high pulls the pin low */
    case P_SNS_RLY: return ry_low() ? g[p].pu : 0;
    case P_ALERT: return alert_low() ? 0 : g[p].pu;
    case P_LED_FLT: return hw.led_short && out_level(P_LED_EN) ? 0 : g[p].pu;
    case P_INV_STATE: return inv_pin() ? g[p].pu : 0;
    case P_BUTTON: return !hw.button; case P_SH_OC: return hw.sh_oc;
    default: return p >= 0 && p < 49 ? out_level(p) : 0; }
}
static void sig_set(sig_id s, bool on) {
    if (sig[s].on == on) return;
    sig[s].on = on; if (on) { sig[s].t_on = T; sig[s].n_on++; } else { sig[s].t_off = T; if (T - sig[s].t_on > sig[s].max_on) sig[s].max_on = T - sig[s].t_on; }
    if (ht_verbose && s != S_BALANCE) fprintf(stderr, "%10.3f . %s %s\n", T / 1e6, SIG_NAME[s], on ? "on" : "off");
}
bool pullups(bool take) { static const uint8_t P[] = {P_SNS_GV14, P_SNS_RLY, P_ALERT, P_INV_STATE}; bool all = true; for (int i = 0; i < 4; i++) { all = all && g[P[i]].pu; if (take) g[P[i]].pu = false; } return all; }
void sig_reset(void) { for (int i = 0; i < S_N; i++) { sig[i].n_on = 0; sig[i].max_on = 0; } }
static bool pumping(void) { const struct ht_rmt *r = g[P_PRE_PUMP].oe ? g[P_PRE_PUMP].rmt : NULL; return r && r->run && r->now.toggles; }
static bool ddsg(void), dchg(void), reg2_up(void);
static void outputs_changed(void) {
    static const uint8_t P[] = {P_GV14_EN, P_CHG_RLY, P_PRE_EN1, P_RST_SHUT, P_INV_SET, P_INV_RESET, P_LED_EN}; for (int i = 0; i < 7; i++) sig_set((sig_id)i, out_level(P[i]));
    sig_set(S_DDSG, ddsg()); sig_set(S_DCHG, dchg()); sig_set(S_ALERT, alert_low()); sig_set(S_PUMP, pumping());
    const bool r2 = reg2_up() || hw.reg2_to_5v;             /* REG2 feeds both lower buffers; a REG2-to-5V bridge keeps them alive */
    const bool c = hw.stack > 8000 && !hw.coil_open && drives(hw.q801, sig[S_GV14_EN].on) && drives(hw.q802, r2 && (ddsg() || (hw.reg2_to_5v && hw.bq.gpo_d && hw.bq.dm[0x302] == 0x29)));
    sig_set(S_COIL, c); sig_set(S_RLY_COIL, !hw.rly_coil_open && drives(hw.qr1, sig[S_CHG_RLY].on) && drives(hw.qr2, r2 && dchg()));
    if (sig[S_INV_SET].on && sig[S_INV_RESET].on) bad("both K1101 coils driven at once");
}
static bool x2_low(void) { return hw.coil_open || hw.stack < 1000 || sig[S_COIL].on; } static bool ry_low(void) { return hw.rly_coil_open || sig[S_RLY_COIL].on; }
static bool inv_pin(void) { return hw.inv_on; }              /* K1101 pole B: on = open = high */
static void fire_alert(void) { if (g[P_ALERT].isr && isr_svc && g[P_ALERT].intr == GPIO_INTR_NEGEDGE && hw.esp_on) { if (crit || in_isr > 0) { isr_wait = true; return; } in_isr++; g[P_ALERT].isr(g[P_ALERT].arg); in_isr--; } }   /* not in IRAM: waits for the end of a flash write too (flash_busy runs with in_isr set) */
static void pins_release(void) { for (int i = 0; i < 49; i++) { g[i].lat = g[i].oe = g[i].pu = g[i].pd = false; g[i].rmt = NULL; g[i].intr = 0; } for (int i = 0; i < 8; i++) ch[i].used = ch[i].run = false; }
esp_err_t gpio_config(const gpio_config_t *c) {
    for (int p = 0; p < 49; p++) if (c->pin_bit_mask >> p & 1) { g[p].oe = c->mode & GPIO_MODE_OUTPUT; g[p].pu = c->pull_up_en; g[p].pd = c->pull_down_en; g[p].intr = c->intr_type; if (g[p].oe) g[p].rmt = NULL; }
    outputs_changed(); return ESP_OK;
}
esp_err_t gpio_set_level(gpio_num_t p, uint32_t v) { if (p == P_SH_NSS && !v && !hw.t_trig) hw.t_trig = T; g[p].lat = v; outputs_changed(); return ESP_OK; } int gpio_get_level(gpio_num_t p) { return pin(p); }
esp_err_t gpio_set_direction(gpio_num_t p, gpio_mode_t m) { g[p].oe = m & GPIO_MODE_OUTPUT; outputs_changed(); return ESP_OK; } esp_err_t gpio_reset_pin(gpio_num_t p) { g[p].oe = false; g[p].rmt = NULL; g[p].pu = true; g[p].lat = false; outputs_changed(); return ESP_OK; }
esp_err_t gpio_set_intr_type(gpio_num_t p, gpio_int_type_t t) { g[p].intr = t; return ESP_OK; } esp_err_t gpio_install_isr_service(int f) { (void)f; isr_svc = true; return ESP_OK; } esp_err_t gpio_isr_handler_add(gpio_num_t p, gpio_isr_t f, void *a) { if (!isr_svc) return ESP_ERR_INVALID_STATE; g[p].isr = f; g[p].arg = a; return ESP_OK; }
esp_err_t gpio_pullup_en(gpio_num_t p) { g[p].pu = true; return ESP_OK; } esp_err_t gpio_set_pull_mode(gpio_num_t p, int m) { g[p].pu = m == 0 || m == 2; return ESP_OK; } esp_err_t gpio_intr_enable(gpio_num_t p) { (void)p; return ESP_OK; } esp_err_t gpio_intr_disable(gpio_num_t p) { g[p].intr = 0; return ESP_OK; }
void ht_reg_write(uint32_t a, uint32_t v) {
    if (a >= GPIO_FUNC0_OUT_SEL_CFG_REG) { if (v == SIG_GPIO_OUT_IDX) g[(a - GPIO_FUNC0_OUT_SEL_CFG_REG) / 4].rmt = NULL; }
    else for (int i = 0; i < 32; i++) if (v >> i & 1) { int p = i + (a == GPIO_OUT1_W1TC_REG || a == GPIO_ENABLE1_W1TC_REG ? 32 : 0); if (p > 48) continue; if (a == GPIO_OUT_W1TC_REG || a == GPIO_OUT1_W1TC_REG) g[p].lat = false; else g[p].oe = false; }
    outputs_changed();
}
/* ---- RMT (rmt_tx.c, IDF 5.5): one transmission at a time, the rest queued; disable ends the running one, enable starts the next queued one; delete releases the pin ---- */
esp_err_t rmt_new_tx_channel(const rmt_tx_channel_config_t *c, rmt_channel_handle_t *o) {
    int n = 0; for (int i = 0; i < 8; i++) n += ch[i].used && !ch[i].orphan;
    if (n >= 4) return ESP_ERR_NOT_FOUND;                   /* the S3 has 4 transmitters */
    for (int i = 0; i < 8; i++) if (!ch[i].used) { memset(&ch[i], 0, sizeof ch[i]); ch[i].used = true; ch[i].pin = c->gpio_num; ch[i].hz = c->resolution_hz; g[c->gpio_num].rmt = &ch[i]; g[c->gpio_num].oe = true; *o = &ch[i]; outputs_changed(); busy(100); return ESP_OK; }
    return ESP_ERR_NOT_FOUND;
}
static void rmt_next(struct ht_rmt *r) { if (!r->run && r->en && r->nq) { r->now.dur = r->q[0].dur; r->now = r->q[0]; memmove(r->q, r->q + 1, sizeof r->q[0] * (size_t)--r->nq); r->run = true; r->t0 = T; r->tend = T + r->now.dur; } outputs_changed(); }
esp_err_t rmt_enable(rmt_channel_handle_t r) { if (!r || r->en) return ESP_ERR_INVALID_STATE; r->en = true; rmt_next(r); return ESP_OK; } esp_err_t rmt_disable(rmt_channel_handle_t r) { if (!r || !r->en) return ESP_ERR_INVALID_STATE; r->en = false; if (r->run) { r->run = false; r->idle = false; } outputs_changed(); return ESP_OK; }
esp_err_t rmt_del_channel(rmt_channel_handle_t r) { if (r->en) return ESP_ERR_INVALID_STATE; r->used = false; if (g[r->pin].rmt == r) { g[r->pin].rmt = NULL; g[r->pin].oe = false; } outputs_changed(); return ESP_OK; }
struct ht_enc { bool bytes; }; static struct ht_enc E_COPY = {false}, E_BYTES = {true};
esp_err_t rmt_new_copy_encoder(const rmt_copy_encoder_config_t *c, rmt_encoder_handle_t *o) { (void)c; *o = &E_COPY; return ESP_OK; } esp_err_t rmt_new_bytes_encoder(const rmt_bytes_encoder_config_t *c, rmt_encoder_handle_t *o) { (void)c; *o = &E_BYTES; return ESP_OK; } esp_err_t rmt_del_encoder(rmt_encoder_handle_t e) { (void)e; return ESP_OK; }
esp_err_t rmt_transmit(rmt_channel_handle_t r, rmt_encoder_handle_t e, const void *p, size_t n, const rmt_transmit_config_t *t) {
    if (!r || !r->used || !r->en) return ESP_ERR_INVALID_STATE;
    if (hw.rmt_no_static && t->flags.eot_level) return ESP_ERR_INVALID_ARG;
    if (r->nq >= 15) return ESP_ERR_INVALID_ARG;             /* more than 1023 loops are fine: the driver sends them in batches (rmt_tx.c) */
    int k = r->nq++; r->q[k].eot = t->flags.eot_level;
    if (e->bytes) { r->q[k].dur = (int64_t)n * 8 * 12 / 10; r->q[k].toggles = true; r->q[k].first = true; r->q[k].p0 = 6; r->q[k].p1 = 6; }
    else { int64_t d = 0; const rmt_symbol_word_t *s = p; for (size_t i = 0; i < n / sizeof *s; i++) d += s[i].duration0 + s[i].duration1; r->q[k].dur = d * 1000000 / r->hz * (t->loop_count > 0 ? t->loop_count : 1); r->q[k].toggles = s->level0 != s->level1; r->q[k].first = s->level0; r->q[k].p0 = s->duration0; r->q[k].p1 = s->duration1; }
    rmt_next(r); if (!in_isr) busy(5); return ESP_OK;
}
esp_err_t rmt_tx_wait_all_done(rmt_channel_handle_t r, int ms) { int64_t e = T + ms * MS; while (r->run || r->nq) { if (T >= e) return ESP_ERR_TIMEOUT; busy(5); } return ESP_OK; }
static void rmt_step(void) { for (int i = 0; i < 8; i++) while (ch[i].used && ch[i].run && T >= ch[i].tend) { ch[i].run = false; ch[i].idle = ch[i].now.eot; const int64_t at = ch[i].tend; rmt_next(&ch[i]); if (ch[i].run) { ch[i].t0 = at; ch[i].tend = at + ch[i].now.dur; } else if (ch[i].orphan) ch[i].used = false; } }
static int64_t rmt_edge(int64_t d) { for (int i = 0; i < 8; i++) if (ch[i].used && ch[i].run) { int64_t x = ch[i].tend - T; if (x > 0 && x < d) d = x; if ((ch[i].pin == P_GV14_EN || ch[i].pin == P_CHG_RLY) && d > 5) d = 5; } return d; }
/* ---- esp_timer: callbacks at a higher priority than every task here ---- */
struct ht_timer { bool used, on; int64_t due, every; esp_timer_create_args_t a; }; static struct ht_timer tmr[8];
esp_err_t esp_timer_create(const esp_timer_create_args_t *a, esp_timer_handle_t *h) { for (int i = 0; i < 8; i++) if (!tmr[i].used) { tmr[i].used = true; tmr[i].on = false; tmr[i].a = *a; *h = &tmr[i]; return ESP_OK; } return ESP_ERR_NO_MEM; }
esp_err_t esp_timer_start_once(esp_timer_handle_t h, uint64_t us) { if (h->on) return ESP_ERR_INVALID_STATE; h->on = true; h->every = 0; h->due = T + (int64_t)us; return ESP_OK; } esp_err_t esp_timer_start_periodic(esp_timer_handle_t h, uint64_t us) { const esp_err_t e = esp_timer_start_once(h, us); if (e == ESP_OK) h->every = (int64_t)us; return e; } esp_err_t esp_timer_delete(esp_timer_handle_t h) { if (h->on) return ESP_ERR_INVALID_STATE; h->used = false; return ESP_OK; } esp_err_t esp_timer_stop(esp_timer_handle_t h) { if (!h || !h->on) return ESP_ERR_INVALID_STATE; h->on = false; return ESP_OK; } bool esp_timer_is_active(esp_timer_handle_t h) { return h && h->on; }
static void timers(void) { if (in_isr || crit) return; for (int i = 0; i < 8; i++) if (tmr[i].used && tmr[i].on && T >= tmr[i].due) { tmr[i].on = tmr[i].every > 0; tmr[i].due += tmr[i].every; in_isr++; tmr[i].a.callback(tmr[i].a.arg); in_isr--; } }

/* ---- BQ76952 (TRM SLUUBY2B): registers, subcommands, CONFIG_UPDATE, protections, alarm latch ---- */
#define B hw.bq
static uint8_t crc8(const uint8_t *p, size_t n) { uint8_t c = 0; while (n--) { c ^= *p++; for (int i = 0; i < 8; i++) c = (uint8_t)(c & 0x80 ? c << 1 ^ 7 : c << 1); } return c; }
static uint8_t rg[256], buf[36], s3e[2], resp[3]; static uint16_t sub_cur; static int64_t sub_ready, t_scan, t_scan3, t_shut_hi, t_por; static int64_t acc[6], rec[6], low_us; static uint16_t alarm_raw; static bool a_was;
static void put16(int a, int v) { rg[a] = (uint8_t)v; rg[a + 1] = (uint8_t)(v >> 8); }
static uint16_t dm16(int a) { return (uint16_t)(B.dm[a] | B.dm[a + 1] << 8); }
static bool powered(void) { return B.on && !B.shut; }
#define REG2_DROP (10 * MS)                                 /* the 2.2 uF on REG2 empty into the BQ's 2.5 k (TRM 6.3.2): time constant 5.5 ms, two of them; guess */
static int64_t t_reg2_off = -REG2_DROP; static bool reg2_was; static bool reg2_up(void) { if (reg2_was && !B.reg2) t_reg2_off = T; reg2_was = B.reg2; return B.reg2 || T - t_reg2_off < REG2_DROP; }
static int64_t reg2_due, cfg_due; static bool reg2_new, cfg_new; static void cfg_reg2_step(void);     /* TRM table 9-2: SET_CFGUPDATE 2 ms, EXIT_CFGUPDATE 1 ms, REG12_CONTROL 450 us */
static int64_t gpo_due[2]; static bool gpo_new[2]; static void gpo_cmd(int i, bool v) { gpo_new[i] = v; gpo_due[i] = T + 500; }     /* the pin follows 500 us after the command (TRM table 9-2) */
static void gpo_step(void) { for (int i = 0; i < 2; i++) if (gpo_due[i] && T >= gpo_due[i]) { gpo_due[i] = 0; if (i) B.gpo_c = gpo_new[i]; else B.gpo_d = gpo_new[i]; } }
static bool ddsg(void) { if (!powered() || !reg2_up()) return false; if (B.dm[0x302] == 0x29) return B.gpo_d; if (B.dm[0x302] != 0xAA || B.cfg || T < t_por || !(B.dm[0x343] & 0x10)) return false; return !((B.ss[0] & B.dm[0x269]) || (B.ss[1] & B.dm[0x26A]) || (B.ss[2] & B.dm[0x26B])); }   /* CONFIG_UPDATE turns the FET outputs off ⚠️ */
static bool dchg(void) { if (!powered() || !reg2_up()) return false; if (B.dm[0x301] == 0x29) return B.gpo_c; if (B.dm[0x301] != 0xAA || B.cfg || T < t_por || !(B.dm[0x343] & 0x10)) return false; return !((B.ss[0] & B.dm[0x265]) || (B.ss[1] & B.dm[0x266]) || (B.ss[2] & B.dm[0x267])); }
static bool alert_low(void) { return hw.alert_stuck || (powered() && B.dm[0x2FC] == 0x82 && !B.cfg && (B.alarm & B.enable)); }
static void bq_defaults(void) { memset(B.dm, 0, sizeof B.dm); B.dm[0x275] = 50; B.dm[0x276] = 74; B.dm[0x278] = 86; B.dm[0x279] = 74; B.dm[0x27B] = 2; B.dm[0x27C] = 2; B.dm[0x261] = 0x88; B.dm[0x265] = 0x98; B.dm[0x269] = 0xE4; B.dm[0x343] = 0x40; B.dm[0x267] = 0x56; B.dm[0x26B] = 0xE2; B.dm[0x2B2] = 60; }
static int64_t hwd_ok;
static void bq_boot(void) {                                 /* full reset: registers from OTP, nothing measured yet */
    if (B.programmed) memcpy(B.dm, B.otp, sizeof B.dm); else bq_defaults();
    reg2_due = cfg_due = 0; B.on = true; B.shut = false; B.cfg = false; B.por = true; B.reg2 = (B.dm[0x236] & 0xF0) == 0xF0; B.gpo_d = B.gpo_c = false; B.alarm = 0; B.enable = 0xF800; B.bal = 0; memset(B.ss, 0, 3); memset(rg, 0, sizeof rg); memset(acc, 0, sizeof acc); memset(rec, 0, sizeof rec);
    alarm_raw = 0; low_us = 0; t_por = T + 250 * MS; t_scan = t_scan3 = T + 63 * MS; B.resets++; B.heard = T; hwd_ok = 0; outputs_changed();   /* guess: FET pins 250 ms after a reset */
}
static void bq_shutdown_now(void) { B.shut = true; B.reg2 = false; B.shutdowns++; if (!hw.usb) t_esp_off = T + 2 * MS; outputs_changed(); }   /* guess: the 3V3 rail falls in 2 ms */
void bq_power_cycle(void) { bq_boot(); }
static int bq_dk(int i) {                                    /* reading in 0.1 K: the BQ's curve is for the bare NTC, 1 k sits in series */
    if (hw.ntc_open[i]) return 1800;
    double r = hw.ntc_short[i] ? 1000 : 10000 * exp(3435 * (1 / (hw.cell_c[i] + 273.15) - 1 / 298.15)) + 1000; return (int)lround(10 / (log(r / 10000) / 3435 + 1 / 298.15));
}
static double cellv(int i) { if (!hw.simulator || !B.bal) return hw.v[i]; const bool on = i < 3 ? B.bal >> i & 1 : B.bal >> 15; return T < B.bal_from ? hw.v[i] : on ? hw.v[i] * 0.1 : hw.v[i] * 1.3; }
static void scan(void) { static const uint8_t C[4] = {0x14, 0x16, 0x18, 0x32}; for (int i = 0; i < 4; i++) put16(C[i], hw.cell_blank == i + 1 ? 0 : (int)lround(!i && hw.cell_lie ? hw.cell_lie : cellv(i))); }
static void scan3(void) { put16(0x34, (int)lround((hw.stack + hw.stack_err) / 10)); put16(0x36, (int)lround((hw.bus + hw.pack_err) / 10)); put16(0x70, bq_dk(0)); put16(0x74, bq_dk(1)); put16(0x6C, bq_dk(2)); }
static void prot(int k, int r, uint8_t bit, bool over, bool clear, int64_t delay, int64_t dt) {
    if (!(B.dm[0x261 + r] & bit)) return;
    acc[k] = over ? acc[k] + dt : 0; if (over && acc[k] == dt) B.alarm |= 0x1000;    /* safety alert: at the first crossing */
    if (acc[k] >= delay) B.ss[r] |= bit;
    rec[k] = clear ? rec[k] + dt : 0; if (rec[k] >= 3 * SEC) B.ss[r] &= (uint8_t)~bit;                       /* Recovery Time 3 s */
}
/* Host watchdog (TRM 5.2.16): no valid frame for the set time: HWDF. "Recovers when valid communications are received", no time given: 1.25 s here ⚠️ (pcb's guess, gv14-driver.md 7a). Runs in CONFIG_UPDATE too: the hard case, the TRM doesn't say */
static void hwd_step(void) {
    if (hw.esp_on && T - B.heard > B.gap_max) B.gap_max = T - B.heard;
    if (!(B.dm[0x263] & 2)) return;
    if (T - B.heard > dm16(0x2B2) * SEC) { if (!(B.ss[2] & 2)) { B.ss[2] |= 2; B.hwd_trips++; } hwd_ok = 0; } else if (B.ss[2] & 2) { if (!hwd_ok) hwd_ok = T; if (T - hwd_ok >= 1250 * MS) B.ss[2] &= (uint8_t)~2; }
}
static void bq_step(int64_t dt) {
    if (!powered()) return;
    cfg_reg2_step(); hwd_step();
    if (sig[S_RST_SHUT].on) { if (!t_shut_hi) t_shut_hi = T; else if (T - t_shut_hi >= SEC) { bq_shutdown_now(); t_shut_hi = 0; return; } } else if (t_shut_hi) { t_shut_hi = 0; bq_boot(); }   /* high 1 s: SHUTDOWN; a shorter pulse is a reset */
    if (B.cfg) { outputs_changed(); return; }
    bool m = false; if (T >= t_scan) { t_scan += 63 * MS; scan(); m = true; } if (T >= t_scan3) { t_scan3 += 189 * MS; scan3(); }
    if (B.bal && T > B.bal_until) B.bal = 0;
    sig_set(S_BALANCE, B.bal && T >= B.bal_from); (void)m;
    if (rg[0x33] || rg[0x32]) {
        int lo = 99999, hi = 0; static const uint8_t C[4] = {0x14, 0x16, 0x18, 0x32}; for (int i = 0; i < 4; i++) { int v = rg[C[i]] | rg[C[i] + 1] << 8; if (v < lo) lo = v; if (v > hi) hi = v; }
        const double u = 50.6; const double cuv = B.dm[0x275] * u, cov = B.dm[0x278] * u;
        prot(0, 0, 0x04, lo < cuv, lo >= cuv + B.dm[0x27B] * u, (int64_t)(dm16(0x276) * 3300), dt); prot(1, 0, 0x08, hi > cov, hi <= cov - (B.dm[0x27C] ? B.dm[0x27C] : 6) * u, (int64_t)((dm16(0x279) ? dm16(0x279) : 74) * 3300), dt);
        double tl = 999, th = -999; for (int i = 0; i < 3; i++) { double c = hw.ntc_open[i] ? -50 : hw.ntc_short[i] ? 90 : hw.cell_c[i]; if (c < tl) tl = c; if (c > th) th = c; }
        if (rg[0x70] || rg[0x71]) { prot(2, 1, 0x10, th > 53, th < 50, 2 * SEC, dt); prot(3, 1, 0x20, th > 60, th < 55, 2 * SEC, dt); prot(4, 1, 0x01, tl < 1, tl > 6, 2 * SEC, dt); prot(5, 1, 0x02, tl < -20, tl > -15, 2 * SEC, dt); }   /* bq76952.md 7.3, true temperatures */
        low_us = lo < 2600 && B.programmed ? low_us + dt : 0; if (low_us >= 5 * SEC) { bq_shutdown_now(); return; }
    }
    uint8_t s[3]; for (int i = 0; i < 3; i++) s[i] = B.ss[i] | hw.force_ss[i];
    static uint8_t shown[3]; if (memcmp(s, B.ss, 3)) memcpy(B.ss, s, 3);
    for (int i = 0; i < 3; i++) if (shown[i] && !hw.force_ss[i]) B.ss[i] &= (uint8_t)~shown[i];   /* a forced bit goes when the test takes it back */
    memcpy(shown, hw.force_ss, 3);
    const uint16_t raw = (uint16_t)((B.ss[0] ? 0x4000 : 0) | (B.ss[1] || B.ss[2] ? 0x8000 : 0)); B.alarm |= raw & (uint16_t)~alarm_raw; alarm_raw = raw;   /* latched on the rising edge of the group: a second bit in a standing group makes no edge (TRM 6.6) */
    if (B.ss[0] & 0x04 || B.ss[1] || B.ss[2]) B.bal = 0;     /* a protection fault other than COV ends balancing (p. 87) */
    outputs_changed();
}
static uint8_t reg12_in;                                     /* does leaving CONFIG_UPDATE undo a REG12_CONTROL? The TRM (6.6, 7.6) doesn't say; hw.reg12_reload = it does */
static void cfg_reg2_step(void) {
    if (cfg_due && T >= cfg_due) { cfg_due = 0;
        if (cfg_new) { if (!B.cfg) reg12_in = B.dm[0x236]; B.cfg = true; B.bal = 0; }
        else if (B.cfg) { B.cfg = false; B.por = false; B.enable = 0xF800; if (hw.reg12_reload || B.dm[0x236] != reg12_in) B.reg2 = (B.dm[0x236] & 0xF0) == 0xF0; t_scan = t_scan3 = T + 63 * MS; } }     /* the registers keep the values from before until the next scan */
    if (reg2_due && T >= reg2_due) { reg2_due = 0; B.reg2 = reg2_new || hw.reg2_ignored; }
}
static void bq_sub(uint16_t s) {
    if (hw.gpo_fail && !B.reg2 && s >> 8 == 0x28) return;
    sub_cur = s; sub_ready = T + (s == 0x00A1 ? 100 * MS : hw.bq_sub_us ? hw.bq_sub_us : s == 0x0083 ? 560 : 400); memset(buf, 0, sizeof buf);
    switch (s) {
    case 0x0001: buf[0] = 0x95; buf[1] = 0x76; break;
    case 0x0090: cfg_new = true; cfg_due = T + 2 * MS; B.cfg_n++; if (sig[S_COIL].on && sig[S_CONTACT].on) bad("CONFIG_UPDATE with the contactor closed: the BQ's protections stop"); break;
    case 0x0092: cfg_new = false; cfg_due = T + 1 * MS; break;
    case 0x2808: gpo_cmd(0, false); break; case 0x2818: gpo_cmd(0, true); break; case 0x2807: gpo_cmd(1, false); break; case 0x2817: gpo_cmd(1, true); break;
    case 0x0083: buf[0] = (uint8_t)B.bal; buf[1] = (uint8_t)(B.bal >> 8); break;
    case 0x0414: if (B.sec == 3) B.sec = 30; break; case 0x3672: if (B.sec == 30) B.sec = 2; break; case 0xFFFF: if (B.sec == 2) B.sec = 1; break;
    case 0x00A0: buf[0] = !B.no_otp && B.cfg && B.sec == 1 && hw.stack >= 10000 && hw.stack <= 12000 ? 0x80 : 0x04; break;
    case 0x00A1: if (!B.no_otp && B.cfg && B.sec == 1 && hw.stack >= 10000 && hw.stack <= 12000) { buf[0] = 0x80; if (!B.programmed) { B.programmed = true; memcpy(B.otp, B.dm, sizeof B.otp); } B.otp_writes++; if (!hw.simulator) bad("OTP written with real cells fitted"); } else { buf[0] = 0; B.otp_writes++; bad("OTP_WRITE sent although the BQ would refuse it"); } break;
    default: if (s >= 0x9000 && s < 0x9400) { buf[0] = B.dm[s - 0x9000]; if (s < 0x93FF) buf[1] = B.dm[s - 0x9000 + 1]; } }
    outputs_changed();
}
static void bq_data(int len) {                               /* 0x61 written: checksum and length finish a write */
    const int n = len - 4; if (n < 1 || n > 32) return;
    uint8_t c = (uint8_t)(s3e[0] + s3e[1]); for (int i = 0; i < n; i++) c = (uint8_t)(c + buf[i]); if ((uint8_t)~c != rg[0x60]) return;
    if (sub_cur >= 0x9000 && sub_cur < 0x9400) { if (B.cfg && B.sec == 1) for (int i = 0; i < n; i++) B.dm[sub_cur - 0x9000 + i] = buf[i]; else bad("data memory written outside CONFIG_UPDATE"); }
    if (sub_cur == 0x0098) { if (B.reg2 && (buf[0] ^ 0xF0) & 0xE0) bad("REG12_CONTROL 0x%02X changes the REG2 voltage bits while REG2 is on (TRM table 13-2)", buf[0]); reg2_new = (buf[0] & 0xF0) == 0xF0; reg2_due = T + 450; }
    if (sub_cur == 0x0083) { const uint16_t v = (uint16_t)(buf[0] | buf[1] << 8); if (v && !B.bal) B.bal_from = T + 400 * MS; if (B.cfg) return; B.bal = v; B.bal_until = T + 20 * SEC; if (!v) sig_set(S_BALANCE, false); }
    outputs_changed();
}
static uint8_t bq_read(uint8_t a) {
    if (a == 0x3E || a == 0x3F) return T < sub_ready ? 0xFF : hw.dm_stale ? 0x55 : s3e[a - 0x3E];
    if (a >= 0x40 && a < 0x60) return buf[a - 0x40];
    if (a == 0x03 || a == 0x05 || a == 0x07) return B.ss[(a - 3) / 2];
    if (a == 0x12) return (uint8_t)((B.cfg ? 1 : 0) | (B.por ? 8 : 0));
    if (a == 0x13) return (uint8_t)(B.sec == 30 ? 3 : B.sec);
    if (a == 0x62) return (uint8_t)B.alarm;
    if (a == 0x63) return (uint8_t)(B.alarm >> 8);
    if (a == 0x66) return (uint8_t)B.enable;
    if (a == 0x67) return (uint8_t)(B.enable >> 8);
    if (a == 0x7F) return (uint8_t)((dchg() ? 1 : 0) | (ddsg() ? 4 : 0));
    return rg[a];
}
static void bq_write(uint8_t a, uint8_t v) {
    if (a == 0x3E) s3e[0] = v; else if (a == 0x3F) { s3e[1] = v; bq_sub((uint16_t)(s3e[0] | v << 8)); } else if (a >= 0x40 && a < 0x60) buf[a - 0x40] = v;
    else if (a == 0x60) rg[0x60] = v; else if (a == 0x61) bq_data(v);
    else if (a == 0x62) B.alarm &= (uint16_t)~v; else if (a == 0x63) B.alarm &= (uint16_t)~(v << 8); else if (a == 0x66) B.enable = (uint16_t)((B.enable & 0xFF00) | v); else if (a == 0x67) B.enable = (uint16_t)((B.enable & 0xFF) | v << 8);
    outputs_changed();
}
struct ht_spi { int host; }; static struct ht_spi sd[4]; static int n_sd; static int frames;
static void bq_frame(const uint8_t tx[3], uint8_t rx[3]) {   /* the answer to a frame leaves in the next one */
    if (hw.bq_echo) { memcpy(rx, tx, 3); return; }
    if (hw.bq_silent || !powered()) { memset(rx, hw.bq_silent && B.on ? 0xFF : 0, 3); return; }
    if (B.dm[0x23C] != 0x60) memset(rx, 0, 3); else memcpy(rx, resp, 3);                                          /* MISO needs SPI Configuration 0x60 */
    frames++; if (hw.bq_drop_every && frames % hw.bq_drop_every == 0) return;
    const bool hit = hw.bq_crc_burst > 0 ? hw.bq_crc_burst-- > 0 : hw.bq_crc_every && frames % hw.bq_crc_every == 0;
    static int tries; if (hw.bq_tries && (tries = (tries + 1) % 10) < 8) rx[1] ^= 0x24;
    if (hit) rx[1] ^= 0x24;                                  /* a disturbed bit pair in the data: only the CRC shows it */
    if (crc8(tx, 2) != tx[2]) { resp[0] = resp[1] = 0xFF; resp[2] = 0xAA; return; }
    B.heard = T; const uint8_t a = tx[0] & 0x7F; uint8_t v = tx[1]; if (tx[0] & 0x80) bq_write(a, v); else v = bq_read(a);
    if (hw.gpo_fail && !B.reg2 && a == 0x3F && (tx[0] & 0x80) && tx[1] == 0x28) { resp[0] = resp[1] = resp[2] = 0xFF; return; }
    if (hw.bq_fail_reg == a && a) v ^= 1;
    resp[0] = tx[0]; resp[1] = v; resp[2] = crc8(resp, 2); if (hw.bq_fail_reg == a && a) resp[2] ^= 1;
}
/* ---- Tesla shunt: 8-byte frames, the reply to a command leaves with the next one; the counter moves every 10 ms (guess) ---- */
static uint8_t shr[8] = {0}; static bool sh_awake; static int64_t sh_last;     /* sh_last: end of the start sequence's last frame; the module isn't ready again for 2 ms (guess, the pause after every other start frame) */
static void sh_frame(const uint8_t *tx, uint8_t *rx, size_t n) {
    if (out_level(P_SH_NSS)) { memset(rx, 0xFF, n); return; }                                                      /* not selected */
    if (hw.sh_echo) { memcpy(rx, tx, n); return; } if (hw.sh_dead) { sh_awake = false; memset(rx, 0xFF, n); return; }   /* no supply: it needs the start sequence again */
    if (n == 11) { memset(rx, 0, n); sh_awake = true; return; }
    if (tx[0] != 0x41) sh_last = T; else if (sh_last) { if (sh_last > 0) sh_last = -T; else { const bool soon = T + sh_last < 2 * MS; sh_last = 0; if (soon) { memset(rx, 0, n); return; } } }
    memcpy(rx, shr, 8); if (hw.sh_crc) rx[3] ^= 0x10;
    memset(shr, 0, 8); shr[0] = tx[0]; if (tx[0] == 0x41 && sh_awake) { const int32_t ma = (int32_t)lround(hw.i_pack * 1000 / hw.sh_gain * hw.sh_sign + hw.sh_off_ma); shr[1] = (uint8_t)(T / (10 * MS) & 15); memcpy(shr + 3, &ma, 4); } shr[7] = crc8(shr, 7);
}
esp_err_t spi_bus_initialize(spi_host_device_t h, const spi_bus_config_t *b, int d) { (void)h; (void)b; (void)d; return ESP_OK; }
esp_err_t spi_bus_add_device(spi_host_device_t h, const spi_device_interface_config_t *d, spi_device_handle_t *o) { (void)d; sd[n_sd % 4].host = h; *o = &sd[n_sd++ % 4]; return ESP_OK; }
esp_err_t spi_device_polling_transmit(spi_device_handle_t d, spi_transaction_t *t) {
    while (hw.spi_hang) busy(100);
    const size_t n = t->length / 8; uint8_t rx[16]; const int64_t bit = d->host == SPI2_HOST ? 1 : 2; busy((int64_t)n * 8 * bit + 12);      /* 12 us per call: guess */
    if (d->host == SPI2_HOST) bq_frame(t->tx_buffer, rx); else sh_frame(t->tx_buffer, rx, n);
    if (t->rx_buffer) memcpy(t->rx_buffer, rx, n);
    return ESP_OK;
}
/* ---- ADC1: raw = mV here, clipped at each range's end ---- */
struct ht_adc { int x; }; struct ht_cali { int att; }; static struct ht_adc adc; static struct ht_cali cal[4]; static int att[10];
esp_err_t adc_oneshot_new_unit(const adc_oneshot_unit_init_cfg_t *c, adc_oneshot_unit_handle_t *o) { (void)c; *o = &adc; return ESP_OK; } esp_err_t adc_oneshot_config_channel(adc_oneshot_unit_handle_t u, adc_channel_t c, const adc_oneshot_chan_cfg_t *k) { (void)u; att[c] = k->atten; return ESP_OK; }
static double esp_ntc(int i, double c) { double r = 10000 * exp(3435 * (1 / (c + 273.15) - 1 / 298.15)); return hw.ntc_open[i] ? 3300 : hw.ntc_short[i] ? 0 : 3300 * r / (r + 33000); }
esp_err_t adc_oneshot_read(adc_oneshot_unit_handle_t u, adc_channel_t c, int *raw) {
    (void)u; busy(40); if (c < 10 && hw.adc_fail[c]) return ESP_ERR_TIMEOUT;
    double mv = c == 0 ? 500 : c == 5 ? esp_ntc(3, hw.cell_c[3]) : c == 6 ? esp_ntc(4, hw.cell_c[4]) : c == 7 ? esp_ntc(5, hw.board_c) : c == 8 ? (hw.ac_fixed_mv > 0 ? hw.ac_fixed_mv : hw.ac ? 14200 : hw.relay ? hw.bus : 0) * 15 / 215 : 0;
    static const int FULL[4] = {950, 1250, 1750, 3100}; *raw = mv > FULL[att[c]] ? FULL[att[c]] : (int)lround(mv); return ESP_OK;
}
esp_err_t adc_cali_create_scheme_curve_fitting(const adc_cali_curve_fitting_config_t *c, adc_cali_handle_t *o) { cal[c->atten].att = c->atten; *o = &cal[c->atten]; return ESP_OK; } esp_err_t adc_cali_raw_to_voltage(adc_cali_handle_t h, int raw, int *mv) { (void)h; *mv = raw; return ESP_OK; }
/* ---- flash: both cores stand still while it writes; an ISR outside IRAM waits ---- */
static void flash_busy(int64_t us) { flash_ops++; if (sig[S_COIL].on && sig[S_CONTACT].on) bad("flash written with the contactor closed: both cores stand still"); in_isr++; int64_t e = T + us; while (T < e) step(e - T > 100 ? 100 : e - T); in_isr--; }
static struct { char ns[16], k[16]; uint8_t v[4096]; size_t n; } kv[80]; static int n_kv; static char hn[8][16]; static int n_hn;
bool nvs_put(const char *ns, const char *k, const void *v, size_t n) { int i; for (i = 0; i < n_kv; i++) if (!strcmp(kv[i].ns, ns) && !strcmp(kv[i].k, k)) break; if (i == n_kv) n_kv++; snprintf(kv[i].ns, 16, "%s", ns); snprintf(kv[i].k, 16, "%s", k); memcpy(kv[i].v, v, n); kv[i].n = n; return true; }
void nvs_del(const char *ns, const char *k) { for (int i = 0; i < n_kv; i++) if (!strcmp(kv[i].ns, ns) && !strcmp(kv[i].k, k)) kv[i].k[0] = 0; }
esp_err_t nvs_flash_init(void) { return ESP_OK; } void nvs_close(nvs_handle_t h) { (void)h; }
esp_err_t nvs_open(const char *ns, nvs_open_mode_t m, nvs_handle_t *h) { if (hw.nvs_open_fail) return ESP_FAIL; if (m == NVS_READONLY) { bool f = false; for (int i = 0; i < n_kv; i++) f |= !strcmp(kv[i].ns, ns); if (!f) return ESP_ERR_NVS_NOT_FOUND; } for (int i = 0; i < n_hn; i++) if (!strcmp(hn[i], ns)) { *h = (nvs_handle_t)i; return ESP_OK; } snprintf(hn[n_hn], 16, "%s", ns); *h = (nvs_handle_t)n_hn++; return ESP_OK; }
esp_err_t nvs_get_blob(nvs_handle_t h, const char *k, void *o, size_t *n) { for (int i = 0; i < n_kv; i++) if (!strcmp(kv[i].ns, hn[h]) && !strcmp(kv[i].k, k)) { if (kv[i].n > *n) return ESP_ERR_NVS_INVALID_LENGTH; *n = kv[i].n; memcpy(o, kv[i].v, *n); return ESP_OK; } return ESP_ERR_NVS_NOT_FOUND; }
esp_err_t nvs_set_blob(nvs_handle_t h, const char *k, const void *v, size_t n) { if (hw.nvs_fail || (hw.nvs_fail_lock && !strcmp(hn[h], "lock"))) return ESP_FAIL; nvs_put(hn[h], k, v, n); flash_busy(hw.nvs_erase_us ? hw.nvs_erase_us : 500); return ESP_OK; } esp_err_t nvs_commit(nvs_handle_t h) { (void)h; nvs_commits++; return ESP_OK; }
static uint8_t hist[0x20000]; static const esp_partition_t P_HIST = {1, 0x40, 0x620000, sizeof hist, 4096, "hist", false}, P_OTA[2] = {{0, 0x10, 0x20000, 0x300000, 4096, "ota_0", false}, {0, 0x11, 0x320000, 0x300000, 4096, "ota_1", false}};
const esp_partition_t *esp_partition_find_first(int t, int s, const char *l) { (void)l; return t == 1 && s == 0x40 ? &P_HIST : NULL; } esp_err_t esp_partition_mmap(const esp_partition_t *p, size_t o, size_t n, int m, const void **q, esp_partition_mmap_handle_t *h) { (void)p; (void)n; (void)m; *q = hist + o; *h = 1; return ESP_OK; }
esp_err_t esp_partition_erase_range(const esp_partition_t *p, size_t o, size_t n) { (void)p; flash_busy(hw.nvs_erase_us ? hw.nvs_erase_us : 70 * MS); memset(hist + o, 0xFF, n); return ESP_OK; } esp_err_t esp_partition_write(const esp_partition_t *p, size_t o, const void *s, size_t n) { (void)p; flash_busy(500); for (size_t i = 0; i < n; i++) hist[o + i] &= ((const uint8_t *)s)[i]; return ESP_OK; }
/* ---- OTA: two slots, rollback as the bootloader does it ---- */
static int run_slot; static int ota_st[2] = {ESP_OTA_IMG_VALID, ESP_OTA_IMG_UNDEFINED};
const esp_partition_t *esp_ota_get_running_partition(void) { return &P_OTA[run_slot]; } const esp_partition_t *esp_ota_get_next_update_partition(const esp_partition_t *f) { (void)f; return &P_OTA[!run_slot]; }
esp_err_t esp_ota_get_state_partition(const esp_partition_t *p, esp_ota_img_states_t *s) { *s = hw.ota_pending_boot && cfg->rollback ? ESP_OTA_IMG_PENDING_VERIFY : ota_st[p == &P_OTA[1]]; return ESP_OK; }
esp_err_t esp_ota_begin(const esp_partition_t *p, size_t n, esp_ota_handle_t *h) { (void)p; (void)n; hw.ota.begins++; hw.ota.bytes = 0; *h = 7; return ESP_OK; } esp_err_t esp_ota_write(esp_ota_handle_t h, const void *d, size_t n) { (void)h; (void)d; hw.ota.writes++; hw.ota.bytes += (uint32_t)n; busy(3 * MS); return ESP_OK; }
esp_err_t esp_ota_end(esp_ota_handle_t h) { (void)h; hw.ota.ends++; return hw.img_bad ? ESP_ERR_OTA_VALIDATE_FAILED : ESP_OK; } esp_err_t esp_ota_abort(esp_ota_handle_t h) { (void)h; hw.ota.aborts++; return ESP_OK; }
esp_err_t esp_ota_set_boot_partition(const esp_partition_t *p) { (void)p; hw.ota.set_boot++; return ESP_OK; } esp_err_t esp_ota_mark_app_valid_cancel_rollback(void) { hw.ota.valid++; hw.ota_pending_boot = false; return ESP_OK; }
esp_err_t esp_ota_mark_app_invalid_rollback_and_reboot(void) { hw.ota.rollback++; hw.ota_pending_boot = false; ((void (*)(void))entry("esp_restart"))(); return ESP_FAIL; }
/* ---- Wi-Fi and the HTTP server's one task (priority 5) ---- */
static struct { const char *uri; httpd_method_t m; esp_err_t (*h)(httpd_req_t *); void *ctx; } uris[16]; static int n_uri; static bool srv;
static struct { char m[8], uri[128], token[80]; const char *body; char copy[2048]; size_t len, at; bool has_token; httpd_req_t r; int64_t rcv_to; } rq;
esp_err_t esp_netif_init(void) { return ESP_OK; } esp_err_t esp_event_loop_create_default(void) { return ESP_OK; } void *esp_netif_create_default_wifi_ap(void) { return &srv; } esp_err_t esp_wifi_init(const wifi_init_config_t *c) { (void)c; return ESP_OK; } esp_err_t esp_wifi_set_mode(int m) { (void)m; return ESP_OK; } esp_err_t esp_wifi_set_config(int i, wifi_config_t *c) { (void)i; (void)c; return ESP_OK; }
esp_err_t esp_wifi_start(void) { vTaskDelay(120); return hw.wifi_fails ? ESP_FAIL : ESP_OK; }                       /* PHY calibration: guess, over 1 s as main.c's comment fears; the caller waits, the idle task runs */
esp_err_t httpd_start(httpd_handle_t *h, const httpd_config_t *c) { (void)c; *h = &srv; srv = true; return ESP_OK; } esp_err_t httpd_register_uri_handler(httpd_handle_t h, const httpd_uri_t *u) { (void)h; uris[n_uri].uri = u->uri; uris[n_uri].m = u->method; uris[n_uri].h = u->handler; uris[n_uri++].ctx = u->user_ctx; return ESP_OK; }
int httpd_req_to_sockfd(httpd_req_t *q) { (void)q; return 5; } int ht_setsockopt(int s, int l, int o, const void *v, unsigned n) { (void)s; (void)l; (void)n; if (o == SO_RCVTIMEO) { const struct timeval *tv = v; rq.rcv_to = tv->tv_sec * SEC + tv->tv_usec; } return 0; }
int httpd_req_recv(httpd_req_t *q, char *b, size_t n) {
    (void)q; size_t left = rq.len - rq.at; if (!left) return 0;
    if (hw.http_rate < 0) { vTaskDelay((TickType_t)(rq.rcv_to / TICK)); return HTTPD_SOCK_ERR_TIMEOUT; }              /* the client sends no more */
    if (n > left) n = left;
    if (n > 1460) n = 1460;
    vTaskDelay((TickType_t)((int64_t)n * SEC / hw.http_rate / TICK)); busy(50);
    if (rq.body) memcpy(b, rq.body + rq.at, n); else memset(b, 0xE9, n);
    rq.at += n; return (int)n;
}
esp_err_t httpd_resp_set_type(httpd_req_t *q, const char *t) { (void)q; (void)t; return ESP_OK; } esp_err_t httpd_resp_set_hdr(httpd_req_t *q, const char *k, const char *v) { (void)q; (void)k; (void)v; return ESP_OK; } esp_err_t httpd_resp_set_status(httpd_req_t *q, const char *s) { (void)q; web.status = atoi(s); return ESP_OK; }
static esp_err_t send_n(const char *b, size_t n) { busy(2 * MS * (int64_t)(n + 1023) / 1024); if (hw.http_send_fails) return ESP_FAIL; if (web.n + n < sizeof web.body) { memcpy(web.body + web.n, b, n); web.n += n; web.body[web.n] = 0; } return ESP_OK; }     /* 2 ms of CPU per kB: guess */
esp_err_t httpd_resp_send(httpd_req_t *q, const char *b, ssize_t n) { (void)q; return send_n(b, (size_t)n); } esp_err_t httpd_resp_send_chunk(httpd_req_t *q, const char *b, ssize_t n) { (void)q; return b ? send_n(b, (size_t)n) : ESP_OK; }
size_t httpd_req_get_hdr_value_len(httpd_req_t *q, const char *k) { (void)q; return !strcmp(k, "X-BMS-Token") && rq.has_token ? strlen(rq.token) : 0; } esp_err_t httpd_req_get_hdr_value_str(httpd_req_t *q, const char *k, char *v, size_t n) { (void)q; (void)k; snprintf(v, n, "%s", rq.token); return strlen(rq.token) < n ? ESP_OK : ESP_FAIL; }
esp_err_t httpd_req_get_url_query_str(httpd_req_t *q, char *b, size_t n) { const char *p = strchr(q->uri, '?'); if (!p) return ESP_ERR_NOT_FOUND; snprintf(b, n, "%s", p + 1); return ESP_OK; }
esp_err_t httpd_query_key_value(const char *qs, const char *k, char *v, size_t n) { size_t l = strlen(k); for (const char *p = qs; p; p = strchr(p, '&') ? strchr(p, '&') + 1 : NULL) if (!strncmp(p, k, l) && p[l] == '=') { snprintf(v, n, "%.*s", (int)strcspn(p + l + 1, "&"), p + l + 1); return ESP_OK; } return ESP_ERR_NOT_FOUND; }
static void web_task(void *a) {
    (void)a; const char *q = strchr(rq.uri, '?'); size_t ul = q ? (size_t)(q - rq.uri) : strlen(rq.uri); web.status = 200; const int m = !strcmp(rq.m, "POST") ? HTTP_POST : HTTP_GET;
    for (int i = 0; i < n_uri; i++) if (uris[i].m == (httpd_method_t)m && strlen(uris[i].uri) == ul && !strncmp(uris[i].uri, rq.uri, ul)) {
        memset(&rq.r, 0, sizeof rq.r); snprintf(rq.r.uri, sizeof rq.r.uri, "%s", rq.uri); rq.r.method = m; rq.r.content_len = rq.len; rq.r.user_ctx = uris[i].ctx; web.ended_ok = uris[i].h(&rq.r) == ESP_OK; web.done = true; return; }
    web.status = 404; web.done = true;
}
void http_start(const char *m, const char *u, const char *t, const char *b, size_t len) {
    memset(&web, 0, sizeof web); rq.rcv_to = 5 * SEC; rq.at = 0; snprintf(rq.m, sizeof rq.m, "%s", m); snprintf(rq.uri, sizeof rq.uri, "%s", u); rq.has_token = t != NULL; snprintf(rq.token, sizeof rq.token, "%s", t ? t : "");
    if (b) { snprintf(rq.copy, sizeof rq.copy, "%s", b); rq.body = rq.copy; rq.len = strlen(b); } else { rq.body = NULL; rq.len = len; }
    if (srv && hw.esp_on && !hw.wifi_fails) spawn(web_task, NULL, 5); else web.done = true;
}
int http(const char *m, const char *u, const char *t, const char *b) { http_start(m, u, t, b, 0); for (int i = 0; i < 15000 && !web.done; i++) run_ms(1); return web.done ? web.status : 0; }
bool json_get(const char *k, char *o, size_t n) { char p[64]; snprintf(p, sizeof p, "\"%s\":", k); const char *s = strstr(web.body, p); if (!s) { *o = 0; return false; } s += strlen(p); if (*s == '"') s++; snprintf(o, n, "%.*s", (int)strcspn(s, "\",}]"), s); return true; }
/* ---- console input ---- */
static char ci[1024]; static size_t ci_n, ci_at; void type(const char *l) { ci_n = (size_t)snprintf(ci, sizeof ci, "%s\n", l); ci_at = 0; }
esp_err_t usb_serial_jtag_driver_install(usb_serial_jtag_driver_config_t *c) { (void)c; return ESP_OK; } int usb_serial_jtag_read_bytes(void *b, uint32_t n, TickType_t t) { (void)n; (void)t; busy(2); if (ci_at >= ci_n) return 0; *(char *)b = ci[ci_at++]; return 1; }
int usb_serial_jtag_write_bytes(const void *b, size_t n, TickType_t t) { (void)t; __wrap_printf("%.*s", (int)n, (const char *)b); return (int)n; }
static void periph_reset(void) {
    for (int i = 0; i < 8; i++) { tmr[i].used = tmr[i].on = false; if (ch[i].used) { ch[i].nq = 0; ch[i].orphan = true; if (!ch[i].run) ch[i].used = false; } }      /* a burst the hardware is counting goes on without its driver */
    for (int i = 0; i < 49; i++) { g[i].isr = NULL; g[i].intr = 0; if (g[i].rmt && !g[i].rmt->used) g[i].rmt = NULL; }
    isr_svc = isr_wait = false; n_sd = 0; n_uri = 0; srv = false; n_hn = 0; ci_n = ci_at = 0;
}

/* ---- the pack ---- */
#define PRE_R 10.2                                           /* AC05 10 ohm and two FETs (power-train.md 9) */
#define Q902_DELAY (5 * MS)                                  /* pump turn-on, bench 16a (pack_core.h PC_PUMP_DELAY_MS) */
#define OPERATE_US (20 * MS)                                 /* GV14 datasheet: operate 20 ms max, release 12 ms max */
#define RELEASE_US (12 * MS)
static int64_t t_pump_on = -1, t_coil = -1, t_uncoil = -1, t_ron = -1, t_roff = -1, inv_t; static double relay_i;
static void pack_step(int64_t dt) {
    const double s = dt / 1e6;
    if (sig[S_COIL].on) { t_uncoil = -1; if (t_coil < 0) t_coil = T; if (!hw.contact && !hw.gv14_stuck_open && T - t_coil >= OPERATE_US) { hw.contact = true; const double dv = fabs(hw.stack - hw.bus); if (dv > hw.dv_close_max) hw.dv_close_max = dv; if (dv > 2000 && !hw.f202_open) bad("inrush: contactor closed with %.1f V across it", dv / 1000); } }
    else { t_coil = -1; if (t_uncoil < 0) t_uncoil = T; if (hw.contact && !hw.gv14_weld && T - t_uncoil >= RELEASE_US) hw.contact = false; }
    if (hw.gv14_weld) hw.contact = true;
    if (sig[S_RLY_COIL].on) { t_roff = -1; if (t_ron < 0) t_ron = T; if (T - t_ron >= 10 * MS) hw.relay = true; } else { t_ron = -1; if (t_roff < 0) t_roff = T; if (hw.relay && !hw.rly_weld && T - t_roff >= 5 * MS) hw.relay = false; }
    if (hw.rly_weld) hw.relay = true;
    sig_set(S_CONTACT, hw.contact); sig_set(S_RELAY, hw.relay);
    if (sig[S_RELAY].on && !hw.contact && T - sig[S_CONTACT].t_off > 100 * MS && T - sig[S_RELAY].t_on > 5 * MS && !hw.rly_weld && !hw.gv14_weld && !hw.qr1 && !hw.qr2) bad("charger relay closed with the contactor open");
    if (sig[S_PUMP].on) { if (t_pump_on < 0) t_pump_on = T; } else if (T - sig[S_PUMP].t_off > 200) t_pump_on = -1;     /* the few us between two bursts don't discharge the gate */
    const bool stat = g[P_PRE_PUMP].oe && g[P_PRE_PUMP].rmt && !sig[S_PUMP].on && out_level(P_PRE_PUMP);
    const bool q2 = drives(hw.q902, (t_pump_on >= 0 && T - t_pump_on >= Q902_DELAY) || (hw.pump_dc && stat)), pre = q2 && drives(hw.q901, sig[S_PRE_EN1].on); sig_set(S_PRE_CUR, pre);
    double i = 0; const double cap = hw.f202_open ? 1e-6 : hw.cap_f, rb = hw.f202_open ? 1e12 : hw.bleed_ohm;
    if (hw.contact && !hw.f202_open) { hw.bus = hw.stack; i += hw.bus > 9000 || hw.cc_always ? hw.load_a : 0; i -= hw.ext_a; if (hw.relay && hw.ac) i -= hw.charger_a; }
    else {
        const double rpar = pre ? PRE_R * rb / (PRE_R + rb) : rb, vss = pre ? hw.stack * rb / (PRE_R + rb) : 0; if (pre) { const double ip = (hw.stack - hw.bus) / 1000 / PRE_R; i += ip; if (ip > 0) hw.r911_j += ip * ip * PRE_R * s; }
        hw.bus = vss + (hw.bus - vss) * exp(-s / (cap * rpar)); if (hw.bus > 9000 || hw.cc_always) hw.bus -= hw.load_a * s / cap * 1000;
        if (hw.relay && hw.ac && hw.charger_a > 0 && hw.bus < hw.charger_mv) hw.bus = hw.charger_mv;   /* the charger holds the bus up through a closed relay: 20 A into 4.7 mF is 4 V/ms */
        if (hw.bus < 0) hw.bus = 0;
        if (hw.contact) i += 0;
    }
    hw.i_pack = i; relay_i = i; double st = 0; for (int k = 0; k < 4; k++) { hw.v[k] = hw.ocv[k] - i * hw.r_cell; st += hw.v[k]; } hw.stack = st;
    static bool inv_rst; if (inv_rst != sig[S_INV_RESET].on) { inv_rst = sig[S_INV_RESET].on; inv_t = 0; }     /* the other coil starts from zero */
    if (sig[S_INV_SET].on || sig[S_INV_RESET].on) { inv_t += dt; if (inv_t >= 10 * MS && !hw.k1101_absent) hw.inv_on = sig[S_INV_RESET].on; } else inv_t = 0;
}
static void step(int64_t dt) { calls++;                             /* at most dt; stops at the next thing that has its own time */
    if (dt > 250) dt = 250;
    dt = rmt_edge(dt); for (int i = 0; i < 8; i++) if (tmr[i].on && tmr[i].due > T && tmr[i].due - T < dt) dt = tmr[i].due - T;
    if (dt < 1) dt = 1;
    const bool a = alert_low(); T += dt; rmt_step(); gpo_step(); outputs_changed(); pack_step(dt); bq_step(dt); (void)a;
    const bool now = alert_low(); if (now && !a_was) fire_alert(); a_was = now; if (isr_wait && !crit && !in_isr) { isr_wait = false; fire_alert(); }
    timers();
    if (t_esp_off >= 0 && T >= t_esp_off) { t_esp_off = -1; if (B.shut && !hw.usb) esp_power_off(); }
    if (B.on && B.shut && hw.button && !sig[S_RST_SHUT].on) { bq_boot(); if (!hw.esp_on) esp_power_on(); }            /* TS2 low wakes the BQ: REG1, 3V3, ESP32 */
    wdt_check(); int_wdt();
}
void bq_table(bool hwd) {
    bq_defaults(); const size_t n = hwd ? sizeof OTP_W / sizeof *OTP_W : sizeof OTP_N / sizeof *OTP_N;
    for (size_t i = 0; i < n; i++) { const uint16_t a = (hwd ? OTP_W[i].a : OTP_N[i].a) - 0x9000, v = hwd ? OTP_W[i].v : OTP_N[i].v; B.dm[a] = (uint8_t)v; if ((hwd ? OTP_W[i].n : OTP_N[i].n) == 2) B.dm[a + 1] = (uint8_t)(v >> 8); }
    memcpy(B.otp, B.dm, sizeof B.otp);
}
void model_reset(void) {
    memset(&hw, 0, sizeof hw); for (int i = 0; i < 4; i++) hw.ocv[i] = hw.v[i] = 3300; hw.stack = 13200; hw.r_cell = 0.5; for (int i = 0; i < 5; i++) hw.cell_c[i] = 25; hw.board_c = 25;
    hw.cap_f = 0.0047; hw.bleed_ohm = 2000; hw.charger_a = 20; hw.charger_mv = 14400; hw.sh_gain = 1; hw.sh_sign = 1; hw.http_rate = 200000; hw.inv_on = true;
    B.sec = 1; B.programmed = true; bq_table(strstr(cfg->variant, "-hwd") != NULL);
    memset(hist, 0xFF, sizeof hist); bq_boot(); B.resets = 0;
}
void pulse_button(int ms) { hw.button = true; run_ms(ms); hw.button = false; }
