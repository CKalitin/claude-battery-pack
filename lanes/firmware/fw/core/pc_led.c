#include "pc_led.h"
static uint32_t lit_ua(const uint8_t *p, int n) { uint32_t s = 0; for (int i = 0; i < 3 * n; i++) s += p[i]; return (uint32_t)((uint64_t)s * LED_FULL_UA / 255u); }
uint32_t led_frame_ua(const uint8_t *p, int n) { return (uint32_t)n * LED_IDLE_UA + lit_ua(p, n); }
uint32_t led_limit(uint8_t *p, int n, uint32_t cap_ma) {
    const uint64_t cap = (uint64_t)cap_ma * 1000u, idle = (uint64_t)n * LED_IDLE_UA;
    uint64_t lit = lit_ua(p, n);
    if (idle + lit <= cap || lit == 0) return (uint32_t)(idle + lit);   /* a black frame can only draw idle: nothing to scale (and no divide by 0) */
    const uint64_t budget = cap > idle ? cap - idle : 0;
    for (int i = 0; i < 3 * n; i++) p[i] = (uint8_t)((uint64_t)p[i] * budget / lit);   /* floor: never above the budget */
    return led_frame_ua(p, n);
}
