#include "st_boot_aux.h"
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

st_bq_class_t st_bq_class(uint8_t a, uint8_t b, uint8_t c) {
    const uint8_t chg_a = 0x18, chg_b = 0x11, chg_c = 0x10;                 /* COV OCC | OTC UTC | COVL */
    if ((a & (uint8_t)~chg_a) || (b & (uint8_t)~chg_b) || (c & (uint8_t)~chg_c)) return ST_BQ_DSG_FAULT;
    return (a | b | c) ? ST_BQ_CHG_STOP : ST_BQ_NONE;
}
