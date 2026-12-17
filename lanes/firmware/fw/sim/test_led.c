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
    { uint8_t g[LED_N * 3]; uint32_t prev = 0; int mono = 1, cap = 1;
      for (int s = 0; s <= 100; s++) { uint32_t u = led_soc_frame(g, s, 255); if (u + 10000 < prev && s != 15) mono = 0; if (u > LED_CAP_TYP_MA * 1000u) cap = 0; prev = u; }
      T(cap, "SOC frames 0-100 % at full level: never over the 1 A typical cap");
      T(mono, "SOC frames: current never falls by more than 10 mA as SOC rises (rounding at the cap; amber-to-white step at 15 % excepted)");
      T(led_soc_frame(g, -1, 255) == 309000, "unknown SOC: black frame");
      T(led_soc_frame(g, 0, 255) == 309000, "0 %: nothing lit");
      led_soc_frame(g, 50, 40); int lo = 0, hi = 0; for (int i = 0; i < LED_N; i++) { if (g[3 * i + 1]) { if (i < LED_N) lo += 1; } else hi++; }
      T(lo > 140 && lo < 170 && hi > 140, "50 %: about half the pixels lit (bottom half)");
      led_soc_frame(g, 10, 40); int amb = 0; for (int i = 0; i < LED_N; i++) if (g[3 * i + 1] && !g[3 * i + 2] && g[3 * i] < g[3 * i + 1]) amb++;
      T(amb > 0, "10 %: amber (no blue, green under red)");
      led_soc_frame(g, 100, 30); int all = 1; for (int i = 0; i < LED_N; i++) if (g[3 * i + 1] != 30) all = 0;
      T(all, "100 % at level 30 (854 mA): every pixel lit, unscaled"); }
    { uint8_t g[LED_N * 3]; uint32_t u = led_fault_frame(g, 12, 255); int red = 0, other = 0;
      for (int i = 0; i < LED_N; i++) { if (g[3 * i + 1]) red++; if (g[3 * i] || g[3 * i + 2]) other++; }
      T(red > 20 && other == 0, "fault 12: red pixels only"); T(u <= LED_CAP_TYP_MA * 1000u, "fault frame under the cap");
      uint8_t a[LED_N * 3], b[LED_N * 3]; led_fault_frame(a, 12, 255); led_fault_frame(b, 13, 255); T(memcmp(a, b, sizeof a) != 0, "12 and 13 differ");
      led_fault_frame(a, 7, 255); led_fault_frame(b, 8, 255); T(memcmp(a, b, sizeof a) != 0, "7 and 8 differ");
      led_fault_frame(a, -1, 255); led_fault_frame(b, 100, 255); T(memcmp(a, b, sizeof a) == 0, "out-of-range codes: E alone");
      int all_distinct = 1; static uint8_t fr2[100][LED_N * 3]; for (int c = 0; c < 100; c++) led_fault_frame(fr2[c], c, 255);
      for (int x = 0; x < 100; x++) for (int y = x + 1; y < 100; y++) if (!memcmp(fr2[x], fr2[y], LED_N * 3)) all_distinct = 0;
      T(all_distinct, "codes 0-99 all give distinct frames on the checkerboard"); }
    { int c = -1; led_in_t x = {.now_ms = 1000, .woke_ms = 0, .soc_pct10 = 500};
      T(led_pick(&x, &c) == LED_SHOW_SOC && c == 0, "awake, no fault, SOC known: charge bar");
      x.soc_pct10 = -1; T(led_pick(&x, &c) == LED_OFF, "awake, SOC unknown: off");
      x.fault_code = 15; T(led_pick(&x, &c) == LED_SHOW_FAULT && c == 15, "awake with a fault: fault code wins over the bar");
      x.now_ms = LED_AWAKE_MS - 1; T(led_pick(&x, &c) == LED_SHOW_FAULT, "29.999 s: still awake");
      x.now_ms = LED_AWAKE_MS; T(led_pick(&x, &c) == LED_OFF, "30 s after waking: rail off, even with a fault");
      x.shown_active = true; x.shown_code = 9; T(led_pick(&x, &c) == LED_SHOW_FAULT && c == 9, "button show-last-fault: shown even asleep");
      x.now_ms = 5; x.woke_ms = 4294967000u; x.shown_active = false; x.fault_code = 0; x.soc_pct10 = 10; T(led_pick(&x, &c) == LED_SHOW_SOC, "millisecond wrap: still awake"); }
    printf("led: %d checks, %d failures\n", n_, f_);
    return f_ != 0;
}
