/* Calibration store in NVS (namespace "cal", key "blob"): selftest/st_cal.h. Never erases NVS (the fault log lives there).
   Not run on hardware. */
#include "st_cal.h"
#include <stdio.h>
#include "nvs.h"
#include "nvs_flash.h"
static esp_err_t open_cal(nvs_handle_t *h, nvs_open_mode_t m) {        /* ESP_OK, ESP_ERR_NVS_NOT_FOUND (namespace never written: first boot) or a real failure */
    const esp_err_t r = nvs_flash_init();                        /* ESP_OK when it is already up (main's log_nvs may run first) */
    if (r != ESP_OK) { printf("cal: NVS init %s\n", esp_err_to_name(r)); return r; }
    return nvs_open("cal", m, h);
}
bool cal_nvs_load(cal_blob_t *c) {                                   /* false: a stored blob was rejected (CRC, version, range): running on defaults */
    nvs_handle_t h; cal_blob_t raw; size_t n = sizeof raw;
    bool ok = true;
    const esp_err_t oe = open_cal(&h, NVS_READONLY);
    if (oe == ESP_OK) { esp_err_t e = nvs_get_blob(h, "blob", &raw, &n); nvs_close(h);
        if (e == ESP_OK) ok = cal_load(c, &raw, (uint32_t)n); else { ok = e == ESP_ERR_NVS_NOT_FOUND; cal_load(c, NULL, 0); } }   /* wrong size (old version) reads as rejected */
    else { cal_load(c, NULL, 0); ok = oe == ESP_ERR_NVS_NOT_FOUND; }   /* NVS unusable: reported as rejected so the page warns (review m7) */
    if (!ok) printf("WARNING cal: stored calibration REJECTED, running on defaults\n"); else if (!c->set_mask) printf("cal: uncalibrated (defaults)\n");
    return ok;
}
bool cal_nvs_save(const cal_blob_t *c) {
    nvs_handle_t h; if (!cal_valid(c) || open_cal(&h, NVS_READWRITE) != ESP_OK) return false;
    const bool ok = nvs_set_blob(h, "blob", c, sizeof *c) == ESP_OK && nvs_commit(h) == ESP_OK; nvs_close(h); return ok;
}
