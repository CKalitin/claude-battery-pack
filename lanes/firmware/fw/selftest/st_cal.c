#include "st_cal.h"
#include <string.h>
#include <stddef.h>
const cal_field_t CAL_FIELDS[CAL_N] = {
    {"shunt_off", 0, -300, 300, "mA"},            /* zero-current reading, subtracted; ±300 mA keeps a real 2.3 A above PC_IDLE_MA (review 1 M2) ⚠️ not measured */
    {"shunt_gain", 1000000, 970000, 1030000, "ppm"},/* reading x gain / 1e6, from a known current; ±3 %: the limits can't drift more than that (review 1 M2) */
    {"imd_r0", 0, 0, 0, "ppm"},                      /* insulation-divider ratio at a known-good pack: unit and range not defined until bench 10/10a, so only 0 is accepted (review m8) ⚠️ */
    {"ntc_off", 0, -150, 150, "0.1 C"},     /* TH1301 to box air (pcb 2026-12-16: P17 dropped); display only, never fed to the safety core */
    {"rail_3v3", 3300, 3300, 3350, "mV"},   /* not below 3300: a low rail reads NTCs cold (review rail M1); not above 3350 (bringup step 6 band; a high value reads hot and could let charging start below 2 °C, review m4); pc_temp ignores values outside */            /* measured 3V3 for ADC scaling (pc_temp.h ⚠️ assumes 3300) */
    {"load_off", 0, -500, 500, "mV"},              /* the BQ's PACK pin reading (0x36 = LOAD+) minus the meter, bench check 30; subtracted in hal_esp.c. TI allows +-0.5 V: more means a fault. The LD pin (0x38) is never read, so it needs none */
};
static uint32_t crc32(const uint8_t *p, uint32_t n) { uint32_t c = 0xFFFFFFFFu; while (n--) { c ^= *p++; for (int k = 0; k < 8; k++) c = (c >> 1) ^ (0xEDB88320u & (0u - (c & 1u))); } return ~c; }
static uint32_t crc_of(const cal_blob_t *c) { return crc32((const uint8_t *)c, (uint32_t)offsetof(cal_blob_t, crc)); }
static bool in_range(int i, int32_t v) { return v >= CAL_FIELDS[i].lo && v <= CAL_FIELDS[i].hi; }
void cal_defaults(cal_blob_t *c) { memset(c, 0, sizeof *c); c->version = CAL_VERSION; for (int i = 0; i < CAL_N; i++) c->v[i] = CAL_FIELDS[i].def; cal_seal(c); }
void cal_seal(cal_blob_t *c) { c->crc = crc_of(c); }
bool cal_valid(const cal_blob_t *c) {
    if (c->version != CAL_VERSION || c->crc != crc_of(c) || (c->set_mask >> CAL_N)) return false;
    for (int i = 0; i < CAL_N; i++) if ((c->set_mask >> i & 1) && !in_range(i, c->v[i])) return false;
    return true;
}
static int find(const char *name) { for (int i = 0; i < CAL_N; i++) if (name && strcmp(name, CAL_FIELDS[i].name) == 0) return i; return -1; }
bool cal_set(cal_blob_t *c, const char *name, int32_t v) { const int i = find(name); if (i < 0 || !in_range(i, v)) return false; c->v[i] = v; c->set_mask |= (uint16_t)(1u << i); cal_seal(c); return true; }
bool cal_clear(cal_blob_t *c, const char *name) { const int i = find(name); if (i < 0) return false; c->v[i] = CAL_FIELDS[i].def; c->set_mask &= (uint16_t)~(1u << i); cal_seal(c); return true; }
int32_t cal_get(const cal_blob_t *c, cal_id_t id, bool *measured) {
    const bool m = id < CAL_N && (c->set_mask >> id & 1); if (measured) *measured = m;
    return id < CAL_N ? (m ? c->v[id] : CAL_FIELDS[id].def) : 0;
}
int32_t cal_shunt_ma(const cal_blob_t *c, int32_t raw) {
    const int64_t x = ((int64_t)raw - cal_get(c, CAL_SHUNT_OFFSET_MA, NULL)) * cal_get(c, CAL_SHUNT_GAIN_PPM, NULL);
    const int64_t r = x >= 0 ? (x + 500000) / 1000000 : -((-x + 500000) / 1000000);
    return r > INT32_MAX ? INT32_MAX : r < -INT32_MAX ? -INT32_MAX : (int32_t)r;   /* -INT32_MAX: the caller may negate it (Kconfig sign) */   /* saturate: a garbage raw reading must not wrap sign */
}
bool cal_load(cal_blob_t *d, const void *raw, uint32_t len) {
    if (raw && len == sizeof *d) { memcpy(d, raw, sizeof *d); if (cal_valid(d)) return true; }
    cal_defaults(d); return raw == NULL;
}
