/* History for the dashboard (spec/history.md): locks, the flash partition "hist" and the clock around core/pc_hist.c and core/pc_days.c. Display only. Not run on hardware.
   The main task never waits here: when the lock is taken (the web task copying one row) it skips that 10 ms sample. */
#include <stdio.h>
#include <string.h>
#include <sys/time.h>
#include <time.h>
#include "esp_attr.h"
#include "esp_partition.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "hist_esp.h"
void hal_wdt_feed(void); void hal_wdt_rest(void);
static pc_hist_t s_h; static pc_days_t s_d; static __NOINIT_ATTR pc_days_q_t s_q;   /* s_q outlives a reset that keeps the power on (watchdog, panic) ⚠️ bench */
static SemaphoreHandle_t s_mx; static const esp_partition_t *s_p;
static uint32_t up_s(void) { return (uint32_t)(esp_timer_get_time() / 1000000); }
void hist_esp_init(void) {
    const void *map = NULL; esp_partition_mmap_handle_t mh; uint32_t size = 0;
    s_p = esp_partition_find_first(ESP_PARTITION_TYPE_DATA, 0x40, "hist");
    if (s_p && esp_partition_mmap(s_p, 0, s_p->size, ESP_PARTITION_MMAP_DATA, &map, &mh) == ESP_OK) size = s_p->size; else { map = NULL; printf("hist: no flash partition, history is lost at power-off\n"); }
    pc_hist_init(&s_h); pc_days_init(&s_d, &s_q, map, size);
    const time_t t = time(NULL); if (t > 0) pc_days_clock(&s_d, up_s(), (uint32_t)t);   /* the chip's clock runs on through a reset without power loss ⚠️ bench; after power-on it starts in 1970 and is refused */
    s_mx = xSemaphoreCreateMutex();
}
void hist_esp_tick(pc_sample_t *s) {                                        /* main task, every core tick */
    if (!s_mx || xSemaphoreTake(s_mx, 0) != pdTRUE) return;
    s->up_s = up_s(); pc_hist_add(&s_h, s); pc_days_add(&s_d, s); xSemaphoreGive(s_mx);
}
static bool job(bool *erased) {                                             /* one erase (typ. 70 ms, max 500 ms) or one write of 48 B (two flash pages at most); s_mx held */
    pc_days_op_t op; if (!pc_days_op(&s_d, &op)) return false;
    if (op.erase) *erased = true;
    pc_days_done(&s_d, &op, (op.erase ? esp_partition_erase_range(s_p, op.off, op.len) : esp_partition_write(s_p, op.off, op.src, op.len)) == ESP_OK); return true;
}
bool hist_esp_write(void) {                                                 /* main task, only with every output off: a flash write stalls both cores */
    bool e = false; if (!s_mx || xSemaphoreTake(s_mx, 0) != pdTRUE) return false;
    job(&e); xSemaphoreGive(s_mx); return e;
}
void hist_esp_off(void) {                                                   /* main task, outputs off, just before SHUTDOWN: keep the unfinished record too */
    hal_wdt_rest(); if (!s_mx || xSemaphoreTake(s_mx, pdMS_TO_TICKS(100)) != pdTRUE) return;   /* fed first: the energy record's save came just before, and one erase takes up to 500 ms */
    bool e = false; pc_days_seal(&s_d); for (int k = 0; k < PC_DAYS_QUEUE + 12 && job(&e); k++) { if (e || k % 32 == 31) hal_wdt_rest(); else hal_wdt_feed(); e = false; }   /* a full queue is 288 writes and at most 5 erases; the rest for retries */
    xSemaphoreGive(s_mx);
}
static void lock(void *c) { (void)c; xSemaphoreTake(s_mx, portMAX_DELAY); }
static void unlock(void *c) { (void)c; xSemaphoreGive(s_mx); }
bool bms_history(const hist_req_t *q, pc_emit_t emit, void *ctx) {          /* httpd task */
    if (!s_mx) return false;
    const pc_io_t io = {lock, unlock, emit, ctx}; const uint32_t up = up_s();
    lock(NULL); if (q->now && pc_days_clock(&s_d, up, q->now)) { const struct timeval tv = {.tv_sec = (time_t)q->now}; settimeofday(&tv, NULL); }
    const uint32_t ux = pc_days_unix(&s_d, up); const uint16_t boot = s_d.boot; unlock(NULL);
    if (q->days) pc_days_bin(&s_d, up, q->days, &io); else if (q->bin) pc_hist_bin(&s_h, up, ux, q->span_s, boot, &io); else pc_hist_json(&s_h, up, q->span_s, &io);
    return true;
}
