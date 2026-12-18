/* Auto-off after idle (spec/ask-autooff.md, FW-4): asks for the pack-off sequence (FW-2 B: charger relay, inverter, contactor, BQ SHUTDOWN)
 * when nothing has used the pack for the set time. Pure C, host-tested (sim/test_idle.c). */
#ifndef PC_IDLE_H
#define PC_IDLE_H
#include <stdbool.h>
#include <stdint.h>
#define PC_IDLE_BAND_MA     500      /* within 0.5 A of the pack's own draw = no load ⚠️ (set from the shunt offset at bring-up) */
#define PC_IDLE_BASE_MS     60000u   /* the pack's own draw is measured over the first minute after a close */
#define PC_IDLE_OWN_MAX_MA  2000     /* the pack's own draw is at most ~1.5 A (18.2 W worst at 12.0 V, FW-4; review 3: 2 A margin): a larger current while learning is a load, not own draw */
#define PC_IDLE_WARN_MS     300000u  /* the dashboard and LEDs warn for the last 5 min ⚠️ */
#define PC_IDLE_AVG_MS      1000u    /* the current is judged as 1 s averages (100 samples), so inverter bursts and single noisy samples don't decide anything */
#define PC_IDLE_LOW_MS      10000u   /* below the baseline for 10 s: a small load learned at the close has gone; learn again */
#define PC_IDLE_BLIND_MS    5000u    /* no valid current for 5 s counts as use; single bad frames are skipped */
#define PC_IDLE_ASK_MS      60000u   /* while due, the off is asked again every 60 s (an off that OTA blocked or that was dropped) */
typedef struct {
    uint32_t now_ms; bool closed;          /* contactor closed (CLOSED, charging included) */
    bool hold;                             /* never switch off now: a weld or X2 (current may flow with everything open), self-test or precharge job running */
    bool ac, activity, shunt_ok;           /* AC present, a button press this tick, current valid this sample */
    bool web;                              /* the dashboard was read this tick: counts as use only with the contactor open (Wi-Fi is the point there; closed, loads decide) */
    int current_ma;                        /* + = discharge */
} pc_idle_in_t;
typedef struct {
    uint32_t closed_limit_ms, open_limit_ms;   /* 0 = never (closed 60 min, FW-4; open 10 min) */
    int band_ma;                               /* PC_IDLE_BAND_MA after init; the ESP sets it from Kconfig BMS_IDLE_BAND_MA */
    bool was_closed; uint32_t t_closed, t_idle, t_shunt, t_acc, t_low, t_ask; bool low, asked;
    int64_t acc_sum; uint32_t acc_n; int64_t base_sum; uint32_t base_n; int base_ma; bool base_ok;
} pc_idle_t;
typedef struct { bool off; bool ask; bool warn; uint32_t left_s; } pc_idle_out_t;   /* off: due. ask: request the off now (once when due, then every 60 s). left_s: until off */
void pc_idle_init(pc_idle_t *s, uint32_t closed_limit_ms, uint32_t open_limit_ms, uint32_t now_ms);
pc_idle_out_t pc_idle_step(pc_idle_t *s, const pc_idle_in_t *in);
#endif
