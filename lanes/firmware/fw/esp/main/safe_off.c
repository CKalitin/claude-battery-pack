/* Every output off, at the start of every panic, of every esp_restart, of a task-watchdog timeout and of every start (spec/runtime-safety.md §1 and R4).
   Why: on the S3 a panic and esp_restart reset only the two CPUs (IDF esp_restart_noos). The GPIOs keep their level, so GV14_EN would stay high until hal_esp()
   runs again; the 100 k pull-downs only act once the pin is released. Host test: ../../selftest/test_safe_off.c. NOT RUN ON HARDWARE.
   Runs with the flash cache off, on either core, in any interrupt level: IRAM, registers only, no table in flash, no call, no lock. Safe to run twice.
   How: level low; then the pin back from the RMT to plain GPIO (the pump, or a self-test pulse); then the output driver off. Released, the board's pull-downs hold
   it low, and gpio_set_level from code still running on the other core can't raise it again. RST_SHUT is left alone: an edge or a hold there means something to the BQ. */
#include "pins.h"
#ifdef SAFE_OFF_HOST
#include "safe_off_host.h"
#else
#include "esp_attr.h"
#include "esp_err.h"
#include "esp_private/startup_internal.h"
#include "soc/gpio_reg.h"
#include "soc/gpio_sig_map.h"
#endif
#define HI(p) (1u << ((p) - 32))
#define MASK0 (1u << P_INV_SET)
#define MASK1 (HI(P_GV14_EN) | HI(P_CHG_RLY) | HI(P_PRE_EN1) | HI(P_PRE_PUMP) | HI(P_LED_EN) | HI(P_INV_RESET))
#define PLAIN(p) REG_WRITE(GPIO_FUNC0_OUT_SEL_CFG_REG + 4 * (p), SIG_GPIO_OUT_IDX)
void IRAM_ATTR safe_off(void) {
    REG_WRITE(GPIO_OUT1_W1TC_REG, MASK1); REG_WRITE(GPIO_OUT_W1TC_REG, MASK0);
    PLAIN(P_GV14_EN); PLAIN(P_CHG_RLY); PLAIN(P_PRE_EN1); PLAIN(P_PRE_PUMP); PLAIN(P_LED_EN); PLAIN(P_INV_SET); PLAIN(P_INV_RESET);
    REG_WRITE(GPIO_ENABLE1_W1TC_REG, MASK1); REG_WRITE(GPIO_ENABLE_W1TC_REG, MASK0);
}
/* Linked in by --wrap (CMakeLists.txt). panicHandler: watchdogs' first stage, cache errors, double exceptions. xt_unhandled_exception: every other crash, abort() too.
   esp_task_wdt_impl_timeout_triggered: first call of the task watchdog's interrupt, which prints before it aborts. esp_restart: before its shutdown handlers (Wi-Fi). */
void __real_panicHandler(void *frame); void __real_xt_unhandled_exception(void *frame); void __real_esp_task_wdt_impl_timeout_triggered(void *ctx); void __real_esp_restart(void) __attribute__((noreturn));
void IRAM_ATTR __wrap_panicHandler(void *frame) { safe_off(); __real_panicHandler(frame); }
void IRAM_ATTR __wrap_xt_unhandled_exception(void *frame) { safe_off(); __real_xt_unhandled_exception(frame); }
void IRAM_ATTR __wrap_esp_task_wdt_impl_timeout_triggered(void *ctx) { safe_off(); __real_esp_task_wdt_impl_timeout_triggered(ctx); }
void __attribute__((noreturn)) IRAM_ATTR __wrap_esp_restart(void) { safe_off(); __real_esp_restart(); }
/* Any CPU-only reset that went past all of these (a debugger's, for one): off again before the first driver starts */
ESP_SYSTEM_INIT_FN(safe_off_start, CORE, BIT(0), 1) { safe_off(); return ESP_OK; }
