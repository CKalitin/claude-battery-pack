#include "pc_idle.h"
static void learn_restart(pc_idle_t *s, uint32_t now) { s->base_ok = false; s->t_closed = now; s->base_sum = 0; s->base_n = 0; s->low = false; }
void pc_idle_init(pc_idle_t *s, uint32_t cl, uint32_t ol, uint32_t now) {
    *s = (pc_idle_t){.closed_limit_ms = cl, .open_limit_ms = ol, .band_ma = PC_IDLE_BAND_MA, .t_idle = now, .t_shunt = now, .t_acc = now, .t_closed = now};
}
pc_idle_out_t pc_idle_step(pc_idle_t *s, const pc_idle_in_t *in) {
    pc_idle_out_t o = {0}; const uint32_t now = in->now_ms;
    if (in->closed != s->was_closed) { s->was_closed = in->closed; s->t_idle = now; learn_restart(s, now); s->acc_sum = 0; s->acc_n = 0; s->t_acc = now; }   /* a close or an open restarts everything */
    bool busy = in->hold || in->activity || in->ac || (in->web && !in->closed);
    if (in->shunt_ok) { s->t_shunt = now; s->acc_sum += in->current_ma; s->acc_n++; }
    else if ((uint32_t)(now - s->t_shunt) >= PC_IDLE_BLIND_MS) busy = true;       /* unknown current for 5 s counts as use: never switch off blind */
    if (in->closed && !s->base_ok) busy = true;                                  /* never idle before the own draw is known */
    if ((uint32_t)(now - s->t_acc) >= PC_IDLE_AVG_MS) {                          /* one 1 s average */
        s->t_acc = now;
        if (s->acc_n) {
            const int a = (int)(s->acc_sum / (int64_t)s->acc_n); s->acc_sum = 0; s->acc_n = 0;
            if (!in->closed) { if (a > s->band_ma || a < -s->band_ma) busy = true; }   /* open but current flows (a weld, review 2 B1): use */
            else if (!s->base_ok) {                                              /* learn the own draw from 1 min of quiet seconds: no AC, |I| <= 2 A (review 1 B1, M1; review 3) */
                if (in->ac || a > PC_IDLE_OWN_MAX_MA || a < -PC_IDLE_OWN_MAX_MA) learn_restart(s, now);
                else { s->base_sum += a; s->base_n++;
                    if ((uint32_t)(now - s->t_closed) >= PC_IDLE_BASE_MS) { s->base_ma = (int)(s->base_sum / (int64_t)s->base_n); s->base_ok = true; s->t_idle = now; } }
            } else {
                const int d = a - s->base_ma;
                if (d > s->band_ma) { busy = true; s->low = false; }             /* a load */
                else if (d < -s->band_ma) {                                      /* below the own draw: a small load learned at the close has gone (or charging) */
                    busy = true; if (!s->low) { s->low = true; s->t_low = now; } else if ((uint32_t)(now - s->t_low) >= PC_IDLE_LOW_MS) learn_restart(s, now);
                } else s->low = false;
            }
        } else s->acc_sum = 0;
    }
    if (busy) s->t_idle = now;
    const uint32_t lim = in->closed ? s->closed_limit_ms : s->open_limit_ms;
    if (!lim) { s->asked = false; return o; }
    const uint32_t idle = now - s->t_idle;
    o.off = idle >= lim; o.left_s = o.off ? 0 : (lim - idle + 999) / 1000; o.warn = !o.off && lim - idle <= PC_IDLE_WARN_MS;
    if (!o.off) s->asked = false;
    else if (!s->asked || (uint32_t)(now - s->t_ask) >= PC_IDLE_ASK_MS) { o.ask = true; s->asked = true; s->t_ask = now; }
    return o;
}
