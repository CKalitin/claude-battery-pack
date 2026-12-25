/* Runtime safety core, phase 3 increment 1. See pack_core.h and spec/runtime-safety.md draft 2. */
#include "pack_core.h"
#include <string.h>

static const char *SN[] = {"READY", "PRE_GATE", "PRE_WAIT", "PRECHARGE", "CLOSING", "CLOSED", "INV_OFF", "OPENING", "FAULT"};
const char *pc_state_name(pc_state_t s) { return s <= PC_FAULT ? SN[s] : "?"; }

void pc_init(pc_t *p) { memset(p, 0, sizeof *p); p->state = PC_READY; p->why = "boot"; p->burst_as2 = PC_BURST_FULL_AS2; }   /* what flowed before a restart is not known: count the burst as used */

static void go(pc_t *p, pc_state_t s, uint32_t now) { p->state = s; p->t_state = now; }
static void opened(pc_t *p, uint32_t now) { p->t_last_open = now; p->ever_opened = true; }
static void fault(pc_t *p, st_code_t c, const char *why, uint32_t now) {
    if (p->state != PC_READY && p->state != PC_FAULT) opened(p, now);   /* any active state may have charged the bus: no false E_WELD later (review 2) */
    if (p->state != PC_FAULT) p->fault = c;             /* first wins */
    p->bus_good = false;                                /* any fault: the bus must be proven again (no gate skip) */
    p->why = why; go(p, PC_FAULT, now);
}

void pc_bus_charged(pc_t *p, uint32_t now) { opened(p, now); }

/* Long-press clear (§7). Never E_X2 (§8b: power cycle only). The caller must also clear the self-test report (st_clear_checked) and run st_boot again:
   until it passes, selftest_ok is false and guard 1 refuses every close (core review M4). Timers and the retry/pending state start fresh. */
bool pc_clear(pc_t *p) {
    if (p->state != PC_FAULT || p->fault == E_X2) return false;
    const uint32_t lo = p->t_last_open, tp = p->t_prev; const bool eo = p->ever_opened; const double used = p->burst_as2;
    pc_init(p); p->t_last_open = lo; p->ever_opened = eo; p->t_prev = tp; p->burst_as2 = used; p->why = "cleared"; return true;
}

/* EVE PBRI-LF105-D06-01 rev E Table 13 (30 s pulse MAP), points quoted in docs/cells.md: 3C at 25-60 °C from 30 % SOC, 2.82C at 20 °C, 2.18C at 0 °C, 1.5C at 20 % SOC.
   and 0.75C at 10 % SOC. Between points this takes the next LOWER quoted value. Below 0 °C (1C) and under 10 % SOC (0.75C) are guesses ⚠️ (full table not in the repo).
   SOC unknown: the most conservative quoted row, 0.75C (spec §8). Continuous: 175 A (SB175), not derated by Table 12 (not in the repo) ⚠️ (core review M3) */
static int cmap_x100(int t_dc, int soc) {
    int c = t_dc >= 250 ? 300 : t_dc >= 200 ? 282 : t_dc >= 0 ? 218 : 100;        /* < 0 °C: 1C ⚠️ */
    int s = soc < 0 ? 75 : soc >= 30 ? 300 : soc >= 20 ? 150 : 75;               /* < 20 %: the 10 % row 0.75C; unknown: the same, most conservative */
    return c < s ? c : s;
}
int pc_burst_limit_a(int t_min_dc, int soc) { int a = 2 * 105 * cmap_x100(t_min_dc, soc) / 100; return a < PC_BURST_CAP_A ? a : PC_BURST_CAP_A; }

static bool temps_window(const pc_in_t *in, const char **why) {
    for (int i = 0; i < 5; i++) {
        if (in->cell_dc[i] == PC_T_BAD) { *why = "cell NTC invalid"; return false; }
        if (in->cell_dc[i] >= PC_HOT_CELL_DC) { *why = "cell over 60 °C"; return false; }
        if (in->cell_dc[i] <= PC_COLD_CELL_DC) { *why = "cell under -20 °C"; return false; }
    }
    if (in->board_dc == PC_T_BAD) { *why = "board NTC invalid"; return false; }
    if (in->board_dc >= PC_HOT_BOARD_DC) { *why = "board over 70 °C"; return false; }
    return true;
}
static int t_min(const pc_in_t *in) { int m = in->cell_dc[0]; for (int i = 1; i < 5; i++) if (in->cell_dc[i] < m) m = in->cell_dc[i]; return m; }

/* C1's limits now: *ib = burst, returns the continuous one */
static double limits(const pc_in_t *in, double *ib) { *ib = pc_burst_limit_a(t_min(in), in->soc_pct); return *ib < PC_CONT_A ? *ib : PC_CONT_A; }
/* C1's budget: A²·s above the continuous limit, in EVERY state and in real time (the fuse cools no faster because the contactor opened; main-battery's heat study, 2026-12-24).
   No current reading: it stays where it is. A step counts as 1 s at most (the task watchdog's time), so a gap is neither a long rest nor a long burst. */
static void burst_step(pc_t *p, const pc_in_t *in, uint32_t ms) {
    double ib; const double ic = limits(in, &ib), i = in->current_ma > 0 ? in->current_ma / 1000.0 : 0;
    if (in->shunt_ok) p->burst_as2 += (i * i - ic * ic) * (ms < 1000 ? ms : 1000) / 1000.0;
    if (p->burst_as2 < 0) p->burst_as2 = 0;
}

/* R1b: C1 and U1 open in order (with K1101 the inverter goes off first: pc_step sends it on leaving CLOSED); never break more than 400 A (Q-6 proposal) */
static pc_out_t begin_open(pc_t *p, const pc_in_t *in, st_code_t code, bool latch, const char *why) {
    pc_out_t o = {.outs = OUT_GV14_EN}; p->pending = code; p->pending_latch = latch; p->why = why;
    p->rly_hold = p->rly_was_on && p->state == PC_CLOSED;      /* M4: relay drops now (INV_OFF masks it); GV14 waits PC_RLY_RELEASE_MS */
    p->chg_on = false;
    if (in->k1101_fitted || p->rly_hold || in->current_ma > PC_BREAK_MAX_A * 1000 || in->current_ma < -PC_BREAK_MAX_A * 1000) go(p, PC_INV_OFF, in->now_ms);
    else { go(p, PC_OPENING, in->now_ms); o.outs = 0; }
    return o;
}

/* §6 charging, only ever called in CLOSED. Sets OUT_CHG_RLY_EN in *o when the relay may be closed. Returns E_NONE, or a code that must open everything. */
static st_code_t charge(pc_t *p, const pc_in_t *in, pc_out_t *o) {
    const uint32_t now = in->now_ms; const int ich = -in->current_ma;   /* charge current, mA, + into the pack */
    int mx = in->cell_mv[0]; for (int i = 1; i < 4; i++) if (in->cell_mv[i] > mx) mx = in->cell_mv[i];
    bool cold = false, hot = false; for (int i = 0; i < 5; i++) { if (in->cell_dc[i] == PC_T_BAD || in->cell_dc[i] < PC_CHG_T_LO_DC) cold = true; if (in->cell_dc[i] == PC_T_BAD || in->cell_dc[i] > PC_CHG_T_HI_DC) hot = true; }
    if (in->board_dc == PC_T_BAD || in->board_dc >= PC_CHG_BOARD_DC) p->chg_hot = true; else if (in->board_dc < PC_CHG_RESUME_DC) p->chg_hot = false;
    const bool settled = now - p->t_rly >= PC_RLY_SETTLE_MS;
    /* relay readback (§6): a CHG-side BQ stop drops DCHG, which is not a mismatch (pcb M6) */
    /* ... and an ALERT main.c has not read yet explains it too, for PC_RLY_ALERT_MS from the drop at most (safety hunt L1, 2026-12-24) */
    const bool lost = p->chg_on && !in->rly_driven && !in->bq_chg_stop; if (!lost || !settled) p->t_lost = now;
    bool mismatch = settled && ((lost && !(in->bq_any && now - p->t_lost < PC_RLY_ALERT_MS)) || (!p->chg_on && in->rly_driven));
    if (!mismatch) p->t_mis = now; else if (now - p->t_mis >= PC_RLY_SETTLE_MS) { p->chg_why = "charger relay readback mismatch (unexplained by the BQ)"; return E_RLY; }
    /* O2 escalation: after a BQ COV stop the max cell must stop rising */
    if (p->cov_watch && now - p->t_cov >= PC_COV_WATCH_MS) { p->cov_watch = false; if (mx > p->cov_mv + PC_COV_RISE_MV) { p->chg_why = "max cell still rising 5 s after a BQ COV stop (O2): something else is charging"; return E_CHG; } }
    /* B1 (charge review 2026-12-03): overvoltage and charge current are checked whatever the relay command */
    if (mx >= PC_HV_MV) { if (now - p->t_hv >= PC_HV_MS) { p->chg_why = "a cell at 3.65 V or more for 2 s: opening the contactor whatever charges it"; return E_CHG; } } else p->t_hv = now;
    if (!p->chg_on && settled && now - p->t_rly >= 1000 && ich > PC_EXT_MA) { if (now - p->t_ext >= PC_EXT_MS) { p->chg_why = "charge current with the charger relay off: welded relay or another source"; return E_RLY; } } else p->t_ext = now;
    /* C2 */
    if (ich > PC_C2_MA) { if (now - p->t_oc >= PC_C2_MS) { p->chg_latched = true; p->chg_why = "charge current over 25 A (C2)"; } } else p->t_oc = now;
    if (p->chg_on) {
        const char *stop = NULL;
        if (in->bq_chg_stop) { stop = "BQ charge-side stop (O2 / temperature)"; if (!p->cov_watch) { p->cov_watch = true; p->t_cov = now; p->cov_mv = mx; } }
        else if (p->chg_latched) stop = p->chg_why;
        else if (cold || hot) stop = "cell temperature outside 2-50 °C";
        else if (p->chg_hot) stop = "board at 45 °C: paused";
        if (mx > PC_O1_MV) { if (now - p->t_ov >= 1000) { stop = "max cell over 3.60 V (O1): counted as full until the stack is under 13.3 V"; p->chg_full = true; } } else p->t_ov = now;   /* re-review m3: no 10 min cycling on an imbalanced pack */
        if (in->stack_mv >= PC_FULL_STACK_MV && ich < PC_FULL_MA && ich > -PC_FULL_MA) { if (now - p->t_full >= PC_FULL_MS) { p->chg_full = true; stop = "full"; p->full_stops++; } } else p->t_full = now;
        if (in->stack_mv < PC_FULL_STACK_MV && ich < PC_DEAD_MA && ich > -PC_DEAD_MA) {   /* M3: only with no net current; a dead charger under a load goes unseen until the load stops ⚠️ */ if (now - p->t_dead >= PC_DEAD_MS) { p->t_dead_stop = now; p->dead_once = true; p->dead_check = true; stop = "no charge current for 60 s: AC lost? re-checking with the relay open"; } } else p->t_dead = now;
        if (stop) { p->chg_on = false; p->t_rly = now; p->chg_why = stop; p->ac_ok = false;
            if (in->bq_chg_stop || cold || hot || mx > PC_O1_MV) { p->t_stop = now; p->stop_hold = true; } }   /* M1: O1, BQ, cell temperature: no restart for 10 min */
    } else {
        if (in->rly_driven) { p->ac_ok = false; p->t_rly_open = now; }          /* relay actually closed (e.g. a shorted FET): AC_SENSE reads the battery, never trust it */
        else if (settled && now - p->t_rly >= PC_AC_SETTLE_MS && now - p->t_rly_open >= PC_AC_SETTLE_MS) {
            p->ac_ok = in->ac_sense;
            if (p->dead_check) { p->dead_check = false; if (p->ac_ok && in->stack_mv >= PC_FLOAT_MV) { p->chg_full = true; p->chg_why = "charger present but gives no current: treated as full (float)"; } }   /* M2; re-review m4/m5: first trusted AC read after the dead stop, and only near full */
        }   /* trust AC_SENSE only with the relay open (commanded AND read back) and settled */
        if (p->chg_full && in->stack_mv < PC_RESTART_MV) p->chg_full = false;
        if (p->dead_once && now - p->t_dead_stop >= PC_DEAD_HOLD_MS) p->dead_once = false;   /* re-review m6: no comeback at the 49.7-day wrap */
        if (p->stop_hold && now - p->t_stop >= PC_STOP_HOLD_MS) p->stop_hold = false;
        bool hold = p->dead_once || p->stop_hold;
        for (int i = 0; i < 5; i++) if (in->cell_dc[i] < PC_CHG_T_LO_DC + PC_CHG_BAND_DC || in->cell_dc[i] > PC_CHG_T_HI_DC - PC_CHG_BAND_DC) cold = true;   /* M1: start 2 K inside */
        if (p->ac_ok && !hold && !p->chg_full && !p->chg_latched && !p->chg_hot && !cold && !hot && mx < PC_CHG_START_MV && !in->bq_chg_stop && !in->bq_any) {
            p->chg_on = true; p->t_rly = now; p->t_full = p->t_dead = p->t_ov = now; p->chg_why = "charging";
        }
    }
    if (p->chg_on) o->outs |= OUT_CHG_RLY_EN;
    p->rly_was_on = p->chg_on;
    return E_NONE;
}

/* spec §4 guard 1-6 (7 is the caller's: close_press only from the lid button or a confirmed website command). Returns NULL when every guard holds. */
static const char *guard(const pc_t *p, const pc_in_t *in, bool *skip_gate, bool *weld) {
    *skip_gate = *weld = false;
    if (!in->selftest_ok) return "self-test not passed";
    if (in->bq_dsg_fault || in->bq_any) return "BQ safety status not clear";
    if (!in->sample_ok) return "no BQ sample";
    for (int i = 0; i < 4; i++) if (in->cell_mv[i] < PC_CELL_LO_MV || in->cell_mv[i] > PC_CELL_HI_MV) return "cell outside 3.00-3.60 V";
    const int bp = st_bplus_mv(in->cell_mv);                   /* after the cell check: every cell has a reading */
    if (in->load_mv > bp + PC_LOAD_OVER_MV) return "LOAD+ above B+: an outside source on the output";   /* review MAJOR: never close across it */
    if (in->stack_mv < PC_MIN_STACK_MV) return "stack under 10.5 V";
    if (!st_sum_ok(bp, in->stack_mv)) return PC_TXT_SUM;
    { const char *w; if (!temps_window(in, &w)) return w; }
    if (!in->shunt_ok) return "shunt not fresh";
    if (in->current_ma > PC_IDLE_MA || in->current_ma < -PC_IDLE_MA) { *weld = true; return "current with everything open"; }
    if (in->load_mv >= bp - PC_GATE_HI_GAP_MV) {
        /* pcb 2026-12-03: no defined bleed on LOAD+, so it can stay up for minutes after an open: not weld evidence. But an isolated PACK node behind an open F202 also
           stays up (weld-rule review BLOCKER), so the gate is skipped only on a bus a confirmed close has proven; otherwise wait, no latch */
        const bool node_gone = in->loadp_bleed && (!p->ever_opened || in->now_ms - p->t_last_open >= PC_NODE_DECAY_MS);   /* D2: an isolated node can't still be up */
        if (!p->bus_good && !node_gone) return in->loadp_bleed ? "LOAD+ held up: checking it is a real bus (1 s)" : "LOAD+ held up and the bus is not proven (F202 may be open, no D2 bleed): wait until it falls under B+ - 2 V";
        *skip_gate = true;
    }
    return NULL;
}

static pc_out_t step(pc_t *p, const pc_in_t *in) {
    pc_out_t o = {.outs = 0}; const uint32_t now = in->now_ms, dt = now - p->t_state; const int sum = st_bplus_mv(in->cell_mv);
    const bool active = p->state != PC_READY && p->state != PC_FAULT;
    if (p->t_prev) burst_step(p, in, now - p->t_prev);
    p->t_prev = now;
    /* B+ against LOAD+: the sum of the cells. If the stack reading disagrees, one of them is wrong (or, with current, older): then the higher one, so E_CLOSE and X1b trip at least as soon as with either */
    const bool apart = !st_sum_ok(sum, in->stack_mv), driven = p->state == PC_CLOSING || p->state == PC_CLOSED; const int bp = apart && in->stack_mv > sum ? in->stack_mv : sum;
    if (!apart || !driven) p->sum_on = false; else if (!p->sum_on) { p->sum_on = true; p->t_sum = now; }

    /* trips common to every active state: everything low at once (R1b: no ordering for these) */
    if (active && p->state != PC_OPENING && p->state != PC_INV_OFF) {
        if (in->bq_dsg_fault) { fault(p, E_BQ, "BQ discharge-side fault (B1)", now); return o; }
        if (!in->sample_ok || sum < 0) { fault(p, E_SPI, in->sample_ok ? "a cell has no reading" : "BQ sample lost", now); return o; }
        if (!in->selftest_ok) { fault(p, E_BOOT, "close no longer allowed (self-test report latched)", now); return o; }   /* R1, core review M5 */
        if (!in->shunt_ok) { fault(p, E_SHUNT, PC_TXT_SHUNT, now); return o; }
        if (p->sum_on && now - p->t_sum >= PC_SUM_MS) { fault(p, E_SPI, PC_TXT_SUM, now); return o; }
        if (p->state != PC_CLOSED) {                           /* before CLOSED (core review M6): an off press aborts, temperatures act at once */
            const char *w; if (!temps_window(in, &w)) { fault(p, E_TEMP, w, now); return o; }
            if (in->bq_any && p->state != PC_CLOSING) { opened(p, now); go(p, PC_READY, now); p->why = "BQ alert during precharge: aborted, no latch"; return o; }   /* weld review m: the ISR cut Q901 */
            if (p->state != PC_CLOSING) { const char *bad = apart ? PC_TXT_SUM : NULL;   /* guard 3 again before the coil is driven, or a 3.65 V cell could see GV14 for CLOSING + 2 s (fuzz v2), and a cell that reads too low makes B+ too low: the contactor would close over the difference (review r5) */
                for (int i = 0; i < 4; i++) { if (in->cell_mv[i] > PC_CELL_HI_MV) bad = "a cell went over 3.60 V during precharge: aborted, no latch"; else if (in->cell_mv[i] < PC_CELL_LO_MV) bad = "a cell went under 3.00 V during precharge: aborted, no latch"; }
                if (bad) { opened(p, now); go(p, PC_READY, now); p->why = bad; return o; } }   /* not in CLOSING: the contacts may be made, and a load may pull a nearly empty cell under 3.00 V. There the stack reading decides if a cell is that wrong */
            if (in->off_press) { p->why = "button off during close"; if (p->state == PC_CLOSING) { go(p, PC_OPENING, now); } else { opened(p, now); go(p, PC_READY, now); } return o; }
        }
    }
    if (p->state == PC_FAULT) {                                /* C3 in FAULT too: a weld escalates over another latch (spec §5) */
        bool flow = in->shunt_ok && (in->current_ma > PC_IDLE_MA || in->current_ma < -PC_IDLE_MA);
        if (flow && !p->weld_on) { p->weld_on = true; p->t_weld = now; } else if (!flow) p->weld_on = false;
        if (p->weld_on && p->fault != E_WELD && p->fault != E_X2 && now - p->t_weld >= PC_WELD_MS && now - p->t_last_open >= PC_WELD_MS) { p->fault = E_WELD; p->why = "current with everything open while faulted (C3)"; }
        return o;
    }

    switch (p->state) {
    case PC_READY: {
        bool flow = in->shunt_ok && (in->current_ma > PC_IDLE_MA || in->current_ma < -PC_IDLE_MA);   /* C3: current while open */
        if (flow && !p->weld_on) { p->weld_on = true; p->t_weld = now; } else if (!flow) p->weld_on = false;
        if (p->weld_on && now - p->t_weld >= PC_WELD_MS && (!p->ever_opened || now - p->t_last_open >= PC_WELD_MS)) { fault(p, E_WELD, "current with everything open (C3)", now); return o; }
        if (in->close_press) {
            bool skip, weld; const char *w = guard(p, in, &skip, &weld);
            if (w) { p->why = w; if (weld) fault(p, E_WELD, w, now); break; }
            p->retried = p->t_pre_last && now - p->t_pre_last < PC_REOPEN_MS; p->t_pre_last = now; p->why = "closing";   /* R911 heat: a press within 60 s of the last attempt gets no fresh retry (review 2) */
            o.inv_off = in->k1101_fitted;                    /* §2: inverter remote held off through precharge and close (spec R1d); re-sent on every press */
            p->skipped = skip;
            if (skip) { go(p, PC_PRECHARGE, now); p->t_pump = now - PC_PUMP_REARM_MS; }
            else { p->gate_n = 1; go(p, PC_PRE_GATE, now); o.pump_kick = true; o.pump_ms = PC_GATE_PULSE_MS; o.outs = OUT_Q901; }   /* the pulse is the RMT burst, not the loop (review 2 M1) */
        }
        break; }
    case PC_PRE_GATE:                                          /* §4 step 2: one gate pulse (delay + 5 ms burst) */
        if (dt < PC_GATE_PULSE_MS) o.outs = OUT_Q901; else go(p, PC_PRE_WAIT, now);
        break;
    case PC_PRE_WAIT:                                          /* wait ≥ 2 PACK scans, then the band */
        if (dt >= PC_GATE_WAIT_MS) {
            if (in->load_mv >= bp - PC_GATE_HI_GAP_MV) { fault(p, E_PRE_OPEN, "open-fuse gate: LOAD+ jumped to B+ (no bus capacitance)", now); return o; }
            if (in->load_mv > PC_GATE_LO_MV) { go(p, PC_PRECHARGE, now); p->t_pump = now - PC_PUMP_REARM_MS; }
            else if (p->gate_n < PC_GATE_MAX_PULSES) { p->gate_n++; go(p, PC_PRE_GATE, now); o.pump_kick = true; o.pump_ms = PC_GATE_PULSE_MS; o.outs = OUT_Q901; }   /* a big bus climbs pulse by pulse; an open-F202 node with D2 falls back to leakage (<= 1.5 V) after each */
            else { fault(p, E_PRE_OPEN, "open-fuse gate: LOAD+ did not hold charge after 8 pulses", now); return o; }
        }
        break;
    case PC_PRECHARGE:                                         /* §4 step 3. "Done" only from a PACK scan that started after precharge began (≥ 2 × 189 ms): an older value may show a bus
                                                                  the load has since drained (core review BLOCKER 1) */
        if (dt >= PC_GATE_WAIT_MS && in->load_mv >= bp - (p->skipped ? PC_TOPUP_GAP_MV : PC_PRE_DONE_GAP_MV) && in->load_mv <= bp + PC_LOAD_OVER_MV) { go(p, PC_CLOSING, now); p->t_hv = now; o.outs = OUT_GV14_EN | OUT_Q901; o.pump_kick = true; p->t_pump = now; break; }
        if (dt >= PC_PRE_TIMEOUT_MS) {
            if (!p->retried) { p->retried = true; p->t_pre_last = now; go(p, PC_PRECHARGE, now); }   /* one retry per press (R911 ≤ 2 × 10.7 J) */
            else { fault(p, E_PRE, in->k1101_fitted ? "precharge time-out twice" : "precharge time-out twice: with no K1101 the inverter starts on LOAD+ and 10 ohm cannot lift it; fit K1101 or disconnect the inverter (pcb, PCB-19)", now); return o; }
        }
        o.outs = OUT_Q901;
        if (now - p->t_pump >= PC_PUMP_REARM_MS) { o.pump_kick = true; p->t_pump = now; }
        break;
    case PC_CLOSING:                                           /* §4 step 4: pump on ≥ 20 ms after GV14_EN, then off */
        if (in->sample_ok) { int mx = 0; for (int i = 0; i < 4; i++) if (in->cell_mv[i] > mx) mx = in->cell_mv[i]; if (mx < PC_HV_MV) p->t_hv = now; }   /* B1 counts real time at >= 3.65 V only (re-review m1) */
        if (dt >= PC_X2_DRIVE_MS && !in->x2_low) { fault(p, E_CLOSE, "coil not driven after GV14_EN", now); return o; }
        if (dt < PC_OPERATE_MS) { o.outs = OUT_GV14_EN | OUT_Q901; break; }   /* on the burst started at entry */
        o.outs = OUT_GV14_EN;
        if (in->load_mv < bp - PC_PRE_DONE_GAP_MV) { fault(p, E_CLOSE, "LOAD+ fell after the pump stopped: contacts did not close, or inverter fuse blown. Before clearing or switching on again, unplug the DC load and check the 50 A inverter fuse", now); return o; }
        if (dt >= PC_OPERATE_MS + PC_CONFIRM_MS) { go(p, PC_CLOSED, now); p->bus_good = true; p->drop_scans = 0; p->why = "closed"; p->uv_on = p->hot_on = p->over_on = false; p->chg_on = false; p->chg_latched = false; p->t_rly = now; p->t_ext = now;   /* t_hv is NOT reset here: it starts at CLOSING entry, when the coil is first driven (fuzz v2) */ p->ac_ok = false; p->cov_watch = false; p->t_mis = now; p->t_oc = now; }
        break;
    case PC_CLOSED:
        o.outs = OUT_GV14_EN;
        if (in->off_press) return begin_open(p, in, E_NONE, false, "button off");   /* re-review M1: same order as U1/C1 (relay first, R1b) */
        if (!in->x2_low) { if (dt >= PC_X1_MS && now - p->t_pump >= PC_X1_MS) { fault(p, E_DROP, "coil drive released while closed (X1)", now); o.outs = 0; return o; } }
        else p->t_pump = now;                                  /* t_pump reused as "X2 last seen low" while CLOSED */
        if (in->load_mv < bp - PC_PRE_DONE_GAP_MV) {   /* X1b: contacts open although driven; below for 2 PACK scans */
            if (!p->drop_scans) { p->drop_scans = 1; p->t_drop = now; }
            else if (now - p->t_drop >= PC_GATE_WAIT_MS) { fault(p, E_DROP, "LOAD+ below B+ while closed (X1b): contacts open, inverter fuse blown, or LOAD+ wire or F202 open. Before clearing or switching on again, unplug the DC load and check the 50 A inverter fuse", now); o.outs = 0; return o; }
        } else p->drop_scans = 0;
        {   /* T1/T2: latched, open at once (not in the R1b order) */
            const char *w = NULL; bool bad = !temps_window(in, &w);
            if (bad && !p->hot_on) { p->hot_on = true; p->t_hot = now; } else if (!bad) p->hot_on = false;
            if (p->hot_on && now - p->t_hot >= PC_TEMP_MS) {
                if (p->chg_on) { p->chg_on = false; p->t_rly = now; }          /* re-review item 8: relay first, GV14 >= 20 ms later (R1b) */
                if (p->rly_was_on && now - p->t_rly < PC_RLY_RELEASE_MS) { o.outs = OUT_GV14_EN; break; }
                fault(p, E_TEMP, w, now); o.outs = 0; return o;
            }
        }
        {   /* U1: min cell < 2.90 V for 5 s: open in order, no latch */
            int mn = in->cell_mv[0]; for (int i = 1; i < 4; i++) if (in->cell_mv[i] < mn) mn = in->cell_mv[i];
            if (mn < PC_UV_MV && !p->uv_on) { p->uv_on = true; p->t_uv = now; } else if (mn >= PC_UV_MV) p->uv_on = false;
            if (p->uv_on && now - p->t_uv >= PC_UV_MS) return begin_open(p, in, E_NONE, false, "min cell under 2.90 V for 5 s (U1)");
        }
        {   /* C1: discharge over the limit. Budget (burst_step): 30 s at the burst limit, recovering below the continuous limit. It never opens a pack that is within the continuous limit */
            double ib; const double ic = limits(in, &ib), i = in->current_ma / 1000.0;
            bool over = i > ib;
            if (over && !p->over_on) { p->over_on = true; p->t_over = now; } else if (!over) p->over_on = false;
            if ((i > ic && p->burst_as2 > (ib * ib - ic * ic) * PC_BURST_S) || (p->over_on && now - p->t_over >= PC_OVER_MS))
                return begin_open(p, in, E_NONE, false, "discharge current over the limit (C1)");
        }
        { st_code_t q = charge(p, in, &o); if (q != E_NONE) { fault(p, q, p->chg_why, now); o.outs = 0; return o; } }
        break;
    case PC_INV_OFF: {                                         /* GV14 stays closed while the inverter stops, or while |I| > 400 A. Every trip that opens
                                                                  at once still does (§8; core review M2): B1, link, shunt, self-test, X1, temperature */
        o.outs = OUT_GV14_EN; const char *w;
        if (in->bq_dsg_fault) { fault(p, E_BQ, "BQ discharge-side fault (B1)", now); o.outs = 0; return o; }
        if (!in->sample_ok || !in->shunt_ok || !in->selftest_ok) { fault(p, !in->sample_ok ? E_SPI : !in->shunt_ok ? E_SHUNT : E_BOOT, in->sample_ok && !in->shunt_ok ? PC_TXT_SHUNT : "link or self-test lost while opening", now); o.outs = 0; return o; }
        if (!in->x2_low) { fault(p, E_DROP, "coil drive released while opening (X1)", now); o.outs = 0; return o; }
        if (!temps_window(in, &w)) { fault(p, E_TEMP, w, now); o.outs = 0; return o; }
        bool low = in->current_ma <= PC_BREAK_MAX_A * 1000 && in->current_ma >= -PC_BREAK_MAX_A * 1000;
        if ((in->k1101_fitted ? dt >= PC_INV_OFF_MS : (!p->rly_hold || (dt >= PC_RLY_RELEASE_MS && !in->rly_driven) || dt >= PC_RLY_RELEASE_MS + PC_RLY_SETTLE_MS)) && low)   /* a relay node stuck low must not hold the GV14 (safety hunt H2-4): the 10 s below are for > 400 A only */
            { go(p, PC_OPENING, now); o.outs = 0; }
        else if (dt >= PC_BREAK_WAIT_MS) { go(p, PC_OPENING, now); o.outs = 0; p->why = "over 400 A for 10 s: opening anyway (the MRBF opens 500 A in about 10 s) ⚠️"; }
        break; }
    case PC_OPENING:                                           /* coil drive must release within 50 ms */
        if (!in->x2_low) { opened(p, now); if (p->pending_latch) { st_code_t q = p->pending; fault(p, q, p->why, now); } else go(p, PC_READY, now); p->pending = E_NONE; p->pending_latch = false; break; }
        if (dt >= PC_X1_MS) {
            bool closed = in->shunt_ok && (in->current_ma > PC_IDLE_MA || in->current_ma < -PC_IDLE_MA);   /* LOAD+ is no evidence here: the bus stays charged after an open */
            fault(p, closed ? E_X2 : E_GV14, closed ? "coil still driven and current flows after open" : "coil node low after open, no current (open coil?)", now); return o;
        }
        break;
    case PC_FAULT: default: break;                             /* everything low; pc_clear() needs the caller's long-press rules (§7) */
    }
    return o;
}

/* Outputs follow the state, whatever path set them (R2; core review fix 2026-12-03: a fault found in CLOSING once returned GV14_EN high for that loop).
   READY, OPENING and FAULT drive nothing; only the closing states may hold GV14_EN; precharge only before CLOSED. */
pc_out_t pc_step(pc_t *p, const pc_in_t *in) {
    const pc_state_t was = p->state; pc_out_t o = step(p, in);
    if (in->k1101_fitted && p->state != was) { if (p->state == PC_CLOSED) o.inv_on = true; else if (was == PC_CLOSED) o.inv_off = true; }   /* §2: inverter on only in CLOSED (the close guard wants every cell >= 3.00 V), off on every way out. A trip drops GV14_EN in the same step, the pulse delays nothing */
    switch (p->state) {
    case PC_READY: case PC_OPENING: case PC_FAULT: o.outs = 0; o.pump_kick = false; break;
    case PC_PRE_GATE: case PC_PRE_WAIT: case PC_PRECHARGE: o.outs &= OUT_Q901; break;
    case PC_CLOSED: o.outs &= OUT_GV14_EN | OUT_CHG_RLY_EN; o.pump_kick = false; break;
    case PC_INV_OFF: o.outs &= OUT_GV14_EN; o.pump_kick = false; break;   /* R1b: charger relay first */
    case PC_CLOSING: default: o.outs &= OUT_GV14_EN | OUT_Q901; break;
    }
    return o;
}

void pc_apply(const st_hal_t *h, pc_out_t o) {
    const uint8_t own = OUT_GV14_EN | OUT_Q901 | OUT_CHG_RLY_EN, off = (uint8_t)(own & ~o.outs), on = (uint8_t)(own & o.outs);
    if (off) h->set(h->ctx, off, false);
    if (on) h->set(h->ctx, on, true);
    if ((o.inv_off || o.inv_on) && h->inv_command) h->inv_command(h->ctx, !o.inv_off);
}
