/* Runtime safety core, phase 3 increment 1 (2026-12-03): close sequence and opening, spec runtime-safety.md draft 2 §2, §4, §5 rows X1/X1b/B1.
 * Portable C, no ESP-IDF: the ESP32 main loop and the host simulator both call pc_step() once per loop (≤ 10 ms in the sim) with fresh inputs and apply the outputs.
 * Increment 2 (2026-12-03): C1 burst budget + 400 A break lockout, C3, U1, T1/T2 (incl. ESP-side NTCs, invalid NTC), R1b inverter-off step.
 * Not yet: charging (§6, O1, C2), T3, X2b, idle sleep, I1. Not wired into the ESP32 main loop: it must not be given a close request on hardware before that and a review. */
#ifndef PACK_CORE_H
#define PACK_CORE_H
#include <stdbool.h>
#include <stdint.h>
#include "selftest.h"                 /* -I../selftest (sim Makefile); copied flat in the ESP build */
#define PC_TXT_SHUNT "Shunt doesn't answer. Hold the button for 10 s and let go to switch the pack off, wait 10 s, then switch it on again. If it comes back, check the shunt cable."   /* E_SHUNT, on the page: hosttest shunt_cycle does what it says */
#define PC_TXT_SUM "The four cells added up and the BQ's own reading of the pack are more than 0.6 V apart: one reading is wrong. Check the cell sense wires with a meter."

#define PC_TXT_PART "Not closed: LOAD+ was already at %d.%d V, partly charged, so the fuse check could not tell a good fuse from a blown one. Try again when LOAD+ is under 3.0 V (up to 15 min). If it does not fall, take everything off the output: something holds it up"   /* PC_GATE_LO_MV. 15 min: 13.2 to 3.0 V at 470 s ⚠️ calculated */

#define PC_TXT_PLUG "Pull the mains plug. The output can still be live from the charger"   /* E_RLY and E_X2, on the page after the reason */
#define PC_TXT_X2 PC_TXT_PLUG ". Take the load off, then open the main fuse disconnect. Let go of the button"
#define PC_TXT_HOURS "8 h of charging without getting full: stopped. Find out why, then press Charge again on the page"
#define PC_TXT_UNSURE "Not closed: the pack may have been charging when it switched off, and can't tell yet that the charger relay has opened. Unplug the charger, wait 5 s and try again. If it still doesn't close, leave it unplugged and try again when LOAD+ is under 3.0 V (up to 15 min)"   /* PC_GATE_LO_MV */
#define PC_TXT_LOCK "Don't use the pack. The contactor opened under charge current. Unplug the charger. Replace the contactor or have it tested on the bench"   /* core/pc_lock */
typedef enum { PC_READY = 0, PC_PRE_GATE, PC_PRE_WAIT, PC_PRECHARGE, PC_CLOSING, PC_CLOSED, PC_INV_OFF, PC_OPENING, PC_FAULT } pc_state_t;

typedef struct {
    uint32_t now_ms;
    bool sample_ok;                 /* BQ read this loop, CRC good */
    int cell_mv[4], stack_mv;       /* stack_mv: BQ 0x34, for limits on the pack's own voltage only. Against LOAD+: st_bplus_mv(cell_mv) */
    int load_mv;                    /* PACK pin (LOAD+), as last scanned by the BQ (189 ms) */
    bool shunt_ok; int current_ma;  /* + = discharge */
    bool x2_low;                    /* coil drive node low = coil driven (NOT contact state) */
    bool bq_dsg_fault;              /* st_bq_class == ST_BQ_DSG_FAULT, or unreadable */
    bool bq_any;                    /* any Safety Status A/B/C bit, or Alarm Status not yet cleared: guard 2 refuses a close */
    int cell_dc[5], board_dc;       /* temperatures, 0.1 °C: 3 BQ NTCs + NTC4/5 on the cells, TH1301 on the board. Invalid (open/short) must be passed as PC_T_BAD */
    int soc_pct;                    /* 0-100, or -1 = unknown (no full charge since boot) */
    int step_a;                     /* first-use current step, A: one of pc_step_a's; anything else counts as the lowest */
    bool ac_sense;                  /* GPIO9 raw. Valid only with the relay open and settled: closed, it reads the battery bus (pcb M4) */
    bool rly_driven;                /* charger relay coil node low = coil driven (SNS_RLY) */
    bool bq_chg_stop;               /* st_bq_class == ST_BQ_CHG_STOP: COV/OCC/OTC/UTC/COVL, DCHG has opened the relay: a normal stop. Read in the same pass when the relay drops without a command */
    bool k1101_fitted;              /* inverter-remote relay present: C1/U1 turn the inverter off first (R1b); rev C: false (R1c) */
    bool selftest_ok;               /* st_close_allowed() */
    bool loadp_bleed;               /* D2 fitted: 100 k across TP901-TP304 (pcb, rev C hand-fit, PCB-19). Then an isolated PACK node (open F202) decays in < 1 ms */
    bool locked;                    /* the contactor must be measured first (core/pc_lock): no close of any kind */
    bool unsure;                    /* the charger relay must be shown open first: the precharge may run (it lifts LOAD+, which shows it), the GV14 stays off */
    bool close_press, off_press;    /* requests this loop: a lid-button event, or a confirmed website command (spec §4 guard 7, core/pc_webctl) */
} pc_in_t;

typedef struct {
    pc_state_t state; st_code_t fault;
    uint32_t t_state, t_last_open, t_pump;
    bool ever_opened, retried;
    int drop_scans; uint32_t t_drop; int gap_mv; uint32_t t_gap; bool gap_on;   /* display and log only: the largest cells minus stack since the last close, and when */
    bool sum_on; uint32_t t_sum;   /* cells and stack apart since, CLOSING and CLOSED only */
    uint32_t w_uv, w_hot, w_hv, w_ov, w_ext, w_oc, w_step;   /* bad time so far, in 1/PC_WIND_BACK ms: held() */
    const char *hot_why;            /* T1/T2 has tripped: why. Relay off, the GV14 follows PC_RLY_RELEASE_MS later */
    uint32_t t_over, t_weld; bool over_on, weld_on;
    uint32_t t_prev, t_pre_last; double burst_as2;               /* C1 budget used, A²·s above the continuous limit; runs in every state, kept over opens and pc_clear */
    bool rly_hold;
    enum { PC_BY_ORDER = 0, PC_BY_UV, PC_BY_OC } by;   /* who asked for the last opening in order, for the record of openings against charge current */
    bool bus_good, skipped; int gate_n;
    uint32_t full_stops;            /* count of real full stops (stack >= 14.1 V, taper < 5 A, 60 s): the charge estimate's 100 % anchor. Not O1, not the dead-charger float (soc review M2) */         /* bus_good: the last close was confirmed (a real bus behind F202): only then may a held-up LOAD+ skip the gate (weld-rule review BLOCKER) */
    /* charging (§6) */
    bool chg_on, chg_full, chg_hot, chg_latched, ac_ok, cov_watch, dead_once, dead_check, stop_hold, rly_was_on;
    uint32_t chg_ms;                /* time with the charger relay commanded on since the last full charge or press; at PC_CHG_MAX_MS charging waits for a press. Outlives a restart: core/pc_hours */
    uint32_t t_rly, t_rly_open, t_stop, t_full, t_dead, t_dead_stop, t_cov, t_mis; int cov_mv; const char *chg_why;   /* why the inverter-off step runs */
    char txt[sizeof PC_TXT_PART + 8]; int part_mv;   /* why, when it holds a reading; LOAD+ at the press, if over PC_GATE_LO_MV (0 = no) */
    const char *no_close;           /* why the last close was refused or ended without a latch, NULL = it wasn't */
    const char *why;                /* last refusal or trip reason, for /status */
} pc_t;

typedef struct { uint8_t outs; bool pump_kick; bool inv_off; uint16_t pump_ms; bool inv_on; } pc_out_t;   /* inv_on: pulse K1101 to "inverter on" now */   /* pump_ms: burst length for this kick, 0 = the standard 45 ms */   /* inv_off: pulse K1101 to "inverter off" now */   /* outs: OUT_GV14_EN | OUT_Q901 | OUT_CHG_RLY_EN levels; pump_kick: start one ≤ 45 ms burst now */

void pc_init(pc_t *p);
pc_out_t pc_step(pc_t *p, const pc_in_t *in);
void pc_apply(const st_hal_t *h, pc_out_t o);   /* writes GV14_EN, Q901, CHG_RLY_EN (releases first, never toggles a held output) and the inverter-off command; the pump burst (pump_kick, pump_ms) is the caller's */
const char *pc_state_name(pc_state_t s);
bool pc_clear(pc_t *p);
void pc_bus_charged(pc_t *p, uint32_t now);   /* the boot self-test's precharge (P3) has just charged LOAD+: treat like an open, so guard 6 doesn't read it as a weld for 60 s */           /* long press while FAULT: back to READY only (a new close still needs a press and the full guard) */

/* tunables (spec values, ⚠️ bench) */
#ifndef PC_PUMP_DELAY_MS
#define PC_PUMP_DELAY_MS   5        /* ⚠️ charge-pump turn-on delay: the earlier sim read 7.8 V vs 11.1 V ideal for 0.5 mF after 10 ms, i.e. ~5 ms lost. Bench 16a measures it; set it here */
#endif
#define PC_GATE_ON_MS      5        /* effective on-time per pulse; the RMT burst is PC_GATE_PULSE_MS = delay + on-time */
#define PC_GATE_PULSE_MS   (PC_PUMP_DELAY_MS + PC_GATE_ON_MS) 
_Static_assert(PC_GATE_PULSE_MS <= 45, "gate burst longer than hal_pump_ms allows (45 ms): every close would fail E_PRE_OPEN");   /* gate-delay review */
       /* weld-rule re-review MAJOR: one 10 ms pulse fits only 0.65-4.5 mF (4.7 mF: 19 % of B+ = 2.0-2.5 V). Now 5 ms pulses, repeated: */
#define PC_GATE_MAX_PULSES 8        /* until LOAD+ holds > PC_GATE_LO_MV. 4.7 mF: 10 % of the gap per pulse, 3 pulses; 0.5 mF: 63 % in one (8.3 V < B+ - 2 V) */
#define PC_GATE_WAIT_MS    400      /* ≥ 2 × 189 ms PACK scan */
#define PC_GATE_LO_MV      3000     /* was 1000: Si2319 leakage (15 µA at 70 °C) holds an isolated node at up to 1.5 V across D2 (pcb 2026-12-03). 4.7 mF after the 10 ms pulse ≈ 2.8 V ⚠️ bench 16a */
#define PC_NODE_DECAY_MS   1000     /* with D2: LOAD+ still >= B+ - 2 V this long after the last open/pulse = real bus capacitance (>= 1000 τ of the node, pcb) */
#define PC_GATE_HI_GAP_MV  2000
#define PC_PRE_DONE_GAP_MV 1000
#define PC_PRE_TIMEOUT_MS  600      /* > PC_GATE_WAIT_MS so a fresh scan can call it done; R911 at a dead bus 17.4 W × 0.6 s = 10.5 J ≤ 10.7 J (power-train.md §9) */
#define PC_PUMP_REARM_MS   ST_PUMP_REARM_MS   /* selftest.h: one value for both */
_Static_assert(PC_PUMP_REARM_MS + 20 < 45, "the re-arm must survive two late 10 ms ticks");
#define PC_OPERATE_MS      20
_Static_assert(PC_OPERATE_MS + 20 < 45, "CLOSING never re-arms: the burst started at its entry must cover the operate time and two late 10 ms ticks");
#define PC_SUM_MS          1000     /* closing or closed, cells and stack apart (st_sum_ok) this long, every reading: E_SPI. A load step ends within 252 ms (one full scan of 189 ms and one cell scan of 63 ms); 5 stack readings */
#define PC_CONFIRM_MS      600      /* ≥ 3 PACK scans after the pump stops */
#define PC_REOPEN_MS       60000
#define PC_LOAD_OVER_MV    300      /* LOAD+ above B+ by more than this: an outside source on the output, refuse. Compared with the cell sum; PACK's own error (TI: +-0.5 V) is taken out per board by load_off, bench check 30. Not calibrated: works up to about +-0.3 V */
#define PC_TOPUP_GAP_MV    300      /* skip-gate top-up: "done" only within 0.3 V of B+ (a stiff source 1 V low would push ~100 A) ⚠️ */
#define PC_MIN_STACK_MV    10500
#define PC_CELL_LO_MV      3000
#define PC_CELL_HI_MV      3600
#define PC_IDLE_MA         2000
#define PC_X1_MS           50
#define PC_T_BAD           (-32768)
#define PC_WIND_BACK       4        /* U1, B1, T1/T2, O1, C2 and charge current with the relay off: bad time counts fully, good time winds the timer back at 1/4 of its length, never to zero. Trips if more than 1/5 of the time is bad (FW-10; ops, 2026-12-24) */
#define PC_UV_MV           2900     /* U1: 2.90 V for 5 s (main-battery UV ladder 2026-12-03) */
#define PC_UV_MS           5000
#define PC_HOT_CELL_DC     600      /* T1: 60 °C cells, 70 °C board, 2 s */
#define PC_HOT_BOARD_DC    700
#define PC_COLD_CELL_DC    (-200)   /* T2: −20 °C, 2 s */
#define PC_TEMP_MS         2000
#define PC_CONT_A          175      /* SB175 connector; EVE 1C = 210 A */
#define PC_BURST_CAP_A     175      /* never more than this for over PC_OVER_MS, in any step: no 300 A bursts in first use (ops 2026-12-24, round 6 C) */
#define PC_FUSE_A          300      /* MRBF 250 A main fuse, 300 A / 30 s (Chris, MB-21, 2026-12-03): only the heat budget is still counted with it */
#define PC_STEP_MIN_A      40       /* first use (MB-60 option A as ops ordered it): the step at every start */
#define PC_STEP_MS         2000     /* above the step this long: open */
#define PC_BURST_S         30
#define PC_BURST_FULL_AS2  (((double)PC_FUSE_A * PC_FUSE_A - (double)PC_CONT_A * PC_CONT_A) * PC_BURST_S)   /* the budget used up at the highest limit: 58 s of rest at 175 A, 72 s at 157 A */
#define PC_OVER_MS         1000     /* above the burst limit this long: open */
#define PC_BREAK_MAX_A     400      /* GV14 break chart ends here: C1 waits for |I| ≤ 400 A (Q-6 proposal) */
#define PC_INV_OFF_MS      100
#define PC_BREAK_WAIT_MS   10000    /* > 400 A: wait at most this long, then open (MRBF 250 A: 500 A opens in about 10 s) ⚠️ spec §8 */
#define PC_X2_DRIVE_MS     5        /* coil drive low within 5 ms of GV14_EN (§4 step 4) */      /* ⚠️ inverter input current falls after remote-off: bench */
#define PC_WELD_MS         1000     /* C3 */
#define PC_AC_SETTLE_MS    200      /* relay open this long before AC_SENSE is trusted ⚠️ */
#define PC_CHG_MAX_MS      28800000u   /* 8 h of charging without getting full: stop (EVE version E, table 14, sheet p. 24) */
#define PC_CHG_T_LO_DC     20       /* cells 2-50 °C (UTC 1, OTC 53 in OTP) */
#define PC_CHG_T_HI_DC     500
#define PC_CHG_BOARD_DC    450      /* pause at 45 °C, resume at 40 °C (main-battery; to re-confirm for a board sensor ⚠️) */
#define PC_CHG_RESUME_DC   400
#define PC_CHG_START_MV    3550     /* max cell to start */
#define PC_O1_MV           3600     /* O1: 1 s */
#define PC_FULL_STACK_MV   14100    /* charger CV 14.2 V minus lead drop: the sim's taper settles at 14.16 V at 2 A ⚠️ bench */
#define PC_FULL_MA         5000
#define PC_FULL_MS         60000
#define PC_RESTART_MV      13300
#define PC_DEAD_MA         500
#define PC_DEAD_MS         60000
#define PC_DEAD_HOLD_MS    600000
#define PC_C2_MA           25000    /* C2: charge over 25 A for 2 s, latched (charger is 20 A) */
#define PC_C2_MS           2000
#define PC_RLY_SETTLE_MS   50
#define PC_COV_RISE_MV     20       /* O2: max cell still rising 5 s after a BQ COV stop */
#define PC_COV_WATCH_MS    5000
#define PC_HV_MV           3650     /* B1 (charge review): any cell at/over this for PC_HV_MS opens the GV14, latched, whatever the relay command (external source, welded relay) */
#define PC_HV_MS           2000
#define PC_EXT_MA          2000     /* charge current with the relay commanded off and settled: welded relay or an external source -> E_RLY */
#define PC_EXT_MS          2000
#define PC_STOP_HOLD_MS    600000   /* M1: after an O1 / BQ / cell-temperature stop, no restart for 10 min (no relay cycling at 20 A) */
#define PC_CHG_BAND_DC     20       /* M1: start window is 2 K inside the stop window (4-48 °C) */
#define PC_FLOAT_MV        13800    /* re-review m4: a charger present but silent counts as full only at or above this stack voltage ⚠️ */
#define PC_RLY_RELEASE_MS  20       /* M4: relay release time: GV14 waits this long after the relay drops (R1b without K1101) ⚠️ datasheet */
int pc_burst_limit_a(int t_min_dc, int soc_pct);   /* min(2 × 105 A × C_MAP(T, SOC), PC_BURST_CAP_A) */
int pc_cont_limit_a(int t_dc, int soc_pct);        /* EVE table 12 (version E) for the pair, A; -1 = charge unknown: the temperature part only */
int pc_step_a(int a);                              /* a, if it is a step; else PC_STEP_MIN_A */
int pc_step_next(int a);                           /* the step after a; a itself at the top */
int pc_limit_a(const pc_in_t *in, const char **why);   /* what may flow now without opening: the lowest of the step, table 12 and the pack's own limit; why: which one, for the page */
#endif
