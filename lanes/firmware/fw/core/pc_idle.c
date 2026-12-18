#include "pc_idle.h"
void pc_idle_init(pc_idle_t *s, uint32_t cl, uint32_t ol, uint32_t now) {
    *s = (pc_idle_t){.closed_limit_ms = cl, .open_limit_ms = ol, .t_idle = now, .band_ma = PC_IDLE_BAND_MA};
}
pc_idle_out_t pc_idle_step(pc_idle_t *s, const pc_idle_in_t *in) {
    pc_idle_out_t o = {0}; const uint32_t now = in->now_ms;
    if (in->closed != s->was_closed) {                                      /* a close or an open restarts everything */
        s->was_closed = in->closed; s->t_closed = now; s->t_idle = now; s->base_sum = 0; s->base_n = 0; s->base_ok = false;
    }
    bool busy = in->activity || in->ac || !in->shunt_ok;                    /* unknown current counts as use: never switch off blind */
    if (in->closed && in->shunt_ok) {
        if (!s->base_ok) {                                                  /* first minute: learn the pack's own draw; a load in that minute is learned too, */
            s->base_sum += in->current_ma; s->base_n++;                     /* so a step away from it later still counts as use either way */
            if ((uint32_t)(now - s->t_closed) >= PC_IDLE_BASE_MS) { s->base_ma = (int)(s->base_sum / (int64_t)s->base_n); s->base_ok = true; }
            busy = true;                                                    /* never idle before the baseline exists */
        } else { const int d = in->current_ma - s->base_ma; if (d > s->band_ma || d < -s->band_ma) busy = true; }
    }
    if (busy) s->t_idle = now;
    const uint32_t lim = in->closed ? s->closed_limit_ms : s->open_limit_ms;
    if (!lim) return o;
    const uint32_t idle = now - s->t_idle;
    o.off = idle >= lim; o.left_s = o.off ? 0 : (lim - idle + 999) / 1000; o.warn = !o.off && lim - idle <= PC_IDLE_WARN_MS;
    return o;
}
