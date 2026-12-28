#include "pc_hours.h"
#include "pc_lock.h"
#include <stddef.h>
#define MAGIC 0x38485243u
static uint32_t chk(uint32_t ms) { return MAGIC ^ ms ^ 0x5A5A5A5Au; }
static bool kept(const pc_hours_rtc_t *r) { return r->magic == MAGIC && r->chk == chk(r->ms) && r->ms <= PC_CHG_MAX_MS; }
bool pc_hours_lost(const pc_hours_blob_t *b, bool never, const pc_hours_rtc_t *r) { return !kept(r) && !never && !(b && b->version == PC_HOURS_VERSION && b->crc == pc_crc32(b, offsetof(pc_hours_blob_t, crc)) && b->ms != PC_HOURS_IN_USE); }
uint32_t pc_hours_load(const pc_hours_blob_t *b, bool never, const pc_hours_rtc_t *r) {
    if (kept(r)) return r->ms;                                       /* newer than any record */
    return never ? 0 : pc_hours_lost(b, never, r) || b->ms > PC_CHG_MAX_MS ? PC_CHG_MAX_MS : b->ms;
}
pc_hours_blob_t pc_hours_blob(uint32_t ms) { pc_hours_blob_t b = {PC_HOURS_VERSION, ms, 0}; b.crc = pc_crc32(&b, offsetof(pc_hours_blob_t, crc)); return b; }
void pc_hours_note(pc_hours_rtc_t *r, uint32_t ms) { r->magic = 0; r->ms = ms; r->chk = chk(ms); r->magic = MAGIC; }
