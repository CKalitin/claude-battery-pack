#include <stdio.h>
#include <string.h>
#include "shunt_proto.h"
#include "st_bench.h"
static int n, fails;
#define T(cond, what) do { n++; if (!(cond)) { fails++; printf("FAIL %s (line %d)\n", what, __LINE__); } } while (0)
static uint8_t f[8]; static const uint8_t *fr(int cnt, int32_t ma) { memset(f, 0, 8); f[0] = 0x41; f[1] = (uint8_t)(cnt & 15); memcpy(f + 3, &ma, 4); f[7] = sh_crc8(f, 7); return f; }
static bool ok(const uint8_t *x) { int32_t ma; return sh_parse(x, &ma); }   /* the driver's own test */
static sr_t s; static int64_t t; static int c;
static void good(int k, int32_t ma) { while (k--) { t += 10000; fr(c++, ma); sr_add(&s, t, ok(f), f, ma); } }
static void start(void) { memset(&s, 0, sizeof s); t = 5000000; c = 0; }
#define SUM (s.good + s.crc + s.missing == s.tried)
int main(void) {
    start(); good(6000, -250);
    T(s.tried == 6000 && s.good == 6000 && SUM && !s.same && !s.jumps && !s.still_us, "6000 good frames, 375 wraps of the counter: no jump, no repeat");
    T(s.lo == -250 && s.hi == -250 && sr_mean_us(&s) == 10000 && s.gap_us == 10000, "current, mean and gap");
    T(sr_verdict(&s, 6000, false) == SR_PASS && sr_verdict(&s, 6060, false) == SR_PASS && sr_verdict(&s, 6061, false) == SR_FAIL, "PASS from 99 % of the planned reads");
    T(sr_verdict(&s, 6000, true) == SR_STOPPED, "stopped: no verdict, however good"); T(sr_verdict(&s, 0, false) == SR_FAIL, "nothing planned");
    start(); good(20, 100); fr(c++, 100); f[4] ^= 0x10; t += 10000; sr_add(&s, t, ok(f), f, 0); good(20, 300);
    T(s.crc == 1 && !s.missing && s.good == 40 && SUM && s.lo == 100 && s.hi == 300, "one planted bad CRC"); T(s.jumps == 1, "its count is missing"); T(sr_verdict(&s, 41, false) == SR_FAIL, "one bad CRC fails");
    for (int i = 0; i < 3; i++) { start(); good(20, 0); if (i < 2) memset(f, i ? 0xFF : 0, 8); else memcpy(f, SH_READ, 8); t += 10000; sr_add(&s, t, false, f, 0); good(1, 0); T(s.missing == 1 && !s.crc && SUM && s.good == 21, "missing reply: all 0, all FF, our own command"); T(sr_verdict(&s, 22, false) == SR_FAIL, "one missing reply fails"); }
    start(); good(20, 0); const int was = c - 1; for (int i = 0; i < 50; i++) { t += 10000; fr(was, 7); sr_add(&s, t, true, f, 7); } c = was + 1; good(1, 7);
    T(s.same == 50 && s.still_us == 500000 && !s.jumps && s.good == 71, "counter frozen for 0.5 s"); good(30, 7); T(s.still_us == 500000, "the longest stays");
    start(); good(16, 0); c = 1; good(1, 0); T(s.jumps == 1 && !s.same, "F to 1: one count lost at the wrap"); start(); good(17, 0); T(!s.jumps, "F to 0 is one step"); c = 5; good(1, 0); T(s.jumps == 1, "0 to 5");
    start(); good(10, 0); t += 25000; good(10, 0); T(s.gap_us == 35000 && sr_mean_us(&s) == (19 * 10000 + 25000) / 19, "a late read: gap and mean"); 
    start(); memset(f, 0xFF, 8); sr_add(&s, 1, false, f, 0); good(3, -5); T(s.missing == 1 && s.lo == -5 && s.hi == -5 && !s.jumps && SUM, "the first read fails");
    start(); T(!sr_mean_us(&s) && sr_verdict(&s, 6000, false) == SR_FAIL, "no read at all");
    { sc_t k = {.t0 = 1000}; for (int i = 0; i < 100; i++) sc_add(&k, 1000 + i * 1000, true); T(k.first && k.on && !k.n && k.gap_us == 1000, "coil on, no change");
      sc_add(&k, 105000, false); T(k.n == 1 && k.t[0] == 104000 && !k.v[0] && k.gap_us == 5000, "the change with its time from the edge, and the late sample"); T(sc_off_after(&k, 91000) == 14000 && sc_off_after(&k, 105000) == 0 && sc_off_after(&k, 105001) == -1, "time from a send to the release");
      for (int i = 0; i < 30; i++) sc_add(&k, 106000 + i * 1000, !(i & 1));
      T(k.n == 31 && k.t[SC_N - 1] == 123000 && k.v[1] && !k.on && k.first, "31 changes: 20 kept, all counted"); T(sc_off_after(&k, 106000) == 1000, "on again is no release"); }
    printf("bench: %d checks, %d failures\n", n, fails); return fails != 0;
}
