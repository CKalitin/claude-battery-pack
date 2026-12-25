/* The GV14 opened against charge current: found, counted, and closing blocked until the contactor has been measured, unless the charger relay was shown to open too (runtime-safety.md §5a; ops, 2026-12-24 and 25).
 * Portable C, host-tested (sim/test_lock.c). Runs after the outputs are written, so it never delays an opening. Main task only; copies for the website. */
#ifndef PC_LOCK_H
#define PC_LOCK_H
#include <stddef.h>
#include "pack_core.h"
#define PC_LOCK_VERSION  2
#define PC_LOCK_BACK_MS  1000       /* a shunt reading older than this says nothing about the opening. Some faults are seen only after the contacts have opened by themselves (E_BQ, a BQ reset, X1b: about 0.6 s later), so for a fault anything in this time counts. Not for E_TEMP and the openings in order: there the relay opens first */
#define PC_LOCK_UNKNOWN  INT32_MIN  /* no reading: never shown as 0 */
#define PC_LOCK_APART_MV 1500       /* AC_SENSE and LOAD+ sit on the two sides of the charger relay: closed, they read the same. Further apart than this: open. PACK is off by up to 0.5 V, AC_SENSE by 0.1 V, so 1.5 V leaves room ⚠️ our choice */
#define PC_LOCK_SEE_MS   250        /* ... for this long: LOAD+ is a PACK scan, up to 189 ms old, and AC_SENSE is not */
#define PC_LOCK_MANY     5          /* healthy openings against charge current until the page asks for a measurement (ops) */
#define PC_LOCK_RETRY_MS 60000      /* flash refused the record: next try */
/* bench measurement on the contactor taken out (gv14-driver.md section 14): GIGAVAC's sheet allows 0.4 mOhm, 0.3 typical; under 0.05 mOhm the meter isn't on both studs (coordinator's choice). 9.5 A: a 10 A supply may read 9.9 A */
#define PC_LOCK_MAX_UOHM 400
#define PC_LOCK_MIN_UOHM 50
#define PC_LOCK_MIN_MA   9500
#define PC_LOCK_MAX_MA   40000
enum { PC_LOCK_BY_ORDER = 0, PC_LOCK_BY_UV = 253, PC_LOCK_BY_OC = 254, PC_LOCK_BY_RESTART = 255 };   /* why it opened; 1 to 252: the fault code */
#define PC_LOCK_BEFORE   0x100      /* v[3]: relay coil node read driven at the opening */
#define PC_LOCK_AFTER    0x200      /* ... and afterwards */
#define PC_LOCK_OK       0x400      /* the relay was shown to open: counted, no lock */
#define PC_LOCK_TOCHECK  0x800      /* not known: looked at before the next close */
#define PC_LOCK_MEASURED 0x10000    /* v = {microvolts, mA, microohms, this}: the lock was cleared with this measurement */
enum { PC_LOCK_NO = 0, PC_LOCK_ON = 1, PC_LOCK_CHECK = 2 };          /* b.on */
typedef struct { uint32_t version, on, count, healthy; int32_t max_ma, v[4]; uint32_t crc; } pc_lock_blob_t;   /* v = {charge mA (+ into the pack), age of that reading ms, LOAD+ mV, reason and relay node}; count (locks) and max_ma are never reset, healthy (openings with the relay shown open) by a measurement */
typedef struct pc_lock_s {
    pc_lock_blob_t b; bool bad, dirty, tried, ev; uint32_t t_try;     /* bad: the record can't be read, locked; dirty: not in flash yet; ev: b.v waits for the log */
    bool have; int ma; uint32_t t_ma;                                /* last valid shunt reading while closed, or in the pass that opened */
    bool fed; int fed_ma; uint32_t t_fed;                            /* last pass with the GV14 commanded on and the charger feeding */
    bool drv; uint32_t t_drv;                                        /* relay node last read driven */
    int wait; uint32_t t_open, t_rly; int32_t v[4];                  /* 1: the relay is judged 50 ms after its command (t_rly: last commanded on); 2: LOAD+ decides, relay opened first; 3: current with the relay long off, locks; 4: 1 was good or unknown, LOAD+ has the last word */
    int see; uint32_t t_see;                                         /* to be checked: 1 relay contacts read open, 2 they don't although LOAD+ is up */
} pc_lock_t;
typedef struct { uint32_t magic; int32_t ma; uint32_t chk; } pc_lock_rtc_t;   /* RAM that outlives a crash: the charger is feeding now */
typedef struct { uint32_t now_ms; bool was_on, on, rly_on, driven, shunt_ok, sample_ok, pre; int ma, load_mv, bplus_mv, ac_mv, by; } pc_lock_in_t;   /* was_on, on: GV14_EN before and after this pass; rly_on: charger relay commanded before it; pre: precharge runs; ac_mv < 0: no reading; by: reason */
void pc_lock_init(pc_lock_t *l, const void *raw, size_t len, bool never);     /* never: flash says for certain that no record was ever written. Anything else that isn't a good record locks */
void pc_lock_restart(pc_lock_t *l, pc_lock_rtc_t *r);                         /* at a start, after init: did it crash while the charger was feeding? Both outputs dropped together then, and nobody saw how it ended: to be checked */
void pc_lock_step(pc_lock_t *l, const pc_lock_in_t *in, pc_lock_rtc_t *r);    /* every pass, after the outputs */
bool pc_lock_due(const pc_lock_t *l, uint32_t now);                           /* write b to flash now (outputs off) */
const pc_lock_blob_t *pc_lock_seal(pc_lock_blob_t *b);
void pc_lock_saved(pc_lock_t *l, bool ok, uint32_t now);
typedef enum { PC_OHM_OK = 0, PC_OHM_AMPS, PC_OHM_METER, PC_OHM_HIGH } pc_ohm_t;
pc_ohm_t pc_lock_judge(uint32_t uv, uint32_t ma);
uint32_t pc_lock_uohm(uint32_t uv, uint32_t ma);                              /* rounded up */
bool pc_lock_measure(const pc_lock_t *l);                                     /* a measurement is taken: locked, or due after PC_LOCK_MANY */
bool pc_lock_clear(pc_lock_t *l, uint32_t uv, uint32_t ma, bool (*save)(const pc_lock_blob_t *b), const char **why);   /* cleared only once it is in flash */
const char *pc_lock_by(int32_t v3);                                          /* the reason in words */
uint32_t pc_crc32(const void *p, size_t n);
#endif
