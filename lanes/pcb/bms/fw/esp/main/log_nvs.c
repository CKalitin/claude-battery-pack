/* NVS storage for the fault log: one blob per slot, so a torn write loses one entry (st_log.c checks the CRC). Not run on hardware. */
#include "st_log.h"
#include <stdio.h>
#include "nvs.h"
#include "nvs_flash.h"
static nvs_handle_t s_h; static bool s_ok;
static bool rd(void *c, int i, log_entry_t *e) { (void)c; char k[8]; snprintf(k, sizeof k, "e%02d", i); size_t n = sizeof *e; return s_ok && nvs_get_blob(s_h, k, e, &n) == ESP_OK && n == sizeof *e; }
static bool wr(void *c, int i, const log_entry_t *e) { (void)c; char k[8]; snprintf(k, sizeof k, "e%02d", i); return s_ok && nvs_set_blob(s_h, k, e, sizeof *e) == ESP_OK && nvs_commit(s_h) == ESP_OK; }
st_log_t log_nvs(void) {
    esp_err_t r = nvs_flash_init(); if (r == ESP_ERR_NVS_NO_FREE_PAGES || r == ESP_ERR_NVS_NEW_VERSION_FOUND) { r = ESP_FAIL; }   /* never erase the fault log by itself: report it instead */
    s_ok = r == ESP_OK && nvs_open("stlog", NVS_READWRITE, &s_h) == ESP_OK; st_log_t l = {0, rd, wr, 0, 0, false}; if (s_ok) st_log_open(&l); else printf("log storage not available\n"); return l;
}
