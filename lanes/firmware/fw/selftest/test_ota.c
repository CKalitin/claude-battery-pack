#include <stdio.h>
#include "st_ota.h"
static int n, f;
#define T(c, m) do { n++; if (!(c)) { f++; printf("FAIL %s (%s:%d)\n", m, __FILE__, __LINE__); } } while (0)
int main(void) {
    ota_ctx_t ok = {.core_ready = true, .chg_relay_on = false, .job_running = false, .soc_pct = 50, .image_bytes = 900000, .authed = true};
    T(ota_guard(&ok) == OTA_OK, "all clear: accepted");
    ota_ctx_t c = ok; c.authed = false; c.core_ready = false; T(ota_guard(&c) == OTA_NOT_AUTH, "auth checked first");
    c = ok; c.core_ready = false; T(ota_guard(&c) == OTA_NOT_READY, "contactor not open: refused");
    c = ok; c.chg_relay_on = true; T(ota_guard(&c) == OTA_CHG_RELAY, "charger relay on: refused");
    c = ok; c.job_running = true; T(ota_guard(&c) == OTA_BUSY, "job running: refused");
    c = ok; c.soc_pct = 19; T(ota_guard(&c) == OTA_LOW_SOC, "19 %: refused");
    c = ok; c.soc_pct = 20; T(ota_guard(&c) == OTA_OK, "20 %: accepted (boundary)");
    c = ok; c.soc_pct = -1; T(ota_guard(&c) == OTA_LOW_SOC, "unknown SOC: refused");
    c = ok; c.image_bytes = 0; T(ota_guard(&c) == OTA_TOO_BIG, "empty image: refused");
    c = ok; c.image_bytes = OTA_SLOT_BYTES; T(ota_guard(&c) == OTA_OK, "exactly the slot size: accepted");
    c = ok; c.image_bytes = OTA_SLOT_BYTES + 1; T(ota_guard(&c) == OTA_TOO_BIG, "slot + 1 byte: refused");
    for (int r = OTA_OK; r <= OTA_NOT_AUTH; r++) T(ota_refuse_name((ota_refuse_t)r)[0] != '?', "every reason named");
    T(ota_verify(false, false, false, false, 999999) == OTA_V_WAIT, "already valid image: never rolls back");
    T(ota_verify(true, false, false, false, 1000) == OTA_V_WAIT, "pending, self-test running: wait");
    T(ota_verify(true, true, false, true, 1000) == OTA_V_ROLLBACK, "self-test failed: roll back at once");
    T(ota_verify(true, true, true, false, 1000) == OTA_V_WAIT, "pass but Wi-Fi not up: wait");
    T(ota_verify(true, true, true, true, 1000) == OTA_V_VALID, "pass and Wi-Fi up: mark valid");
    T(ota_verify(true, true, true, false, OTA_VERIFY_MS - 1) == OTA_V_WAIT, "59.999 s: still waiting");
    T(ota_verify(true, true, true, false, OTA_VERIFY_MS) == OTA_V_ROLLBACK, "60 s without Wi-Fi: roll back");
    T(ota_verify(true, false, false, false, OTA_VERIFY_MS) == OTA_V_ROLLBACK, "60 s with the self-test unfinished: roll back");
    printf("ota: %d checks, %d failures\n", n, f);
    return f != 0;
}
