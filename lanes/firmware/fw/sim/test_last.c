/* Host test of core/pc_last.c: which fault the dashboard names after a power cycle. */
#include "../core/pc_last.h"
#include "../selftest/st_button.h"
#include "../selftest/st_web.h"
#include <stdio.h>
#include <string.h>
static int n, fails, writes; static log_entry_t MEM[LOG_N]; static bool wr_fail;
#define CHECK(name, c) do { n++; if (!(c)) { fails++; printf("FAIL %s (line %d)\n", name, __LINE__); } } while (0)
static bool rd(void *c, int i, log_entry_t *e) { (void)c; *e = MEM[i]; return true; }
static bool wr(void *c, int i, const log_entry_t *e) { (void)c; writes++; if (wr_fail) return false; MEM[i] = *e; return true; }
static st_log_t L; static pc_last_t N; static uint32_t now;
static void power(void) { memset(&N, 0, sizeof N); L = (st_log_t){0, rd, wr, 0, 0, false}; st_log_open(&L); pc_last_load(&N, &L); now = 0; }
static void wipe(void) { memset(MEM, 0, sizeof MEM); power(); }
static void fault(st_code_t c) { const int32_t v[4] = {c, 0, 0, 0}; st_log_add(&L, now / 1000, (uint16_t)c, v); pc_last_fault(&N, c); }
static void ticks(uint32_t ms, bool closed) { for (uint32_t t = 0; t < ms; t += 10) { now += 10; pc_last_tick(&N, now, closed); } }
static void clr(void) { pc_last_dealt(&N, &L); }
static void wr1(void) { pc_last_write(&N, &L, 1); }
/* The main loop's order (esp/main/main.c), with the real log rules: 100 core ticks, then the monitor's fault, the core's fault, the clear and its self-test. */
static st_report_t R; static bool core_f, core_closed; static st_code_t core_c;
static void latch(st_code_t c) { if (!R.latched) R.fault = c; R.latched = true; }      /* first wins, as selftest.c */
static int entries(void) { log_entry_t e[LOG_N]; int k = 0; for (int i = st_log_list(&L, e) - 1; i >= 0; i--) k += e[i].code != E_NONE; return k; }
static st_code_t newest(int back) { log_entry_t e[LOG_N]; const int k = st_log_list(&L, e); return k > back ? (st_code_t)e[k - 1 - back].code : E_COUNT; }
static void tick1(void) {                                            /* a self-test latch opens the core one tick later: E_BOOT */
    if (R.latched && core_closed) { core_closed = false; core_f = true; core_c = E_BOOT; }
    now += 10; pc_last_tick(&N, now, core_closed); if (!core_closed && !core_f && !R.latched) pc_last_write(&N, &L, now / 1000);
}
static void trip(st_code_t c) { core_closed = false; core_f = true; core_c = c; }       /* the core's own fault, in a tick */
static void boot(void) { memset(&R, 0, sizeof R); core_f = core_closed = false; power(); }
static void logs(st_code_t mon) {
    if (mon != E_NONE) latch(mon);
    st_code_t c; for (int i = 0; i < 5 && (c = pc_last_st(&N, &R, mon)) != E_NONE; i++) fault(c);
    c = pc_last_core(&N, &R, core_f, core_c); if (c != E_NONE) fault(c);
}
static void pass(st_code_t mon) { for (int i = 0; i < 100; i++) tick1(); logs(mon); }
static void press(st_code_t selftest) { memset(&R, 0, sizeof R); core_f = false; clr(); if (selftest != E_NONE) latch(selftest); if (pc_last_st(&N, &R, E_NONE) != E_NONE) fault(R.fault); }
static void off(void) { core_closed = false; wr1(); boot(); }        /* 10 s hold or auto-off: outputs low, one write, power gone */
static void order(void) {
    /* 1. a fault that the monitor logs before the core opens, after a long time closed */
    wipe(); boot(); core_closed = true; ticks(120000, true); now += 10; fault(E_BQ); ticks(10, false); CHECK("1: 120 s closed, E_BQ, one tick open: still named", N.code == E_BQ && !(N.done & PC_LAST_BIT(E_BQ))); wr1(); power(); CHECK("1: and after a power cycle", N.code == E_BQ);
    wipe(); ticks(120000, true); fault(E_BQ); ticks(50, true); CHECK("1: the core stays closed for 5 ticks: still named", N.code == E_BQ && !N.done); ticks(59950, true); CHECK("1: the 60 s count from the fault", N.code == E_BQ); ticks(20, true); CHECK("1: and end there", N.code == E_NONE);
    wipe(); boot(); core_closed = true; for (int i = 0; i < 120; i++) pass(E_NONE); pass(E_BQ); pass(E_BQ); off(); CHECK("1: the main loop's order, then switched off", N.code == E_BQ);
    /* 2. the core's E_BOOT only repeats the latch */
    wipe(); boot(); core_closed = true; pass(E_NONE); pass(E_BQ); CHECK("2: the cause first", entries() == 1 && newest(0) == E_BQ); for (int i = 0; i < 50; i++) pass(E_BQ); CHECK("2: E_BOOT after it isn't logged", core_f && core_c == E_BOOT && entries() == 1 && N.code == E_BQ); boot(); CHECK("2: the cause is named", N.code == E_BQ);
    wipe(); boot(); core_closed = true; pass(E_NONE); latch(E_SPI); pass(E_NONE); pass(E_NONE); CHECK("2: latched by st_link, which doesn't log, and the link is back: E_SPI is logged, not E_BOOT", entries() == 1 && newest(0) == E_SPI && core_c == E_BOOT);
    wipe(); boot(); latch(E_BOOT); logs(E_NONE); CHECK("2: the self-test's own E_BOOT (3 brown-outs) is logged", entries() == 1 && newest(0) == E_BOOT);
    wipe(); boot(); trip(E_BOOT); pass(E_NONE); CHECK("2: a core E_BOOT without a latch would be logged", entries() == 1);
    /* 3. the fuse advice isn't hidden by a newer fault */
    for (int k = 0; k < 2; k++) { const st_code_t f = k ? E_CLOSE : E_DROP; wipe(); boot(); trip(f); pass(E_NONE); boot(); CHECK("3: named", N.code == f); pass(E_BQ); CHECK("3: a newer fault doesn't hide it", N.code == f && newest(0) == E_BQ); boot(); CHECK("3: nor after a power cycle", N.code == f);
        pass(E_BQ); press(E_NONE); CHECK("3: nor once the newer one is cleared", N.code == f); pass(E_NONE); boot(); CHECK("3: and after that", N.code == f); core_closed = true; for (int i = 0; i < 61; i++) pass(E_NONE); off(); CHECK("3: closed 60 s, switched off: gone", N.code == E_NONE); }
    wipe(); fault(E_DROP); fault(E_CLOSE); CHECK("3: the newest of the two", N.code == E_CLOSE); fault(E_DROP); CHECK("3: the newest of the two again", N.code == E_DROP); power(); CHECK("3: also from the log", N.code == E_DROP);
    wipe(); fault(E_OC); fault(E_BQ); CHECK("3: else the newest", N.code == E_BQ); power(); CHECK("3: also from the log", N.code == E_BQ);
    /* 4. a clear covers everything logged since the last one, and nothing from before the restart */
    wipe(); boot(); trip(E_OC); pass(E_NONE); pass(E_GV14); CHECK("4: both logged", entries() == 2); press(E_NONE); CHECK("4: E_OC, then E_GV14: cleared, nothing named", N.code == E_NONE); pass(E_NONE); boot(); CHECK("4: also after a power cycle", N.code == E_NONE);
    wipe(); boot(); trip(E_DROP); pass(E_NONE); trip(E_WELD); pass(E_NONE); CHECK("4: E_DROP, then the core's E_WELD: both logged", entries() == 2); press(E_NONE); CHECK("4: cleared, nothing named", N.code == E_NONE);
    wipe(); boot(); trip(E_TEMP); pass(E_NONE); boot(); trip(E_OC); pass(E_NONE); press(E_NONE); CHECK("4: one from before the restart comes back", N.code == E_TEMP); pass(E_NONE); trip(E_TEMP); pass(E_NONE); press(E_NONE); CHECK("4: unless it was logged again and cleared", N.code == E_NONE); pass(E_NONE); boot(); CHECK("4: for good", N.code == E_NONE);
    wipe(); boot(); trip(E_OC); pass(E_NONE); press(E_NONE); trip(E_TEMP); pass(E_NONE); boot(); trip(E_OC); pass(E_NONE); press(E_NONE); CHECK("4: a code of an earlier episode isn't covered", N.code == E_TEMP);
    /* 5. standing faults are logged once each, not every pass */
    wipe(); boot(); core_closed = true; pass(E_NONE); trip(E_OC); writes = 0; for (int i = 0; i < 1000; i++) pass(E_GV14); CHECK("5: two standing faults: two writes in 1,000 passes", writes == 2 && entries() == 2);
    for (int i = 0; i < 1000; i++) pass(i % 3 ? E_WELD : E_GV14);
    CHECK("5: a monitor fault that changes to and fro: one more", writes == 3);
    press(E_NONE); CHECK("5: the clear logs nothing", writes == 3); for (int i = 0; i < 5; i++) pass(E_GV14); CHECK("5: still standing after the clear: logged again, once (and the note)", entries() == 4 && newest(0) == E_GV14);
    trip(E_OC); pass(E_GV14); CHECK("5: the core's fault too: logged again after the clear", entries() == 5 && newest(0) == E_OC);
    press(E_LED); CHECK("5: the self-test after a clear fails: logged", newest(0) == E_LED); press(E_LED); CHECK("5: and again after the next clear", newest(0) == E_LED && newest(1) == E_LED);
    /* 6. what the front display and a short press show: a clear must not cover a fuse fault nobody saw */
    for (int k = 0; k < 2; k++) { const st_code_t f = k ? E_CLOSE : E_DROP; wipe(); boot(); trip(f); pass(E_NONE); latch(E_SPI); pass(E_NONE); CHECK("6: the core's fuse fault goes before a later latch", pc_last_show(&R, core_f, core_c) == f);
        press(E_NONE); CHECK("6: the clear covers both", pc_last_show(&R, core_f, core_c) == E_NONE && N.code == E_NONE); trip(f); latch(E_X2); CHECK("6: but not before E_X2", pc_last_show(&R, core_f, core_c) == E_X2); }
    wipe(); boot(); core_closed = true; pass(E_NONE); pass(E_BQ); pass(E_NONE); CHECK("6: otherwise the latch, not the core's E_BOOT", core_c == E_BOOT && pc_last_show(&R, core_f, core_c) == E_BQ);
    boot(); core_c = E_DROP; CHECK("6: no fault standing: nothing", pc_last_show(&R, false, core_c) == E_NONE); trip(E_OC); CHECK("6: the core's alone", pc_last_show(&R, core_f, core_c) == E_OC);
    /* 7. st_link's latch and a brief monitor fault in one pass */
    wipe(); boot(); core_closed = true; pass(E_NONE); latch(E_SPI); writes = 0; pass(E_OC); pass(E_NONE); CHECK("7: both logged, the latch first", entries() == 2 && writes == 2 && newest(1) == E_SPI && newest(0) == E_OC);
    /* 8. another BQ fault while E_BQ stands: printed, not logged */
    { uint8_t was[3] = {0}; const uint8_t a[3] = {0x08, 0, 0}, b[3] = {0x08, 0, 1}; wipe(); boot(); pass(E_BQ); writes = 0;
      CHECK("8: the first is printed once", pc_last_bq(was, a, true, true) && !pc_last_bq(was, a, true, true)); CHECK("8: unreadable: not printed, not forgotten", !pc_last_bq(was, b, true, false) && !pc_last_bq(was, a, true, true));
      pass(E_BQ); CHECK("8: a second one is printed, no flash write", pc_last_bq(was, b, true, true) && !pc_last_bq(was, b, true, true) && !writes); CHECK("8: gone and back: printed again", !pc_last_bq(was, b, false, true) && pc_last_bq(was, b, true, true)); }
    /* everything at random against a plain list of what is outstanding; RAM and log must agree */
    static const st_code_t K[] = {E_DROP, E_CLOSE, E_BQ, E_OC, E_SPI, E_GV14}; uint32_t x = 1; int bad = 0;
    for (int run = 0; run < 3000; run++) {
        st_code_t o[8]; int m = 0; uint32_t ep = 0; wipe();
        for (int step = 0; step < 14; step++) {                       /* at most 28 entries: the ring doesn't lose any */
            x = x * 1103515245u + 12345u; const int a = (int)(x >> 16) % 8; const st_code_t c = K[(x >> 20) % 6];
            if (a < 4) { if (!(ep & PC_LAST_BIT(c))) { fault(c); ep |= PC_LAST_BIT(c); int k = 0; for (int i = 0; i < m; i++) if (o[i] != c) o[k++] = o[i]; o[k++] = c; m = k; } }
            else if (a == 4) { clr(); int k = 0; for (int i = 0; i < m; i++) if (!(ep & PC_LAST_BIT(o[i]))) o[k++] = o[i]; m = k; ep = 0; }
            else if (a == 5) { ticks(60020, true); m = 0; ticks(10, false); }
            else if (a == 6) wr1();
            else { wr1(); power(); ep = 0; }
            st_code_t w = m ? o[m - 1] : E_NONE; for (int i = 0; i < m; i++) if (pc_last_fuse(o[i])) w = o[i];
            if (N.code != w) bad++;
            const pc_last_t k = N; pc_last_load(&N, &L); if (N.code != w) bad++; N = k;   /* the log says the same */
        }
    }
    CHECK("random order: RAM, log and the plain list agree", !bad); if (bad) printf("  %d differences\n", bad);
}
int main(void) {
    wipe(); CHECK("empty log: nothing", N.code == E_NONE && !N.done);
    fault(E_DROP); { pc_last_t k = N; power(); CHECK("power cycle after a trip: named", N.code == E_DROP); power(); CHECK("and again after another one", N.code == E_DROP); N = k; }
    /* cleared: gone at once, written once, gone after a power cycle */
    clr(); CHECK("cleared: gone at once", N.code == E_NONE && N.done == PC_LAST_BIT(E_DROP) && !N.seen);
    { pc_last_t k = N; power(); CHECK("power lost before the note was written: named once more", N.code == E_DROP); N = k; }
    writes = 0; pc_last_write(&N, &L, 7); pc_last_write(&N, &L, 8); CHECK("written exactly once", writes == 1 && !N.done); power(); CHECK("after the note: nothing", N.code == E_NONE);
    fault(E_DROP); power(); CHECK("the same fault again, after the note: named", N.code == E_DROP);
    /* closed without a trip */
    wipe(); fault(E_CLOSE); fault(E_DROP); power(); writes = 0; ticks(59990, true); CHECK("closed 59.99 s: still named", N.code == E_DROP); ticks(500, false); ticks(59990, true); CHECK("the 60 s start again after an open", N.code == E_DROP && !N.done);
    ticks(30, true); CHECK("closed 60 s: gone, nothing written yet", N.code == E_NONE && N.done == UINT32_MAX && !writes); ticks(600000, true); CHECK("no write while closed", !writes);
    { pc_last_t k = N; power(); CHECK("power lost while closed: named once more", N.code == E_DROP); N = k; }
    wr1(); power(); CHECK("every older fault is dealt with", N.code == E_NONE);
    ticks(120000, true); CHECK("nothing to deal with: no note", !N.done);
    wipe(); fault(E_CLOSE); fault(E_DROP); ticks(60020, true); fault(E_DROP); CHECK("trip after 60 s: named", N.code == E_DROP); wr1(); power(); CHECK("the note, written after the new fault, doesn't cover it", N.code == E_DROP);
    wipe(); fault(E_CLOSE); ticks(60020, true); fault(E_BQ); wr1(); power(); CHECK("but it covers the older ones", N.code == E_BQ);
    wipe(); fault(E_DROP); clr(); fault(E_DROP); CHECK("the self-test after a clear finds it again: named", N.code == E_DROP); wr1(); power(); CHECK("and after a power cycle", N.code == E_DROP);
    wipe(); fault(E_DROP); ticks(60020, false); CHECK("open for 60 s doesn't count", N.code == E_DROP);
    { wipe(); fault(E_DROP); now = UINT32_MAX - 30000; ticks(59990, true); CHECK("ms wrap: not early", N.code == E_DROP); ticks(30, true); CHECK("ms wrap: on time", N.code == E_NONE); }
    /* a write that fails is not tried again every tick */
    wipe(); fault(E_DROP); clr(); wr_fail = true; writes = 0; for (int i = 0; i < 100; i++) wr1(); wr_fail = false; CHECK("failed write: one try", writes == 1); power(); CHECK("failed write: named once more", N.code == E_DROP);
    { st_log_t none = {0, rd, wr, 0, 0, false}; fault(E_DROP); clr(); writes = 0; pc_last_write(&N, &none, 1); CHECK("no log storage: nothing written", !writes && !N.done); }
    wipe(); { const int32_t v[4] = {0}; st_log_add(&L, 1, 77, v); } power(); CHECK("a code of newer firmware: not named", N.code == E_NONE);
    wipe(); fault(E_CHG); power(); CHECK("the highest code", N.code == E_CHG); fault(E_CHG); clr(); wr1(); power(); CHECK("the highest code, dealt with", N.code == E_NONE);
    order();
    /* the ring: a note can push out the oldest entry, never bring an old fault back */
    wipe(); for (int i = 0; i < 100; i++) { fault((st_code_t)(1 + i % (E_COUNT - 1))); CHECK("ring: named", N.code == (st_code_t)(1 + i % (E_COUNT - 1))); ticks(60020, true); pc_last_write(&N, &L, 1); power(); CHECK("ring: dealt with stays dealt with", N.code == E_NONE); }
    /* the other readers, and older firmware after a rollback, which has the same two functions: an entry with code 0 */
    { log_entry_t e[LOG_N]; char b[4096]; st_report_t r; memset(&r, 0, sizeof r); wipe(); fault(E_DROP); clr(); pc_last_write(&N, &L, 9); const int k = st_log_list(&L, e); CHECK("two entries", k == 2);
      st_log_json(e, k, b, sizeof b); CHECK("/log", !strcmp(b, "[{\"seq\":1,\"t_s\":0,\"code\":\"E_DROP\",\"v\":[23,0,0,0]},{\"seq\":2,\"t_s\":9,\"code\":\"E_NONE\",\"v\":[8388608,0,0,0]}]"));
      CHECK("short press: nothing to show", st_btn_fault(&r, &e[k - 1]) == E_NONE); r.latched = true; r.fault = E_BQ; CHECK("short press: a latched fault first", st_btn_fault(&r, &e[k - 1]) == E_BQ);
      st_log_t old = {0, rd, wr, 0, 0, false}; const int32_t v[4] = {0}; st_log_open(&old); CHECK("the ring goes on after a note", old.seq == 2 && st_log_add(&old, 1, E_OC, v) && st_log_list(&old, e) == 3 && e[2].code == E_OC); }
    printf("last: %d checks, %d failures\n", n, fails); return fails != 0;
}
