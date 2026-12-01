/* Fault log, 32 entries (spec 1.5): time, code, 4 values. Storage is two callbacks (NVS on the ESP, RAM in the host test). */
#ifndef ST_LOG_H
#define ST_LOG_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#define LOG_N 32
typedef struct { uint32_t seq, time_s; uint16_t code; int32_t v[4]; uint8_t crc; } log_entry_t;   /* seq 0 = empty */
typedef struct { void *ctx; bool (*rd)(void *, int slot, log_entry_t *); bool (*wr)(void *, int slot, const log_entry_t *); uint32_t seq; int next; bool ready; } st_log_t;
void st_log_open(st_log_t *l);                                              /* finds the newest valid entry; damaged slots are ignored */
bool st_log_add(st_log_t *l, uint32_t time_s, uint16_t code, const int32_t v[4]);
int st_log_list(st_log_t *l, log_entry_t out[LOG_N]);                       /* oldest first, valid entries only */
#endif
