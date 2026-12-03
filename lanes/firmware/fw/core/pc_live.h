/* GET /api/live body (web/api.md): built from the core's state and its last inputs. Portable, host-tested (sim/test_live.c). */
#ifndef PC_LIVE_H
#define PC_LIVE_H
#include <stddef.h>
#include "pack_core.h"
#include "pc_soc.h"
typedef struct { uint8_t outs; bool st_latched; st_code_t st_fault; const char *st_first; bool st_pass; const pc_soc_t *soc; } pc_live_extra_t;   /* soc may be NULL */   /* outs = last pc_apply outputs; self-test summary */
size_t pc_live_json(const pc_t *p, const pc_in_t *in, const pc_live_extra_t *x, char *o, size_t n);   /* returns the length snprintf would need; o is always terminated */
#endif
