/* What the lid button and the website may do, in one place (spec/web-control.md, runtime-safety.md §4, §7). Portable C, no ESP-IDF; host-tested by sim/test_ctl.c.
 * main.c and the tests call the same functions: the 10 ms order (view, web request, close gate, core), the clear, and the HTTP request gate. */
#ifndef PC_CTL_H
#define PC_CTL_H
#include <stddef.h>
#include "pc_webctl.h"
#include "st_web.h"
/* the self-test's close gate without its B31 override: a held lid button never lets an untested precharge through (decisions.md D3) */
bool ctl_close_allowed(const st_hal_t *h, st_report_t *r);

#define CTL_REST_MS 1000        /* ⚠️ default: a press counts only after the pack was at rest, with the button up and untouched, for this long (web-control.md rule 6) */
typedef struct {
    const st_hal_t *h; st_report_t *r; pc_t *core; wc_t *wc;         /* core and wc may be NULL (build without the core): then only ctl_button and ctl_clears work */
    wc_view_t view; struct { bool set, ok; const char *why; } res;   /* res: a result waiting for the lock */
    bool kept; uint32_t kept_t;                                      /* a button close that found the lock busy: tried again for WC_PEND_MS, dropped by any newer event */
    bool up, may, busy; uint32_t busy_t, flt, lng, jobs;                 /* lid button: seen up last tick; this press may close; no CTL_REST_MS of rest yet, last disturbed at busy_t; faults latched when this press started; the same of a finished long press, 0 = none; in->jobs last tick */
    wc_cmd_t todo; uint32_t clr_t, clr_epoch, a, b;                  /* a website command taken that runs at the end of the pass: a clear, or one with numbers (a, b) */
} ctl_t;                                                             /* main task only, except *wc (under the lock) */
typedef struct {
    uint32_t now_ms; st_btn_ev_t ev; bool btn_down, held, idle_off, off_pending, ota_unverified, ota_busy, job, locked, measure, again; uint32_t jobs; int step_a, soc_pct, t_min_dc;   /* btn_down: raw or debounced; held: debounced */
    bool sample_ok; int cell_mv[4];                                  /* the core's last sample */
} ctl_in_t;
typedef struct {
    void *ctx;
    bool (*lock)(void *ctx, bool wait); void (*unlock)(void *ctx);   /* guards *wc. wait = false: try once (10 ms tick) */
    void (*core)(void *ctx, bool close, bool off, bool web);         /* one core tick: pc_in_t.close_press = close, .off_press = off, nothing added. web: a website command was taken (counts as use) */
    bool (*close_begin)(void *ctx);                                  /* lock held: mark "close starting" so that no update starts; false = an update already runs. The mark goes once the core's new state is published */
    bool (*claim)(void *ctx);                                        /* take the job that a self-test needs, so no update can start; false = an update runs */
    void (*release)(void *ctx);
    void (*alarm_clear)(void *ctx);                                  /* BQ Alarm Status (spec guard 2) */
    bool (*act)(void *ctx, wc_cmd_t c, uint32_t a, uint32_t b, const char **why);   /* do it: unlock, step or again. Checked again before the call; may write flash */
    void (*say)(void *ctx, const char *src, bool ok, const char *why);   /* result of a clear, for the console */
} ctl_io_t;
typedef struct { wc_cmd_t web; bool closing, off; const char *src; } ctl_out_t;   /* closing: a close was started; off: an open was asked for; src: who asked */
ctl_out_t ctl_tick(ctl_t *c, const ctl_in_t *in, const ctl_io_t *io);
void ctl_button(ctl_t *c, const ctl_in_t *in);                       /* every 10 ms in a build without the core; ctl_tick does it itself */
/* After the 10 ms part of a pass: a long press that started with this fault already latched, then a website clear taken in this pass. true = cleared AND the job is claimed: the caller must run the full self-test and then release the job */
bool ctl_clears(ctl_t *c, const ctl_in_t *in, uint8_t inputs, st_cmd_t k, const ctl_io_t *io);

/* About once a minute: run a skipped precharge test again. Asks first whether it is needed, so nothing is claimed (and no website code dies) for nothing. true = it ran */
bool ctl_retry(const st_hal_t *h, st_report_t *r, const ctl_io_t *io);

/* POST /api/control/arm and /confirm: the whole request, in order: control on, password, length, body, fields, then arm or confirm. arm of "unlock" also needs mv= and a=, of "step" a=. Returns the HTTP status and writes the JSON body; 0 = the body never came, close without an answer */
#define CTL_BODY_MAX 96
typedef struct {
    void *ctx; bool on;                                              /* on: the build has a real password */
    bool (*authed)(void *ctx);                                       /* password right and not locked out; NULL refuses */
    int (*recv)(void *ctx, char *b, size_t n);                       /* > 0 bytes read, else failed */
    int (*arm)(const char *cmd, const char *seen, uint32_t a, uint32_t b, char code[WC_CODE_LEN + 1], const char **why);   /* 0 = armed */
    int (*confirm)(const char *cmd, const char *code, const char **why);                           /* 0 = done, 1 = refused, 2 = not known */
} ctl_http_t;
int ctl_http(const ctl_http_t *q, bool confirm, size_t len, char *o, size_t n);
bool ctl_field(const char *body, const char *key, char *o, size_t n);   /* key=value of a form body; false when missing, empty or too long. No %-decoding: our values need none */
#endif
