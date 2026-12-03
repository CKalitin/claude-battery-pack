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
/* BQ Safety Status A/B/C (0x03/0x05/0x07, TRM SLUUBY2B 12.2) -> what the firmware does (runtime-safety.md B1, spec review MAJOR 1, 2026-12-03).
   DSG side = the bits of the DSG FET Protections defaults 0xE4/0xE6/0xE2 (A: CUV OCD1 OCD2 SCD; B: UTD UTINT OTD OTINT OTF; C: HWDF OCDL SCDL OCD3): open + latch E_BQ.
   CHG side only (A: COV OCC; B: UTC OTC; C: COVL): a normal charge stop, relay off, no latch. Any other set bit (reserved, PTO): treated as DSG (fail open). */
typedef enum { ST_BQ_NONE = 0, ST_BQ_CHG_STOP, ST_BQ_DSG_FAULT } st_bq_class_t;
st_bq_class_t st_bq_class(uint8_t ssa, uint8_t ssb, uint8_t ssc);
#endif
