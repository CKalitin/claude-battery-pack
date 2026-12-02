/* Boot: run the self-test, print and log the result, then monitor at 1 Hz with everything commanded off. This build never commands GV14_EN, the charge relay or precharge. Not run on hardware. */
#include "selftest.h"
#include "st_log.h"
#include "st_rate.h"
#include <stdio.h>
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
st_hal_t hal_esp(void);
st_log_t log_nvs(void);
void hal_spi_counts(uint32_t *t, uint32_t *b);
bool hal_bq_alert(void);
void app_main(void) {
    static st_report_t r; static char buf[2048]; static st_log_t lg; static st_rate_t rate; st_hal_t h = hal_esp(); lg = log_nvs(); st_boot(&h, &r); st_summary(&r, buf, sizeof buf); printf("%s\n", buf); st_json(&r, buf, sizeof buf); printf("%s\nclose allowed: %d\n", buf, st_close_allowed(&h, &r));   /* spec 6: one summary line, then the JSON */
    int64_t t0 = esp_timer_get_time();                                         /* last precharge or contactor command: the E_WELD grace counts from here */
    st_code_t logged = E_NONE; int64_t t_retry = t0;
    if (r.latched) { const int32_t v[4] = {r.value[ST_G3], r.value[ST_P3], r.value[ST_B2], r.value[ST_B1a]}; st_log_add(&lg, 0, (uint16_t)r.fault, v); logged = r.fault; }
    for (;;) {
        bool early = false;                                                     /* 100 ms BQ ping and ALERT poll between the 1 Hz checks; reads are CRC checked */
        for (int i = 0; i < 10 && !early; i++) { vTaskDelay(pdMS_TO_TICKS(100)); uint16_t a = 0, v_ = 0; h.otp_expect(h.ctx, 0, &a); if (st_link(&h, &r, h.otp_read(h.ctx, a, &v_)) != E_NONE || hal_bq_alert()) early = true; }
        uint32_t tt = 0, bb = 0; hal_spi_counts(&tt, &bb); st_rate_tick(&rate, tt, bb);
        const st_cmd_t k = {.bq_alert = hal_bq_alert(), .spi_bad = st_rate_bad(&rate), .ms_since_cmd = (int)((esp_timer_get_time() - t0) / 1000)}; const st_code_t c = st_monitor(&h, &r, k);   /* TODO: ALERT as an interrupt (this polls at 1 Hz: too slow to drop a closed contactor), clearing it on the BQ, button, Wi-Fi */
        if (c != E_NONE && c != logged) { int ma = 0; bool oc = false; h.shunt(h.ctx, &ma, &oc); const int32_t v[4] = {ma, oc, r.shunt_misses, 0}; st_log_add(&lg, (uint32_t)(esp_timer_get_time() / 1000000), (uint16_t)c, v); logged = c; printf("fault %s\n", st_code_name(c)); if (st_needs_bq_shutdown(c) && h.bq_shutdown) h.bq_shutdown(h.ctx); }   /* logged first (spec 5) */
        if (esp_timer_get_time() - t_retry >= 60000000 && (t_retry = esp_timer_get_time(), st_retry_precharge(&h, &r))) { t0 = esp_timer_get_time(); st_summary(&r, buf, sizeof buf); printf("precharge retry: %s\n", buf); }   /* spec 4: about once a minute while P1..P3 are untested */
    }
}
