/* Runtime safety core, phase 3 increment 1 (2026-12-03): close sequence and opening, spec runtime-safety.md draft 2 §2, §4, §5 rows X1/X1b/B1.
 * Portable C, no ESP-IDF: the ESP32 main loop and the host simulator both call pc_step() once per loop (≤ 10 ms in the sim) with fresh inputs and apply the outputs.
 * Not yet: current/UV/temperature trips (C1-C3, U1, T1-T3), charging (§6), X2b, idle sleep. Until those exist this core must not be given a close request on hardware. */
#ifndef PACK_CORE_H
#define PACK_CORE_H
#include <stdbool.h>
#include <stdint.h>
#include "../selftest/selftest.h"

typedef enum { PC_READY = 0, PC_PRE_GATE, PC_PRE_WAIT, PC_PRECHARGE, PC_CLOSING, PC_CLOSED, PC_OPENING, PC_FAULT } pc_state_t;

typedef struct {
    uint32_t now_ms;
    bool sample_ok;                 /* BQ read this loop, CRC good */
    int cell_mv[4], stack_mv;       /* B+ */
    int load_mv;                    /* PACK pin (LOAD+), as last scanned by the BQ (189 ms) */
    bool shunt_ok; int current_ma;  /* + = discharge */
    bool x2_low;                    /* coil drive node low = coil driven (NOT contact state) */
    bool bq_dsg_fault;              /* st_bq_class == ST_BQ_DSG_FAULT, or unreadable */
    bool temps_ok;                  /* every temperature inside the discharge window (rows T1-T3 decide it, outside this module for now) */
    bool selftest_ok;               /* st_close_allowed() */
    bool close_press, off_press;    /* lid button events this loop; HTTP can never set close_press (spec §4 guard 7) */
} pc_in_t;

typedef struct {
    pc_state_t state; st_code_t fault;
    uint32_t t_state, t_last_open, t_pump;
    bool ever_opened, retried;
    int drop_scans; uint32_t t_drop;
    const char *why;                /* last refusal or trip reason, for /status */
} pc_t;

typedef struct { uint8_t outs; bool pump_kick; } pc_out_t;   /* outs: OUT_GV14_EN | OUT_Q901 | OUT_CHG_RLY_EN levels; pump_kick: start one ≤ 45 ms burst now */

void pc_init(pc_t *p);
pc_out_t pc_step(pc_t *p, const pc_in_t *in);
const char *pc_state_name(pc_state_t s);
bool pc_clear(pc_t *p);
void pc_bus_charged(pc_t *p, uint32_t now);   /* the boot self-test's precharge (P3) has just charged LOAD+: treat like an open, so guard 6 doesn't read it as a weld for 60 s */           /* long press while FAULT: back to READY only (a new close still needs a press and the full guard) */

/* tunables (spec values, ⚠️ bench) */
#define PC_GATE_PULSE_MS   10
#define PC_GATE_WAIT_MS    400      /* ≥ 2 × 189 ms PACK scan */
#define PC_GATE_LO_MV      1000
#define PC_GATE_HI_GAP_MV  2000
#define PC_PRE_DONE_GAP_MV 1000
#define PC_PRE_TIMEOUT_MS  500
#define PC_PUMP_REARM_MS   40
#define PC_OPERATE_MS      20
#define PC_CONFIRM_MS      600      /* ≥ 3 PACK scans after the pump stops */
#define PC_REOPEN_MS       60000
#define PC_MIN_STACK_MV    10500
#define PC_CELL_LO_MV      3000
#define PC_CELL_HI_MV      3600
#define PC_IDLE_MA         2000
#define PC_X1_MS           50
#endif
