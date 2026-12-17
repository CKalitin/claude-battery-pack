/* pc_ledger: the energy record. */
#include <stdio.h>
#include <string.h>
#include "../core/pc_ledger.h"
static int n, f;
#define T(c, msg) do { n++; if (!(c)) { f++; printf("FAIL %s (%s:%d)\n", msg, __FILE__, __LINE__); } } while (0)
int main(void) {
    pc_ledger_t l; pc_ledger_init(&l, NULL, 0);
    for (uint32_t t = 0; t <= 3600000; t += 10) pc_ledger_step(&l, t, true, 13000, 100000);   /* 100 A out at 13.0 V for 1 h, 10 ms steps */
    T(l.b.out_mwh >= 1299990 && l.b.out_mwh <= 1300000, "1 h at 1.3 kW: 1300 Wh out (no rounding loss at 10 ms steps)");
    T(l.b.out_mas / 3600 == 100000 && l.b.in_mwh == 0, "100 Ah out, nothing in");
    T(pc_ledger_cycles_x100(&l, 210000) == 47, "100 Ah / 210 Ah = 0.47 cycles");
    for (uint32_t t = 3600000; t <= 5400000; t += 1000) pc_ledger_step(&l, t, true, 13600, -20000);   /* 20 A charge for 30 min at 1 s steps */
    T(l.b.in_mwh >= 135990 && l.b.in_mwh <= 136000 && l.b.in_mas / 3600 == 10000, "30 min of 20 A charge at 13.6 V: 136 Wh, 10 Ah in");
    { const uint64_t o = l.b.out_mwh; pc_ledger_step(&l, 5500000, true, 13000, 100000); pc_ledger_step(&l, 5510000, true, 13000, 100000); T(l.b.out_mwh == o, "a 10 s gap is not integrated"); }
    { const uint64_t o = l.b.out_mwh; pc_ledger_step(&l, 5511000, false, 13000, 100000); pc_ledger_step(&l, 5511500, true, 13000, 100000); T(l.b.out_mwh == o, "a bad sample breaks the chain"); }
    T(pc_ledger_due(&l, 600000) && !pc_ledger_due(&l, 599999), "dirty and 10 min since the last save: due");
    { const pc_ledger_blob_t *b = pc_ledger_seal(&l, 6000000); pc_ledger_blob_t c; memcpy(&c, b, sizeof c);
      T(!pc_ledger_due(&l, 6000000 + 1000), "just saved: not due");
      pc_ledger_t m; pc_ledger_init(&m, &c, sizeof c); T(m.b.out_mwh == l.b.out_mwh && m.b.in_mas == l.b.in_mas, "round trip through the saved bytes");
      c.out_mwh ^= 1; pc_ledger_init(&m, &c, sizeof c); T(m.b.out_mwh == 0 && m.b.version == PC_LEDGER_VERSION, "a flipped bit: CRC fails, starts at zero");
      pc_ledger_init(&m, &c, 7); T(m.b.out_mwh == 0, "wrong length: starts at zero"); }
    printf("ledger: %d checks, %d failures\n", n, f);
    return f != 0;
}
