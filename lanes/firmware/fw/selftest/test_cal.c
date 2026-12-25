#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include "st_cal.h"
static int n, f;
#define T(c, m) do { n++; if (!(c)) { f++; printf("FAIL %s (%s:%d)\n", m, __FILE__, __LINE__); } } while (0)
int main(void) {
    cal_blob_t c; bool m = true; cal_defaults(&c);
    T(cal_valid(&c) && c.set_mask == 0, "defaults are valid and unmeasured");
    T(cal_get(&c, CAL_SHUNT_GAIN_PPM, &m) == 1000000 && !m, "default gain 1.000000, unmeasured");
    T(cal_set(&c, "shunt_off", -37) && cal_get(&c, CAL_SHUNT_OFFSET_MA, &m) == -37 && m && cal_valid(&c), "set offset: measured, still valid");
    { cal_blob_t e; cal_defaults(&e); bool k; T(cal_get(&e, CAL_LOAD_OFFSET_MV, &k) == 0 && !k, "load_off missing: 0 and not measured"); T(cal_set(&e, "load_off", 500) && cal_set(&e, "load_off", -500) && !cal_set(&e, "load_off", 501) && !cal_set(&e, "load_off", -501) && cal_get(&e, CAL_LOAD_OFFSET_MV, &k) == -500 && k, "load_off +-0.5 V, beyond it refused"); }
    T(!cal_set(&c, "shunt_off", 301) && cal_get(&c, CAL_SHUNT_OFFSET_MA, NULL) == -37, "out of range: refused, old value kept");
    T(!cal_set(&c, "shunt_sign", -1), "no shunt_sign field (one sign source: Kconfig)");
    T(!cal_set(&c, "shunt_gain", 969999) && !cal_set(&c, "shunt_gain", 1030001) && cal_set(&c, "shunt_gain", 970000), "gain limited to ±3 %");
    cal_clear(&c, "shunt_gain");
    T(!cal_set(&c, "no_such", 1), "unknown name refused");
    T(!cal_set(&c, NULL, 1), "NULL name refused");
    cal_blob_t d; T(cal_load(&d, &c, sizeof c) && memcmp(&c, &d, sizeof c) == 0, "round trip through bytes");
    cal_blob_t t = c; ((uint8_t *)&t)[9] ^= 0x10; T(!cal_load(&d, &t, sizeof t) && d.set_mask == 0 && cal_valid(&d), "one flipped bit: CRC fails, defaults, reported as rejected");
    cal_load(&d, &c, sizeof c - 1); T(d.set_mask == 0, "short blob: defaults");
    T(cal_load(&d, NULL, 0) && d.set_mask == 0, "no blob: defaults, not a rejection");
    t = c; t.version = CAL_VERSION + 1; cal_seal(&t); cal_load(&d, &t, sizeof t); T(d.set_mask == 0, "other version: defaults");
    t = c; t.v[CAL_RAIL_3V3_MV] = 5000; t.set_mask |= 1u << CAL_RAIL_3V3_MV; cal_seal(&t); cal_load(&d, &t, sizeof t); T(d.set_mask == 0, "sealed but out of range: defaults");
    t = c; t.set_mask |= 0x8000; cal_seal(&t); T(!cal_valid(&t), "unknown mask bit: invalid");
    t = c; t.v[CAL_RAIL_3V3_MV] = 5000; cal_seal(&t); T(cal_valid(&t), "out-of-range value in an unmeasured field is ignored (default used)");
    T(cal_clear(&c, "shunt_off") && cal_get(&c, CAL_SHUNT_OFFSET_MA, &m) == 0 && !m && cal_valid(&c), "clear: default, unmeasured");
    for (int i = 0; i < CAL_N; i++) { cal_blob_t e; cal_defaults(&e); T(cal_set(&e, CAL_FIELDS[i].name, CAL_FIELDS[i].hi) && cal_set(&e, CAL_FIELDS[i].name, CAL_FIELDS[i].lo), CAL_FIELDS[i].name); }
    T(cal_get(&c, CAL_N, &m) == 0 && !m, "id out of range: 0, unmeasured");
    { cal_blob_t s; cal_defaults(&s); T(cal_shunt_ma(&s, 12345) == 12345 && cal_shunt_ma(&s, -500) == -500, "uncalibrated shunt: raw passes through");
      cal_set(&s, "shunt_off", 40); cal_set(&s, "shunt_gain", 1020000);
      T(cal_shunt_ma(&s, 40) == 0, "offset removed: raw 40 reads 0");
      T(cal_shunt_ma(&s, 100040) == 102000, "gain 1.02: 100 A raw reads 102 A");
      T(cal_shunt_ma(&s, -400000) == -408041, "400 A the other way: no overflow, rounded");
      cal_set(&s, "shunt_gain", 1030000); T(cal_shunt_ma(&s, 2147483647) == INT32_MAX && cal_shunt_ma(&s, -2147483647 - 1) == -INT32_MAX, "int32 extremes saturate to ±INT32_MAX (safe to negate)"); }
    printf("cal: %d checks, %d failures\n", n, f);
    return f != 0;
}
