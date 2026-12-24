/* What the lid button and the website may do, in one place (spec/web-control.md, runtime-safety.md §4, §7). Portable C, no ESP-IDF; host-tested by sim/test_ctl.c.
 * main.c and the tests call the same functions: the 10 ms order (view, web request, close gate, core), the clear, and the HTTP request gate. */
#ifndef PC_CTL_H
#define PC_CTL_H
#include <stddef.h>
#include "pc_webctl.h"
#include "st_web.h"
/* the self-test's close gate without its B31 override: a held lid button never lets an untested precharge through (decisions.md D3) */
bool ctl_close_allowed(const st_hal_t *h, st_report_t *r);

typedef struct {
    const st_hal_t *h; st_report_t *r; pc_t *core; wc_t *wc;         /* core and wc may be NULL (build without the core): then only ctl_clears works, for the button */
    wc_view_t view; struct { bool set, ok; const char *why; } res;   /* res: a result waiting for the lock */
    bool clr; uint32_t clr_t, clr_epoch;                             /* a website clear taken, not yet run */
} ctl_t;                                                             /* main task only, except *wc (under the lock) */
typedef struct {
    uint32_t now_ms; st_btn_ev_t ev; bool btn_down, idle_off, off_pending, ota_unverified, ota_busy, job; uint32_t jobs;
    bool sample_ok; int cell_mv[4];                                  /* the core's last sample */
} ctl_in_t;
typedef struct {
    void *ctx;
    bool (*lock)(void *ctx, bool wait); void (*unlock)(void *ctx);   /* guards *wc. wait = false: try once (10 ms tick) */
    void (*core)(void *ctx, bool close, bool off, bool web);         /* one core tick: pc_in_t.close_press = close, .off_press = off, nothing added. web: a website command was taken (counts as use) */
    bool (*claim)(void *ctx);                                        /* take the job that a self-test needs, so no update can start; false = an update runs */
    void (*release)(void *ctx);
    void (*alarm_clear)(void *ctx);                                  /* BQ Alarm Status (spec guard 2) */
    void (*say)(void *ctx, const char *src, bool ok, const char *why);   /* result of a clear, for the console */
} ctl_io_t;
typedef struct { wc_cmd_t web; bool closing, off; const char *src; } ctl_out_t;   /* closing: a close was started; off: an open was asked for; src: who asked */
ctl_out_t ctl_tick(ctl_t *c, const ctl_in_t *in, const ctl_io_t *io);
/* After the 10 ms part of a pass: a long press, then a website clear taken in this pass. true = cleared AND the job is claimed: the caller must run the full self-test and then release the job */
bool ctl_clears(ctl_t *c, const ctl_in_t *in, bool long_press, uint8_t inputs, st_cmd_t k, const ctl_io_t *io);

/* POST /api/control/arm and /confirm: the whole request, in order: control on, password, length, body, fields, then arm or confirm. Returns the HTTP status and writes the JSON body; 0 = the body never came, close without an answer */
#define CTL_BODY_MAX 96
typedef struct {
    void *ctx; bool on;                                              /* on: the build has a real password */
    bool (*authed)(void *ctx);                                       /* password right and not locked out; NULL refuses */
    int (*recv)(void *ctx, char *b, size_t n);                       /* > 0 bytes read, else failed */
    int (*arm)(const char *cmd, const char *seen, char code[WC_CODE_LEN + 1], const char **why);   /* 0 = armed */
    int (*confirm)(const char *cmd, const char *code, const char **why);                           /* 0 = done, 1 = refused, 2 = not known */
} ctl_http_t;
int ctl_http(const ctl_http_t *q, bool confirm, size_t len, char *o, size_t n);
bool ctl_field(const char *body, const char *key, char *o, size_t n);   /* key=value of a form body; false when missing, empty or too long. No %-decoding: our values need none */
#endif
