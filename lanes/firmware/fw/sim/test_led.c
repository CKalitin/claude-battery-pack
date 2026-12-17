#include <stdio.h>
#include <string.h>
#include "../core/pc_led.h"
static int n_, f_;
#define T(c, m) do { n_++; if (!(c)) { f_++; printf("FAIL %s (%s:%d)\n", m, __FILE__, __LINE__); } } while (0)
static uint8_t fr[LED_N * 3];
int main(void) {
    memset(fr, 0, sizeof fr); T(led_frame_ua(fr, LED_N) == 309000, "black frame: idle only, 309 mA");
    memset(fr, 255, sizeof fr); T(led_frame_ua(fr, LED_N) == 309000 + 309 * 15000, "full white: 309 x 16 mA = 4.94 A (led.md)");
    uint32_t a = led_limit(fr, LED_N, LED_CAP_TYP_MA); T(a <= 1000000 && a > 990000, "full white capped to 1 A typical, within 1 %");
    memset(fr, 255, sizeof fr); a = led_limit(fr, LED_N, LED_CAP_PEAK_MA); T(a <= 2000000 && a > 1990000, "full white capped to 2 A peak");
    memset(fr, 0, sizeof fr); for (int i = 0; i < 20; i++) fr[3 * i] = 255;
    uint8_t before[sizeof fr]; memcpy(before, fr, sizeof fr); a = led_limit(fr, LED_N, LED_CAP_TYP_MA);
    T(memcmp(before, fr, sizeof fr) == 0 && a == 309000 + 20 * 5000, "a frame under the cap is untouched (20 green pixels, 409 mA)");
    memset(fr, 200, sizeof fr); led_limit(fr, LED_N, LED_CAP_TYP_MA); int same = 1; for (int i = 1; i < 3 * LED_N; i++) if (fr[i] != fr[0]) same = 0;
    T(same && fr[0] < 200, "uniform frame scales uniformly (no colour shift)");
    memset(fr, 0, sizeof fr); for (int i = 0; i < LED_N; i++) { fr[3 * i] = 255; fr[3 * i + 1] = 64; }
    led_limit(fr, LED_N, LED_CAP_TYP_MA); T(fr[0] > fr[1] && fr[1] > 0, "mixed colour keeps its ratio order and doesn't drop the dim channel to 0");
    memset(fr, 255, sizeof fr); a = led_limit(fr, LED_N, 300); int black = 1; for (size_t i = 0; i < sizeof fr; i++) if (fr[i]) black = 0;
    T(black && a == 309000, "cap below idle: black (idle can't be cut by data)");
    memset(fr, 0, sizeof fr); T(led_limit(fr, LED_N, 100) == 309000, "black frame with a cap below idle: no divide by zero, idle reported");
    memset(fr, 255, sizeof fr); for (uint32_t cap = 310; cap <= 2000; cap += 7) { memset(fr, 255, sizeof fr); if (led_limit(fr, LED_N, cap) > cap * 1000u) { T(0, "sweep: over the cap"); break; } }
    T(1, "sweep 310-2000 mA: never over the cap");
    memset(fr, 255, sizeof fr); T(led_limit(fr, 0, LED_CAP_TYP_MA) == 0, "zero pixels: 0");
    printf("led: %d checks, %d failures\n", n_, f_);
    return f_ != 0;
}
