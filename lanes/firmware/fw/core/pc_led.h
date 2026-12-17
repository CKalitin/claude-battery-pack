/* LED frame power cap (plan phase 7). Pure C, host-tested (sim/test_led.c).
   Pixel model (Inolux IN-PI20TAT5R5G5B, pcb led/design/parts/led.md): 1 mA idle per pixel whenever the rail is on,
   plus 5 mA per colour at level 255, linear in the level ⚠️ (PWM average; datasheet not read, pixel part still open in PCB-7).
   Caps (led-link.md, interface spec): 5 W typical = 1000 mA at 5 V for steady frames, 10 W peak = 2000 mA never exceeded.
   The BMS eFuse trips at 2.39-2.78 A: the 2 A peak cap stays below it. */
#ifndef PC_LED_H
#define PC_LED_H
#include <stdint.h>
#define LED_N           309
#define LED_IDLE_UA     1000
#define LED_FULL_UA     5000      /* one colour channel at 255 */
#define LED_CAP_TYP_MA  1000      /* 5 W at 5 V, idle included */
#define LED_CAP_PEAK_MA 2000      /* 10 W */
/* Frame current in µA for n pixels of 3 bytes each (any byte order: the model is per channel). */
uint32_t led_frame_ua(const uint8_t *rgb, int n);
/* Scale every channel by one factor so the frame draws at most cap_ma (idle included). Returns the frame's µA after scaling.
   A cap below the idle draw scales to black. Never brightens; never changes a frame already under the cap. */
uint32_t led_limit(uint8_t *rgb, int n, uint32_t cap_ma);
#endif
