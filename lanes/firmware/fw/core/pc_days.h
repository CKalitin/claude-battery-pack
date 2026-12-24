/* Two weeks for GET /api/history?days=14 (spec/history.md, web/api.md): one 48-byte record every 10 min, kept through a reboot. Display only, never used by a safety decision.
   Records wait in RAM while an output is on and go to a flash log only when the caller says so (outputs off: a flash write stalls both cores).
   No ESP calls: pc_days_op says what to erase or write, the caller does it (esp/main/hist_esp.c). Host-tested (sim/test_days.c). */
#ifndef PC_DAYS_H
#define PC_DAYS_H
#include "pc_hist.h"
#define PC_DAYS_SLOT_S   600u
#define PC_DAYS_QUEUE    288                                               /* 2 days in RAM (13.8 kB): a contactor closed for longer loses the oldest, which shows as a gap */
#define PC_DAYS_SECTOR   4096u
#define PC_DAYS_PER_SEC  (PC_DAYS_SECTOR / 48u)                            /* 85 records in a sector, 16 bytes unused */
#define PC_DAYS_U16_NONE 0xFFFFu
#define PC_DAYS_WH       50                                                /* records per Wh: 20 mWh each */
#define PC_DAYS_BIN_W    50                                                /* power levels of 50 W: 0-50 ... 450-500, over 500 */
#define PC_DAYS_BINS     11
#define PC_DAYS_PEAK_MS  500u                                              /* peak power = highest mean over 0.5 s: no inrush spike, yet a load on for 1 s is seen in full */
#define PC_DAYS_GAP_MS   2000u                                             /* a longer gap between samples is not integrated (as pc_ledger) */
#define PC_UNIX_MIN      1796083200u                                       /* 2026-12-01: an earlier clock is wrong */
#define PC_UNIX_MAX      4102444800u                                       /* 2100-01-01 */
typedef struct {                                                           /* little endian, no padding; the same bytes in flash and on the wire */
    uint32_t up_s, unix_s;                                                 /* first second covered: since boot, and as unix time (0 = clock unknown) */
    uint16_t boot, cov_s;                                                  /* boot number; seconds the energy was measured for: current and voltage both good (600 = no gap, up to 2 s either way at a gap) */
    uint16_t out, in;                                                      /* energy out and in, 20 mWh each */
    uint16_t peak_w, peak_at_s;                                            /* highest power out over 0.5 s, W, and when (s after up_s) */
    uint16_t soc10; int16_t tmax_dc;                                       /* mean charge 0.1 % (0xFFFF unknown); hottest cell 0.1 °C (PC_HIST_NONE none) */
    int16_t lo_da, hi_da; uint16_t v_lo, v_hi, share, sw;                  /* the two levels as in pc_hist.h: current 0.1 A (PC_HIST_NONE none), pack mV at each (0xFFFF none), time at the high one 0.01 %, switches */
    uint8_t bin[PC_DAYS_BINS - 1];                                         /* share of `out` spent at 50-100, 100-150 ... over 500 W, 1/255, rounded down; what is missing to 255 is 0-50 W */
    uint16_t crc;                                                          /* CRC-16 over all before it; the start value holds the format version */
} pc_day_t;
_Static_assert(sizeof(pc_day_t) == 48 && offsetof(pc_day_t, crc) == 46, "fixed layout");
typedef struct { uint32_t magic, head, n, check; pc_day_t r[PC_DAYS_QUEUE]; } pc_days_q_t;   /* in RAM that a reset without power loss keeps; head = oldest */
typedef struct {
    pc_days_q_t *q; const uint8_t *log; uint32_t nsec, sec, pos; int fails; bool stopped;   /* log: the flash as memory; sec, pos: next free record; nsec 0 = no log; stopped: no more writing until the next boot, reading goes on */
    uint16_t boot; uint32_t unix0;                                         /* unix time at boot, 0 = unknown */
    bool open, have; uint32_t slot, up0, up_last, cov, t_ms; pc_acc_t acc; int tmax;
    int64_t out, in, bin[PC_DAYS_BINS];                                    /* µW·ms (mA x mV x ms) */
    int64_t pk_sum; uint32_t pk_n, pk_t, pk_up; int peak_w; uint32_t peak_up;
} pc_days_t;
typedef struct { bool erase; uint32_t off; const void *src; uint32_t len; } pc_days_op_t;
void pc_days_init(pc_days_t *d, pc_days_q_t *q, const uint8_t *log, uint32_t bytes);   /* finds the end of the log, takes over what waits in q */
void pc_days_add(pc_days_t *d, const pc_sample_t *s);                      /* every core tick, after pc_hist_add (which marks switches) */
void pc_days_seal(pc_days_t *d);                                           /* end the record now (before SHUTDOWN) */
bool pc_days_clock(pc_days_t *d, uint32_t up_s, uint32_t unix_s);          /* the browser's time; the last one wins, for this whole boot. false: not plausible */
uint32_t pc_days_unix(const pc_days_t *d, uint32_t up_s);                  /* 0 = unknown */
/* One flash job at a time (an erase, or a write of one record), only while every output is off. After it, pc_days_done(d, no error); the log is read back there. */
bool pc_days_op(pc_days_t *d, pc_days_op_t *op);
void pc_days_done(pc_days_t *d, const pc_days_op_t *op, bool ok);
/* header "PCD1" (its third field: 1 = new records are not saved to flash), then records, oldest first, with unix_s filled in for every record whose boot had a clock at some time. Older than `days` left out (when dated). */
void pc_days_bin(const pc_days_t *d, uint32_t up_now, uint32_t days, const pc_io_t *io);
#endif
