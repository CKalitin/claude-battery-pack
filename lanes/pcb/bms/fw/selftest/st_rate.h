/* SPI error rate over a sliding 10 s window (spec 5: > 1 % over 10 s). Ten 1 s buckets; st_rate_tick once per second. */
#ifndef ST_RATE_H
#define ST_RATE_H
#include <stdbool.h>
#include <stdint.h>
#define RATE_N 10
typedef struct { uint32_t total[RATE_N], bad[RATE_N]; int i, filled; } st_rate_t;
void st_rate_tick(st_rate_t *r, uint32_t total, uint32_t bad);              /* counts since the last tick */
bool st_rate_bad(const st_rate_t *r);                                       /* true above 1 %, or with no traffic at all in the window once it has filled */
#endif
