/* Glue for the history (hist_esp.c, spec/history.md) */
#ifndef HIST_ESP_H
#define HIST_ESP_H
#include "pc_days.h"
typedef struct { uint32_t span_s, days, now; bool bin; } hist_req_t;        /* days > 0: the 10 min records; else span_s, as rows (bin) or the old JSON. now: the browser's unix time, 0 = not given */
void hist_esp_init(void);
void hist_esp_tick(pc_sample_t *s);                                         /* s without up_s */
bool hist_esp_write(void);                                                  /* true: a sector was erased, up to 500 ms went by */
void hist_esp_off(void);
bool bms_history(const hist_req_t *q, pc_emit_t emit, void *ctx);
#endif
