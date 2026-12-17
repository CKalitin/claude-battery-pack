/* LED frame power cap (plan phase 7). Pure C, host-tested (sim/test_led.c).
   Pixel model (Inolux IN-PI20TAT5R5G5B, pcb led/design/parts/led.md): 1 mA idle per pixel whenever the rail is on,
   plus 5 mA per colour at level 255, linear in the level ⚠️ (PWM average; datasheet not read, pixel part still open in PCB-7).
   Caps (led-link.md, interface spec): 5 W typical = 1000 mA at 5 V for steady frames, 10 W peak = 2000 mA never exceeded.
   The BMS eFuse trips at 2.39-2.78 A: the 2 A peak cap stays below it. */
#ifndef PC_LED_H
#define PC_LED_H
#include <stdint.h>
#include <stdbool.h>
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
/* Frames, written in the chain's byte order G, R, B (led.md: "order G R B"). Every renderer ends with led_limit(.., LED_CAP_TYP_MA). */
#define LED_ROWS 34                                      /* k 0 (bottom) .. 33 (top), from core/led_map.h */
/* Charge bar: rows from the bottom lit up to soc_pct (the top lit row partly, in proportion). White; amber under 15 %.
   soc_pct < 0 (unknown) gives a black frame. level = brightness of a full row, 0-255. Returns the frame's µA. */
uint32_t led_soc_frame(uint8_t *grb, int soc_pct, uint8_t level);
/* Fault frame: the code number in the clean top rows, a red "E" at the bottom (0-99, 3x5 font, each font cell a 2x2 block of the grid = 2 pixels of the checkerboard).
   Proposed format ⚠️ (ask-button.md: "red E + number"; LED code set still open). code outside 0-99 shows "E" alone.
   Orientation (pcb 2026-12-17, from tower17 axes and the revC front view): j 0 (y -77.8 mm) is the viewer's LEFT seen from the front,
   k 33 the TOP row, so glyphs are drawn unmirrored. ⚠️ Not checked on hardware: on the first board, light k 0 j 0 and see it bottom left. */
uint32_t led_fault_frame(uint8_t *grb, int code, uint8_t level);
/* What the display shows (pure, host-tested). The rail alone draws 309 mA (1.5 W) before any light, so the display sleeps:
   it wakes for LED_AWAKE_MS ⚠️ (a default, not a decision from Chris) after any button press, pack state change or new fault. */
#define LED_AWAKE_MS 30000
typedef enum { LED_OFF = 0, LED_SHOW_SOC, LED_SHOW_FAULT } led_mode_t;
typedef struct { uint32_t now_ms, woke_ms; bool shown_active; int shown_code; int fault_code; int soc_pct10; } led_in_t;   /* fault_code 0 = none; soc -1 = unknown */
led_mode_t led_pick(const led_in_t *in, int *code);
#endif
