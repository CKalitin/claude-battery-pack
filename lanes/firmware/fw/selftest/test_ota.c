#include <stdio.h>
#include <stddef.h>
#include <string.h>
#include "st_ota.h"
static int n, f;
#define T(c, m) do { n++; if (!(c)) { f++; printf("FAIL %s (%s:%d)\n", m, __FILE__, __LINE__); } } while (0)
int main(void) {
    ota_ctx_t ok = {.core_ready = true, .chg_relay_on = false, .job_running = false, .outputs_off = true, .min_cell_mv = 3300, .image_bytes = 900000, .authed = true};
    T(ota_guard(&ok) == OTA_OK, "all clear: accepted");
    ota_ctx_t c = ok; c.authed = false; c.core_ready = false; T(ota_guard(&c) == OTA_NOT_AUTH, "auth checked first");
    c = ok; c.core_ready = false; T(ota_guard(&c) == OTA_NOT_READY, "contactor not open: refused");
    c = ok; c.close_starting = true; T(ota_guard(&c) == OTA_NOT_READY, "a close just started, core state still old: refused");
    c = ok; c.chg_relay_on = true; T(ota_guard(&c) == OTA_CHG_RELAY, "charger relay on: refused");
    c = ok; c.job_running = true; T(ota_guard(&c) == OTA_BUSY, "job running: refused");
    c = ok; c.min_cell_mv = 3199; T(ota_guard(&c) == OTA_LOW_SOC, "3.199 V: refused");
    c = ok; c.min_cell_mv = 3200; T(ota_guard(&c) == OTA_OK, "3.200 V: accepted (boundary)");
    c = ok; c.min_cell_mv = -1; T(ota_guard(&c) == OTA_LOW_SOC, "no cell reading: refused");
    c = ok; c.outputs_off = false; T(ota_guard(&c) == OTA_OUTPUTS_ON, "output commanded or sensed on: refused");
    c = ok; c.hard_fault = true; T(ota_guard(&c) == OTA_HARD_FAULT, "E_X2 or BQ DSG fault: refused");
    c = ok; c.hard_fault = true; c.authed = false; T(ota_guard(&c) == OTA_NOT_AUTH, "auth still checked first");
    c = ok; c.image_bytes = 0; T(ota_guard(&c) == OTA_TOO_BIG, "empty image: refused");
    c = ok; c.image_bytes = OTA_SLOT_BYTES; T(ota_guard(&c) == OTA_OK, "exactly the slot size: accepted");
    c = ok; c.image_bytes = OTA_SLOT_BYTES + 1; T(ota_guard(&c) == OTA_TOO_BIG, "slot + 1 byte: refused");
    for (int r = OTA_OK; r <= OTA_HARD_FAULT; r++) T(ota_refuse_name((ota_refuse_t)r)[0] != '?', "every reason named");
    T(ota_verify(false, false, false, 999999999) == OTA_V_WAIT, "already valid image: never rolls back");
    T(ota_verify(true, false, false, 1000) == OTA_V_WAIT, "pending, nothing up yet: wait");
    T(ota_verify(true, true, false, 1000) == OTA_V_WAIT, "Wi-Fi up, no request served: wait");
    T(ota_verify(true, false, true, 1000) == OTA_V_WAIT, "served flag without Wi-Fi: wait");
    T(ota_verify(true, true, true, 1000) == OTA_V_VALID, "Wi-Fi up and a request served: mark valid");
    T(ota_verify(true, true, true, OTA_VERIFY_MS + 5) == OTA_V_VALID, "served late but before the check: valid wins over timeout");
    T(ota_verify(true, true, false, OTA_VERIFY_MS - 1) == OTA_V_WAIT, "just under 5 min: still waiting");
    T(ota_verify(true, true, false, OTA_VERIFY_MS) == OTA_V_ROLLBACK, "5 min with nothing served: roll back");
    T(ota_token_ok("s3cret-token-0001", "s3cret-token-0001", "CHANGE-ME"), "right token: ok");
    T(!ota_token_ok("s3cret-token-0002", "s3cret-token-0001", "CHANGE-ME"), "wrong token: refused");
    T(!ota_token_ok("s3cret-token-0001x", "s3cret-token-0001", "CHANGE-ME"), "longer token: refused");
    T(!ota_token_ok("s3cret", "s3cret-token-0001", "CHANGE-ME"), "prefix: refused");
    T(!ota_token_ok("", "s3cret-token-0001", "CHANGE-ME"), "empty header: refused");
    T(!ota_token_ok(NULL, "s3cret-token-0001", "CHANGE-ME"), "no header: refused");
    T(!ota_token_ok("CHANGE-ME", "CHANGE-ME", "CHANGE-ME"), "placeholder token: OTA disabled even when sent");
    T(!ota_token_ok("short-token", "short-token", "CHANGE-ME"), "build token under 16 characters: OTA disabled");
    T(!ota_token_ok("", "", "CHANGE-ME"), "empty build token: OTA disabled");
    { char big[80]; memset(big, 'a', 65); big[65] = 0; T(!ota_token_ok(big, big, "CHANGE-ME"), "build token over 64 characters: OTA disabled"); }
    T(!ota_token_ok("CHANGE-ME-ota-token", "CHANGE-ME-ota-token", "CHANGE-ME-ota-token"), "the real 19-character placeholder disables OTA (mutation: not only by length)");
    { auth_lim_t a = {0}; bool ok = true; for (int i = 0; i < 4; i++) ok &= !auth_check(&a, false, 1000);
      T(ok && auth_check(&a, true, 1000), "4 wrong then right: through, count reset");
      for (int i = 0; i < 5; i++) auth_check(&a, false, 2000);
      T(!auth_check(&a, true, 2000) && !auth_check(&a, true, 2000 + AUTH_LOCK_MS - 1), "5 wrong: locked, even the right token, for 60 s");
      T(auth_check(&a, true, 2000 + AUTH_LOCK_MS), "after 60 s the right token works");
      for (int i = 0; i < 5; i++) auth_check(&a, false, 0xFFFFFF00u);
      T(!auth_check(&a, true, 0x100u) && auth_check(&a, true, 0xFFFFFF00u + AUTH_LOCK_MS), "lockout survives the 49-day ms wrap");
      auth_lim_t b = {0}; for (int i = 0; i < 5; i++) auth_check(&b, false, 0); auth_check(&b, true, AUTH_LOCK_MS);
      T(b.fails == 0 && !b.locked, "lock expiry clears the count"); }
    printf("ota: %d checks, %d failures\n", n, f);
    return f != 0;
}
