/* core/pc_lock.c: the GV14 opened against charge current (runtime-safety.md §5a). */
#include <stdio.h>
#include <string.h>
#include <stddef.h>
#include "../core/pc_lock.h"
#include "../core/pc_hours.h"
const char *st_code_name(st_code_t c) { return c == E_BQ ? "E_BQ" : "?"; }
static int n, f;
#define T(c, m) do { n++; if (!(c)) { f++; printf("FAIL %s (%s:%d)\n", m, __FILE__, __LINE__); } } while (0)
static pc_lock_t L; static pc_lock_rtc_t R; static pc_lock_in_t I; static uint32_t t;
static void go(int ticks) { while (ticks--) { t += 10; I.now_ms = t; pc_lock_step(&L, &I, &R); I.was_on = I.on; } }
static void start(bool on, bool driven, int charge_ma) { pc_lock_init(&L, NULL, 0, true); memset(&R, 0, sizeof R); t = 0xFFFFFF00u; I = (pc_lock_in_t){.was_on = on, .on = on, .driven = driven, .shunt_ok = true, .sample_ok = true, .ma = -charge_ma, .load_mv = 13400, .bplus_mv = 13400}; go(50); T(!L.b.on && !L.ev, "nothing while closed"); }
static void open_by(int by) { I.on = false; I.by = by; go(1); }
static int saves; static bool save_ok; static pc_lock_blob_t F; static bool sv(const pc_lock_blob_t *b) { saves++; if (save_ok) F = *b; return save_ok; }
static bool seen(int32_t a, int32_t b, int32_t c, int32_t d) { return L.b.on && L.ev && L.dirty && L.b.v[0] == a && L.b.v[1] == b && L.b.v[2] == c && L.b.v[3] == d; }
static void routes(void) {
    start(true, true, 20000); open_by(PC_LOCK_BY_ORDER); T(!L.b.on, "one pass later, for the relay node"); go(1); T(seen(20000, 0, 13400, PC_LOCK_BEFORE | PC_LOCK_AFTER) && L.b.count == 1 && L.b.max_ma == 20000, "relay node stuck, 20 A");
    start(true, true, 20000); I.on = false; I.by = E_BQ; go(1); I.driven = false; go(1); T(seen(20000, 0, 13400, E_BQ | PC_LOCK_BEFORE), "a trip that drops both at once; the node lets go afterwards");
    /* healthy: relay off, node released, 20 ms later the contactor, the shunt still shows the last charge current */
    start(true, true, 20000); I.driven = false; go(2); open_by(PC_LOCK_BY_ORDER); I.ma = 0; go(200); T(!L.b.on && !L.ev && !L.b.count, "healthy button-off while charging: no entry");
    start(true, true, 20000); I.driven = false; go(2); open_by(PC_LOCK_BY_ORDER); I.load_mv = 13701; go(39); T(!L.b.on, "LOAD+ is judged after two PACK scans"); go(1); T(seen(20000, 0, 13701, PC_LOCK_BY_ORDER), "relay contacts welded: LOAD+ goes over B+ by more than 0.3 V");
    start(true, true, 20000); I.driven = false; go(2); open_by(PC_LOCK_BY_ORDER); I.load_mv = 13700; go(200); T(!L.b.on, "0.3 V exactly: no");
    start(true, true, 20000); I.driven = false; go(2); open_by(PC_LOCK_BY_ORDER); I.load_mv = 14400; I.sample_ok = false; go(200); T(!L.b.on, "a lost sample says nothing about LOAD+");
    start(true, true, 20000); I.driven = false; go(3); open_by(0); go(1); T(!L.b.on, "node released 40 ms ago: LOAD+ decides"); start(true, true, 20000); I.driven = false; go(4); open_by(0); go(1); T(L.b.on, "50 ms ago: the current counts by itself");
    start(true, false, 2000); open_by(0); go(60); T(!L.b.on, "2.000 A with no relay: under the threshold"); start(true, false, 2001); open_by(PC_LOCK_BY_UV); go(1); T(seen(2001, 0, 13400, PC_LOCK_BY_UV), "2.001 A from another source");
    start(true, false, -30000); open_by(PC_LOCK_BY_OC); go(60); T(!L.b.on, "discharging: no entry");
    start(true, true, -5000); open_by(0); go(1); T(seen(-5000, 0, 13400, PC_LOCK_BEFORE | PC_LOCK_AFTER) && L.b.max_ma == 0, "relay driven, but the pack discharges: entry with the true sign, no highest charge current");
    /* the shunt */
    start(true, true, 20000); I.shunt_ok = false; go(10); open_by(E_SHUNT); go(1); T(seen(20000, 110, 13400, E_SHUNT | PC_LOCK_BEFORE | PC_LOCK_AFTER), "last valid reading with its age");
    start(true, true, 20000); I.shunt_ok = false; go(100); open_by(E_SHUNT); go(1); T(seen(PC_LOCK_UNKNOWN, -1, 13400, E_SHUNT | PC_LOCK_BEFORE | PC_LOCK_AFTER) && !L.b.max_ma, "1 s without a reading: unknown, not 0");
    start(true, false, 20000); I.shunt_ok = false; go(100); open_by(E_SHUNT); go(60); T(!L.b.on, "no relay and only an old reading: no evidence");
    start(true, true, 20000); I.sample_ok = false; open_by(E_SPI); go(1); T(seen(20000, 0, -1, E_SPI | PC_LOCK_BEFORE | PC_LOCK_AFTER), "LOAD+ unknown is -1");
    /* contacts that opened by themselves first (BQ, coil supply): what was true up to 1 s before counts */
    for (int k = 0; k < 5; k++) { const int by[5] = {E_BQ, E_DROP, E_TEMP, PC_LOCK_BY_UV, PC_LOCK_BY_ORDER}; start(true, true, 20000); I.driven = false; I.ma = 0; go(60); open_by(by[k]); go(60); T(k < 2 ? seen(20000, 610, 13400, by[k] | PC_LOCK_BEFORE) : !L.b.on, "faults look back, openings with the relay first don't"); }
    start(true, true, 20000); I.driven = false; I.ma = 0; go(100); open_by(E_BQ); go(60); T(!L.b.on, "1 s after charging ended: no"); start(true, true, 20000); I.driven = false; I.ma = 0; go(60); t += 1000; open_by(E_BQ); go(60); T(!L.b.on, "nor over one long pass");
    start(false, true, 20000); I.was_on = false; go(100); T(!L.b.on, "contactor not commanded: nothing opened"); T(R.magic == 0, "and nothing to remember for a crash");
    start(true, true, 20000); open_by(0); go(1); L.ev = false; I.on = I.was_on = true; I.ma = -24000; go(50); open_by(0); go(1); T(L.b.count == 2 && L.b.max_ma == 24000 && L.ev, "counted, highest current"); I.on = I.was_on = true; I.ma = -3000; go(50); open_by(0); go(1); T(L.b.count == 3 && L.b.max_ma == 24000, "the highest stays");
}
static void crash(void) {
    { pc_lock_blob_t b = {0}; b.version = PC_LOCK_VERSION + 1; b.crc = pc_crc32(&b, offsetof(pc_lock_blob_t, crc)); pc_lock_init(&L, &b, sizeof b, false); T(L.b.on && L.bad, "a record of another version: locked"); }
    start(true, true, 18000); pc_lock_init(&L, NULL, 0, true); pc_lock_restart(&L, &R); T(seen(18000, -1, -1, PC_LOCK_BY_RESTART), "crash while charging"); pc_lock_init(&L, NULL, 0, true); pc_lock_restart(&L, &R); T(!L.b.on, "told once");
    start(true, true, 18000); I.shunt_ok = false; go(100); pc_lock_init(&L, NULL, 0, true); pc_lock_restart(&L, &R); T(seen(PC_LOCK_UNKNOWN, -1, -1, PC_LOCK_BY_RESTART), "crash, current unknown");
    start(true, false, -10000); pc_lock_restart(&L, &R); T(!L.b.on, "crash while discharging: nothing");
    start(true, true, 18000); I.driven = false; I.ma = 0; go(1); pc_lock_restart(&L, &R); T(!L.b.on, "charging had ended"); start(true, true, 18000); open_by(0); { pc_lock_t m; pc_lock_init(&m, NULL, 0, true); pc_lock_restart(&m, &R); T(!m.b.on, "contactor already open"); }
    start(true, true, 18000); R.ma ^= 1; pc_lock_restart(&L, &R); T(!L.b.on, "random memory after a power-on is not a crash");
    start(true, false, 20000); pc_lock_restart(&L, &R); T(L.b.on, "crash with another source charging");
}
static void record(void) {
    const char *w = ""; pc_lock_blob_t b; pc_lock_init(&L, NULL, 0, true); T(!L.b.on, "new board: not locked");
    start(true, true, 20000); open_by(0); T(!pc_lock_due(&L, t), "nothing to write yet"); go(1); T(pc_lock_due(&L, t), "to flash at once"); b = *pc_lock_seal(&L.b);
    pc_lock_saved(&L, false, t); T(L.b.on && L.dirty && !pc_lock_due(&L, t + PC_LOCK_RETRY_MS - 1) && pc_lock_due(&L, t + PC_LOCK_RETRY_MS), "write failed: locked in RAM, tried again after a minute"); pc_lock_saved(&L, true, t); T(!L.dirty && L.b.on && !pc_lock_due(&L, t + 999999), "written");
    pc_lock_init(&L, &b, sizeof b, false); T(L.b.on && !L.bad && L.b.count == 1 && L.b.max_ma == 20000 && L.b.v[0] == 20000, "restart: still locked, all values back");
    for (size_t i = 0; i < sizeof b; i++) { pc_lock_blob_t c = b; ((uint8_t *)&c)[i] ^= 4; pc_lock_init(&L, &c, sizeof c, false); T(L.b.on && L.bad, "one wrong bit anywhere: locked"); }
    pc_lock_init(&L, NULL, sizeof b, false); T(L.b.on && L.bad, "record gone or unreadable: locked"); pc_lock_init(&L, &b, sizeof b - 1, false); T(L.b.on && L.bad, "wrong length: locked");
    b.on = 0; pc_lock_init(&L, &b, sizeof b, false); T(L.b.on, "an unlocked record with the old checksum: locked");
    /* measurement: 9.5 to 40 A, 0.05 to 0.40 mOhm */
    T(pc_lock_judge(4000, 10000) == PC_OHM_OK && pc_lock_judge(4100, 10000) == PC_OHM_HIGH && pc_lock_judge(4001, 10000) == PC_OHM_HIGH, "0.40 passes, 0.41 fails, and so does a hair over"); T(pc_lock_judge(500, 10000) == PC_OHM_OK && pc_lock_judge(400, 10000) == PC_OHM_METER && pc_lock_judge(499, 10000) == PC_OHM_METER, "0.05 passes, 0.04 refused");
    T(pc_lock_judge(3000, 9499) == PC_OHM_AMPS && pc_lock_judge(3000, 9500) == PC_OHM_OK && pc_lock_judge(12000, 40000) == PC_OHM_OK && pc_lock_judge(12000, 40001) == PC_OHM_AMPS && pc_lock_judge(0, 0) == PC_OHM_AMPS && pc_lock_judge(0, 10000) == PC_OHM_METER && pc_lock_judge(999999999, 40000) == PC_OHM_HIGH, "currents, zero, nonsense");
    T(pc_lock_uohm(4000, 10000) == 400 && pc_lock_uohm(4001, 10000) == 401 && pc_lock_uohm(1, 0) == 0, "microohms, rounded up");
    start(true, true, 20000); open_by(0); go(1); L.ev = false; save_ok = false; T(!pc_lock_clear(&L, 3000, 10000, sv, &w) && L.b.on && !L.ev && strstr(w, "stays locked"), "flash refuses: stays locked");
    save_ok = true; saves = 0; T(!pc_lock_clear(&L, 4100, 10000, sv, &w) && !saves && L.b.on, "0.41: nothing written"); T(pc_lock_clear(&L, 3000, 10000, sv, &w) && !L.b.on && !L.dirty && L.ev && L.b.v[0] == 3000 && L.b.v[1] == 10000 && L.b.v[2] == 300 && L.b.v[3] == PC_LOCK_MEASURED && L.b.count == 1 && L.b.max_ma == 20000, "0.30: unlocked, values for the log, history kept");
    pc_lock_init(&L, &F, sizeof F, false); T(!L.b.on && !L.bad && L.b.count == 1, "and after a restart"); T(!pc_lock_clear(&L, 3000, 10000, sv, &w), "not locked: nothing to clear");
    pc_lock_init(&L, NULL, 0, false); T(pc_lock_clear(&L, 3000, 10000, sv, &w) && !L.bad && !L.b.on, "an unreadable record goes the same way");
    start(true, true, 20000); L.b.on = 1; open_by(0); T(!pc_lock_clear(&L, 3000, 10000, sv, &w), "an opening not yet judged");
    T(!strcmp(pc_lock_by(E_BQ | PC_LOCK_BEFORE), "E_BQ") && strstr(pc_lock_by(PC_LOCK_BY_RESTART), "may have") && strstr(pc_lock_by(0x300), "button") && strstr(pc_lock_by(PC_LOCK_BY_UV), "2.90") && strstr(pc_lock_by(PC_LOCK_BY_OC), "discharge"), "reasons in words");
}
static void hours(void) {                                            /* core/pc_hours */
    pc_hours_rtc_t r = {0}; pc_hours_blob_t b = pc_hours_blob(1000); T(pc_hours_load(&b, false, &r) == 1000, "switched off cleanly: the count"); T(pc_hours_load(NULL, true, &r) == 0, "a new board: 0"); T(pc_hours_load(NULL, false, &r) == PC_CHG_MAX_MS, "can't be read: wait");
    b.ms = 999; T(pc_hours_load(&b, false, &r) == PC_CHG_MAX_MS, "damaged: wait"); b = pc_hours_blob(PC_HOURS_IN_USE); T(pc_hours_load(&b, false, &r) == PC_CHG_MAX_MS, "power lost while in use: wait"); b = pc_hours_blob(1000); b.version = 2; b.crc = pc_crc32(&b, offsetof(pc_hours_blob_t, crc)); T(pc_hours_load(&b, false, &r) == PC_CHG_MAX_MS, "another version: wait");
    b = pc_hours_blob(PC_HOURS_IN_USE); pc_hours_note(&r, 5000); T(pc_hours_load(&b, false, &r) == 5000 && pc_hours_load(NULL, false, &r) == 5000 && pc_hours_load(NULL, true, &r) == 5000, "a reset: RAM has it"); r.ms++; T(pc_hours_load(&b, false, &r) == PC_CHG_MAX_MS, "RAM damaged: not used"); pc_hours_note(&r, PC_CHG_MAX_MS); T(pc_hours_load(NULL, true, &r) == PC_CHG_MAX_MS, "waiting stays waiting"); pc_hours_note(&r, PC_CHG_MAX_MS + 1); T(pc_hours_load(NULL, true, &r) == 0, "impossible: not used"); pc_hours_note(&r, 5000); r.magic = 0; T(pc_hours_load(&b, false, &r) == PC_CHG_MAX_MS, "power was off: RAM not used");
}
int main(void) { hours(); routes(); crash(); record(); printf("test_lock: %d checks, %d failures\n", n, f); return f != 0; }
