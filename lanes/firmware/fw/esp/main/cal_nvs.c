/* Calibration store in NVS (namespace "cal", key "blob"): selftest/st_cal.h. Never erases NVS (the fault log lives there).
   Not run on hardware. */
#include "st_cal.h"
#include <stdio.h>
#include "nvs.h"
#include "nvs_flash.h"
static bool open_cal(nvs_handle_t *h, nvs_open_mode_t m) {
    const esp_err_t r = nvs_flash_init();                        /* ESP_OK when it is already up (main's log_nvs may run first) */
    if (r != ESP_OK) { printf("cal: NVS init %s, uncalibrated\n", esp_err_to_name(r)); return false; }
    return nvs_open("cal", m, h) == ESP_OK;
}
void cal_nvs_load(cal_blob_t *c) {
    nvs_handle_t h; cal_blob_t raw; size_t n = sizeof raw;
    if (open_cal(&h, NVS_READONLY)) { const bool got = nvs_get_blob(h, "blob", &raw, &n) == ESP_OK; nvs_close(h); cal_load(c, got ? &raw : NULL, got ? (uint32_t)n : 0); }
    else cal_load(c, NULL, 0);
    if (!c->set_mask) printf("cal: uncalibrated (defaults)\n");
}
bool cal_nvs_save(const cal_blob_t *c) {
    nvs_handle_t h; if (!cal_valid(c) || !open_cal(&h, NVS_READWRITE)) return false;
    const bool ok = nvs_set_blob(h, "blob", c, sizeof *c) == ESP_OK && nvs_commit(h) == ESP_OK; nvs_close(h); return ok;
}
