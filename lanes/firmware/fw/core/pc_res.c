#include "pc_res.h"
#include <string.h>
void pc_res_init(pc_res_t *r) { memset(r, 0, sizeof *r); }
void pc_res_step(pc_res_t *r, uint32_t now, bool ok, int ma, const int mv[4]) {
    if (!ok || !mv) { r->have = false; return; }
    if (r->have && (uint32_t)(now - r->t) <= PC_RES_GAP_MS) {
        const int64_t di = (int64_t)ma - r->ma;
        if (di >= PC_RES_STEP_MA || di <= -PC_RES_STEP_MA) {
            int32_t e[4]; bool good = true;
            for (int i = 0; i < 4 && good; i++) { const int64_t x = -((int64_t)mv[i] - r->mv[i]) * 1000000 / di; good = x >= 0 && x <= PC_RES_MAX_UOHM; e[i] = (int32_t)x; }   /* R = -dV/dI */
            if (good) { for (int i = 0; i < 4; i++) r->r_uohm[i] = r->events ? r->r_uohm[i] + (e[i] - r->r_uohm[i]) / 8 : e[i]; r->events++; }   /* first event sets it, then a 1/8 moving average */
        }
    }
    r->have = true; r->t = now; r->ma = ma; memcpy(r->mv, mv, sizeof r->mv);
}
int pc_res_odd(const pc_res_t *r) {
    if (r->events < PC_RES_MIN_EVENTS) return -1;
    int32_t s[4]; memcpy(s, r->r_uohm, sizeof s);
    for (int a = 1; a < 4; a++) for (int b = a; b > 0 && s[b] < s[b - 1]; b--) { int32_t t = s[b]; s[b] = s[b - 1]; s[b - 1] = t; }
    const int32_t med = (s[1] + s[2]) / 2; int odd = -1;
    for (int i = 0; i < 4; i++) if ((int64_t)r->r_uohm[i] * 100 >= (int64_t)med * PC_RES_ODD_PCT && r->r_uohm[i] - med >= PC_RES_ODD_UOHM) { if (odd >= 0) return -1; odd = i; }   /* two odd groups: no single verdict */
    return odd;
}
