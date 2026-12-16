#include "st_ota.h"
ota_refuse_t ota_guard(const ota_ctx_t *c) {
    if (!c->authed) return OTA_NOT_AUTH;
    if (!c->core_ready) return OTA_NOT_READY;
    if (c->chg_relay_on) return OTA_CHG_RELAY;
    if (c->job_running) return OTA_BUSY;
    if (c->soc_pct < OTA_MIN_SOC_PCT) return OTA_LOW_SOC;          /* unknown SOC (-1) refuses too */
    if (c->image_bytes == 0 || c->image_bytes > OTA_SLOT_BYTES) return OTA_TOO_BIG;
    return OTA_OK;
}
const char *ota_refuse_name(ota_refuse_t r) {
    switch (r) {
    case OTA_OK: return "ok";
    case OTA_NOT_AUTH: return "not authenticated";
    case OTA_NOT_READY: return "pack not idle: open the contactor first";
    case OTA_CHG_RELAY: return "charger relay on";
    case OTA_BUSY: return "another job is running";
    case OTA_LOW_SOC: return "battery under 20 % or unknown";
    case OTA_TOO_BIG: return "image empty or larger than the 3 MB slot";
    }
    return "?";
}
ota_verify_t ota_verify(bool pending, bool selftest_done, bool selftest_pass, bool wifi_up, uint32_t ms) {
    if (!pending) return OTA_V_WAIT;                                  /* already valid: nothing to do */
    if (selftest_done && !selftest_pass) return OTA_V_ROLLBACK;       /* a new image that fails its self-test goes back at once */
    if (selftest_done && selftest_pass && wifi_up) return OTA_V_VALID;
    if (ms >= OTA_VERIFY_MS) return OTA_V_ROLLBACK;
    return OTA_V_WAIT;
}
