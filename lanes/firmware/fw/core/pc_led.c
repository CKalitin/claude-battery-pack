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
#include "led_map.h"
#include <string.h>
_Static_assert(LED_MAP_N == LED_N, "led_map.h and LED_N disagree");
uint32_t led_soc_frame(uint8_t *p, int soc, uint8_t level) {
    memset(p, 0, 3 * LED_N);
    if (soc < 0) return led_frame_ua(p, LED_N);
    if (soc > 100) soc = 100;
    const int fill = soc * LED_ROWS * 256 / 100;           /* rows lit, 8-bit fraction */
    const int amber = soc < 15;
    for (int i = 0; i < LED_N; i++) {
        const int k = LED_MAP[i][0], on = fill - k * 256;     /* this row's share, in 1/256 */
        if (on <= 0) continue;
        const uint8_t v = (uint8_t)(on >= 256 ? level : level * on / 256);
        p[3 * i + 0] = amber ? (uint8_t)(v / 2) : v;           /* G */
        p[3 * i + 1] = v;                                      /* R */
        p[3 * i + 2] = amber ? 0 : v;                          /* B */
    }
    return led_limit(p, LED_N, LED_CAP_TYP_MA);
}
