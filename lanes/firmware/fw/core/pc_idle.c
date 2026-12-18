#include "pc_idle.h"
void pc_idle_init(pc_idle_t *s, uint32_t cl, uint32_t ol, uint32_t now) {
    *s = (pc_idle_t){.closed_limit_ms = cl, .open_limit_ms = ol, .t_idle = now, .band_ma = PC_IDLE_BAND_MA};
}
pc_idle_out_t pc_idle_step(pc_idle_t *s, const pc_idle_in_t *in) {
    pc_idle_out_t o = {0}; const uint32_t now = in->now_ms;
    if (in->closed != s->was_closed) {                                      /* a close or an open restarts everything */
        s->was_closed = in->closed; s->t_closed = now; s->t_idle = now; s->base_sum = 0; s->base_n = 0; s->base_ok = false;
    }
    bool busy = in->activity || in->ac || !in->shunt_ok || (in->web && !in->closed);   /* unknown current counts as use: never switch off blind */
    if (in->closed) {
        const bool plaus = in->shunt_ok && !in->ac && in->current_ma >= -PC_IDLE_OWN_MAX_MA && in->current_ma <= PC_IDLE_OWN_MAX_MA;
        if (!s->base_ok) {                                                  /* learn the pack's own draw over 1 min of plausible samples: no AC, |I| <= 1.5 A. */
            if (!plaus) { s->t_closed = now; s->base_sum = 0; s->base_n = 0; }   /* a load, charging or no reading restarts the window (review B1, M1) */
            else { s->base_sum += in->current_ma; s->base_n++;
                if ((uint32_t)(now - s->t_closed) >= PC_IDLE_BASE_MS && s->base_n) { s->base_ma = (int)(s->base_sum / (int64_t)s->base_n); s->base_ok = true; } }
            busy = true;                                                    /* never idle before the baseline exists */
        } else if (in->shunt_ok) {
            const int d = in->current_ma - s->base_ma;
            if (d > s->band_ma) busy = true;                                /* a load */
            else if (d < -s->band_ma) { busy = true; s->base_ok = false; s->t_closed = now; s->base_sum = 0; s->base_n = 0; }   /* below the baseline: a small load was learned and has gone, or charging: learn again */
        }
    }
    if (busy) s->t_idle = now;
    const uint32_t lim = in->closed ? s->closed_limit_ms : s->open_limit_ms;
    if (!lim) return o;
    const uint32_t idle = now - s->t_idle;
    o.off = idle >= lim; o.left_s = o.off ? 0 : (lim - idle + 999) / 1000; o.warn = !o.off && lim - idle <= PC_IDLE_WARN_MS;
    return o;
}
