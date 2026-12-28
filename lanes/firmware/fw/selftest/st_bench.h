/* Counting for two bench commands of the bring-up console (spec: ../spec/bringup-fw.md): `shunt rate` and `shut time`. Plain C, no hardware, no printing. */
#ifndef ST_BENCH_H
#define ST_BENCH_H
#include <stdbool.h>
#include <stdint.h>
/* shunt rate: every read lands in exactly one of good, crc, missing */
#define SR_PER_MIN 6000                                                     /* one read every 10 ms, as the pack build's loop */
typedef enum { SR_GOOD = 0, SR_CRC, SR_MISSING } sr_kind_t;
typedef enum { SR_PASS = 0, SR_FAIL, SR_STOPPED } sr_verdict_t;
typedef struct { uint32_t tried, good, crc, missing, same, jumps; int32_t lo, hi; uint8_t cnt; int64_t t_first, t_last, t_cnt, still_us, gap_us; } sr_t;
sr_kind_t sr_kind(bool driver_ok, const uint8_t rx[8]);                    /* driver_ok: what the pack build's shunt function answered; rx: the bytes it saw */
void sr_add(sr_t *s, int64_t t_us, bool driver_ok, const uint8_t rx[8], int32_t ma);
int64_t sr_mean_us(const sr_t *s);                                          /* real mean time between two reads, 0 under two reads */
sr_verdict_t sr_verdict(const sr_t *s, uint32_t planned, bool stopped);    /* PASS: full length, >= 99 % of the planned reads, no bad CRC, no missing reply */
/* shut time, shut reg2off: the coil node, sampled every 1 ms from the rising edge of RST_SHUT */
#define SC_N 20                                                             /* changes and sends kept; the rest are counted */
#define SC_MS 5000
typedef struct { int n; int64_t t0, last, gap_us, t[SC_N]; bool any, on, first, v[SC_N]; } sc_t;     /* n: changes; first: the state at the edge */
void sc_add(sc_t *s, int64_t t_us, bool on);                                /* t0 set by the caller */
int64_t sc_off_after(const sc_t *s, int64_t t_us);                          /* us from t_us to the coil's next release, -1 = none seen */
#endif
