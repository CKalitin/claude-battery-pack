/* Energy record in NVS (namespace "ledger", key "blob"): core/pc_ledger.h. Never erases NVS (the fault log lives there). Not run on hardware. */
#include "pc_ledger.h"
#include <stdio.h>
#include "nvs.h"
#include "nvs_flash.h"
void ledger_nvs_load(pc_ledger_t *l) {
    nvs_handle_t h; pc_ledger_blob_t raw; size_t n = sizeof raw; bool got = false;
    if (nvs_flash_init() == ESP_OK && nvs_open("ledger", NVS_READONLY, &h) == ESP_OK) { got = nvs_get_blob(h, "blob", &raw, &n) == ESP_OK; nvs_close(h); }
    pc_ledger_init(l, got ? &raw : NULL, got ? n : 0);
}
bool ledger_nvs_save(pc_ledger_t *l, uint32_t now_ms) {                 /* main task, outputs off only (a flash write stalls both cores) */
    nvs_handle_t h; if (nvs_open("ledger", NVS_READWRITE, &h) != ESP_OK) return false;
    const pc_ledger_blob_t *b = pc_ledger_seal(l, now_ms);
    const bool ok = nvs_set_blob(h, "blob", b, sizeof *b) == ESP_OK && nvs_commit(h) == ESP_OK; nvs_close(h);
    if (!ok) l->dirty = true;                                             /* try again at the next chance */
    return ok;
}
