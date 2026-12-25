/* One small record per namespace in NVS, for what must outlive a restart: the contactor lock (core/pc_lock) and the 8 h charge time. Not run on hardware.
   A second key says that a record was once written, so a lost record is not taken for a new board. Main task, outputs off only: a write can stall both cores for up to 500 ms. */
#include "keep_nvs.h"
#include "nvs.h"
void hal_wdt_rest(void);
#include "nvs_flash.h"
keep_t keep_load(const char *ns, void *o, size_t n) {
    nvs_handle_t h; esp_err_t e = nvs_flash_init(); if (e == ESP_OK) e = nvs_open(ns, NVS_READONLY, &h);
    if (e != ESP_OK) return e == ESP_ERR_NVS_NOT_FOUND ? KEEP_NEVER : KEEP_BAD;
    uint8_t m = 0; size_t k = 1, got = n; const esp_err_t em = nvs_get_blob(h, "set", &m, &k), er = nvs_get_blob(h, "rec", o, &got); nvs_close(h);
    return er == ESP_OK && got == n ? KEEP_OK : er == ESP_ERR_NVS_NOT_FOUND && em == ESP_ERR_NVS_NOT_FOUND ? KEEP_NEVER : KEEP_BAD;
}
bool keep_save(const char *ns, const void *b, size_t n) {
    nvs_handle_t h; if (nvs_open(ns, NVS_READWRITE, &h) != ESP_OK) return false;
    const uint8_t m = 1; bool ok = nvs_set_blob(h, "rec", b, n) == ESP_OK; hal_wdt_rest();   /* each can erase a sector (up to 500 ms), the watchdog has 1 s. The record first: power lost between the two leaves a good one */
    ok = ok && nvs_set_blob(h, "set", &m, 1) == ESP_OK && nvs_commit(h) == ESP_OK; nvs_close(h); hal_wdt_rest(); return ok;
}
