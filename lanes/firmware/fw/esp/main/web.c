/* Soft-AP and HTTP (selftest-spec.md 6): GET /status, GET /log, POST /selftest. No internet calls. No route writes an output:
   close, open and clear (POST /api/control/arm and /confirm, spec/web-control.md) leave a request that main.c treats like a lid-button press.
   The bodies come from ../selftest/st_web.c (host-tested); main.c owns the report and runs a requested self-test in its own task. Not run on hardware. */
#include "st_ota.h"
#include "pc_ctl.h"
#include "esp_ota_ops.h"
#include "esp_timer.h"
#define OTA_TOKEN_PLACEHOLDER "CHANGE-ME-ota-token"
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include "esp_err.h"
#include "esp_event.h"
#include "esp_http_server.h"
#include "esp_netif.h"
#include "esp_wifi.h"
#include "lwip/sockets.h"
#include "sdkconfig.h"
size_t bms_status(char *o, size_t n);
size_t bms_log(char *o, size_t n);
size_t bms_live(char *o, size_t n);
#include "hist_esp.h"
extern const char dash_start[] asm("_binary_index_html_start"), dash_end[] asm("_binary_index_html_end");   /* web/dashboard/index.html, EMBED_TXTFILES */
int bms_request_selftest(const char **why);                                 /* 0 = queued */
#define AP_PLACEHOLDER "CHANGE-ME-bms-pw"                                   /* sdkconfig.defaults; ⚠️ must be changed with menuconfig before the board leaves the bench */
static bool s_up; static volatile bool s_served;
bool web_up(void) { return s_up; }
bool web_served(void) { return s_served; }                                   /* an HTTP request answered since boot (OTA verify) */                                           /* AP and HTTP server both started (OTA verify, spec/ota.md) */
bool web_default_password(void) { return strcmp(CONFIG_BMS_AP_PASSWORD, AP_PLACEHOLDER) == 0; }
static char s_buf[4096];                                                    /* one httpd task: handlers never run at the same time */
static esp_err_t send_json(httpd_req_t *q, size_t k) {
    httpd_resp_set_type(q, "application/json"); httpd_resp_set_hdr(q, "Cache-Control", "no-store");
    if (k >= sizeof s_buf) { httpd_resp_set_status(q, "500 Internal Server Error"); return httpd_resp_sendstr(q, "{\"error\":\"too_long\"}"); }
    return httpd_resp_send(q, s_buf, (ssize_t)k);
}
static esp_err_t h_status(httpd_req_t *q) { esp_err_t e = send_json(q, bms_status(s_buf, sizeof s_buf)); if (e == ESP_OK) s_served = true; return e; }
static esp_err_t h_log(httpd_req_t *q) { return send_json(q, bms_log(s_buf, sizeof s_buf)); }
static esp_err_t h_live(httpd_req_t *q) { esp_err_t e = send_json(q, bms_live(s_buf, sizeof s_buf)); if (e == ESP_OK) s_served = true; return e; }   /* the dashboard polls this, not /status: it must count for OTA verify too */
#define SEND_S 15                                                           /* one web task for everyone: a slow phone may hold it this long for a long answer, not for minutes (spec/history.md, Slow phones) */
typedef struct { httpd_req_t *q; char b[1024]; size_t n; bool err; int64_t end; } chunk_t;    /* history and page go out in 1 kB chunks */
static chunk_t s_k;                                                         /* one httpd task: never two at once */
static chunk_t *chunk_begin(httpd_req_t *q) { s_k.q = q; s_k.n = 0; s_k.err = false; s_k.end = esp_timer_get_time() + SEND_S * 1000000LL; return &s_k; }
static bool chunk_emit(void *c, const char *s, size_t n) {                  /* false: stop, the answer is lost */
    chunk_t *k = c; if (k->err || esp_timer_get_time() > k->end) { k->err = true; return false; }
    if (k->n + n > sizeof k->b) { k->err = httpd_resp_send_chunk(k->q, k->b, (ssize_t)k->n) != ESP_OK; k->n = 0; }
    if (n > sizeof k->b) { k->err = k->err || httpd_resp_send_chunk(k->q, s, (ssize_t)n) != ESP_OK; return !k->err; }
    memcpy(k->b + k->n, s, n); k->n += n; return !k->err;
}
static esp_err_t chunk_end(chunk_t *k) {
    if (k->n && !k->err) k->err = httpd_resp_send_chunk(k->q, k->b, (ssize_t)k->n) != ESP_OK;
    return k->err ? ESP_FAIL : httpd_resp_send_chunk(k->q, NULL, 0);         /* a broken send closes the connection, so the browser sees a cut answer as an error, not as a short one */
}
static esp_err_t h_hist(httpd_req_t *q) {
    char qs[64] = "", v[12] = ""; hist_req_t r = {.span_s = 600};           /* s, f=b, days, now: web/api.md */
    if (httpd_req_get_url_query_str(q, qs, sizeof qs) == ESP_OK) {
        if (httpd_query_key_value(qs, "s", v, sizeof v) == ESP_OK) { const long s = strtol(v, NULL, 10); r.span_s = s < 10 ? 10 : s > 86400 ? 86400 : (uint32_t)s; }
        if (httpd_query_key_value(qs, "days", v, sizeof v) == ESP_OK) { const long s = strtol(v, NULL, 10); r.days = s < 1 ? 1 : s > 14 ? 14 : (uint32_t)s; }
        if (httpd_query_key_value(qs, "now", v, sizeof v) == ESP_OK) r.now = (uint32_t)strtoul(v, NULL, 10);
        r.bin = httpd_query_key_value(qs, "f", v, sizeof v) == ESP_OK && !strcmp(v, "b");
    }
    httpd_resp_set_type(q, r.bin || r.days ? "application/octet-stream" : "application/json"); httpd_resp_set_hdr(q, "Cache-Control", "no-store");
    chunk_t *k = chunk_begin(q);
    if (!bms_history(&r, chunk_emit, k)) { httpd_resp_set_type(q, "application/json"); httpd_resp_set_status(q, "503 Service Unavailable"); return httpd_resp_sendstr(q, "{\"error\":\"no history in this build\"}"); }
    return chunk_end(k);
}
static esp_err_t h_dash(httpd_req_t *q) {                                   /* the dashboard page: self-contained, no outside requests */
    httpd_resp_set_type(q, "text/html; charset=utf-8"); httpd_resp_set_hdr(q, "Cache-Control", "no-cache");
    chunk_t *k = chunk_begin(q); const char *const e = dash_end - 1;         /* EMBED_TXTFILES adds a 0 terminator */
    for (const char *s = dash_start; s < e;) { const size_t n = e - s < 1024 ? (size_t)(e - s) : 1024; if (!chunk_emit(k, s, n)) break; s += n; }
#if CONFIG_BMS_HANG_TEST
    static const char T[] = "<div style=\"position:fixed;top:0;left:0;right:0;z-index:9999;pointer-events:none;background:#b00020;color:#fff;text-align:center;font:bold 18px sans-serif\">TEST IMAGE, NOT FOR USE</div>"; chunk_emit(k, T, sizeof T - 1);   /* after the page: the browser puts it into the body */
#endif
    return chunk_end(k);
}
/* End a refused request by closing the socket. Returning ESP_OK instead makes esp_http_server read the whole declared body (httpd_req_delete), 5 s per read and with no
   limit on the total, and there is one HTTP task for everyone. What has already arrived is read first, for at most ms: closing with unread data resets the connection and can lose the answer. */
#define DROP_MS 300
#define DROP_AUTHED_MS 10000                                               /* right password: long enough for a refused firmware upload to finish sending, so the browser shows the reason */
static esp_err_t drop_rest(httpd_req_t *q, int ms) {
    const struct timeval tv = {.tv_usec = 100000}; setsockopt(httpd_req_to_sockfd(q), SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof tv);
    for (const int64_t end = esp_timer_get_time() + (int64_t)ms * 1000; esp_timer_get_time() < end;) { const int n = httpd_req_recv(q, s_buf, sizeof s_buf); if (n == 0 || (n < 0 && n != HTTPD_SOCK_ERR_TIMEOUT)) break; }
    return ESP_FAIL;                                                        /* httpd_sess_process then deletes the session without httpd_req_delete */
}
static esp_err_t h_get(httpd_req_t *q) { const esp_err_t e = ((esp_err_t (*)(httpd_req_t *))q->user_ctx)(q); return q->content_len ? ESP_FAIL : e; }   /* a GET with a body: answered, then closed, for the same reason */
int bms_ota(int step, bool authed, uint32_t len, const char **why);
static esp_err_t ota_fail(httpd_req_t *q, bool authed, const char *st, const char *why) {
    httpd_resp_set_type(q, "application/json"); httpd_resp_set_status(q, st); httpd_resp_set_hdr(q, "Connection", "close"); snprintf(s_buf, sizeof s_buf, "{\"ok\":false,\"refused\":\"%s\"}", why); printf("ota: %s\n", why);
    httpd_resp_sendstr(q, s_buf); return drop_rest(q, authed ? DROP_AUTHED_MS : DROP_MS);
}
static auth_lim_t s_auth;                                                   /* shared lockout: httpd runs one handler at a time */
static bool authed_req(httpd_req_t *q) {                                    /* X-BMS-Token right and not locked out (st_ota.h auth_check) */
    char tok[OTA_TOKEN_MAX + 1] = "";
    if (httpd_req_get_hdr_value_len(q, "X-BMS-Token") == 0) return false;        /* no header: refused but not counted, so a header-less (e.g. cross-origin no-cors) POST can't hold the lockout (review M1) */
    const bool right = httpd_req_get_hdr_value_str(q, "X-BMS-Token", tok, sizeof tok) == ESP_OK && ota_token_ok(tok, CONFIG_BMS_OTA_TOKEN, OTA_TOKEN_PLACEHOLDER);
    memset(tok, 0, sizeof tok); return auth_check(&s_auth, right, (uint32_t)(esp_timer_get_time() / 1000));
}
static esp_err_t h_ota(httpd_req_t *q) {                                    /* POST /api/ota, body = a signed app image (esp/sign_fw.sh), header X-BMS-Token */
    const char *why = ""; const bool authed = authed_req(q);
    const uint32_t len = (uint32_t)q->content_len;
    if (bms_ota(0, authed, len, &why) != OTA_OK) return ota_fail(q, authed, authed ? "409 Conflict" : "401 Unauthorized", why);
    const esp_partition_t *p = esp_ota_get_next_update_partition(NULL); esp_ota_handle_t oh = 0;
    if (!p || esp_ota_begin(p, len, &oh) != ESP_OK) { bms_ota(2, true, 0, &why); return ota_fail(q, true, "500 Internal Server Error", "no update slot"); }
    uint32_t got = 0; int to = 0; const int64_t t_end = esp_timer_get_time() + 120000000;   /* whole upload ≤ 120 s: a trickling client can't hold busy (review 2 M2) */
    while (got < len) {
        if (esp_timer_get_time() > t_end) { esp_ota_abort(oh); bms_ota(2, true, 0, &why); return ota_fail(q, true, "408 Request Timeout", "upload took over 120 s"); }
        const int n = httpd_req_recv(q, s_buf, sizeof s_buf < len - got ? sizeof s_buf : len - got);
        if (n == HTTPD_SOCK_ERR_TIMEOUT && ++to < 5) continue;
        if (n <= 0 || esp_ota_write(oh, s_buf, (size_t)n) != ESP_OK) { esp_ota_abort(oh); bms_ota(2, true, 0, &why); return ota_fail(q, true, "400 Bad Request", "upload broken or short"); }
        got += (uint32_t)n; to = 0;
    }
    esp_err_t e = esp_ota_end(oh);                                          /* image check and signature check (signed apps, spec/ota.md) */
    if (e != ESP_OK) { bms_ota(2, true, 0, &why); return ota_fail(q, true, "400 Bad Request", e == ESP_ERR_OTA_VALIDATE_FAILED ? "image invalid or not signed with our key" : esp_err_to_name(e)); }
    if (bms_ota(1, true, len, &why) != OTA_OK) { bms_ota(2, true, 0, &why); return ota_fail(q, true, "409 Conflict", why); }   /* the pack changed during the upload: keep the old image */
    if ((e = esp_ota_set_boot_partition(p)) != ESP_OK) { bms_ota(2, true, 0, &why); return ota_fail(q, true, "500 Internal Server Error", esp_err_to_name(e)); }
    /* busy is still set, so the main loop starts no job and no close from here to the restart (review 2 M1): reply only now (review 2 minor) */
    httpd_resp_set_type(q, "application/json"); httpd_resp_sendstr(q, "{\"ok\":true,\"note\":\"restarting; the new image must serve /status within 5 min or it rolls back\"}");
    printf("ota: %u bytes written to %s, restarting\n", (unsigned)len, p->label); vTaskDelay(pdMS_TO_TICKS(500));
    esp_restart(); return ESP_OK;
}
bool web_control_on(void) { return ota_token_ok(CONFIG_BMS_OTA_TOKEN, CONFIG_BMS_OTA_TOKEN, OTA_TOKEN_PLACEHOLDER); }   /* a placeholder or short token switches website control off */
int bms_ctl_arm(const char *cmd, const char *seen, uint32_t a, uint32_t b, char code[17], const char **why);
int bms_ctl_confirm(const char *cmd, const char *code, const char **why);
static bool ctl_authed(void *c) { return authed_req(c); }
static int ctl_recv(void *c, char *b, size_t n) { return httpd_req_recv(c, b, n); }
static esp_err_t h_ctl(httpd_req_t *q) {                                    /* POST /api/control/arm: cmd, seen. POST /api/control/confirm: cmd, code. All decisions in core/pc_ctl.c ctl_http */
    const ctl_http_t io = {.ctx = q, .on = web_control_on(), .authed = ctl_authed, .recv = ctl_recv, .arm = bms_ctl_arm, .confirm = bms_ctl_confirm};
    const int st = ctl_http(&io, q->user_ctx != NULL, q->content_len, s_buf, sizeof s_buf); if (st == 0) return ESP_FAIL;   /* the body never came: close */
    const bool bye = st == 400 || st == 401 || st == 403;                   /* refused, the body perhaps unread */
    httpd_resp_set_type(q, "application/json"); httpd_resp_set_hdr(q, "Cache-Control", "no-store"); if (bye) httpd_resp_set_hdr(q, "Connection", "close");
    httpd_resp_set_status(q, st == 200 ? "200 OK" : st == 202 ? "202 Accepted" : st == 400 ? "400 Bad Request" : st == 401 ? "401 Unauthorized" : st == 403 ? "403 Forbidden" : "409 Conflict");
    const esp_err_t e = httpd_resp_sendstr(q, s_buf); return bye ? drop_rest(q, DROP_MS) : e;
}
static esp_err_t h_selftest(httpd_req_t *q) {                               /* POST /selftest, header X-BMS-Token (same token as OTA) */
    httpd_resp_set_type(q, "application/json");
    if (!authed_req(q)) { httpd_resp_set_status(q, "401 Unauthorized"); httpd_resp_sendstr(q, "{\"queued\":false,\"refused\":\"token missing, wrong or locked out (5 wrong: 60 s)\"}"); return q->content_len ? drop_rest(q, DROP_MS) : ESP_OK; }
    const char *why = ""; int r = bms_request_selftest(&why);
    if (r) { httpd_resp_set_status(q, "409 Conflict"); snprintf(s_buf, sizeof s_buf, "{\"queued\":false,\"refused\":\"%s\"}", why); }
    else { httpd_resp_set_status(q, "202 Accepted"); snprintf(s_buf, sizeof s_buf, "{\"queued\":true,\"note\":\"poll /status: runs goes up by one\"}"); }
    const esp_err_t e = httpd_resp_sendstr(q, s_buf); return q->content_len ? drop_rest(q, DROP_MS) : e;   /* it has no body to read */
}
void web_start(void) {                                                       /* errors are printed, never fatal: the BMS runs without Wi-Fi */
    esp_err_t e;
    if ((e = esp_netif_init()) != ESP_OK || ((e = esp_event_loop_create_default()) != ESP_OK && e != ESP_ERR_INVALID_STATE)) { printf("wifi: netif/event %s\n", esp_err_to_name(e)); return; }
    if (!esp_netif_create_default_wifi_ap()) { printf("wifi: no AP netif\n"); return; }
    wifi_init_config_t ic = WIFI_INIT_CONFIG_DEFAULT(); ic.nvs_enable = 0;   /* keep Wi-Fi out of NVS: it holds the fault log, and the SSID/password come from sdkconfig */
    if ((e = esp_wifi_init(&ic)) != ESP_OK) { printf("wifi: init %s\n", esp_err_to_name(e)); return; }
    wifi_config_t w; memset(&w, 0, sizeof w);
    static const char ssid[] = CONFIG_BMS_AP_SSID, pw[] = CONFIG_BMS_AP_PASSWORD;
    _Static_assert(sizeof ssid >= 2 && sizeof ssid - 1 <= 32, "SSID 1-32 characters");
    _Static_assert(sizeof pw - 1 >= 8 && sizeof pw - 1 <= 63, "WPA2 password 8-63 characters");
    memcpy(w.ap.ssid, ssid, sizeof ssid - 1); w.ap.ssid_len = (uint8_t)(sizeof ssid - 1); memcpy(w.ap.password, pw, sizeof pw - 1);
    w.ap.channel = CONFIG_BMS_AP_CHANNEL; w.ap.max_connection = 2; w.ap.authmode = WIFI_AUTH_WPA2_PSK;
    if ((e = esp_wifi_set_mode(WIFI_MODE_AP)) != ESP_OK || (e = esp_wifi_set_config(WIFI_IF_AP, &w)) != ESP_OK || (e = esp_wifi_start()) != ESP_OK) { printf("wifi: start %s\n", esp_err_to_name(e)); return; }
    if (web_default_password()) printf("WARNING wifi: placeholder password in use, change CONFIG_BMS_AP_PASSWORD\n");
    httpd_config_t c = HTTPD_DEFAULT_CONFIG(); c.stack_size = 6144; c.max_uri_handlers = 10; httpd_handle_t s = NULL;
    if ((e = httpd_start(&s, &c)) != ESP_OK) { printf("http: %s\n", esp_err_to_name(e)); return; }
    const httpd_uri_t u[] = {{.uri = "/status", .method = HTTP_GET, .handler = h_get, .user_ctx = (void *)h_status}, {.uri = "/log", .method = HTTP_GET, .handler = h_get, .user_ctx = (void *)h_log}, {.uri = "/selftest", .method = HTTP_POST, .handler = h_selftest},
                            {.uri = "/api/live", .method = HTTP_GET, .handler = h_get, .user_ctx = (void *)h_live}, {.uri = "/api/history", .method = HTTP_GET, .handler = h_get, .user_ctx = (void *)h_hist}, {.uri = "/", .method = HTTP_GET, .handler = h_get, .user_ctx = (void *)h_dash},
                            {.uri = "/api/ota", .method = HTTP_POST, .handler = h_ota},
                            {.uri = "/api/control/arm", .method = HTTP_POST, .handler = h_ctl}, {.uri = "/api/control/confirm", .method = HTTP_POST, .handler = h_ctl, .user_ctx = (void *)1}};
    for (size_t i = 0; i < sizeof u / sizeof *u; i++) httpd_register_uri_handler(s, &u[i]);
    s_up = true;
    printf("wifi: AP \"%s\" up, http://192.168.4.1/ (dashboard), /status\n", CONFIG_BMS_AP_SSID);
}
