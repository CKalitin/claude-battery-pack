/* ESP32-S3 pins, rev B/C board (../../../../pcb/bms/design/parts/esp32-pinmap.md). Shared by hal_esp.c, safe_off.c and the host test. */
#ifndef PINS_H
#define PINS_H
enum { P_IMD = 1, P_SNS_RLY = 2, P_SNS_GV14 = 4, P_NTC4 = 6, P_NTC5 = 7, P_BOARD_NTC = 8, P_AC = 9, P_ALERT = 10, P_MISO = 11, P_BUTTON = 12, P_INV_STATE = 13, P_SH_OC = 14, P_SCLK = 15, P_RST_SHUT = 16,
       P_MOSI = 17, P_CS = 18, P_INV_SET = 21, P_SH_MISO = 35, P_SH_MOSI = 36, P_SH_SCK = 37, P_SH_NSS = 38, P_LED_FLT = 39, P_GV14_EN = 41, P_LED_DATA = 43, P_PRE_PUMP = 44, P_LED_EN = 45, P_PRE_EN1 = 46, P_CHG_RLY = 47, P_INV_RESET = 48 };
#endif
