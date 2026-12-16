#include "st_button.h"
void st_btn_init(st_btn_t *b, bool pressed, uint32_t now) { b->stable = b->raw = b->locked = pressed; b->raw_t = b->down_t = now; }
st_btn_ev_t st_btn_step(st_btn_t *b, bool pressed, uint32_t now) {
    if (pressed != b->raw) { b->raw = pressed; b->raw_t = now; }            /* times are taken at the first edge, so debounce doesn't shift them */
    if (b->raw == b->stable || now - b->raw_t < BTN_DEBOUNCE_MS) return BTN_NONE;
    b->stable = b->raw;
    if (b->stable) { b->down_t = b->raw_t; return BTN_NONE; }
    if (b->locked) { b->locked = false; return BTN_NONE; }
    uint32_t held = b->raw_t - b->down_t;
    if (held < BTN_SHORT_MAX_MS) return BTN_SHORT;
    if (held < BTN_LONG_MS) return BTN_NONE;
    if (held < BTN_OFF_MS) return BTN_LONG;
    if (held < BTN_STUCK_MS) return BTN_OFF;
    return BTN_NONE;
}
st_code_t st_btn_fault(const st_report_t *r, const log_entry_t *e) {
    if (r->latched) return r->fault;
    if (e && e->code < E_COUNT) return (st_code_t)e->code;
    return E_NONE;
}
void st_off_arm(st_off_t *o, uint32_t now) { if (!o->pending) { o->pending = true; o->t = now; } }
st_off_act_t st_off_step(st_off_t *o, bool off_ev, bool active, uint32_t now) {
    if (off_ev) st_off_arm(o, now);
    if (!o->pending) return OFF_NONE;
    if (!active) { o->pending = false; return OFF_NOW; }                  /* core idle: every output off */
    if (now - o->t >= BTN_OFF_WAIT_MS) { o->pending = false; return OFF_DROPPED; }
    return OFF_WAIT;
}
