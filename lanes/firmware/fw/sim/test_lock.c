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
static void go(int ticks) { while (ticks--) { t += 10; I.now_ms = t; pc_lock_step(&L, &I, &R); I.was_on = I.on; I.rly_on = I.on && I.rly_on; } }   /* the core drops the relay with the GV14 */
static void start(bool on, bool driven, int charge_ma) { pc_lock_init(&L, NULL, 0, true); memset(&R, 0, sizeof R); t = 0xFFFFFF00u; I = (pc_lock_in_t){.was_on = on, .on = on, .rly_on = driven, .driven = driven, .shunt_ok = true, .sample_ok = true, .ma = -charge_ma, .load_mv = 13400, .bplus_mv = 13400}; go(50); T(!L.b.on && !L.ev, "nothing while closed"); }
static void open_by(int by) { I.on = false; I.by = by; go(1); }
static void rly_off(void) { I.rly_on = I.driven = false; }             /* relay first, as an ordered opening does */
static void stuck(int by) { I.rly_on = false; go(7); open_by(by); go(1); }   /* commanded off 70 ms before, the node stays */
static int saves; static bool save_ok; static pc_lock_blob_t F; static bool sv(const pc_lock_blob_t *b) { saves++; if (save_ok) F = *b; return save_ok; }
static bool seen(int32_t a, int32_t b, int32_t c, int32_t d) { return L.b.on && L.ev && L.dirty && L.b.v[0] == a && L.b.v[1] == b && L.b.v[2] == c && L.b.v[3] == d; }
static bool is(uint32_t on, uint32_t locks, uint32_t good) { return L.b.on == on && L.b.count == locks && L.b.healthy == good; }
static void routes(void) {
    /* stuck: the node is still driven 50 ms after the command */
    start(true, true, 20000); I.rly_on = false; go(7); open_by(PC_LOCK_BY_ORDER); T(!L.b.on, "one pass later, for the relay node"); go(1); T(seen(20000, 0, 13400, PC_LOCK_BEFORE | PC_LOCK_AFTER) && is(PC_LOCK_ON, 1, 0) && L.b.max_ma == 20000, "relay node stuck, 20 A");
    start(true, true, 20000); open_by(E_BQ); go(4); T(!L.b.on && !L.ev, "both dropped at once: the relay has 50 ms"); go(1); T(seen(20000, 0, 13400, E_BQ | PC_LOCK_BEFORE | PC_LOCK_AFTER) && is(PC_LOCK_ON, 1, 0), "still driven at 50 ms: locked");
    /* healthy: released and no charge current at 50 ms */
    start(true, true, 20000); open_by(E_BQ); rly_off(); I.ma = 0; go(5); T(!L.ev, "LOAD+ has the last word"); go(34); T(!L.ev, "at 400 ms, not before"); go(1); T(is(PC_LOCK_NO, 0, 1) && L.ev && L.dirty && L.b.v[0] == 20000 && L.b.v[3] == (E_BQ | PC_LOCK_BEFORE | PC_LOCK_OK) && L.b.max_ma == 20000, "healthy: counted and logged, no lock");
    start(true, true, 20000); open_by(E_BQ); rly_off(); I.ma = -2000; go(60); T(is(PC_LOCK_NO, 0, 1), "2.000 A at 50 ms: no current"); start(true, true, 20000); open_by(E_BQ); rly_off(); I.ma = -2001; go(4); T(!L.b.on, "not judged early"); go(1); T(is(PC_LOCK_ON, 1, 0) && L.b.v[3] == (E_BQ | PC_LOCK_BEFORE), "2.001 A still flowing: locked");
    /* not known at 50 ms */
    for (int k = 0; k < 4; k++) { start(true, true, 20000); open_by(E_SPI); rly_off(); I.ma = 0; go(3); if (k == 0) I.shunt_ok = false; if (k == 1) I.sample_ok = false; go(2); I.shunt_ok = I.sample_ok = true; go(30); if (k == 2) I.sample_ok = false; if (k == 3) I.load_mv = 13701; go(5); T(is(PC_LOCK_CHECK, 0, 0) && L.ev && L.dirty && L.b.v[3] == (E_SPI | PC_LOCK_BEFORE | PC_LOCK_TOCHECK) && L.b.max_ma == 20000 && (k != 3 || L.b.v[2] == 13701), "shunt silent, chip link lost, link lost later, LOAD+ over B+: to be checked"); }
    start(true, true, 20000); open_by(E_SPI); rly_off(); I.ma = 0; I.load_mv = 13700; go(60); T(is(PC_LOCK_NO, 0, 1), "LOAD+ 0.3 V over B+ exactly: healthy");
    /* healthy, ordered: relay off, node released, 20 ms later the contactor, the shunt still shows the last charge current */
    start(true, true, 20000); rly_off(); go(2); open_by(PC_LOCK_BY_ORDER); I.ma = 0; go(200); T(!L.b.on && !L.ev && !L.b.count && !L.b.healthy, "healthy button-off while charging: no entry");
    start(true, true, 20000); rly_off(); go(2); open_by(PC_LOCK_BY_ORDER); I.load_mv = 13701; go(39); T(!L.b.on, "LOAD+ is judged after two PACK scans"); go(1); T(seen(20000, 0, 13701, PC_LOCK_BY_ORDER), "relay contacts welded: LOAD+ goes over B+ by more than 0.3 V");
    start(true, true, 20000); rly_off(); go(2); open_by(PC_LOCK_BY_ORDER); I.load_mv = 13700; go(200); T(!L.b.on && !L.ev, "0.3 V exactly: no");
    start(true, true, 20000); rly_off(); go(2); open_by(PC_LOCK_BY_ORDER); I.load_mv = 14400; I.sample_ok = false; go(200); T(!L.b.on, "a lost sample says nothing about LOAD+");
    start(true, true, 20000); rly_off(); go(3); open_by(0); go(1); T(!L.b.on, "node released 40 ms ago: LOAD+ decides"); start(true, true, 20000); rly_off(); go(4); open_by(0); go(1); T(L.b.on == PC_LOCK_ON, "50 ms ago: the current counts by itself");
    start(true, false, 2000); open_by(0); go(60); T(!L.b.on, "2.000 A with no relay: under the threshold"); start(true, false, 2001); open_by(PC_LOCK_BY_UV); go(1); T(seen(2001, 0, 13400, PC_LOCK_BY_UV), "2.001 A from another source"); start(true, false, 20000); open_by(PC_LOCK_BY_UV); I.ma = 0; go(1); T(is(PC_LOCK_ON, 1, 0), "that current stops with the opening: still locked");
    start(true, false, -30000); open_by(PC_LOCK_BY_OC); go(60); T(!L.b.on && !L.ev, "discharging: no entry");
    start(true, true, -5000); stuck(0); T(seen(-5000, 0, 13400, PC_LOCK_BEFORE | PC_LOCK_AFTER) && L.b.max_ma == 0, "relay driven, but the pack discharges: entry with the true sign, no highest charge current");
    /* the shunt */
    start(true, true, 20000); I.shunt_ok = false; go(3); stuck(E_SHUNT); T(seen(20000, 110, 13400, E_SHUNT | PC_LOCK_BEFORE | PC_LOCK_AFTER), "last valid reading with its age");
    start(true, true, 20000); I.shunt_ok = false; go(93); stuck(E_SHUNT); T(seen(PC_LOCK_UNKNOWN, -1, 13400, E_SHUNT | PC_LOCK_BEFORE | PC_LOCK_AFTER) && !L.b.max_ma, "1 s without a reading: unknown, not 0");
    start(true, false, 20000); I.shunt_ok = false; go(100); open_by(E_SHUNT); go(60); T(!L.b.on, "no relay and only an old reading: no evidence");
    start(true, true, 20000); I.rly_on = false; go(7); I.sample_ok = false; open_by(E_SPI); go(1); T(seen(20000, 0, -1, E_SPI | PC_LOCK_BEFORE | PC_LOCK_AFTER), "LOAD+ unknown is -1");
    /* contacts that opened by themselves first (BQ, coil supply): what was true up to 1 s before counts */
    for (int k = 0; k < 5; k++) { const int by[5] = {E_BQ, E_DROP, E_TEMP, PC_LOCK_BY_UV, PC_LOCK_BY_ORDER}; start(true, true, 20000); I.driven = false; I.ma = 0; go(60); open_by(by[k]); go(60); T(k < 2 ? is(PC_LOCK_NO, 0, 1) && L.b.v[0] == 20000 && L.b.v[1] == 610 && L.b.v[3] == (by[k] | PC_LOCK_BEFORE | PC_LOCK_OK) : !L.b.on && !L.ev, "faults look back, openings with the relay first don't"); }
    start(true, true, 20000); rly_off(); I.ma = 0; go(100); open_by(E_BQ); go(60); T(!L.ev, "1 s after charging ended: no"); start(true, true, 20000); rly_off(); I.ma = 0; go(60); t += 1000; open_by(E_BQ); go(60); T(!L.ev, "nor over one long pass");
    start(false, true, 20000); I.was_on = false; go(100); T(!L.b.on, "contactor not commanded: nothing opened"); T(R.magic == 0, "and nothing to remember for a crash");
    start(true, true, 20000); stuck(0); L.ev = false; I.on = I.was_on = true; I.ma = -24000; go(50); stuck(0); T(L.b.count == 2 && L.b.max_ma == 24000 && L.ev, "counted, highest current"); I.on = I.was_on = true; I.ma = -3000; go(50); stuck(0); T(L.b.count == 3 && L.b.max_ma == 24000, "the highest stays");
    I.ac_mv = 0; I.load_mv = 13400; I.driven = false; I.ma = 0; L.ev = false; go(60); T(is(PC_LOCK_ON, 3, 0) && !L.ev, "locked: the relay isn't looked at"); I.driven = true; I.ma = -3000;
    I.on = I.was_on = I.rly_on = true; go(50); open_by(E_BQ); rly_off(); I.ma = 0; go(60); T(is(PC_LOCK_ON, 3, 1), "a healthy opening never takes a lock away");
}
/* "to be checked": AC_SENSE and LOAD+ on the two sides of the relay */
static void unsure(int load, int ac) { start(true, true, 20000); open_by(E_SHUNT); rly_off(); I.ma = 0; I.shunt_ok = false; go(40); T(is(PC_LOCK_CHECK, 0, 0), "to be checked"); I.shunt_ok = true; I.load_mv = load; I.ac_mv = ac; L.ev = L.dirty = false; }
static void check(void) {
    unsure(13400, 0); go(25); T(L.b.on == PC_LOCK_CHECK, "not before 250 ms"); go(1); T(is(PC_LOCK_NO, 0, 1) && L.ev && L.dirty && L.b.v[0] == 20000 && L.b.v[3] == (E_SHUNT | PC_LOCK_BEFORE | PC_LOCK_OK), "unplugged, LOAD+ up, nothing on AC_SENSE: the contacts are open");
    unsure(200, 14200); go(30); T(is(PC_LOCK_NO, 0, 1), "plugged in, LOAD+ drained: open"); unsure(12700, 14200); go(30); T(is(PC_LOCK_NO, 0, 1), "1.5 V apart"); unsure(12701, 14200); go(300); T(is(PC_LOCK_CHECK, 0, 0) && !L.ev, "less: not known"); unsure(14200, 12701); go(300); T(is(PC_LOCK_CHECK, 0, 0), "nor the other way round");
    unsure(0, 0); go(6000); T(is(PC_LOCK_CHECK, 0, 0), "charger off, LOAD+ drained: no current, and that proves nothing"); I.pre = true; I.load_mv = 13000; go(30); T(is(PC_LOCK_NO, 0, 1), "the precharge lifts LOAD+, AC_SENSE stays: open");
    unsure(0, 0); I.pre = true; I.load_mv = I.ac_mv = 12399; go(60); T(is(PC_LOCK_CHECK, 0, 0), "precharge not done yet"); I.load_mv = I.ac_mv = 12400; go(25); T(L.b.on == PC_LOCK_CHECK, "250 ms again"); go(1); T(seen(20000, 0, 12400, E_SHUNT | PC_LOCK_BEFORE) && is(PC_LOCK_ON, 1, 0), "AC_SENSE follows LOAD+: welded, locked");
    unsure(0, 0); I.pre = I.driven = true; I.load_mv = 13000; go(30); T(is(PC_LOCK_ON, 1, 0) && (L.b.v[3] & PC_LOCK_AFTER), "node driven: locked");
    for (int k = 0; k < 6; k++) { unsure(13400, 0); if (k == 0) I.driven = true; if (k == 1) I.shunt_ok = false; if (k == 2) I.ma = -2001; if (k == 3) I.sample_ok = false; if (k == 4) I.ac_mv = -1; if (k == 5) I.on = I.was_on = true; go(300); T(is(PC_LOCK_CHECK, 0, 0), "node driven, no shunt, current, no sample, no AC reading, contactor on: not shown"); }
    unsure(13400, 0); for (int k = 0; k < 20; k++) { go(19); I.load_mv = 0; go(1); I.load_mv = 13400; } T(is(PC_LOCK_CHECK, 0, 0), "an old LOAD+ reading (189 ms) over a falling bus proves nothing");
    unsure(0, 0); pc_lock_blob_t b = *pc_lock_seal(&L.b); pc_lock_init(&L, &b, sizeof b, false); T(is(PC_LOCK_CHECK, 0, 0) && !L.bad, "survives a restart"); go(100); T(is(PC_LOCK_CHECK, 0, 0), "and waits"); I.load_mv = 13400; go(30); T(is(PC_LOCK_NO, 0, 1), "then healthy");
    { const char *w; L.b.on = PC_LOCK_CHECK; L.b.healthy = 9; save_ok = true; T(!pc_lock_measure(&L) && !pc_lock_clear(&L, 3000, 10000, sv, &w) && L.b.on == PC_LOCK_CHECK, "a measured contactor says nothing about the relay"); }
}
static void many(void) {
    const char *w; start(true, true, 20000); for (int k = 1; k <= 5; k++) { T(!pc_lock_measure(&L), "under 5: nothing asked"); I.on = I.was_on = I.rly_on = I.driven = true; I.ma = -20000; go(20); open_by(E_BQ); rly_off(); I.ma = 0; go(60); T(is(PC_LOCK_NO, 0, (uint32_t)k), "counted"); pc_lock_blob_t b = *pc_lock_seal(&L.b); pc_lock_init(&L, &b, sizeof b, false); T(is(PC_LOCK_NO, 0, (uint32_t)k) && !L.bad, "over a restart"); }
    T(pc_lock_measure(&L), "the 5th: measure at the next service"); save_ok = false; T(!pc_lock_clear(&L, 3000, 10000, sv, &w) && L.b.healthy == 5, "flash refuses: count stays"); save_ok = true; T(!pc_lock_clear(&L, 4100, 10000, sv, &w) && L.b.healthy == 5, "0.41: count stays"); T(pc_lock_clear(&L, 3000, 10000, sv, &w) && is(PC_LOCK_NO, 0, 0) && L.b.max_ma == 20000 && L.b.v[3] == PC_LOCK_MEASURED && !pc_lock_measure(&L), "accepted: counts from 0");
}
static void crash(void) {
    { pc_lock_blob_t b = {0}; b.version = PC_LOCK_VERSION + 1; b.crc = pc_crc32(&b, offsetof(pc_lock_blob_t, crc)); pc_lock_init(&L, &b, sizeof b, false); T(L.b.on && L.bad, "a record of another version: locked"); }
    start(true, true, 18000); pc_lock_init(&L, NULL, 0, true); pc_lock_restart(&L, &R); T(L.b.on == PC_LOCK_CHECK && seen(18000, -1, -1, PC_LOCK_BY_RESTART | PC_LOCK_TOCHECK) && !L.b.count, "crash while charging: to be checked"); pc_lock_init(&L, NULL, 0, true); pc_lock_restart(&L, &R); T(!L.b.on, "told once");
    start(true, true, 18000); I.shunt_ok = false; go(100); pc_lock_init(&L, NULL, 0, true); pc_lock_restart(&L, &R); T(seen(PC_LOCK_UNKNOWN, -1, -1, PC_LOCK_BY_RESTART | PC_LOCK_TOCHECK), "crash, current unknown");
    start(true, false, -10000); pc_lock_restart(&L, &R); T(!L.b.on, "crash while discharging: nothing");
    start(true, true, 18000); I.driven = false; I.ma = 0; go(1); pc_lock_restart(&L, &R); T(!L.b.on, "charging had ended"); start(true, true, 18000); open_by(0); { pc_lock_t m; pc_lock_init(&m, NULL, 0, true); pc_lock_restart(&m, &R); T(!m.b.on, "contactor already open"); }
    start(true, true, 18000); R.ma ^= 1; pc_lock_restart(&L, &R); T(!L.b.on, "random memory after a power-on is not a crash");
    start(true, false, 20000); pc_lock_restart(&L, &R); T(L.b.on == PC_LOCK_CHECK, "crash with another source charging"); start(true, true, 18000); L.b.on = PC_LOCK_ON; pc_lock_restart(&L, &R); T(L.b.on == PC_LOCK_ON, "a lock stays a lock");
}
static void record(void) {
    const char *w = ""; pc_lock_blob_t b; pc_lock_init(&L, NULL, 0, true); T(!L.b.on, "new board: not locked");
    start(true, true, 20000); I.rly_on = false; go(7); open_by(0); T(!pc_lock_due(&L, t), "nothing to write yet"); go(1); T(pc_lock_due(&L, t), "to flash at once"); b = *pc_lock_seal(&L.b);
    pc_lock_saved(&L, false, t); T(L.b.on && L.dirty && !pc_lock_due(&L, t + PC_LOCK_RETRY_MS - 1) && pc_lock_due(&L, t + PC_LOCK_RETRY_MS), "write failed: locked in RAM, tried again after a minute"); pc_lock_saved(&L, true, t); T(!L.dirty && L.b.on && !pc_lock_due(&L, t + 999999), "written");
    pc_lock_init(&L, &b, sizeof b, false); T(L.b.on && !L.bad && L.b.count == 1 && L.b.max_ma == 20000 && L.b.v[0] == 20000, "restart: still locked, all values back");
    for (size_t i = 0; i < sizeof b; i++) { pc_lock_blob_t c = b; ((uint8_t *)&c)[i] ^= 4; pc_lock_init(&L, &c, sizeof c, false); T(L.b.on && L.bad, "one wrong bit anywhere: locked"); }
    pc_lock_init(&L, NULL, sizeof b, false); T(L.b.on && L.bad, "record gone or unreadable: locked"); pc_lock_init(&L, &b, sizeof b - 1, false); T(L.b.on && L.bad, "wrong length: locked");
    b.on = 0; pc_lock_init(&L, &b, sizeof b, false); T(L.b.on, "an unlocked record with the old checksum: locked");
    /* measurement: 9.5 to 40 A, 0.05 to 0.40 mOhm */
    T(pc_lock_judge(4000, 10000) == PC_OHM_OK && pc_lock_judge(4100, 10000) == PC_OHM_HIGH && pc_lock_judge(4001, 10000) == PC_OHM_HIGH, "0.40 passes, 0.41 fails, and so does a hair over"); T(pc_lock_judge(500, 10000) == PC_OHM_OK && pc_lock_judge(400, 10000) == PC_OHM_METER && pc_lock_judge(499, 10000) == PC_OHM_METER, "0.05 passes, 0.04 refused");
    T(pc_lock_judge(3000, 9499) == PC_OHM_AMPS && pc_lock_judge(3000, 9500) == PC_OHM_OK && pc_lock_judge(12000, 40000) == PC_OHM_OK && pc_lock_judge(12000, 40001) == PC_OHM_AMPS && pc_lock_judge(0, 0) == PC_OHM_AMPS && pc_lock_judge(0, 10000) == PC_OHM_METER && pc_lock_judge(999999999, 40000) == PC_OHM_HIGH, "currents, zero, nonsense");
    T(pc_lock_uohm(4000, 10000) == 400 && pc_lock_uohm(4001, 10000) == 401 && pc_lock_uohm(1, 0) == 0, "microohms, rounded up");
    start(true, true, 20000); stuck(0); L.ev = false; save_ok = false; T(!pc_lock_clear(&L, 3000, 10000, sv, &w) && L.b.on && !L.ev && strstr(w, "stays locked"), "flash refuses: stays locked");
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
int main(void) { hours(); routes(); check(); many(); crash(); record(); printf("test_lock: %d checks, %d failures\n", n, f); return f != 0; }
