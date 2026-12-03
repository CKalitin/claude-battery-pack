#include "pc_soc.h"
#include <string.h>
int pc_soc_pct10(const pc_soc_t *s);
/* lowest group at rest → charge left, LFP low knee only (above ~3.25 V the curve is flat: no anchor there).
   ⚠️ generic LFP shape, not EVE LF105 data: replace with EVE's OCV table or a bench discharge curve (phase 5). */
static const int OCV_MV[] = {2900, 3000, 3100, 3150, 3200, 3220};
static const int OCV_PCT10[] = {0, 10, 30, 50, 90, 120};
#define NOCV ((int)(sizeof OCV_MV / sizeof OCV_MV[0]))
void pc_soc_init(pc_soc_t *s) { memset(s, 0, sizeof *s); }
static void anchor(pc_soc_t *s, int pct10) { s->known = true; s->rem_uah = (int64_t)PC_SOC_CAP_MAH * 1000 * pct10 / 1000; s->rem_mams = 0; }
void pc_soc_step(pc_soc_t *s, uint32_t now, bool shunt_ok, int ima, uint32_t full_stops, bool sample_ok, int min_mv) {
    if (!shunt_ok) { if (s->have_t && now - s->t_last > PC_SOC_GAP_MS) { s->known = false; s->have_t = false; s->resting = false; } return; }
    if (s->have_t) {
        const uint32_t dt = now - s->t_last;
        if (dt > PC_SOC_GAP_MS) s->known = false;                       /* a gap: charge moved unseen */
        else { s->rem_mams += (int64_t)ima * dt; const int64_t d = s->rem_mams / 3600;   /* mA x ms / 3600 = µAh; the remainder carries */
            s->rem_mams -= d * 3600; s->rem_uah -= d;
            if (s->rem_uah < 0) s->rem_uah = 0;
            if (s->rem_uah > (int64_t)PC_SOC_CAP_MAH * 1000) s->rem_uah = (int64_t)PC_SOC_CAP_MAH * 1000; }
    }
    s->t_last = now; s->have_t = true;
    if (full_stops > s->full_seen) anchor(s, 1000);                     /* the core's real full stop (not O1, not float) */
    s->full_seen = full_stops;                                           /* a core reset (pc_clear -> pc_init) zeroes it: resync, no anchor */
    const bool rest = ima < PC_SOC_REST_MA && ima > -PC_SOC_REST_MA;
    if (!rest) s->resting = false; else if (!s->resting) { s->resting = true; s->t_rest = now; }
    if (s->resting && sample_ok && now - s->t_rest >= PC_SOC_REST_MS && min_mv < OCV_MV[NOCV - 1]) {
        int p = 0;
        if (min_mv > OCV_MV[0]) for (int k = 1; k < NOCV; k++) if (min_mv <= OCV_MV[k]) { p = OCV_PCT10[k - 1] + (OCV_PCT10[k] - OCV_PCT10[k - 1]) * (min_mv - OCV_MV[k - 1]) / (OCV_MV[k] - OCV_MV[k - 1]); break; }
        if (s->known) { const int c = pc_soc_pct10(s); if (p > c + 50) p = c + 50; if (p < c - 50) p = c - 50; }   /* the generic table moves a running count by at most 5 % per anchor (soc review m2) */
        anchor(s, p); s->t_rest = now;                                   /* re-anchor at most every 30 min of rest */
    }
}
int pc_soc_pct10(const pc_soc_t *s) { return s->known ? (int)(s->rem_uah * 1000 / ((int64_t)PC_SOC_CAP_MAH * 1000)) : -1; }
long pc_soc_runtime_s(const pc_soc_t *s, int ima) {
    if (!s->known) return -1;
    if (ima > PC_SOC_REST_MA) return (long)(s->rem_uah * 3600 / 1000 / ima);
    if (ima < -PC_SOC_REST_MA) return (long)(((int64_t)PC_SOC_CAP_MAH * 1000 - s->rem_uah) * 3600 / 1000 / -ima);   /* ⚠️ constant current; the CV tail adds time */
    return -1;
}
