#include "st_boot_aux.h"
#include <limits.h>
#include <string.h>
static uint32_t sum(const st_br_t *s) { uint32_t x = BR_MAGIC; for (int i = 0; i < BR_N; i++) x = x * 31u + (uint32_t)s->t[i] + (uint32_t)(s->t[i] >> 32) * 7u; return x; }
int st_br_boot(st_br_t *s, bool power_on, bool brown_out, uint64_t now_us) {
    if (!now_us) now_us = 1;                                                                                          /* 0 marks an empty slot */
    if (power_on || s->magic != BR_MAGIC || s->sum != sum(s)) { memset(s, 0, sizeof *s); s->magic = BR_MAGIC; }      /* garbage after a power loss is an empty record, not a count */
    for (int i = 0; i < BR_N; i++) if (s->t[i] > now_us) s->t[i] = 0;                                                 /* the clock restarted: those stamps mean nothing */
    if (brown_out) { for (int i = BR_N - 1; i > 0; i--) s->t[i] = s->t[i - 1]; s->t[0] = now_us; }
    int n = 0; for (int i = 0; i < BR_N; i++) n += s->t[i] && now_us - s->t[i] < BR_WINDOW_US;
    s->sum = sum(s); return n;
}
int st_adc_two(int (*rd)(void *c, int range), void *c) { const int a = rd(c, 1); return a < 1500 ? a : rd(c, 2); }
uint8_t st_inputs_from_pins(bool sns_gv14, bool sns_rly, bool led_flt, bool inv_state, bool gv14_en) {
    return (uint8_t)((!sns_gv14 ? IN_SNS_GV14 : 0) | (!sns_rly ? IN_SNS_RLY : 0) | (led_flt ? IN_LED_FLT_N : 0) | (!inv_state ? IN_INV_STATE : 0) | (gv14_en ? IN_GV14_EN_RB : 0));
}
bool st_read16(bool (*rd)(uint8_t a, uint8_t *v), uint8_t a, int *v) {
    uint8_t lo, hi, h2; if (!rd((uint8_t)(a + 1), &hi)) return false;
    for (int k = 0; k < 3; k++, hi = h2) {                                    /* high, low, high: the same high byte on both sides = one value. The BQ writes a new one at most every 63 ms, a round takes under 1 ms */
        if (!rd(a, &lo) || !rd((uint8_t)(a + 1), &h2)) return false;
        if (h2 == hi) { *v = (int16_t)(lo | hi << 8); return true; }
    }
    return false;
}
bool st_shut_edge(st_shut_t *s, bool want, bool bq_ok, bool coil_on, bool pressed, uint32_t now_ms) {
    if (!want) { if (bq_ok) s->sent = false; return false; }                  /* the BQ answers again: the next request is a new one */
    const bool go = coil_on ? !s->sent || now_ms - s->t >= ST_SHUT_GAP_MS     /* coil on, contactor closed: from normal mode an edge opens it, TS2 low or not, and it can't close anything */
                            : !s->sent && !pressed;                           /* coil off: once, and never with TS2 low */
    if (go) { s->sent = true; s->t = now_ms; }
    return go;
}
static bool coil_on(const st_hal_t *h) { return !(h->inputs(h->ctx) & IN_SNS_GV14); }
bool st_x2_step(st_shut_t *s, const st_hal_t *h, bool bq_ok, uint32_t now_ms) {
    if (!coil_on(h)) { if (bq_ok) s->sent = false; return false; }
    const bool sent = h->reg2(h->ctx, false);
    if (sent) { h->delay_ms(h->ctx, ST_REG2_DROP_MS); if (!coil_on(h)) return false; }
    if (s->sent && (sent || now_ms - s->t < ST_SHUT_GAP_MS)) return false;
    s->sent = true; s->t = now_ms; return true;
}
int st_ms_since(int64_t now_us, int64_t t0_us) { const int64_t ms = (now_us - t0_us) / 1000; return ms < INT_MAX ? (int)ms : INT_MAX; }

st_bq_class_t st_bq_class(uint8_t a, uint8_t b, uint8_t c) {
    const uint8_t chg_a = 0x18, chg_b = 0x11, chg_c = 0x10;                 /* COV OCC | OTC UTC | COVL */
    if ((a & (uint8_t)~chg_a) || (b & (uint8_t)~chg_b) || (c & (uint8_t)~chg_c)) return ST_BQ_DSG_FAULT;
    return (a | b | c) ? ST_BQ_CHG_STOP : ST_BQ_NONE;
}
