#include <stdio.h>
#include "../core/pc_soc.h"
static int n, f;
#define CHECK(w, c) do { n++; if (!(c)) { f++; printf("FAIL %s (line %d)\n", w, __LINE__); } } while (0)
static uint32_t FS;   /* the core's full_stops counter */
static void run(pc_soc_t *s, uint32_t *t, uint32_t ms, int ima, bool full, int mv) { if (full) FS++; for (uint32_t k = 0; k < ms; k += 10) { *t += 10; pc_soc_step(s, *t, true, ima, FS, true, mv); } }   /* 10 ms steps, as main.c */
int main(void) {
    pc_soc_t s; uint32_t t = 0; pc_soc_init(&s);
    run(&s, &t, 5000, 20000, false, 3300); CHECK("unknown at boot, even while counting", pc_soc_pct10(&s) == -1 && pc_soc_runtime_s(&s, 20000) == -1);
    run(&s, &t, 1000, -1000, true, 3600); CHECK("charge stop at full: 100 %", pc_soc_pct10(&s) == 1000);
    run(&s, &t, 3600000, 21000, false, 3300); CHECK("21 A for 1 h out of 210 Ah: 90 %", pc_soc_pct10(&s) >= 999 - 100 && pc_soc_pct10(&s) <= 901);
    CHECK("time to empty at 21 A: about 9 h", pc_soc_runtime_s(&s, 21000) > 9 * 3600 - 60 && pc_soc_runtime_s(&s, 21000) < 9 * 3600 + 60);
    CHECK("time to full at 21 A charge: about 1 h", pc_soc_runtime_s(&s, -21000) > 3600 - 60 && pc_soc_runtime_s(&s, -21000) < 3600 + 60);
    FS--; run(&s, &t, 1000, 21000, true, 3300); CHECK("counter unchanged: no re-anchor", pc_soc_pct10(&s) < 1000);
    { uint32_t keep = FS; FS = 0; run(&s, &t, 100, 21000, false, 3300); CHECK("core reset zeroes the counter: no anchor", pc_soc_pct10(&s) < 1000); FS = 0; (void)keep; }
    run(&s, &t, 1000, 0, false, 3300); run(&s, &t, 1000, -1000, true, 3600); CHECK("new full edge re-anchors", pc_soc_pct10(&s) == 1000);
    pc_soc_step(&s, t + 20000, true, 0, FS, true, 3300); CHECK("a 20 s gap in shunt data: unknown again", pc_soc_pct10(&s) == -1);
    t += 20000;
    run(&s, &t, 29 * 60000, 100, false, 3100); CHECK("29 min at rest, low: not yet", pc_soc_pct10(&s) == -1);
    run(&s, &t, 2 * 60000, 100, false, 3100); CHECK("30 min at rest at 3.10 V: anchored low (3 %)", pc_soc_pct10(&s) >= 25 && pc_soc_pct10(&s) <= 35);
    FS = 0; pc_soc_init(&s); t = 0; run(&s, &t, 40 * 60000, 0, false, 3300); CHECK("rest on the flat part (3.30 V): no anchor", pc_soc_pct10(&s) == -1);
    FS = 0; pc_soc_init(&s); t = 0; run(&s, &t, 1000, -1000, true, 3600); run(&s, &t, 3600000, -50000, false, 3600); CHECK("count never above 100 %", pc_soc_pct10(&s) == 1000);
    run(&s, &t, 15 * 3600000u, 50000, false, 3000); CHECK("count never below 0 %", pc_soc_pct10(&s) == 0);
    pc_soc_init(&s); t = 0; FS = 0; pc_soc_step(&s, 100, true, -1000, 1, true, 3600); pc_soc_step(&s, 200, false, 0, 1, true, 3600); pc_soc_step(&s, 5000, true, 0, 1, true, 3600);
    CHECK("shunt missing under 10 s: still known", pc_soc_pct10(&s) == 1000);
    FS = 0; pc_soc_init(&s); t = 0; run(&s, &t, 100, 0, true, 3600); run(&s, &t, 24u * 3600000u, 300, false, 3300);
    CHECK("300 mA standby for 24 h at 10 ms steps: 7.2 Ah = 3.4 % counted (soc review M1)", pc_soc_pct10(&s) >= 965 && pc_soc_pct10(&s) <= 967);
    FS = 0; pc_soc_init(&s); t = 0; run(&s, &t, 100, 0, true, 3600); run(&s, &t, 3600000, 1000, false, 3300);
    CHECK("1 A for 1 h: 1 Ah = 0.48 % (no -28 % truncation)", pc_soc_pct10(&s) == 995);
    printf("%d checks, %d failures\n", n, f); return f != 0;
}
