/* Reporting over Wi-Fi (selftest-spec.md 6): the JSON bodies and the /selftest guard. Portable; esp/main/web.c serves them. */
#ifndef ST_WEB_H
#define ST_WEB_H
#include <stddef.h>
#include <stdint.h>
#include "selftest.h"
#include "st_log.h"
typedef enum { ST_REQ_OK = 0, ST_REQ_COMMANDED, ST_REQ_COIL_LOW, ST_REQ_EN_HIGH, ST_REQ_RELAY_LOW } st_req_t;
/* /selftest only with the contactor open (st_boot drives every output off first, and pulses the coil paths): nothing commanded,
   GV14_EN readback low, coil node X2 high (SNS_GV14 bit), charge-relay node high (SNS_RLY bit). in = st_hal_t.inputs() */
st_req_t st_selftest_allowed(uint8_t in, st_cmd_t cmd);
const char *st_req_name(st_req_t q);
typedef struct { uint32_t uptime_s, runs; st_code_t shown; bool shown_active, ap_default_pw, cal_rejected; uint16_t cal_mask; } st_web_info_t;   /* cal_*: calibration store state (review 1 M3) */
size_t st_status_json(const st_report_t *r, const st_web_info_t *w, char *out, size_t n);   /* {"state":..,"first":..,...,"report":<st_json>}; returns the full length like snprintf */
typedef struct { bool on, faulted; st_code_t fault; } st_web_core_t;                         /* the runtime core: on = this build runs it, faulted = it stands in FAULT */
size_t st_status_core_json(const st_report_t *r, const st_web_info_t *w, const st_web_core_t *c, char *out, size_t n);   /* the same body; "state" is "fault" while the core is in FAULT. then also, at the end, "core":{"fault": its code or null,"selftest": the self-test's own state}. c NULL or not on: exactly st_status_json */
size_t st_log_json(const log_entry_t *e, int count, char *out, size_t n);                    /* [{"seq":..,"t_s":..,"code":"E_..","v":[4]}...], oldest first */
#endif
