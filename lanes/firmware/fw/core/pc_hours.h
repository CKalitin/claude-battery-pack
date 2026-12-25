/* The 8 h charge time over a restart (ops 2026-12-24, round 6 D). Counted by pack_core (pc_t.chg_ms). Portable C; NVS is esp/main/keep_nvs.
 * NVS can't be written while the contactor is closed (a write stops both cores for up to 500 ms), so the running count is only in RAM that outlives a reset.
 * In NVS: at every start "in use" (count not known), at switch-off the count. A start that finds "in use" and no RAM copy (power lost without switching off) waits for the press. */
#ifndef PC_HOURS_H
#define PC_HOURS_H
#include <stdbool.h>
#include <stdint.h>
#include "pack_core.h"
#define PC_HOURS_VERSION 1u
#define PC_HOURS_IN_USE  0xFFFFFFFFu
typedef struct { uint32_t version, ms, crc; } pc_hours_blob_t;
typedef struct { uint32_t magic, ms, chk; } pc_hours_rtc_t;          /* RAM that a reset doesn't clear */
uint32_t pc_hours_load(const pc_hours_blob_t *b, bool never, const pc_hours_rtc_t *r);   /* b = NULL: none, or it can't be read; never: a new board. Anything doubtful = PC_CHG_MAX_MS */
bool pc_hours_lost(const pc_hours_blob_t *b, bool never, const pc_hours_rtc_t *r);       /* the power went while the pack was in use, or that can't be ruled out (pc_lock) */
pc_hours_blob_t pc_hours_blob(uint32_t ms);
void pc_hours_note(pc_hours_rtc_t *r, uint32_t ms);                  /* every pass */
#endif
