/* Lid button (J208 -> BUTTON, GPIO12): debounce and press classes. Portable; the ESP calls st_btn_step every 10 ms with the pressed level.
   Spec: selftest-spec.md 1.5 (latched fault needs a long press), 6 (short press shows the last fault for 5 s); intent.md (long press = off).
   The spec gives no times: every number below is a documented default, ⚠️ to confirm with Chris at the bench. */
#ifndef ST_BUTTON_H
#define ST_BUTTON_H
#include <stdbool.h>
#include <stdint.h>
#include "selftest.h"
#include "st_log.h"
#define BTN_DEBOUNCE_MS 30      /* ⚠️ default: level must be stable this long (contact bounce of a lid momentary, typ. < 10 ms) */
#define BTN_SHORT_MAX_MS 1500   /* ⚠️ default: shorter = short press (show the last fault) */
#define BTN_LONG_MS 3000        /* ⚠️ default: 3 s .. 10 s = long press (clear a latched fault, then re-run the self-test) */
#define BTN_OFF_MS 10000        /* ⚠️ default: 10 s .. 30 s = off (BQ SHUTDOWN via RST_SHUT); acts on release so a held button can't re-wake the BQ through TS2 */
#define BTN_STUCK_MS 30000      /* longer = stuck or shorted lead: ignored */
#define BTN_SHOW_MS 5000        /* spec 6 */
typedef enum { BTN_NONE = 0, BTN_SHORT, BTN_LONG, BTN_OFF } st_btn_ev_t;    /* 1.5 s .. 3 s gives nothing: a gap so a press is never read as the wrong class */
typedef struct { bool stable, raw, locked; uint32_t raw_t, down_t; } st_btn_t;
void st_btn_init(st_btn_t *b, bool pressed, uint32_t now_ms);               /* pressed at boot (the wake press) is ignored until it is released */
st_btn_ev_t st_btn_step(st_btn_t *b, bool pressed, uint32_t now_ms);        /* events fire on release */
/* FW-2 decision B (Chris, 2026-12-03): one 10 s hold opens the contactor first, then switches the pack off (BQ SHUTDOWN).
   SHUTDOWN only ever happens with the core idle (READY or FAULT: every output off). If the open has not finished within
   BTN_OFF_WAIT_MS the off is dropped and the pack stays on: never a shutdown with GV14 still driven. */
#define BTN_OFF_WAIT_MS 12000   /* > PC_BREAK_WAIT_MS 10 s (the core waits out > 400 A before opening) + 2 s for INV_OFF/OPENING */
typedef struct { bool pending; uint32_t t; } st_off_t;
typedef enum { OFF_NONE = 0, OFF_WAIT, OFF_NOW, OFF_DROPPED } st_off_act_t;
void st_off_arm(st_off_t *o, uint32_t now_ms);   /* call the moment BTN_OFF fires (10 ms loop), so a close press in the same second is already blocked (review M1) */
st_off_act_t st_off_step(st_off_t *o, bool off_ev, bool core_active, uint32_t now_ms);   /* call once per loop; OFF_NOW = do the SHUTDOWN now */
st_code_t st_btn_fault(const st_report_t *r, const log_entry_t *newest);    /* what a short press shows: the latched fault, else the newest logged one, else E_NONE */
#endif
