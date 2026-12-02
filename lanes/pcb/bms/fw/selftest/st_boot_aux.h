/* Pure helpers for the HAL, so the host can test them: brown-out reset counter and two-range ADC read. */
#ifndef ST_BOOT_AUX_H
#define ST_BOOT_AUX_H
#include <stdbool.h>
#include <stdint.h>
#include "selftest.h"
#define BR_MAGIC 0x42524f57u
#define BR_N 3
#define BR_WINDOW_US 60000000ull
typedef struct { uint32_t magic, sum; uint64_t t[BR_N]; } st_br_t;          /* lives in memory that survives a reset (RTC_NOINIT); may come up as garbage */
int st_br_boot(st_br_t *s, bool power_on, bool brown_out, uint64_t now_us);  /* call once per boot: brown-outs in the last 60 s, this one included */
int st_adc_two(int (*rd)(void *c, int range), void *c);                      /* range 1 first, range 2 only above 1500 mV; -1 = no reading */
/* GPIO levels -> st_in_t bits. Schematic polarity (netlist 2026-12-02): SNS_GV14/SNS_RLY are BSS138 drains (Q803/Q1003, gate from X2 / relay drain via 47 k), so a HIGH node reads LOW at the pin
   (parts/self-test.md 5: "H = node high = GPIO low"); INV_STATE is pole B of K1101 to GND, "LOW = set" (s11 sheet note); LED_FLT is the eFuse's open-drain FLT, high = no fault; GV14_EN readback is the pin itself. */
uint8_t st_inputs_from_pins(bool sns_gv14, bool sns_rly, bool led_flt, bool inv_state, bool gv14_en);
#endif
