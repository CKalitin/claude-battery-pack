#include "pc_live.h"
#include "pc_last.h"
#include "pc_res.h"
#include "pc_ledger.h"
#include "pc_soc.h"
#include "st_cal.h"
#include <stdio.h>
#define ADD(...) do { int w_ = snprintf(k < n ? o + k : NULL, k < n ? n - k : 0, __VA_ARGS__); if (w_ > 0) k += (size_t)w_; } while (0)
static size_t str(char *o, size_t n, size_t k, const char *s) {        /* JSON string, escaped; the page inserts it as text anyway */
    ADD("\"");
    for (; s && *s; s++) {
        const unsigned char c = (unsigned char)*s;
        if (c == '"' || c == '\\') ADD("\\%c", c); else if (c < 0x20) ADD("\\u%04x", c); else ADD("%c", c);
    }
    ADD("\""); return k;
}
static size_t temp(char *o, size_t n, size_t k, int dc) { if (dc == PC_T_BAD) ADD("null"); else { const int a = dc < 0 ? -dc : dc; ADD("%s%d.%d", dc < 0 ? "-" : "", a / 10, a % 10); } return k; }   /* -0.5 °C printed as 0.5 before (dashboard review 2) */
static const char *api_state(const pc_t *p, const pc_live_extra_t *x) {
    if (x->st_latched || p->state == PC_FAULT) return "FAULT";
    switch (p->state) {
    case PC_READY: return "READY";
    case PC_PRE_GATE: case PC_PRE_WAIT: case PC_PRECHARGE: return "PRECHARGE";
    case PC_CLOSING: return "CLOSING";
    case PC_CLOSED: return p->chg_on ? "CHARGING" : "CLOSED";
    default: return "OPENING";
    }
}
static const char *advice(st_code_t c) {                               /* what to do before switching on after this fault; NULL = no short, true advice */
    return pc_last_fuse(c) ? "Before switching on, unplug the DC load and check the 50 A inverter fuse" : NULL;
}
size_t pc_live_json(const pc_t *p, const pc_in_t *in, const pc_live_extra_t *x, char *o, size_t n) {
    size_t k = 0; if (n) o[0] = 0;
    ADD("{\"t\":%lu.%03lu,\"state\":\"%s\",\"fault\":", (unsigned long)(in->now_ms / 1000), (unsigned long)(in->now_ms % 1000), api_state(p, x));
    if (p->state == PC_FAULT) {
        ADD("{\"code\":\"%s\",\"id\":null,\"since\":%lu,\"latched\":true,\"text\":", st_code_name(p->fault), (unsigned long)(p->t_state / 1000)); k = str(o, n, k, p->why); ADD("}");
    } else if (x->st_latched) {
        ADD("{\"code\":\"%s\",\"id\":null,\"since\":null,\"latched\":true,\"text\":", st_code_name(x->st_fault)); k = str(o, n, k, x->st_fault == E_SHUNT ? PC_TXT_SHUNT : "self-test fault: see /status"); ADD("}");
    } else ADD("null");
    ADD(",\"faults\":{\"core\":"); if (p->state == PC_FAULT) ADD("\"%s\"", st_code_name(p->fault)); else ADD("null");   /* both latches: "fault" shows only the first, and a clear clears both */
    ADD(",\"selftest\":"); if (x->st_latched) ADD("\"%s\"", st_code_name(x->st_fault)); else ADD("null");
    ADD("}");
    if (x->last_fault != E_NONE && p->state != PC_FAULT && !x->st_latched) {    /* only while nothing is latched */
        ADD(",\"last_fault\":{\"code\":\"%s\",\"text\":", st_code_name(x->last_fault)); if (advice(x->last_fault)) k = str(o, n, k, advice(x->last_fault)); else ADD("null");
        ADD("}");
    } else ADD(",\"last_fault\":null");
    const int s10 = x->soc ? pc_soc_pct10(x->soc) : -1;                        /* display-only estimate (pc_soc.h) */
    if (s10 >= 0) ADD(",\"soc\":%d.%03d,\"soc_known\":true", s10 / 1000, s10 % 1000); else ADD(",\"soc\":null,\"soc_known\":false");
    if (in->sample_ok) ADD(",\"v\":%d.%03d", in->stack_mv / 1000, in->stack_mv % 1000); else ADD(",\"v\":null");
    if (in->sample_ok) ADD(",\"load_v\":%d.%03d", (in->load_mv < 0 ? 0 : in->load_mv) / 1000, (in->load_mv < 0 ? 0 : in->load_mv) % 1000); else ADD(",\"load_v\":null");   /* LOAD+ */
    if (in->shunt_ok) { const int a = in->current_ma < 0 ? -in->current_ma : in->current_ma; ADD(",\"i\":%s%d.%03d", in->current_ma < 0 ? "-" : "", a / 1000, a % 1000); } else ADD(",\"i\":null");
    if (in->sample_ok) ADD(",\"cells\":[%d.%03d,%d.%03d,%d.%03d,%d.%03d]", in->cell_mv[0] / 1000, in->cell_mv[0] % 1000, in->cell_mv[1] / 1000, in->cell_mv[1] % 1000,
                           in->cell_mv[2] / 1000, in->cell_mv[2] % 1000, in->cell_mv[3] / 1000, in->cell_mv[3] % 1000);
    else ADD(",\"cells\":null");
    if (x->bal_mask == 0xFF) ADD(",\"balancing\":null,\"temps\":{\"cell\":[");   /* read-back failed: unknown (PC_BAL_UNKNOWN) */
    else ADD(",\"balancing\":[%s,%s,%s,%s],\"temps\":{\"cell\":[", x->bal_mask & 1 ? "true" : "false", x->bal_mask & 2 ? "true" : "false", x->bal_mask & 4 ? "true" : "false", x->bal_mask & 8 ? "true" : "false");
    for (int i = 0; i < 5; i++) { if (i) ADD(","); k = temp(o, n, k, in->cell_dc[i]); }
    ADD("],\"board\":"); k = temp(o, n, k, in->board_dc);
    ADD(",\"box_air\":"); k = temp(o, n, k, x->air_cal && in->board_dc != PC_T_BAD ? in->board_dc + x->air_off_dc : PC_T_BAD);   /* null until ntc_off is measured */
    ADD("},\"contactor\":%s,\"output_live\":%s,\"charger_relay\":%s,\"ac\":%s,\"inverter\":null", (x->outs & OUT_GV14_EN) ? "true" : "false", pc_output_live(p, in, x) ? "true" : "false", (x->outs & OUT_CHG_RLY_EN) ? "true" : "false", in->ac_sense ? "true" : "false");
    int tmin = 32767; for (int i = 0; i < 5; i++) if (in->cell_dc[i] != PC_T_BAD && in->cell_dc[i] < tmin) tmin = in->cell_dc[i];
    ADD(",\"cell_low_mv\":%d,\"limit_a\":%d", PC_UV_MV, pc_burst_limit_a(tmin == 32767 ? PC_T_BAD : tmin, in->soc_pct));
    const long rt = x->soc && in->shunt_ok ? pc_soc_runtime_s(x->soc, in->current_ma) : -1; char rs[24] = "null", fs[24] = "null";
    if (rt >= 0) snprintf(in->current_ma > 0 ? rs : fs, sizeof rs, "%ld", rt);
    ADD(",\"cal\":{\"mask\":%u,\"rejected\":%s,\"load_cal\":%s}", x->cal_mask, x->cal_rejected ? "true" : "false", x->cal_mask >> CAL_LOAD_OFFSET_MV & 1 ? "true" : "false");   /* calibration store state (st_cal.h), as /status */
    if (x->res && x->res->events >= PC_RES_MIN_EVENTS) { const int od = pc_res_odd(x->res);   /* per-group resistance (core/pc_res), null until 8 load steps */
        ADD(",\"group_res_uohm\":[%ld,%ld,%ld,%ld],\"group_odd\":", (long)x->res->r_uohm[0], (long)x->res->r_uohm[1], (long)x->res->r_uohm[2], (long)x->res->r_uohm[3]);
        if (od < 0) ADD("null"); else ADD("%d", od + 1); }
    else ADD(",\"group_res_uohm\":null,\"group_odd\":null");
    if (x->idle_left_s > 0) ADD(",\"auto_off_s\":%ld,\"auto_off_warn\":%s", x->idle_left_s, x->idle_warn ? "true" : "false");   /* auto-off countdown (core/pc_idle) */
    else ADD(",\"auto_off_s\":null,\"auto_off_warn\":false");
    if (x->ledger) { const pc_ledger_blob_t *b = x->ledger;              /* energy record: lifetime, kept in NVS */
        ADD(",\"energy\":{\"in_wh\":%llu,\"out_wh\":%llu,\"in_ah\":%llu,\"out_ah\":%llu,\"cycles\":%lu.%02lu}", (unsigned long long)(b->in_mwh / 1000), (unsigned long long)(b->out_mwh / 1000),
            (unsigned long long)(b->in_mas / 3600000), (unsigned long long)(b->out_mas / 3600000), (unsigned long)(b->out_mas / 36 / PC_SOC_CAP_MAH / 100), (unsigned long)(b->out_mas / 36 / PC_SOC_CAP_MAH % 100)); }
    else ADD(",\"energy\":null");
    if (x->ctl) { ADD(",\"control\":{\"close\":%s,\"open\":%s,\"clear\":%s,\"why\":", x->can_close ? "true" : "false", x->can_open ? "true" : "false", x->can_clear ? "true" : "false");
        if (x->ctl_why) k = str(o, n, k, x->ctl_why); else ADD("null");
        ADD("}"); }
    else ADD(",\"control\":null");                                       /* website control off: no password in this build */
    ADD(",\"imd\":{\"calibrated\":false,\"dev_ppm\":null},\"runtime_s\":%s,\"full_s\":%s,\"selftest\":{\"state\":\"%s\",\"first\":", rs, fs, x->st_pass ? "pass" : (x->st_latched || x->st_first) ? "fail" : "incomplete");
    if (x->st_first) k = str(o, n, k, x->st_first); else ADD("null");
    ADD("},\"warnings\":[");
    const char *w = pc_weld_suspect(p, in); if (w) k = str(o, n, k, w);
    if (x->ntc_spread_dc > ST_NTC_SPREAD_WARN_DC) { char t[96]; snprintf(t, sizeof t, "cell temperatures %d.%d K apart at boot: check the NTCs (B2 fails above 20 K)", x->ntc_spread_dc / 10, x->ntc_spread_dc % 10);
        if (w) { ADD(","); } k = str(o, n, k, t); }
    ADD("]}");
    if (n && k >= n) o[n - 1] = 0;
    return k;
}

/* Contacts welded while feeding a small load (< 2 A) are unseen by the current rules (spec §4 guard 6). With everything open,
   a healthy bus decays (470 s with no bleed, < 1 ms with D2), so LOAD+ still at or above B+ - 1 V 15 min after the last open means
   welded contacts or an outside source on the output. Display only: it changes nothing the pack does. */
static bool shows_live(st_code_t c) { return c == E_WELD || c == E_X2; }   /* current with everything open; coil energised uncommanded */
bool pc_output_live(const pc_t *p, const pc_in_t *in, const pc_live_extra_t *x) {
    return (x->outs & OUT_GV14_EN) || (p->state == PC_FAULT && shows_live(p->fault)) || (x->st_latched && shows_live(x->st_fault)) || pc_weld_suspect(p, in);
}
static bool is_open(const pc_t *p) { return (p->state == PC_READY || p->state == PC_FAULT) && p->ever_opened; }
static bool bus_up(const pc_t *p, const pc_in_t *in) {
    const int bp = st_bplus_mv(in->cell_mv);                 /* a cell without a reading: the stack reading, so the warning isn't lost */
    return is_open(p) && in->sample_ok && in->load_mv >= (bp < 0 ? in->stack_mv : bp) - PC_WELD_SUSPECT_MV;   /* one-sided: a source above B+ also warns (weld-fuzz review M4) */
}
static volatile bool s_up;                                  /* LOAD+ was up at the last reading since this open. Written by the control loop only (pc_weld_wait, every pass), read by the web task */
bool pc_weld_wait(const pc_t *p, const pc_in_t *in) { if (in->sample_ok || !is_open(p)) s_up = bus_up(p, in); return bus_up(p, in) && in->now_ms - p->t_last_open < PC_WELD_SUSPECT_MS; }
const char *pc_weld_suspect(const pc_t *p, const pc_in_t *in) {
    if (!(in->sample_ok ? bus_up(p, in) : is_open(p) && s_up) || in->now_ms - p->t_last_open < PC_WELD_SUSPECT_MS) return NULL;
    if (!in->sample_ok) return "output still at pack voltage at the last reading, no reading now: welded contactor or another source on the output; check before touching the output";
    return "output still at pack voltage 15 min after opening: welded contactor or another source on the output; check before touching the output";
}
