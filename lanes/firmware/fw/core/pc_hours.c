#include "pc_hours.h"
#include "pc_lock.h"
#include <stddef.h>
#define MAGIC 0x38485243u
static uint32_t chk(uint32_t ms) { return MAGIC ^ ms ^ 0x5A5A5A5Au; }
uint32_t pc_hours_load(const pc_hours_blob_t *b, bool never, const pc_hours_rtc_t *r) {
    if (r->magic == MAGIC && r->chk == chk(r->ms) && r->ms <= PC_CHG_MAX_MS) return r->ms;   /* newer than any record */
    if (never) return 0;
    return b && b->version == PC_HOURS_VERSION && b->crc == pc_crc32(b, offsetof(pc_hours_blob_t, crc)) && b->ms < PC_CHG_MAX_MS ? b->ms : PC_CHG_MAX_MS;
}
pc_hours_blob_t pc_hours_blob(uint32_t ms) { pc_hours_blob_t b = {PC_HOURS_VERSION, ms, 0}; b.crc = pc_crc32(&b, offsetof(pc_hours_blob_t, crc)); return b; }
void pc_hours_note(pc_hours_rtc_t *r, uint32_t ms) { r->magic = 0; r->ms = ms; r->chk = chk(ms); r->magic = MAGIC; }
