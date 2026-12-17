/* Energy record (plan phase 5): lifetime Wh and Ah in and out, and equivalent full cycles, kept across reboots in NVS (esp/main/ledger_nvs.c).
 * Display only. Pure C, host-tested (sim/test_ledger.c). */
#ifndef PC_LEDGER_H
#define PC_LEDGER_H
#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>
#define PC_LEDGER_VERSION   1
#define PC_LEDGER_SAVE_MS   600000u   /* write to flash at most every 10 min (NVS wear), and before SHUTDOWN */
#define PC_LEDGER_GAP_MS    2000u     /* a gap longer than this between steps is not integrated (a stall, a reboot) */
typedef struct { uint32_t version; uint32_t pad; uint64_t in_mwh, out_mwh, in_mas, out_mas; uint32_t crc; uint32_t pad2; } pc_ledger_blob_t;   /* mAs = mA·s; fixed layout, CRC over all before crc */
typedef struct { pc_ledger_blob_t b; bool have; uint32_t t; uint32_t saved_t; bool dirty; int64_t acc_uwh_in, acc_uwh_out, acc_mams_in, acc_mams_out; } pc_ledger_t;   /* acc_uwh_*: µW·ms remainders below 1 mWh; acc_mams_*: mA·ms below 1 mAs */
void pc_ledger_init(pc_ledger_t *l, const void *raw, size_t len);   /* from NVS bytes; anything invalid starts at zero */
void pc_ledger_step(pc_ledger_t *l, uint32_t now_ms, bool ok, int stack_mv, int current_ma);   /* current: + = discharge (out) */
bool pc_ledger_due(const pc_ledger_t *l, uint32_t now_ms);   /* time to save: dirty and 10 min since the last save */
const pc_ledger_blob_t *pc_ledger_seal(pc_ledger_t *l, uint32_t now_ms);   /* CRC set; call before writing, then treat it as saved */
uint32_t pc_ledger_cycles_x100(const pc_ledger_t *l, uint32_t cap_mah);    /* equivalent full cycles x 100: Ah out / capacity */
#endif
