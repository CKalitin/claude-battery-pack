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
/* 3x5 glyphs, one byte per row (bit 2 = left), top row first */
static const uint8_t GLYPH[11][5] = {
    {7, 5, 5, 5, 7}, {2, 6, 2, 2, 7}, {7, 1, 7, 4, 7}, {7, 1, 7, 1, 7}, {5, 5, 7, 1, 1},
    {7, 4, 7, 1, 7}, {7, 4, 7, 5, 7}, {7, 1, 1, 1, 1}, {7, 5, 7, 5, 7}, {7, 5, 7, 1, 7}, {7, 4, 6, 4, 7}};   /* 0-9, E */
#define LED_COLS 21
static int16_t s_at[LED_ROWS][LED_COLS]; static int s_at_ok;
static void at_init(void) { if (s_at_ok) return; for (int k = 0; k < LED_ROWS; k++) for (int j = 0; j < LED_COLS; j++) s_at[k][j] = -1; for (int i = 0; i < LED_N; i++) s_at[LED_MAP[i][0]][LED_MAP[i][1]] = (int16_t)i; s_at_ok = 1; }
/* glyph g with its top-left font cell at (cx, cy); cy counts font cells down from the top row */
static void glyph(uint8_t *p, int g, int cx, int cy, uint8_t level) {
    for (int r = 0; r < 5; r++) for (int col = 0; col < 3; col++) if (GLYPH[g][r] & (4 >> col))
        for (int dk = 0; dk < 2; dk++) for (int dj = 0; dj < 2; dj++) {
            const int k = LED_ROWS - 1 - 2 * (cy + r) - dk, j = 2 * (cx + col) + dj;
            if (k < 0 || k >= LED_ROWS || j < 0 || j >= LED_COLS) continue;
            const int i = s_at[k][j]; if (i >= 0) p[3 * i + 1] = level;   /* R only */
        }
}
uint32_t led_fault_frame(uint8_t *p, int code, uint8_t level) {
    /* The middle rows (k 8-24) have gaps for the panel's lettering, so the code goes in the clean top rows (k 24-33) and "E" in the
       bottom rows (k 0-9); red alone already says "fault". Glyph rows: top cell cy = 0 is k 33/32. */
    at_init(); memset(p, 0, 3 * LED_N);
    if (code >= 0 && code <= 99) {
        if (code >= 10) { glyph(p, code / 10, 1, 0, level); glyph(p, code % 10, 6, 0, level); }
        else glyph(p, code, 4, 0, level);
    }
    glyph(p, 10, 4, 12, level);                                  /* E: rows k 9..0 */
    return led_limit(p, LED_N, LED_CAP_TYP_MA);
}
led_mode_t led_pick(const led_in_t *in, int *code) {
    *code = 0;
    if (in->shown_active) { *code = in->shown_code; return LED_SHOW_FAULT; }   /* FW-2 B: a short press in a fault shows the last fault for 5 s */
    if (in->now_ms - in->woke_ms >= LED_AWAKE_MS) return LED_OFF;
    if (in->fault_code) { *code = in->fault_code; return LED_SHOW_FAULT; }
    return in->soc_pct10 >= 0 ? LED_SHOW_SOC : LED_OFF;
}
