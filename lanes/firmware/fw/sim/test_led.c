#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include "../core/pc_led.h"
#include "../core/led_map.h"
static int n_, f_;
#define T(c, m) do { n_++; if (!(c)) { f_++; printf("FAIL %s (%s:%d)\n", m, __FILE__, __LINE__); } } while (0)
static uint8_t fr[LED_N * 3];
#define GUARD 64
static uint8_t box[GUARD + LED_N * 3 + GUARD];                  /* a frame between two guard strips */
static uint8_t *const bx = box + GUARD;
static int guard_ok(void) { for (int i = 0; i < GUARD; i++) if (box[i] != 0xA5 || box[GUARD + LED_N * 3 + i] != 0xA5) return 0; return 1; }
static uint32_t ua_of(const uint8_t *p) { uint32_t s = 0; for (int i = 0; i < 3 * LED_N; i++) s += p[i]; return 617000u + (uint32_t)((uint64_t)s * 5000u / 255u); }   /* the current model, written out again */
static int slot_at(int j) { for (int i = 0; i < LED_SLOT_N; i++) if (LED_SLOT[i] == j) return LED_SLOT_FIRST + i; return -1; }
/* ./test_led soc 23 | fault 12 87: one frame as text, "G R B" per LED in chain order (sim/led_preview.py draws it) */
static int dump(int c, char **v) {
    if (!strcmp(v[1], "soc")) led_soc_frame(fr, atoi(v[2]), 60); else led_fault_frame(fr, atoi(v[2]), c > 3 ? atoi(v[3]) : -1, 120);   /* the levels main.c uses */
    for (int i = 0; i < LED_N; i++) printf("%d %d %d\n", fr[3 * i], fr[3 * i + 1], fr[3 * i + 2]);
    return 0;
}
int main(int argc, char **argv) {
    if (argc > 2) return dump(argc, argv);
    memset(fr, 0, sizeof fr); T(led_frame_ua(fr, LED_N) == 617000, "black frame: idle only, 617 mA");
    memset(fr, 255, sizeof fr); T(led_frame_ua(fr, LED_N) == 617000 + 617 * 15000, "full white: 617 x 16 mA = 9.87 A");
    uint32_t a = led_limit(fr, LED_N, LED_CAP_TYP_MA); T(a <= 1000000 && a > 960000, "full white capped to 1 A typical, within one level step (36 mA)");
    memset(fr, 255, sizeof fr); a = led_limit(fr, LED_N, LED_CAP_PEAK_MA); T(a <= 2000000 && a > 1960000, "full white capped to 2 A peak, within one level step");
    memset(fr, 0, sizeof fr); for (int i = 0; i < 20; i++) fr[3 * i] = 255;
    uint8_t before[sizeof fr]; memcpy(before, fr, sizeof fr); a = led_limit(fr, LED_N, LED_CAP_TYP_MA);
    T(memcmp(before, fr, sizeof fr) == 0 && a == 617000 + 20 * 5000, "a frame under the cap is untouched (20 green pixels, 717 mA)");
    memset(fr, 200, sizeof fr); led_limit(fr, LED_N, LED_CAP_TYP_MA); int same = 1; for (int i = 1; i < 3 * LED_N; i++) if (fr[i] != fr[0]) same = 0;
    T(same && fr[0] < 200, "uniform frame scales uniformly (no colour shift)");
    memset(fr, 0, sizeof fr); for (int i = 0; i < LED_N; i++) { fr[3 * i] = 255; fr[3 * i + 1] = 64; }
    led_limit(fr, LED_N, LED_CAP_TYP_MA); T(fr[0] > fr[1] && fr[1] > 0, "mixed colour keeps its ratio order and doesn't drop the dim channel to 0");
    memset(fr, 255, sizeof fr); a = led_limit(fr, LED_N, 300); int black = 1; for (size_t i = 0; i < sizeof fr; i++) if (fr[i]) black = 0;
    T(black && a == 617000, "cap below idle: black (idle can't be cut by data)");
    memset(fr, 0, sizeof fr); T(led_limit(fr, LED_N, 100) == 617000, "black frame with a cap below idle: no divide by zero, idle reported");
    memset(fr, 255, sizeof fr); for (uint32_t cap = 618; cap <= 2000; cap += 7) { memset(fr, 255, sizeof fr); if (led_limit(fr, LED_N, cap) > cap * 1000u) { T(0, "sweep: over the cap"); break; } }
    T(1, "sweep 618-2000 mA: never over the cap");
    memset(fr, 255, sizeof fr); T(led_limit(fr, 0, LED_CAP_TYP_MA) == 0, "zero pixels: 0");
    { uint8_t g[LED_N * 3]; int cap = 1;
      for (int s = 0; s <= 100; s++) if (led_soc_frame(g, s, 255) > LED_CAP_TYP_MA * 1000u) cap = 0;
      T(cap, "SOC frames 0-100 % at full level: never over the 1 A typical cap");
      T(led_soc_frame(g, -1, 255) == 617000, "unknown SOC: black frame, no number"); }
    {   /* the charge as digits on the matrix (FW-7), rows k 1-7. Read back as text: two LEDs per stroke, the double rows 7-6 and 2-1 count once */
        static const char *const D[10] = {"####.##.##.####", ".#.##..#..#.###", "###..#####..###", "###..####..####", "#.##.####..#..#", "####..###..####", "####..####.####", "###..#..#..#..#", "####.#####.####", "####.####..####"};   /* 3 wide, 5 rows from the top, written by hand */
        static const int R[5] = {7, 5, 4, 3, 2}; uint8_t g[LED_N * 3]; int text = 1, twin = 1, stray = 1, hue = 1, lvl = 1, px[33][21];
        for (int s = 0; s <= 103; s++) { led_soc_frame(g, s, 60); memset(px, 0, sizeof px); int lit = 0, used = 0, hi = 0;
            for (int i = 0; i < LED_MATRIX_N; i++) { const uint8_t *q = g + 3 * (LED_MATRIX_FIRST + i); if (!q[0] && !q[1] && !q[2]) continue; px[LED_MATRIX[i][0]][LED_MATRIX[i][1]] = 1; lit++; if (q[1] > hi) hi = q[1]; if (s < 15 ? q[2] || q[0] != q[1] / 2 : q[0] != q[1] || q[2] != q[1]) hue = 0; }
            char w[8]; const int n = snprintf(w, sizeof w, "%d", s > 100 ? 100 : s); static const int J[4][3] = {{0}, {8}, {3, 12}, {0, 7, 14}};
            for (int d = 0; d < n; d++) for (int r = 0; r < 5; r++) for (int x = 0; x < 3; x++) { const int want = D[w[d] - '0'][3 * r + x] == '#';
                for (int y = 0; y < 2; y++) { const int j = J[n][d] + 2 * x + y; if (px[R[r]][j] != want) text = 0; used += px[R[r]][j]; if (r == 0 || r == 4) { if (px[R[r] - 1][j] != want) twin = 0; used += px[R[r] - 1][j]; } } }
            if (used != lit) stray = 0;
            if (s < 100 ? hi != 60 : hi < 50) lvl = 0; }
        T(text, "0-100 %: the matrix shows the number, unmirrored, two columns per stroke"); T(twin, "0-100 %: top and bottom strokes two rows high"); T(stray, "0-100 %: nothing else lit on the matrix");
        T(hue, "digits white, amber under 15 %"); T(lvl, "digits 0-99 at level 60: not dimmed by the cap; 100 at least level 50"); }
    {   /* the charge bar in the top row */
        uint8_t g[LED_N * 3]; int keep = 1, white = 1, full = 1;
        for (int s = 15; s <= 100; s++) { led_soc_frame(g, s, 255); const int f = s * LED_SLOT_N * 256 / 100;
            for (int j = 0; j < 21; j++) { const uint8_t *q = g + 3 * slot_at(j); const int on = f - 256 * j, want = on <= 0 ? 0 : on >= 256 ? 60 : 60 * on / 256; if (q[1] != want) keep = 0; if (q[0] != q[1] || q[2] != q[1]) white = 0; } }
        T(keep, "top row 15-100 %: fills from j 0 (the viewer's left), last LED in proportion, brightness never cut by the matrix"); T(white, "top row at 15 % and more: white");
        led_soc_frame(g, 14, 60); T(g[3 * slot_at(0) + 1] == 60 && g[3 * slot_at(0)] == 30 && !g[3 * slot_at(0) + 2], "top row at 14 %: amber");
        led_soc_frame(g, 100, 60); for (int j = 0; j < 21; j++) if (slot_at(j) < 0 || g[3 * slot_at(j)] != 60) full = 0;
        T(full, "top row at 100 %: all 21 lit");
        led_soc_frame(g, 50, 60); T(g[3 * slot_at(9) + 1] == 60 && g[3 * slot_at(10) + 1] == 30 && g[3 * slot_at(11) + 1] == 0, "top row at 50 %: 10 and a half LEDs");
        uint8_t a[LED_N * 3], b[LED_N * 3]; led_soc_frame(a, 62, 60); led_fault_frame(b, 12, 62, 120);
        T(!memcmp(a, b, 3 * LED_SLOT_N), "a fault leaves the charge bar as it is"); led_fault_frame(b, 12, -1, 120); int dark = 1; for (int i = 0; i < 3 * LED_SLOT_N; i++) if (b[i]) dark = 0;
        T(dark, "fault with unknown charge: top row dark");
        led_soc_frame(a, 100, 60); led_soc_frame(b, 250, 60); T(!memcmp(a, b, sizeof a), "charge over 100 is drawn as 100");
    }
    {   /* every mode, every input: under the cap and inside the buffer */
        static const uint8_t LV[] = {0, 1, 8, 60, 120, 255}; int cap = 1, honest = 1; memset(box, 0xA5, sizeof box);
        for (size_t l = 0; l < sizeof LV; l++) {
            for (int s = -3; s <= 103; s++) { const uint32_t u = led_soc_frame(bx, s, LV[l]); if (ua_of(bx) > 1000000u) cap = 0; if (u != ua_of(bx)) honest = 0; }
            for (int c = -2; c <= 101; c++) for (int s = -1; s <= 100; s += 101) { const uint32_t u = led_fault_frame(bx, c, s, LV[l]); if (ua_of(bx) > 1000000u) cap = 0; if (u != ua_of(bx)) honest = 0; }
        }
        led_fault_frame(bx, 2147483647, 2147483647, 255); led_fault_frame(bx, -2147483647, -2147483647, 255); if (ua_of(bx) > 1000000u) cap = 0;
        led_soc_frame(bx, 2147483647, 255); if (ua_of(bx) > 1000000u) cap = 0;
        T(cap, "charge and fault frames, all inputs and levels: never over 1 A"); T(honest, "the returned current is the frame's"); T(guard_ok(), "nothing written outside the frame");
        memset(bx, 255, 3 * LED_N); led_limit(bx, LED_N, LED_CAP_PEAK_MA); T(ua_of(bx) <= 2000000u && guard_ok(), "limiter: 2 A peak, inside the buffer");
        T(LED_CAP_TYP_MA == 1000 && LED_CAP_PEAK_MA == 2000 && LED_IDLE_UA >= 1000 && LED_FULL_UA >= 5000, "caps and current model not loosened (interface.md §5; datasheets A2 §10, A1 §9)");
    }
    { uint8_t g[LED_N * 3], a[LED_N * 3], b[LED_N * 3]; int red = 1, whole = 1, clean = 1;
      static const int PX[10] = {40, 26, 40, 40, 30, 40, 42, 24, 44, 42}, PX_E = 32;   /* LEDs per glyph, counted from the font by hand: one missing means a stroke lies on a gap */
      for (int c = 0; c < 100; c++) { led_fault_frame(g, c, -1, 120); int n = 0;
          for (int i = 0; i < LED_N; i++) { if (g[3 * i] || g[3 * i + 2]) red = 0; if (g[3 * i + 1]) { n++; if (g[3 * i + 1] != 120) whole = 0; if (i < LED_SLOT_N) clean = 0; } }
          if (n != PX_E + PX[c % 10] + (c > 9 ? PX[c / 10] : 0)) clean = 0; }
      T(red, "fault 0-99: red only"); T(clean, "fault 0-99: every stroke has its LED"); T(whole, "fault 0-99 at level 120: not dimmed by the cap");
      led_fault_frame(a, -1, -1, 255); led_fault_frame(b, 100, -1, 255); T(memcmp(a, b, sizeof a) == 0, "out-of-range codes: E alone");
      int all_distinct = 1; static uint8_t fr2[100][LED_N * 3]; for (int c = 0; c < 100; c++) led_fault_frame(fr2[c], c, 50, 255);
      for (int x = 0; x < 100; x++) for (int y = x + 1; y < 100; y++) if (!memcmp(fr2[x], fr2[y], LED_N * 3)) all_distinct = 0;
      T(all_distinct, "codes 0-99 all give distinct frames"); }
    { int c = -1; led_in_t x = {.now_ms = 1000, .woke_ms = 0, .soc_pct10 = 500};
      T(led_pick(&x, &c) == LED_SHOW_SOC && c == 0, "awake, no fault, SOC known: charge");
      x.soc_pct10 = -1; T(led_pick(&x, &c) == LED_OFF, "awake, SOC unknown: off");
      x.fault_code = 15; T(led_pick(&x, &c) == LED_SHOW_FAULT && c == 15, "awake with a fault: fault code wins over the bar");
      x.now_ms = LED_AWAKE_MS - 1; T(led_pick(&x, &c) == LED_SHOW_FAULT, "29.999 s: still awake");
      x.now_ms = LED_AWAKE_MS; T(led_pick(&x, &c) == LED_OFF, "30 s after waking: rail off, even with a fault");
      x.shown_active = true; x.shown_code = 9; T(led_pick(&x, &c) == LED_SHOW_FAULT && c == 9, "button show-last-fault: shown even asleep");
      x.now_ms = 5; x.woke_ms = 4294967000u; x.shown_active = false; x.fault_code = 0; x.soc_pct10 = 10; T(led_pick(&x, &c) == LED_SHOW_SOC, "millisecond wrap: still awake"); }
    printf("led: %d checks, %d failures\n", n_, f_);
    return f_ != 0;
}
