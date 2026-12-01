#include "st_rate.h"
void st_rate_tick(st_rate_t *r, uint32_t total, uint32_t bad) { r->i = (r->i + 1) % RATE_N; const int k = r->i; if (r->filled < RATE_N) r->filled++; r->total[k] = total; r->bad[k] = bad > total ? total : bad; }
bool st_rate_bad(const st_rate_t *r) {
    uint64_t t = 0, b = 0; for (int k = 0; k < RATE_N; k++) { t += r->total[k]; b += r->bad[k]; }
    if (t == 0) return r->filled >= RATE_N;                                      /* silence is a fault, not health */
    return b * 100 > t;
}
