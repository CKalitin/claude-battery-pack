/* esp/main/safe_off.c against a model of the S3's GPIO block. gcc -DSAFE_OFF_HOST (make test_safe_off) */
#include <stdio.h>
#include <string.h>
#include <setjmp.h>
#include "../esp/main/safe_off.c"
static uint64_t out, en; static int sel[49], rmt_level, writes, high_writes; static int n, fails; static const char *seen; static bool low_at_real; static jmp_buf back;
static const int OFF[] = {P_GV14_EN, P_CHG_RLY, P_PRE_EN1, P_PRE_PUMP, P_LED_EN, P_INV_SET, P_INV_RESET}; enum { N = sizeof OFF / sizeof *OFF };
static const int KEEP[] = {P_RST_SHUT, P_CS, P_SH_NSS, P_SCLK, P_MOSI, P_LED_DATA};
/* what the pin does: 1 driven high, 0 driven low, -1 released (the board's pull-down holds it) */
static int pin(int p) { if (!(en >> p & 1)) return -1; return sel[p] == SIG_GPIO_OUT_IDX ? (int)(out >> p & 1) : rmt_level; }
void reg_write(uint32_t a, uint32_t v) {
    int was[N]; for (int i = 0; i < N; i++) was[i] = pin(OFF[i]);
    writes++;
    if (a == GPIO_OUT_W1TC_REG) out &= ~(uint64_t)v; else if (a == GPIO_OUT1_W1TC_REG) out &= ~((uint64_t)v << 32); else if (a == GPIO_ENABLE_W1TC_REG) en &= ~(uint64_t)v; else if (a == GPIO_ENABLE1_W1TC_REG) en &= ~((uint64_t)v << 32);
    else if (a >= GPIO_FUNC0_OUT_SEL_CFG_REG && a < GPIO_FUNC0_OUT_SEL_CFG_REG + 49 * 4 && !(a & 3)) sel[(a - GPIO_FUNC0_OUT_SEL_CFG_REG) / 4] = (int)v; else { fails++; printf("FAIL write to 0x%X\n", (unsigned)a); }
    for (int i = 0; i < N; i++) if (pin(OFF[i]) == 1 && was[i] != 1) high_writes++;
}
static void set_level(int p, bool on) { if (on) out |= 1ULL << p; else out &= ~(1ULL << p); }   /* gpio_set_level */
static void on_all(bool rmt) { out = en = ~0ULL; for (int i = 0; i < 49; i++) sel[i] = SIG_GPIO_OUT_IDX; rmt_level = 1; if (rmt) sel[P_PRE_PUMP] = sel[P_GV14_EN] = 81; writes = high_writes = 0; seen = NULL; low_at_real = false; }
static bool all_off(void) { for (int i = 0; i < N; i++) if (pin(OFF[i]) != -1) return false; return true; }
static void T(bool ok, const char *what) { n++; if (!ok) { fails++; printf("FAIL %s\n", what); } }
void __real_panicHandler(void *f) { (void)f; seen = "panicHandler"; low_at_real = all_off(); }
void __real_xt_unhandled_exception(void *f) { (void)f; seen = "xt"; low_at_real = all_off(); }
void __real_esp_task_wdt_impl_timeout_triggered(void *c) { (void)c; seen = "twdt"; low_at_real = all_off(); }
void __real_esp_restart(void) { seen = "restart"; low_at_real = all_off(); longjmp(back, 1); }
static void restart(void *x) { (void)x; if (!setjmp(back)) __wrap_esp_restart(); }
static void start(void *x) { (void)x; T(safe_off_start() == ESP_OK, "start hook result"); }
int main(void) {
    const struct { const char *name, *real; void (*f)(void *); } P[] = {{"panicHandler", "panicHandler", __wrap_panicHandler}, {"unhandled exception", "xt", __wrap_xt_unhandled_exception}, {"task watchdog", "twdt", __wrap_esp_task_wdt_impl_timeout_triggered}, {"esp_restart", "restart", restart}, {"start", NULL, start}};
    for (int r = 0; r < 2; r++) for (unsigned i = 0; i < sizeof P / sizeof *P; i++) {
        on_all(r); P[i].f(NULL); T(all_off(), P[i].name); T(!high_writes, "no pin goes high on the way");
        T(P[i].real ? seen && !strcmp(seen, P[i].real) && low_at_real : !seen, "off before the IDF code runs, which still runs");
        for (unsigned k = 0; k < sizeof KEEP / sizeof *KEEP; k++) T(pin(KEEP[k]) == 1, "RST_SHUT, SPI and the rest untouched");
        for (int k = 0; k < N; k++) { set_level(OFF[k], true); T(pin(OFF[k]) != 1, "gpio_set_level from the other core can't raise it"); }
        P[i].f(NULL); T(all_off(), "a second time (panic in the panic handler)");
        for (int k = 0; k < N; k++) { en |= 1ULL << OFF[k]; T(pin(OFF[k]) == 0, "driven again by hal_esp: low"); } }
    on_all(true); safe_off(); T(writes <= 12, "a handful of register writes");
    printf("safe_off: %d checks, %d failures\n", n, fails); return fails != 0;
}
