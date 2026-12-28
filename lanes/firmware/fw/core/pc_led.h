/* LED frame power cap (plan phase 7). Pure C, host-tested (sim/test_led.c).
   Pixel: OPSCO SK6805-EC20 (front board REV C, 617 of them). Model: 1 mA idle per pixel whenever the rail is on, plus 5 mA per colour at
   level 255, linear in the level ⚠️ (PWM average, not measured). Idle is 1 mA typ in the datasheet of 2021 (A2 §10) and 0.5 mA typ in the one
   of 2025 (EC20-001 A1 §9, NextPCB's copy); neither gives a maximum. The higher one is used, so the real frame should be under the estimate.
   Caps (led-link.md, interface spec §5): 5 W typical = 1000 mA at 5 V for steady frames, 10 W peak = 2000 mA never exceeded.
   Idle takes 617 mA of the 1000: 383 mA of light is left, 4 % of full white. The BMS eFuse trips at 2.39-2.78 A: the 2 A peak cap stays below it. */
#ifndef PC_LED_H
#define PC_LED_H
#include <stdint.h>
#include <stdbool.h>
#define LED_N           617       /* 21 in the top row + 596 in the matrix, core/led_map.h (LED_SLOT = the top row) */
#define LED_IDLE_UA     1000
#define LED_FULL_UA     5000      /* one colour channel at 255 */
#define LED_CAP_TYP_MA  1000      /* 5 W at 5 V, idle included */
#define LED_CAP_PEAK_MA 2000      /* 10 W */
/* Frame current in µA for n pixels of 3 bytes each (any byte order: the model is per channel). */
uint32_t led_frame_ua(const uint8_t *rgb, int n);
/* Scale every channel by one factor so the frame draws at most cap_ma (idle included). Returns the frame's µA after scaling.
   A cap below the idle draw scales to black. Never brightens; never changes a frame already under the cap. */
uint32_t led_limit(uint8_t *rgb, int n, uint32_t cap_ma);
/* Frames, written in the chain's byte order G, R, B (datasheet §15: G R B, high bit first). Every renderer keeps the whole frame under LED_CAP_TYP_MA:
   the top row keeps its level, the matrix is scaled into what it leaves. */
#define LED_ROWS 33                                      /* matrix rows k 0 (bottom) .. 32 (top); row 33 is the top row (LED_SLOT) */
#define LED_SLOT_LEVEL 60                                /* top row brightness, 74 mA when full ⚠️ until the diffuser is seen */
/* Charge: the top row is a bar, filling from the viewer's left, its last LED partly lit, in proportion. The matrix shows the percentage as digits
   (3x5 font, strokes 2 LEDs wide, rows k 1-7, below the panel's lettering; FW-7, decided by ops 2026-12-24). White; amber under 15 %.
   soc_pct < 0 (unknown) gives a black frame, over 100 shows 100. level = brightness of the digits, 0-255, before the cap: at 60 only "100" is dimmed (to 54). Returns the frame's µA. */
uint32_t led_soc_frame(uint8_t *grb, int soc_pct, uint8_t level);
/* Fault: on the matrix the code number above a red "E" (0-99, 3x5 font, strokes 2 LEDs wide); the top row still shows the charge (dark if soc_pct < 0).
   Proposed format ⚠️ (ask-button.md: "red E + number"; LED code set still open). A code outside 0-99 shows "E" alone.
   Orientation (pcb 2026-12-17, from tower17 axes and the revC front view): j 0 (y -77.8 mm) is the viewer's LEFT seen from the front,
   k 33 the TOP row, so glyphs are drawn unmirrored. ⚠️ Not checked on hardware: on the first board, light k 0 j 1 and see it bottom left. */
uint32_t led_fault_frame(uint8_t *grb, int code, int soc_pct, uint8_t level);
/* What the display shows (pure, host-tested). The rail alone draws about 617 mA (3.1 W) before any light, so the display sleeps:
   it wakes for LED_AWAKE_MS ⚠️ (a default, not a decision from Chris) after any button press, pack state change or new fault. */
#define LED_AWAKE_MS 30000
typedef enum { LED_OFF = 0, LED_SHOW_SOC, LED_SHOW_FAULT } led_mode_t;
typedef struct { uint32_t now_ms, woke_ms; bool shown_active; int shown_code; int fault_code; int soc_pct10; } led_in_t;   /* fault_code 0 = none; soc -1 = unknown */
led_mode_t led_pick(const led_in_t *in, int *code);
#endif
