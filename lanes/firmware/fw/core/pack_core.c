/* Runtime safety core, phase 3 increment 1. See pack_core.h and spec/runtime-safety.md draft 2. */
#include "pack_core.h"
#include <string.h>

static const char *SN[] = {"READY", "PRE_GATE", "PRE_WAIT", "PRECHARGE", "CLOSING", "CLOSED", "OPENING", "FAULT"};
const char *pc_state_name(pc_state_t s) { return s <= PC_FAULT ? SN[s] : "?"; }

void pc_init(pc_t *p) { memset(p, 0, sizeof *p); p->state = PC_READY; p->why = "boot"; }

static void go(pc_t *p, pc_state_t s, uint32_t now) { p->state = s; p->t_state = now; }
static void opened(pc_t *p, uint32_t now) { p->t_last_open = now; p->ever_opened = true; }
static void fault(pc_t *p, st_code_t c, const char *why, uint32_t now) {
    if (p->state == PC_CLOSING || p->state == PC_CLOSED || p->state == PC_OPENING) opened(p, now);
    if (p->state != PC_FAULT) p->fault = c;             /* first wins */
    p->why = why; go(p, PC_FAULT, now);
}

void pc_bus_charged(pc_t *p, uint32_t now) { opened(p, now); }

bool pc_clear(pc_t *p) {
    if (p->state != PC_FAULT) return false;
    p->fault = E_NONE; p->why = "cleared"; p->state = PC_READY; return true;
}

/* spec §4 guard 1-6 (7 is the caller's: close_press only from the lid button). Returns NULL when every guard holds. */
static const char *guard(const pc_t *p, const pc_in_t *in, bool *skip_gate, bool *weld) {
    *skip_gate = *weld = false;
    if (!in->selftest_ok) return "self-test not passed";
    if (in->bq_dsg_fault) return "BQ safety status";
    if (!in->sample_ok) return "no BQ sample";
    for (int i = 0; i < 4; i++) if (in->cell_mv[i] < PC_CELL_LO_MV || in->cell_mv[i] > PC_CELL_HI_MV) return "cell outside 3.00-3.60 V";
    if (in->stack_mv < PC_MIN_STACK_MV) return "stack under 10.5 V";
    if (!in->temps_ok) return "temperature outside the discharge window";
    if (!in->shunt_ok) return "shunt not fresh";
    if (in->current_ma > PC_IDLE_MA || in->current_ma < -PC_IDLE_MA) { *weld = true; return "current with everything open"; }
    if (in->load_mv >= in->stack_mv - PC_GATE_HI_GAP_MV) {
        if (p->ever_opened && in->now_ms - p->t_last_open < PC_REOPEN_MS) *skip_gate = true;   /* re-close inside 60 s: bus still charged (fw review MAJOR 3) */
        else { *weld = true; return "LOAD+ held up with everything open"; }
    }
    return NULL;
}

pc_out_t pc_step(pc_t *p, const pc_in_t *in) {
    pc_out_t o = {0, false}; const uint32_t now = in->now_ms, dt = now - p->t_state;
    const bool active = p->state != PC_READY && p->state != PC_FAULT;

    /* trips common to every active state: everything low at once (R1b: no ordering for these) */
    if (active && p->state != PC_OPENING) {
        if (in->bq_dsg_fault) { fault(p, E_BQ, "BQ discharge-side fault (B1)", now); return o; }
        if (!in->sample_ok) { fault(p, E_SPI, "BQ sample lost", now); return o; }
    }

    switch (p->state) {
    case PC_READY:
        if (in->close_press) {
            bool skip, weld; const char *w = guard(p, in, &skip, &weld);
            if (w) { p->why = w; if (weld) fault(p, E_WELD, w, now); break; }
            p->retried = false; p->why = "closing";
            if (skip) { go(p, PC_PRECHARGE, now); p->t_pump = now - PC_PUMP_REARM_MS; }
            else { go(p, PC_PRE_GATE, now); o.pump_kick = true; o.outs = OUT_Q901; }
        }
        break;
    case PC_PRE_GATE:                                          /* §4 step 2: 10 ms pulse */
        if (dt < PC_GATE_PULSE_MS) o.outs = OUT_Q901; else go(p, PC_PRE_WAIT, now);
        break;
    case PC_PRE_WAIT:                                          /* wait ≥ 2 PACK scans, then the band */
        if (dt >= PC_GATE_WAIT_MS) {
            if (in->load_mv > PC_GATE_LO_MV && in->load_mv < in->stack_mv - PC_GATE_HI_GAP_MV) { go(p, PC_PRECHARGE, now); p->t_pump = now - PC_PUMP_REARM_MS; }
            else { fault(p, E_PRE_OPEN, in->load_mv <= PC_GATE_LO_MV ? "open-fuse gate: LOAD+ did not hold charge" : "open-fuse gate: LOAD+ jumped to B+ (no bus capacitance)", now); return o; }
        }
        break;
    case PC_PRECHARGE:                                         /* §4 step 3 */
        if (in->load_mv >= in->stack_mv - PC_PRE_DONE_GAP_MV) { go(p, PC_CLOSING, now); o.outs = OUT_GV14_EN | OUT_Q901; o.pump_kick = true; p->t_pump = now; break; }
        if (dt >= PC_PRE_TIMEOUT_MS) {
            if (!p->retried) { p->retried = true; go(p, PC_PRECHARGE, now); }   /* one retry per press (R911 ≤ 2 × 10.7 J) */
            else { fault(p, E_PRE, "precharge time-out twice", now); return o; }
        }
        o.outs = OUT_Q901;
        if (now - p->t_pump >= PC_PUMP_REARM_MS) { o.pump_kick = true; p->t_pump = now; }
        break;
    case PC_CLOSING:                                           /* §4 step 4: pump on ≥ 20 ms after GV14_EN, then off */
        if (dt < PC_OPERATE_MS) { o.outs = OUT_GV14_EN | OUT_Q901; if (now - p->t_pump >= PC_PUMP_REARM_MS) { o.pump_kick = true; p->t_pump = now; } break; }
        if (!in->x2_low) { fault(p, E_CLOSE, "coil not driven after GV14_EN", now); return o; }
        o.outs = OUT_GV14_EN;
        if (in->load_mv < in->stack_mv - PC_PRE_DONE_GAP_MV) { fault(p, E_CLOSE, "LOAD+ fell after the pump stopped: contacts did not close", now); return o; }
        if (dt >= PC_OPERATE_MS + PC_CONFIRM_MS) { go(p, PC_CLOSED, now); p->drop_scans = 0; p->why = "closed"; }
        break;
    case PC_CLOSED:
        o.outs = OUT_GV14_EN;
        if (!in->shunt_ok) { fault(p, E_SHUNT, "shunt lost while closed", now); o.outs = 0; return o; }
        if (in->off_press) { go(p, PC_OPENING, now); o.outs = 0; p->why = "button off"; break; }
        if (!in->x2_low) { if (dt >= PC_X1_MS && now - p->t_pump >= PC_X1_MS) { fault(p, E_DROP, "coil drive released while closed (X1)", now); o.outs = 0; return o; } }
        else p->t_pump = now;                                  /* t_pump reused as "X2 last seen low" while CLOSED */
        if (in->load_mv < in->stack_mv - PC_PRE_DONE_GAP_MV) {   /* X1b: contacts open although driven; below for 2 PACK scans */
            if (!p->drop_scans) { p->drop_scans = 1; p->t_drop = now; }
            else if (now - p->t_drop >= PC_GATE_WAIT_MS) { fault(p, E_DROP, "LOAD+ below B+ while closed (X1b)", now); o.outs = 0; return o; }
        } else p->drop_scans = 0;
        break;
    case PC_OPENING:                                           /* coil drive must release within 50 ms */
        if (!in->x2_low) { opened(p, now); go(p, PC_READY, now); break; }
        if (dt >= PC_X1_MS) {
            bool closed = in->shunt_ok && (in->current_ma > PC_IDLE_MA || in->current_ma < -PC_IDLE_MA);   /* LOAD+ is no evidence here: the bus stays charged after an open */
            fault(p, closed ? E_X2 : E_GV14, closed ? "coil still driven and current flows after open" : "coil node low after open, no current (open coil?)", now); return o;
        }
        break;
    case PC_FAULT: default: break;                             /* everything low; pc_clear() needs the caller's long-press rules (§7) */
    }
    if (p->state == PC_FAULT) o.outs = 0, o.pump_kick = false;
    return o;
}
