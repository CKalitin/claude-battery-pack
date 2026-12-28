#include "pc_led.h"
static uint32_t lit_ua(const uint8_t *p, int n) { uint32_t s = 0; for (int i = 0; i < 3 * n; i++) s += p[i]; return (uint32_t)((uint64_t)s * LED_FULL_UA / 255u); }
uint32_t led_frame_ua(const uint8_t *p, int n) { return (uint32_t)n * LED_IDLE_UA + lit_ua(p, n); }
uint32_t led_limit(uint8_t *p, int n, uint32_t cap_ma) {
    const uint64_t cap = (uint64_t)cap_ma * 1000u, idle = (uint64_t)n * LED_IDLE_UA;
    uint64_t lit = lit_ua(p, n);
    if (idle + lit <= cap || lit == 0) return (uint32_t)(idle + lit);   /* a black frame can only draw idle: nothing to scale (and no divide by 0) */
    const uint64_t budget = cap > idle ? cap - idle : 0;
    const uint32_t f = (uint32_t)((budget << 16) / lit);                 /* < 1 in 1/65536: one 64-bit division, not one per colour (1851 of them) */
    for (int i = 0; i < 3 * n; i++) p[i] = (uint8_t)(p[i] * f >> 16);    /* floor: never above the budget */
    return led_frame_ua(p, n);
}
#include "led_map.h"
#include <string.h>
_Static_assert(LED_MAP_N == LED_N, "led_map.h and LED_N disagree");
_Static_assert(LED_MATRIX_FIRST + LED_MATRIX_N == LED_N && LED_SLOT_FIRST + LED_SLOT_N == LED_MATRIX_FIRST, "top row, then matrix");
static void charge_px(uint8_t *p, int i, int on, bool amber, uint8_t level) {   /* on = this LED's share, in 1/256 */
    if (on <= 0) return;
    const uint8_t v = (uint8_t)(on >= 256 ? level : level * on / 256);
    p[3 * i + 0] = amber ? (uint8_t)(v / 2) : v;               /* G */
    p[3 * i + 1] = v;                                          /* R */
    p[3 * i + 2] = amber ? 0 : v;                              /* B */
}
static void slot_bar(uint8_t *p, int soc) {                    /* the top row */
    if (soc > 100) soc = 100;
    for (int i = 0; i < LED_SLOT_N; i++) charge_px(p, LED_SLOT_FIRST + i, soc * LED_SLOT_N * 256 / 100 - LED_SLOT[i] * 256, soc < 15, LED_SLOT_LEVEL);
}
static uint32_t cap_frame(uint8_t *p) {                        /* the top row keeps its brightness at any charge; the matrix gets the rest of the cap */
    const uint32_t slot_ma = led_frame_ua(p + 3 * LED_SLOT_FIRST, LED_SLOT_N) / 1000u + 1u;
    led_limit(p + 3 * LED_MATRIX_FIRST, LED_MATRIX_N, LED_CAP_TYP_MA - slot_ma);
    return led_limit(p, LED_N, LED_CAP_TYP_MA);                /* the whole frame, whatever happened above */
}
/* 3x5 glyphs, one byte per row (bit 2 = left), top row first */
static const uint8_t GLYPH[11][5] = {
    {7, 5, 5, 5, 7}, {2, 6, 2, 2, 7}, {7, 1, 7, 4, 7}, {7, 1, 7, 1, 7}, {5, 5, 7, 1, 1},
    {7, 4, 7, 1, 7}, {7, 4, 7, 5, 7}, {7, 1, 1, 1, 1}, {7, 5, 7, 5, 7}, {7, 5, 7, 1, 7}, {7, 4, 6, 4, 7}};   /* 0-9, E */
#define LED_COLS 21
static int16_t s_at[LED_ROWS][LED_COLS]; static int s_at_ok;   /* chain index of a node, -1 = no LED */
static void at_init(void) { if (s_at_ok) return; for (int k = 0; k < LED_ROWS; k++) for (int j = 0; j < LED_COLS; j++) s_at[k][j] = -1; for (int i = 0; i < LED_MATRIX_N; i++) s_at[LED_MATRIX[i][0]][LED_MATRIX[i][1]] = (int16_t)(LED_MATRIX_FIRST + i); s_at_ok = 1; }
/* Glyph rows are 2 or 1 LEDs high, so a fault digit fits the 8 rows and the "E" and the charge digits the 7 rows that have no gap for the panel's lettering
   (k 25-32 and 1-7; the test checks that every stroke has its LED). */
static const uint8_t H_DIGIT[5] = {2, 1, 2, 1, 2}, H_LOW[5] = {2, 1, 1, 1, 2};
typedef enum { RED, WHITE, AMBER } ink_t;
static void glyph(uint8_t *p, int g, int j0, int top, const uint8_t h[5], uint8_t level, ink_t ink) {   /* top left corner at column j0, row top */
    for (int r = 0, k = top; r < 5; k -= h[r++]) for (int d = 0; d < h[r]; d++) for (int x = 0; x < 6; x++) if (GLYPH[g][r] & (4 >> x / 2)) {
        const int kk = k - d, j = j0 + x; if (kk < 0 || kk >= LED_ROWS || j < 0 || j >= LED_COLS) continue;
        const int i = s_at[kk][j]; if (i < 0) continue;
        if (ink == RED) p[3 * i + 1] = level; else charge_px(p, i, 256, ink == AMBER, level);
    }
}
uint32_t led_soc_frame(uint8_t *p, int soc, uint8_t level) {
    at_init(); memset(p, 0, 3 * LED_N);
    if (soc < 0) return led_frame_ua(p, LED_N);
    if (soc > 100) soc = 100;
    slot_bar(p, soc);
    const ink_t ink = soc < 15 ? AMBER : WHITE;
    if (soc == 100) { glyph(p, 1, 0, 7, H_LOW, level, ink); glyph(p, 0, 7, 7, H_LOW, level, ink); glyph(p, 0, 14, 7, H_LOW, level, ink); }
    else if (soc >= 10) { glyph(p, soc / 10, 3, 7, H_LOW, level, ink); glyph(p, soc % 10, 12, 7, H_LOW, level, ink); }
    else glyph(p, soc, 8, 7, H_LOW, level, ink);
    return cap_frame(p);
}
uint32_t led_fault_frame(uint8_t *p, int code, int soc, uint8_t level) {
    at_init(); memset(p, 0, 3 * LED_N);
    if (soc >= 0) slot_bar(p, soc);
    if (code >= 10 && code <= 99) { glyph(p, code / 10, 3, 32, H_DIGIT, level, RED); glyph(p, code % 10, 12, 32, H_DIGIT, level, RED); }
    else if (code >= 0 && code <= 9) glyph(p, code, 8, 32, H_DIGIT, level, RED);
    glyph(p, 10, 8, 7, H_LOW, level, RED);
    return cap_frame(p);
}
led_mode_t led_pick(const led_in_t *in, int *code) {
    *code = 0;
    if (in->shown_active) { *code = in->shown_code; return LED_SHOW_FAULT; }   /* FW-2 B: a short press in a fault shows the last fault for 5 s */
    if (in->now_ms - in->woke_ms >= LED_AWAKE_MS) return LED_OFF;
    if (in->fault_code) { *code = in->fault_code; return LED_SHOW_FAULT; }
    return in->soc_pct10 >= 0 ? LED_SHOW_SOC : LED_OFF;
}
