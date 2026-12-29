/* BMS rev B self-test skeleton. Spec: ../../../pcb/bms/design/selftest-spec.md (2026-11-30). Hardware behind st_hal_t; nothing here touches a register.
   Not run on hardware. Thresholds marked TBD need the bench. */
#ifndef SELFTEST_H
#define SELFTEST_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
/* B+ for every comparison with LOAD+: the sum of the cells (TI: +-10 mV each), never the BQ's stack reading 0x34 (+-0.5 V, like LOAD+ itself). -1 = a cell has no reading:
   0 or less, or over what the BQ measures (TRM 4.1: 5.5 V). A missing cell would make the sum small, and a small B+ makes "LOAD+ has reached B+" true: the caller must fail then */
static inline int st_bplus_mv(const int c[4]) { int s = 0; for (int i = 0; i < 4; i++) { if (c[i] <= 0 || c[i] > 5500) return -1; s += c[i]; } return s; }
/* The sum is only as good as every single cell, so it must agree with the stack reading. TI's limits (SLUSE13B): stack +-500 mV, cells 4 x +-10 mV, rounding 10 mV: 550 mV with the pack
   at rest (570 below 0 and above 60 C, +-15 mV each there), so 600. A cell wrong by 1.15 V or more is always seen, with an exact stack reading from 0.6 V. With current the two also differ because they are read up to 252 ms apart */
#define ST_SUM_GAP_MV 600
static inline bool st_sum_ok(int bp, int stack) { return bp >= 0 && bp - stack <= ST_SUM_GAP_MV && stack - bp <= ST_SUM_GAP_MV; }
static inline int st_bref_mv(const int c[4], int stack) { const int bp = st_bplus_mv(c); return st_sum_ok(bp, stack) ? bp : stack; }   /* where a wrong cell must not decide: the stack reading then */
#define ST_PUMP_REARM_MS 20   /* precharge pump re-arm, for the self-test and the core (PC_PUMP_REARM_MS, asserts in pack_core.h). A burst lasts 45 ms and nothing is queued behind it:
                                 at 40 (until 2026-12-24) one late 10 ms tick left a gap in the pump, at 30 two did. A multiple of 10: the self-test counts 10 ms steps */

typedef enum { ST_NOT_TESTED = 0, ST_PASS, ST_FAIL } st_result_t;           /* zero value is "not tested": never a pass by accident */
#define ST_CHECKS(X) X(B0) X(B1a) X(B1) X(B2) X(G0) X(G1) X(G2) X(G3) X(G4) X(C0) X(C1) X(C2) X(C3) X(C4) X(B1b) X(P1) X(P2) X(P4) X(P3) X(L1) X(P4L) X(V1) X(I1r) X(M1) X(M2)
typedef enum {
#define X(n) ST_##n,
    ST_CHECKS(X)
#undef X
    ST_COUNT
} st_id_t;

/* latched fault codes; the first one wins and stays */
typedef enum { E_NONE = 0, E_BOOT, E_OTP_REG2, E_OTP, E_RANGE, E_REG2, E_GV14, E_RLY, E_GPO, E_PRE, E_LED, E_INV, E_I1R, E_IMD, E_X2, E_WELD, E_BQ, E_SPI, E_PUMP, E_SHUNT, E_OC, E_PRE_OPEN, E_CLOSE, E_DROP, E_TEMP, E_CHG, E_GV_CHG /* no fault: the GV14 opened against charge current (core/pc_lock) */, E_STEP /* no fault: the first-use step changed; v = new, old, 1 = by a restart */, E_COUNT } st_code_t;

typedef enum { OUT_GV14_EN = 1, OUT_DDSG_HI = 2, OUT_CHG_RLY_EN = 4, OUT_DCHG_HI = 8, OUT_Q901 = 16, OUT_PUMP_RUN = 32, OUT_PUMP_STATIC = 64 } st_out_t;
typedef enum { IN_SNS_GV14 = 1, IN_SNS_RLY = 2, IN_LED_FLT_N = 4, IN_INV_STATE = 8 /* set = INV_STATE pin LOW = K1101 SET = inverter remote OFF (inverter-remote.md) */, IN_GV14_EN_RB = 16 } st_in_t;

typedef struct {
    int pack_mv, load_mv, cell_mv[4], reset_brownouts;                      /* brown-outs in the last 60 s */
    int ntc_mv[6];                                                          /* 3 BQ, 2 ESP, TH1301 */
    int imd_ppm_from_r0;                                                    /* deviation of r from the stored r0, 1e-6; INT32_MAX = uncalibrated */
    bool rail_3v3_ok, ac_hum_60hz, on_charger;
} st_sample_t;

typedef struct {
    void *ctx;
    bool (*otp_read)(void *, uint16_t addr, uint16_t *val);                 /* false = CRC or link error */
    uint16_t (*otp_expect)(void *, size_t i, uint16_t *addr);               /* returns the i-th expected register; addr 0 = end of table */
    bool (*sample)(void *, st_sample_t *);
    int (*pulse)(void *, uint8_t outs, int us, int read_at_us);             /* RMT: drive outs, return inputs (st_in_t bits) read at read_at_us, then release; < 0 = no usable sample */
                                                                            /* contract: during a pulse every coil-FET gate NOT in outs is off, incl. DDSG/DCHG (GPO low), whatever the BQ's protection state */
    bool (*gpo_restore)(void *);                                            /* restore DDSG/DCHG config 0xAA and read it back */
    void (*set)(void *, uint8_t outs, bool on);
    uint8_t (*inputs)(void *);
    void (*delay_ms)(void *, int ms);
    bool (*reg2)(void *, bool on);                                          /* REG2 off/on command (0x0098) */
    bool (*button_held)(void *);
    bool (*inv_command)(void *, bool on);
    void (*led)(void *, bool en, bool frames);                              /* LED rail enable; frames = stream data (a black frame first, always) */
    bool (*shunt)(void *, int *ma, bool *oc);                               /* false = no valid frame (CRC-8) */
    void (*bq_shutdown)(void *);                                             /* optional: RST_SHUT high > 1 s (spec 5, E_X2); the ESP32 may lose its rail during it */
    bool (*cfg_mode)(void *);                                                /* optional: the BQ says it is in CONFIG_UPDATE (Battery Status 0x12 bit 0): it answers with valid CRC, but measures and protects nothing (TRM 7.6) */
} st_hal_t;

typedef struct {
    st_result_t r[ST_COUNT];
    st_code_t fault;
    bool latched, override_used;
    int value[ST_COUNT];
    int min_cell_mv;                                                        /* lowest cell of the last good st_monitor sample; 0 = none yet (OTA guard) */
    int ntc_spread_dc;                                                      /* B2: max - min of the 5 cell NTCs at boot, 0.1 K; -1 = not measured. > 10 K warns, > 20 K fails B2 (selftest-spec B2 note, pcb 2026-12-17) */
    int shunt_misses, link_misses;
} st_report_t;
#define ST_NTC_SPREAD_WARN_DC 100   /* B2 note: over 10 K warns (/status, dashboard), the close goes ahead */
#define ST_NTC_SPREAD_FAIL_DC 200   /* over 20 K: E_RANGE, B2 fails; re-checked at every boot */

void st_boot(const st_hal_t *h, st_report_t *rep);                          /* B0 ... P3, contactor open throughout */
bool st_reg2_back(const st_hal_t *h, st_report_t *rep);                    /* before st_boot after a clear or /selftest: REG2 on again without closing the contactor on a shorted Q801. false = shorted: E_X2 latched, no st_boot */
bool st_close_allowed(const st_hal_t *h, st_report_t *rep);                 /* the only gate to GV14_EN */
typedef struct { bool gv14, pre, chg_rly, bq_alert, spi_bad; int ms_since_cmd; } st_cmd_t;
st_code_t st_monitor(const st_hal_t *h, st_report_t *rep, st_cmd_t c);   /* 1 Hz and on ALERT. E_X2 wins over every other code (it alone asks for SHUTDOWN) */
st_code_t st_link(const st_hal_t *h, st_report_t *rep, bool ok);          /* every 100 ms with the result of one BQ read: 3 misses in a row (about 300 ms plus bus time) open everything (review pass 8 G7, bench row 18) */
bool st_clear(st_report_t *rep, bool long_press);                           /* latched faults need a long press; the log keeps them */
bool st_clear_checked(const st_hal_t *h, st_report_t *rep, bool long_press); /* as st_clear, and E_BQ only once re-qualified: every cell >= 3.00 V (spec 5) */
bool st_retry_needed(const st_report_t *rep);                             /* the case above: nothing latched, all required checks passed, P1..P3 not tested. Drives nothing */
bool st_retry_precharge(const st_hal_t *h, st_report_t *rep);              /* spec 4: P1..P3 skipped at boot (LOAD+ > 1 V) are run again; call every 60 s. true = it ran */
bool st_needs_bq_shutdown(st_code_t c);                                     /* spec 5: E_X2 -> RST_SHUT high > 1 s, after the fault is logged */
typedef enum { ST_LED_GREEN = 0, ST_LED_AMBER, ST_LED_RED } st_led_t;
st_led_t st_indicate(const st_report_t *rep, int *id);                      /* spec 6: red + first failed ID (or -1: fault with no failed step), amber + first untested ID, green only when every ID passed */
size_t st_summary(const st_report_t *rep, char *out, size_t n);             /* spec 6: the one boot line for the USB console */
size_t st_json(const st_report_t *rep, char *out, size_t n);
const char *st_name(st_id_t id);
const char *st_code_name(st_code_t c);
#endif
