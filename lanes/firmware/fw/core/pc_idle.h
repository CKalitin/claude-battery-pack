/* Auto-off after idle (spec/ask-autooff.md, FW-4): asks for the pack-off sequence (FW-2 B: charger relay, inverter, contactor, BQ SHUTDOWN)
 * when nothing has used the pack for the set time. Pure C, host-tested (sim/test_idle.c). */
#ifndef PC_IDLE_H
#define PC_IDLE_H
#include <stdbool.h>
#include <stdint.h>
#define PC_IDLE_BAND_MA     500      /* within 0.5 A of the pack's own draw = no load ⚠️ (set from the shunt offset at bring-up) */
#define PC_IDLE_BASE_MS     60000u   /* the pack's own draw is measured over the first minute after a close */
#define PC_IDLE_OWN_MAX_MA  1500     /* the pack's own draw is at most ~1.4 A (18.2 W worst, FW-4): a larger current while learning is a load, not own draw */
#define PC_IDLE_WARN_MS     300000u  /* the dashboard and LEDs warn for the last 5 min ⚠️ */
typedef struct {
    uint32_t now_ms; bool closed;          /* contactor closed (CLOSED, charging included) */
    bool ac, activity, shunt_ok;           /* AC present, a button press this tick, current valid */
    bool web;                              /* the dashboard was read this tick: counts as use only with the contactor open (Wi-Fi is the point there; closed, loads decide) */
    int current_ma;                        /* + = discharge */
} pc_idle_in_t;
typedef struct {
    uint32_t closed_limit_ms, open_limit_ms;   /* 0 = never (closed: FW-4's answer; open: 10 min proposed) */
    bool was_closed; uint32_t t_closed, t_idle; int64_t base_sum; uint32_t base_n; int base_ma; bool base_ok;
    int band_ma;                               /* PC_IDLE_BAND_MA after init; the ESP sets it from Kconfig BMS_IDLE_BAND_MA */
} pc_idle_t;
typedef struct { bool off; bool warn; uint32_t left_s; } pc_idle_out_t;   /* left_s: until off, valid when a limit applies */
void pc_idle_init(pc_idle_t *s, uint32_t closed_limit_ms, uint32_t open_limit_ms, uint32_t now_ms);
pc_idle_out_t pc_idle_step(pc_idle_t *s, const pc_idle_in_t *in);
#endif
