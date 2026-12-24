#include "st_ota.h"
#include <string.h>
bool ota_token_ok(const char *g, const char *e, const char *ph) {
    if (!g || !e || strlen(e) < OTA_TOKEN_MIN || strlen(e) > OTA_TOKEN_MAX || (ph && strcmp(e, ph) == 0)) return false;   /* too short or too long a build token disables OTA */
    const size_t n = strlen(e), m = strlen(g); unsigned char d = (unsigned char)(n != m);
    for (size_t i = 0; i < n; i++) d |= (unsigned char)(e[i] ^ (i < m ? g[i] : 0));   /* time depends only on the build token's length (review 2 minor) */
    return d == 0;
}
ota_refuse_t ota_guard(const ota_ctx_t *c) {
    if (!c->authed) return OTA_NOT_AUTH;
    if (c->hard_fault) return OTA_HARD_FAULT;
    if (!c->core_ready || c->close_starting) return OTA_NOT_READY;
    if (!c->outputs_off) return OTA_OUTPUTS_ON;
    if (c->chg_relay_on) return OTA_CHG_RELAY;
    if (c->job_running) return OTA_BUSY;
    if (c->min_cell_mv < OTA_MIN_CELL_MV) return OTA_LOW_SOC;      /* no sample (-1) refuses too */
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
    case OTA_LOW_SOC: return "lowest cell under 3.20 V, or no cell reading";
    case OTA_OUTPUTS_ON: return "an output is commanded or the coil or relay reads energised";
    case OTA_HARD_FAULT: return "coil fault (E_X2) or cell-monitor discharge fault active";
    case OTA_TOO_BIG: return "image empty or larger than the 3 MB slot";
    }
    return "?";
}
ota_verify_t ota_verify(bool pending, bool wifi_up, bool served, uint32_t ms) {
    if (!pending) return OTA_V_WAIT;                                  /* already valid: nothing to do */
    if (wifi_up && served) return OTA_V_VALID;
    if (ms >= OTA_VERIFY_MS) return OTA_V_ROLLBACK;
    return OTA_V_WAIT;
}

bool auth_check(auth_lim_t *a, bool right, uint32_t now) {
    if (a->locked) { if ((uint32_t)(now - a->lock_ms) < AUTH_LOCK_MS) return false; a->locked = false; a->fails = 0; }
    if (right) { a->fails = 0; return true; }
    if (++a->fails >= AUTH_FAILS_MAX) { a->locked = true; a->lock_ms = now; }
    return false;
}
