/* Boot: run the self-test once, print the report, never close anything here. */
#include "selftest.h"
#include <stdio.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
st_hal_t hal_esp(void);
void app_main(void) {
    static st_report_t r; static char buf[2048]; st_hal_t h = hal_esp(); st_boot(&h, &r); st_json(&r, buf, sizeof buf); printf("%s\nclose allowed: %d\n", buf, st_close_allowed(&h, &r));
    while (1) vTaskDelay(pdMS_TO_TICKS(1000));              /* TODO: st_monitor at 1 Hz, Wi-Fi, NVS log */
}
