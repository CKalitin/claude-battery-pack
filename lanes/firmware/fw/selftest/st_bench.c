#include "st_bench.h"
#include "shunt_proto.h"
sr_kind_t sr_kind(bool ok, const uint8_t rx[8]) {
    bool all0 = true, allf = true; for (int i = 0; i < 8; i++) { all0 &= rx[i] == 0; allf &= rx[i] == 0xFF; }
    if (ok) return SR_GOOD;
    return all0 || allf || sh_frame_ok(rx) ? SR_MISSING : SR_CRC;           /* a clean frame the driver refused: an answer to something else, or our own command coming back */
}
void sr_add(sr_t *s, int64_t t, bool ok, const uint8_t rx[8], int32_t ma) {
    if (!s->tried) s->t_first = t; else if (t - s->t_last > s->gap_us) s->gap_us = t - s->t_last;
    s->t_last = t; s->tried++;
    const sr_kind_t k = sr_kind(ok, rx); if (k == SR_CRC) { s->crc++; return; } if (k == SR_MISSING) { s->missing++; return; }
    const uint8_t c = rx[1] & 15, step = (uint8_t)((c - s->cnt) & 15);     /* the module counts 0 to F and starts again. A stop of exactly 16 counts can't be seen */
    if (!s->good++) { s->lo = s->hi = ma; s->cnt = c; s->t_cnt = t; return; }
    if (ma < s->lo) s->lo = ma;
    if (ma > s->hi) s->hi = ma;
    if (step > 1) s->jumps++;
    if (!step) { s->same++; if (t - s->t_cnt > s->still_us) s->still_us = t - s->t_cnt; } else { s->cnt = c; s->t_cnt = t; }
}
int64_t sr_mean_us(const sr_t *s) { return s->tried > 1 ? (s->t_last - s->t_first) / (s->tried - 1) : 0; }
sr_verdict_t sr_verdict(const sr_t *s, uint32_t planned, bool stopped) {
    if (stopped) return SR_STOPPED;
    return planned && (uint64_t)s->tried * 100 >= (uint64_t)planned * 99 && !s->crc && !s->missing ? SR_PASS : SR_FAIL;
}
void sc_add(sc_t *s, int64_t t, bool on) {
    if (!s->any) { s->any = true; s->on = s->first = on; s->last = t; return; }
    if (t - s->last > s->gap_us) s->gap_us = t - s->last;
    s->last = t; if (on == s->on) return;
    if (s->n < SC_N) { s->t[s->n] = t - s->t0; s->v[s->n] = on; }
    s->n++; s->on = on;
}
int64_t sc_off_after(const sc_t *s, int64_t t) {
    for (int i = 0; i < s->n && i < SC_N; i++) if (!s->v[i] && s->t[i] >= t - s->t0) return s->t[i] - (t - s->t0);
    return -1;
}
