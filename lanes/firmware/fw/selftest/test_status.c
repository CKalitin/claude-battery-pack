/* /status with the runtime core in the picture (safety hunt C, 2026-12-24): "pass" is impossible while the core stands in FAULT. */
#include <stdio.h>
#include <string.h>
#include "st_web.h"
#include "st_cal.h"
static int n, f; static char a[4096], b[4096];
#define T(c, what) do { n++; if (!(c)) { f++; printf("FAIL %s (line %d): %.60s\n", what, __LINE__, b); } } while (0)
int main(void) {
    st_report_t r; memset(&r, 0, sizeof r); st_web_info_t w; memset(&w, 0, sizeof w); for (int i = 0; i < ST_COUNT; i++) r.r[i] = ST_PASS;
    st_web_core_t c = {.on = true, .faulted = true, .fault = E_DROP};
    st_status_core_json(&r, &w, &c, b, sizeof b); T(!strstr(b, "\"state\":\"pass\"") && !strncmp(b, "{\"state\":\"fault\",\"first\":\"\"", 27), "core in FAULT: not pass"); T(strstr(b, "},\"core\":{\"fault\":\"E_DROP\",\"selftest\":\"pass\"}}"), "which of the two");
    r.r[ST_P1] = ST_NOT_TESTED; st_status_core_json(&r, &w, &c, b, sizeof b); T(!strncmp(b, "{\"state\":\"fault\",\"first\":\"P1\"", 28) && strstr(b, "\"selftest\":\"incomplete\""), "FAULT over incomplete"); r.r[ST_P1] = ST_PASS;
    for (int k = E_NONE; k <= E_CLOSE; k++) { c.fault = (st_code_t)k; st_status_core_json(&r, &w, &c, b, sizeof b); T(!strncmp(b, "{\"state\":\"fault\"", 16), "any code, also E_NONE"); }
    c.faulted = false; st_status_core_json(&r, &w, &c, b, sizeof b); T(!strncmp(b, "{\"state\":\"pass\"", 15) && strstr(b, "\"core\":{\"fault\":null,"), "core fine: pass");
    r.latched = true; r.fault = E_SPI; st_status_core_json(&r, &w, &c, b, sizeof b); T(!strncmp(b, "{\"state\":\"fault\"", 16) && strstr(b, "\"core\":{\"fault\":null,\"selftest\":\"fault\"}"), "self-test latch"); r.latched = false;
    c.on = false; c.faulted = true; st_status_core_json(&r, &w, &c, b, sizeof b); T(!strncmp(b, "{\"state\":\"pass\"", 15) && !strstr(b, "\"core\""), "build without the core");
    size_t m = st_status_json(&r, &w, a, sizeof a); T(m == st_status_core_json(&r, &w, NULL, b, sizeof b) && !strcmp(a, b), "the old call is the same without a core");
    T(strstr(a, "\"load_cal\":false"), "LOAD+ offset not measured: said"); w.cal_mask = 1u << CAL_LOAD_OFFSET_MV; st_status_json(&r, &w, a, sizeof a); T(strstr(a, "\"load_cal\":true"), "measured"); w.cal_mask = ~w.cal_mask; st_status_json(&r, &w, a, sizeof a); T(strstr(a, "\"load_cal\":false"), "only its own bit"); w.cal_mask = 0;
    char t[24]; T(st_status_core_json(&r, &w, &c, t, sizeof t) == m && t[23] == 0, "short buffer");
    printf("status: %d checks, %d failures\n", n, f); return f != 0;
}
