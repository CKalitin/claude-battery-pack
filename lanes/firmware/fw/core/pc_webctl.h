/* Website control: close, open, clear a fault (spec/web-control.md; Chris 2026-12-24, D7, D8). Portable C, no ESP-IDF, host-tested (sim/test_webctl.c).
 * Two steps: arm gives a one-time code bound to the command and the pack's state; confirm leaves one request, which the 10 ms tick takes at once or never.
 * The caller holds one lock around every call that takes a wc_t. wc_view_t updates belong to the main task alone. */
#ifndef PC_WEBCTL_H
#define PC_WEBCTL_H
#include <stdbool.h>
#include <stdint.h>
#include "pack_core.h"
#include "st_button.h"
#define WC_ARM_MS   12000u   /* a code's life: read two sentences (~5 s), tap, 2 s request time-out */
#define WC_PEND_MS  300u     /* the tick takes a request within this, or it is dropped */
#define WC_ACT_MS   1000u    /* a taken clear runs at the end of the main loop's pass: at most this much later */
#define WC_RES_MS   3000u    /* the HTTP task waits this long for the result of a taken command */
#define WC_VIEW_MS  500u     /* a view older than this (main loop busy with a self-test) refuses everything */
#define WC_REQUAL_MV 3000    /* E_BQ clears only with every cell at or above this (runtime-safety.md §7) */
#define WC_SKEW_MS  500u     /* the tick reads the clock before it gets the lock, so a code or request can look this much younger than now: that is age 0 */
#define WC_CODE_LEN 16       /* hex digits */
#define WC_SEEN_LEN 32       /* room for two fault codes, "-" and the 0 */
typedef enum { WC_NONE = 0, WC_CLOSE, WC_OPEN, WC_CLEAR, WC_UNLOCK, WC_STEP, WC_AGAIN } wc_cmd_t;   /* unlock: with the bench measurement, core/pc_lock. step: the first-use current step. again: another 8 h of charging */
typedef enum { WC_S_READY = 0, WC_S_CLOSING, WC_S_CLOSED, WC_S_OPENING, WC_S_FAULT } wc_cls_t;
typedef enum { WC_OK = 0, WC_R_BUSY, WC_R_OTA, WC_R_OFF, WC_R_JOB, WC_R_UNVERIFIED, WC_R_FAULT, WC_R_NOT_READY, WC_R_SELFTEST, WC_R_NOT_CLOSED, WC_R_NO_FAULT, WC_R_X2, WC_R_CELLS,
               WC_R_SEEN, WC_R_CODE, WC_R_CHANGED, WC_R_LATE, WC_R_BAD, WC_R_HELD, WC_R_ACTIVE, WC_R_LOCK, WC_R_NOT_LOCKED, WC_R_AMPS, WC_R_METER, WC_R_OHMS, WC_R_STEP, WC_R_TOP, WC_R_NOT_WAIT, WC_R_COUNT } wc_ref_t;
typedef struct {
    wc_cls_t cls; st_code_t core_fault, st_fault; bool st_latched;   /* core_fault: E_NONE unless the core is in FAULT; st_fault: E_NONE unless latched */
    bool ota_busy, ota_unverified, off_pending, job, btn_down; uint32_t jobs;   /* btn_down: the lid button reads pressed, raw or debounced */  /* jobs: how many self-tests and precharge retries have started */
    bool close_ok; int min_cell_mv;                                  /* st_close_allowed without the B31 button override; lowest cell, 0 = no sample. Not counted as state changes */
    bool locked, measure;                                            /* the contactor must be measured first; a measurement is taken now */
    int step_a; bool again; int soc_pct, t_min_dc;                   /* the present step; charging waits after 8 h; charge level (-1 unknown) and coldest cell sensor (not state changes) */
    uint32_t epoch;                                                  /* the state counter, set by wc_update */
} wc_view_t;
typedef enum { WC_IDLE = 0, WC_PENDING, WC_TAKEN, WC_DONE } wc_phase_t;
typedef struct {
    wc_view_t v; bool have; uint32_t v_ms;
    wc_cmd_t armed; uint64_t code; uint32_t arm_ms, arm_epoch, a, b;   /* a, b: the command's two numbers (unlock: microvolts, mA; step: mA in b), fixed when it is armed */
    wc_phase_t phase; wc_cmd_t cmd; uint32_t t, epoch; bool ok; const char *why;
} wc_t;                                                              /* all zero = empty */
typedef enum { WC_WAIT = 0, WC_ACCEPTED, WC_REFUSED, WC_UNKNOWN } wc_res_t;
typedef struct { bool close, off; } wc_req_t;

wc_cls_t wc_class(pc_state_t s);
wc_cmd_t wc_cmd_parse(const char *s);                                /* "close", "open", "clear", "unlock", "step", "again"; anything else WC_NONE */
bool wc_milli(const char *s, uint32_t *v);                           /* "4", "4.05" or "4,05" to thousandths: at most 6 digits, then up to 3 decimals; nothing else */
bool wc_code_parse(const char *s, uint64_t *code);                   /* exactly 16 lower-case hex digits */
void wc_code_str(uint64_t code, char out[WC_CODE_LEN + 1]);
const char *wc_ref_name(wc_ref_t r);
void wc_seen(const wc_view_t *v, char out[WC_SEEN_LEN]);             /* both latches as a clear must name them: "<core>-<self-test>", "none" for an empty one, e.g. E_OC-E_BOOT */
wc_ref_t wc_check(const wc_view_t *v, wc_cmd_t c);                   /* may this command be asked for now? The core's own guard still decides a close */
wc_ref_t wc_numbers(const wc_view_t *v, wc_cmd_t c, uint32_t a, uint32_t b);   /* are the command's numbers allowed now? Asked when it is armed and again where it runs */
bool wc_requal(bool sample_ok, const int cell_mv[4]);                /* E_BQ re-qualified: a good sample and every cell >= 3.00 V */
/* main task */
void wc_update(wc_view_t *v, wc_view_t now, bool button_event);      /* every tick, lock or not: moves the state counter on any change (a lid-button press edge too) or lid-button event */
wc_cmd_t wc_step(wc_t *w, const wc_view_t *v, uint32_t now_ms);      /* every tick that gets the lock: publishes the view; returns a command to act on in this tick, or WC_NONE */
wc_ref_t wc_still(const wc_view_t *v, uint32_t epoch, wc_cmd_t c, uint32_t t_taken, uint32_t now_ms);   /* a taken clear, checked again where it runs */
void wc_done(wc_t *w, bool ok, const char *why);                     /* result of the taken command; why = a string constant */
wc_req_t wc_requests(wc_cmd_t web, st_btn_ev_t btn, bool held, bool idle_off, pc_state_t s, bool off_pending, bool ota_unverified, bool ota_busy);   /* button and web into the core's two inputs */
/* HTTP task */
wc_ref_t wc_arm(wc_t *w, wc_cmd_t c, const char *seen, uint64_t rnd, uint32_t now_ms);   /* a command without numbers */
wc_ref_t wc_arm_v(wc_t *w, wc_cmd_t c, const char *seen, uint32_t a, uint32_t b, uint64_t rnd, uint32_t now_ms);
wc_ref_t wc_confirm(wc_t *w, wc_cmd_t c, uint64_t code, uint32_t now_ms);
wc_res_t wc_poll(wc_t *w, uint32_t now_ms, const char **why);        /* after a confirm, until it is not WC_WAIT. Withdraws a request the tick has not taken in time */
void wc_cancel(wc_t *w);                                             /* an update or self-test starts: drops the code and any request not yet taken */
#endif
