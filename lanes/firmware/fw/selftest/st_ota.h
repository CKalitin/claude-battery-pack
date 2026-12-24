/* Firmware update over Wi-Fi (spec/ota.md, plan phase 8): the pure rules. The ESP glue only calls esp_ota_*. */
#ifndef ST_OTA_H
#define ST_OTA_H
#include <stdbool.h>
#include <stdint.h>
#define OTA_MIN_CELL_MV 3200                     /* ⚠️ guess (LFP at rest, roughly 10-20 % left): an update reboots and the pack must come back; every build has cell voltages, not every build has SOC (review M6) */
#define OTA_SLOT_BYTES  (3u * 1024u * 1024u)     /* ota_0 / ota_1 in partitions.csv */
typedef enum { OTA_OK = 0, OTA_NOT_READY, OTA_CHG_RELAY, OTA_BUSY, OTA_LOW_SOC, OTA_TOO_BIG, OTA_NOT_AUTH, OTA_OUTPUTS_ON, OTA_HARD_FAULT } ota_refuse_t;
typedef struct {
    bool core_ready;      /* safety core in READY or FAULT (bench builds); true in builds without the core, where nothing can close */
    bool outputs_off;     /* nothing commanded (GV14, relay, Q901, pump) AND the coil and relay sense inputs read de-energised */
    bool hard_fault;      /* E_X2 (coil energised uncommanded) or an active BQ discharge-side fault: a reboot doesn't clear these, so no update */
    bool chg_relay_on;    /* charger relay commanded or read back on */
    bool job_running;     /* self-test, bring-up output, log export or another OTA */
    int  min_cell_mv;     /* lowest cell from the last sample; 0 or -1 = none (refused) */
    uint32_t image_bytes; /* Content-Length */
    bool close_starting;  /* the 10 ms tick has marked a close that core_ready may not show yet (web-control.md review 2 m3) */
    bool authed;          /* HTTP authentication passed */
} ota_ctx_t;
ota_refuse_t ota_guard(const ota_ctx_t *c);                 /* OTA_OK or the first reason to refuse, checked in the order above */
const char *ota_refuse_name(ota_refuse_t r);
/* HTTP auth for /api/ota: header X-BMS-Token must equal the build's token. A placeholder token disables OTA entirely.
   Compared in constant time over the expected length. */
#define OTA_TOKEN_MIN 16                         /* shorter build tokens disable OTA */
#define OTA_TOKEN_MAX 64                         /* the handler reads at most 64 characters */
bool ota_token_ok(const char *given, const char *expected, const char *placeholder);
/* Wrong-token lockout for every token-guarded endpoint (POST /api/ota, POST /selftest): after AUTH_FAILS_MAX wrong tokens in a row,
   every request is refused for AUTH_LOCK_MS, right token or not, so the token can't be guessed quickly. A right token resets the count. */
#define AUTH_FAILS_MAX 5
#define AUTH_LOCK_MS 60000u
typedef struct { uint8_t fails; bool locked; uint32_t lock_ms; } auth_lim_t;
bool auth_check(auth_lim_t *a, bool token_right, uint32_t now_ms);   /* true = let it through; counts failures (wraparound-safe time) */
/* A newly booted image marks itself valid only once it has proved it can take the next update: Wi-Fi up and an HTTP
   request served (/status or the dashboard's /api/live poll), within OTA_VERIFY_MS of boot; otherwise it rolls back to the previous slot.
   A pack fault does NOT roll back (review M5: a real E_BQ or UV latch says nothing about the image, and a fix for it must be able to install).
   While pending, the contactor may not close (review B3), so a crash before verify never reboots with it closed. */
#define OTA_VERIFY_MS 300000
typedef enum { OTA_V_WAIT = 0, OTA_V_VALID, OTA_V_ROLLBACK } ota_verify_t;
ota_verify_t ota_verify(bool pending, bool wifi_up, bool served, uint32_t ms_since_boot);
#endif
