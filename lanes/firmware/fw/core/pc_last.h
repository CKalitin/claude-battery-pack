/* Which faults go into the log, and which one nobody has dealt with, so the dashboard can still name it after a power cycle (runtime-safety.md §5, X1b).
 * Log and display only: nothing that closes, clears or trips reads it. Portable, host-tested (sim/test_last.c). */
#ifndef PC_LAST_H
#define PC_LAST_H
#include <string.h>
#include "selftest.h"
#include "st_log.h"
#define PC_LAST_OK_MS 60000u    /* ⚠️ default: closed this long without a fault = every older fault is dealt with */
#define PC_LAST_BIT(c) (1u << (c))
/* A "dealt with" log entry has code 0 (E_NONE) and v[0] = the fault codes it covers, one bit each (-1 = all). It covers only entries older than itself.
   seen: codes logged since the last successful clear (or the start). Each is logged once, and the next clear covers them all.
   done: codes dealt with but not written yet. Lost with the power, the fault is simply named once more */
typedef struct { st_code_t code; uint32_t seen, done; bool closed; uint32_t t; } pc_last_t;   /* code: what to show, E_NONE = nothing. Zeroed = start */
static inline bool pc_last_fuse(st_code_t c) { return c == E_DROP || c == E_CLOSE; }   /* a blown inverter fuse is one possible cause: comes with advice, and goes before newer faults */
void pc_last_load(pc_last_t *n, st_log_t *l);                        /* at boot. Reads the log: not from the 10 ms tick */
/* What to log now, E_NONE = nothing new. One code at a time: pc_last_st is asked again until E_NONE. */
st_code_t pc_last_st(const pc_last_t *n, const st_report_t *r, st_code_t mon);              /* the self-test's latch, whoever set it (st_link doesn't log), then mon = what st_monitor found */
st_code_t pc_last_core(const pc_last_t *n, const st_report_t *r, bool fault, st_code_t c);  /* the core's fault c, if it is in FAULT. Its E_BOOT only repeats a self-test latch, which pc_last_st logs */
st_code_t pc_last_show(const st_report_t *r, bool fault, st_code_t c);  /* standing fault for the front display and the short press: the self-test's latch, else the core's c. The core's E_DROP or E_CLOSE goes first, except before E_X2 */
bool pc_last_bq(uint8_t was[3], const uint8_t ss[3], bool dsg, bool ok); /* true = print Safety Status: it changed while a discharge-side BQ fault stands. ok = it could be read */
void pc_last_fault(pc_last_t *n, st_code_t c);                       /* c has just been logged. Reads nothing: a trip may still be under way */
void pc_last_dealt(pc_last_t *n, st_log_t *l);                       /* a successful clear (long press or website), before the self-test that follows it. Reads the log */
void pc_last_tick(pc_last_t *n, uint32_t now_ms, bool closed);       /* every core tick; closed = PC_CLOSED. Writes nothing */
void pc_last_write(pc_last_t *n, st_log_t *l, uint32_t time_s);      /* one flash write when done is set, tried once. The caller makes sure every output is off */
#endif
