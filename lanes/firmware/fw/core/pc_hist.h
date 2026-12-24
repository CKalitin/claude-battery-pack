/* Last 24 h for GET /api/history (spec/history.md, web/api.md): one row a second for 10 min, one a minute for 24 h. Display only, never used by a safety decision.
   A row keeps the two levels a switching load runs at (current, share of time, pair voltages at each), not only a mean, so 0 / 340 W never turns into 170 W.
   Portable, host-tested (sim/test_hist.c). RAM: 600 x 28 B + 1440 x 40 B = 74 kB, lost at a reboot. No time is stored: a row's place in the ring is its time, and a time without data is an empty row. */
#ifndef PC_HIST_H
#define PC_HIST_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#define PC_HIST_NONE   INT16_MIN                                           /* no reading */
#define PC_LVL_BAND_MA 2000                                                /* currents closer than 2 A (26 W) are one level ⚠️ shunt noise not measured */
#define PC_LVL_HOLD_MS 50                                                  /* a new level counts once held this long */
#define PC_LVL_RAMP_MS 1000                                                /* a further change the same way within this is one ramp, not another switch */
#define PC_LVL_CELL_MS 300                                                 /* pair voltages count for a level only this long after a change: the BQ scan lags up to 189 ms (sim/README.md) ⚠️ bench */
/* columns, all int16. Two groups: electrical (both rings), slow (minute ring only) */
enum { PH_MIN, PH_MAX,                                                      /* lowest and highest current seen at any 10 ms sample, 0.1 A, + = discharge */
       PH_LO, PH_HI, PH_SHARE,                                             /* mean current of the low and of the high level, 0.1 A; time at the high level, 0.01 %. Mean current = LO + (HI - LO) x SHARE / 10000, always */
       PH_SW,                                                              /* switches seen; 0 = steady or a slow ramp */
       PH_CL, PH_CH = PH_CL + 4, PH_NE = PH_CH + 4,                         /* pair voltages at the low and at the high level, mV */
       PH_SOC = PH_NE, PH_T, PH_N = PH_T + 5 };                            /* charge 0.1 %; five cell temperatures 0.1 °C */
typedef struct { int16_t v[PH_N]; } pc_row_t;
typedef struct { uint32_t up_s, ms; bool i_ok, c_ok; int ma, cell_mv[4], cell_dc[5], soc10;   /* up_s: s since boot; ms may wrap. cell_dc: PC_T_BAD (-32768) = bad sensor. soc10: 0.1 %, -1 = unknown */
                 bool sw, settled; } pc_sample_t;                           /* the last two are set by pc_mark */
typedef struct { bool have, moving; int level, cand, dir; uint32_t t_cand, t_sw; } pc_mark_t;   /* finds switches */
void pc_mark(pc_mark_t *m, pc_sample_t *s);
#define PC_CLU 8
typedef struct { uint32_t n, nc; int64_t i, c[4]; } pc_clu_t;              /* samples near one current: count, sum; settled voltages: count, sums */
typedef struct { pc_clu_t k[PC_CLU]; int nk, min, max; uint32_t sw, na, ns, nt[5]; int64_t ca[4], soc, t[5]; } pc_acc_t;
typedef struct { int lo, hi, share, c_lo[4], c_hi[4]; } pc_lv_t;           /* mA, 0.01 %, mV or -1 */
void pc_acc_add(pc_acc_t *a, const pc_sample_t *s);
bool pc_acc_levels(const pc_acc_t *a, pc_lv_t *l);                         /* false: no current reading */
typedef struct { int16_t *buf; uint32_t cap, cols, period_s, slot, newest; bool open, any; pc_acc_t acc; } pc_ring_t;   /* slot: being filled (open); newest: last finished (any) */
typedef struct { int16_t sec_buf[600 * PH_NE], min_buf[1440 * PH_N]; pc_ring_t sec, min; pc_mark_t mark; } pc_hist_t;
typedef bool (*pc_emit_t)(void *ctx, const char *s, size_t n);               /* false: the reader is gone or too slow, stop here */
typedef struct { void (*lock)(void *), (*unlock)(void *); pc_emit_t emit; void *ctx; } pc_io_t;   /* the lock is held only while a row is copied, never during emit */
void pc_hist_init(pc_hist_t *h);
void pc_hist_add(pc_hist_t *h, pc_sample_t *s);                            /* every core tick */
pc_row_t pc_hist_row(const pc_ring_t *r, uint32_t slot);                   /* empty when the ring doesn't hold that slot */
/* span_s <= 600: 1 s rows, else 1 min rows, up to 24 h. unix_now: 0 = clock unknown. Header (PC_HDR) then rows, little endian, oldest first, unfinished period left out. */
void pc_hist_bin(const pc_hist_t *h, uint32_t up_now, uint32_t unix_now, uint32_t span_s, uint16_t boot, const pc_io_t *io);
/* the first format (JSON columns, 10 s or 1 min means): kept until the new page replaces the old one */
void pc_hist_json(const pc_hist_t *h, uint32_t up_now, uint32_t span_s, const pc_io_t *io);
#define PC_HDR 24                                                          /* bytes: magic[4], period_s u32, up of the first row u32, up_now u32, unix_now u32, row bytes u16, boot u16 */
void pc_hdr(uint8_t b[PC_HDR], const char *magic, uint32_t period_s, uint32_t up0, uint32_t up_now, uint32_t unix_now, uint16_t row, uint16_t boot);
int64_t pc_rdiv(int64_t a, int64_t b);                                     /* a / b to nearest, half away from zero; b > 0 */
#endif
