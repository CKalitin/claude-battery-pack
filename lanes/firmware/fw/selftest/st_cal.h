/* Calibration store (plan phase 8): values measured on the bench, kept in NVS, read at boot. Pure part, host-tested (test_cal.c).
   One blob with a version and a CRC: a torn or foreign blob reads as "uncalibrated" (every field at its default), never as a wrong number.
   Each field has a range; a value outside it is refused when set and treated as uncalibrated when loaded. */
#ifndef ST_CAL_H
#define ST_CAL_H
#include <stdbool.h>
#include <stdint.h>
#define CAL_VERSION 3                    /* 3: load_off added (a version 2 blob is rejected: measure again; no board has one yet). 2: shunt_sign dropped (review 1 M1: the sign comes only from Kconfig BMS_SHUNT_SIGN, so a rejected blob can never flip it) */
typedef enum { CAL_SHUNT_OFFSET_MA = 0, CAL_SHUNT_GAIN_PPM, CAL_IMD_R0_PPM, CAL_BOARD_NTC_OFFSET_DC, CAL_RAIL_3V3_MV, CAL_LOAD_OFFSET_MV, CAL_N } cal_id_t;
typedef struct { uint16_t version; uint16_t set_mask; int32_t v[CAL_N]; uint32_t crc; } cal_blob_t;   /* set_mask bit i: field i measured */
typedef struct { const char *name; int32_t def, lo, hi; const char *unit; } cal_field_t;
extern const cal_field_t CAL_FIELDS[CAL_N];
void cal_defaults(cal_blob_t *c);                                   /* every field at its default, set_mask 0 */
bool cal_valid(const cal_blob_t *c);                                /* version, CRC and every set field in range */
void cal_seal(cal_blob_t *c);                                       /* recompute the CRC after a change */
bool cal_set(cal_blob_t *c, const char *name, int32_t v);           /* by name (CAL_FIELDS[].name, ≤ 10 characters); false (unchanged) if unknown or out of range */
bool cal_clear(cal_blob_t *c, const char *name);                    /* back to default, unmeasured */
int32_t cal_get(const cal_blob_t *c, cal_id_t id, bool *measured);  /* the value, or the default if unmeasured */
bool cal_load(cal_blob_t *dst, const void *raw, uint32_t len);      /* from NVS bytes: anything invalid gives cal_defaults; returns false when bytes were present but rejected */
int32_t cal_shunt_ma(const cal_blob_t *c, int32_t raw_ma);         /* (raw - offset) x gain / 1e6, rounded, saturated to ±INT32_MAX; uncalibrated fields use defaults */
#endif
