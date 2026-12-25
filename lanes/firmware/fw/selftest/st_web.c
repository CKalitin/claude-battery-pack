#include "st_web.h"
#include "st_cal.h"
#include <stdarg.h>
#include <stdio.h>
static void ap(char *o, size_t n, size_t *k, const char *f, ...) {
    va_list a; va_start(a, f); int m = vsnprintf(n > *k ? o + *k : NULL, n > *k ? n - *k : 0, f, a); va_end(a); if (m > 0) *k += (size_t)m;
}
st_req_t st_selftest_allowed(uint8_t in, st_cmd_t c) {
    if (c.gv14 || c.pre || c.chg_rly) return ST_REQ_COMMANDED;
    if (in & IN_GV14_EN_RB) return ST_REQ_EN_HIGH;
    if (!(in & IN_SNS_GV14)) return ST_REQ_COIL_LOW;
    if (!(in & IN_SNS_RLY)) return ST_REQ_RELAY_LOW;
    return ST_REQ_OK;
}
const char *st_req_name(st_req_t q) {
    static const char *n[] = {"ok", "output_commanded", "coil_node_low", "gv14_en_high", "relay_node_low"};
    return (unsigned)q < sizeof n / sizeof *n ? n[q] : "?";
}
size_t st_status_json(const st_report_t *r, const st_web_info_t *w, char *o, size_t n) { return st_status_core_json(r, w, NULL, o, n); }
size_t st_status_core_json(const st_report_t *r, const st_web_info_t *w, const st_web_core_t *c, char *o, size_t n) {
    const bool cf = c && c->on && c->faulted;   /* the self-test knows nothing of it */
    static const char *sn[] = {"pass", "incomplete", "fault"}; int id; st_led_t s = st_indicate(r, &id); size_t k = 0;
    char sp[16] = "null"; if (r->ntc_spread_dc >= 0) snprintf(sp, sizeof sp, "%d.%d", r->ntc_spread_dc / 10, r->ntc_spread_dc % 10);   /* B2 cell-NTC spread, K */
    ap(o, n, &k, "{\"state\":\"%s\",\"first\":\"%s\",\"uptime_s\":%lu,\"runs\":%lu,\"shown\":\"%s\",\"ap_default_password\":%s,\"ntc_spread_k\":%s,\"cal\":{\"mask\":%u,\"rejected\":%s,\"load_cal\":%s},\"report\":", cf ? "fault" : sn[s], id >= 0 ? st_name((st_id_t)id) : "",
       (unsigned long)w->uptime_s, (unsigned long)w->runs, w->shown_active ? st_code_name(w->shown) : "", w->ap_default_pw ? "true" : "false", sp, (unsigned)w->cal_mask, w->cal_rejected ? "true" : "false", w->cal_mask >> CAL_LOAD_OFFSET_MV & 1 ? "true" : "false");
    k += st_json(r, n > k ? o + k : NULL, n > k ? n - k : 0);
    if (c && c->on) ap(o, n, &k, ",\"core\":{\"fault\":%s%s%s,\"selftest\":\"%s\"}", cf ? "\"" : "", cf ? st_code_name(c->fault) : "null", cf ? "\"" : "", sn[s]);   /* last: nothing before it moves */
    ap(o, n, &k, "}"); return k;
}
size_t st_log_json(const log_entry_t *e, int count, char *o, size_t n) {
    size_t k = 0; ap(o, n, &k, "[");
    for (int i = 0; i < count; i++) ap(o, n, &k, "%s{\"seq\":%lu,\"t_s\":%lu,\"code\":\"%s\",\"v\":[%ld,%ld,%ld,%ld]}", i ? "," : "", (unsigned long)e[i].seq, (unsigned long)e[i].time_s,
                                       st_code_name((st_code_t)e[i].code), (long)e[i].v[0], (long)e[i].v[1], (long)e[i].v[2], (long)e[i].v[3]);
    ap(o, n, &k, "]"); return k;
}
