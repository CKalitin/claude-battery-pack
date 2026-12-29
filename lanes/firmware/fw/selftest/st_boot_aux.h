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
bool st_read16(bool (*rd)(uint8_t a, uint8_t *v), uint8_t a, int *v);      /* a 16-bit BQ value over single-byte SPI reads, never half old and half new */
/* BQ SHUTDOWN is a RST_SHUT edge held 1.2 s. With TS2 low (wake press still held, button lead shorted) the BQ only gets to "soft shutdown": outputs off, no SPI. The next
   edge ENDS that (TRM 7.5), and DDSG can be high for about 1 s without a precharge. So one edge per request, and another only while the coil is on. ⚠️ bench check 28 */
#define ST_SHUT_GAP_MS 2200                                                 /* edge to edge, as before: 1.2 s hold plus one 1 s pass (the BQ checks the pin every 250 ms, so the coil may drop after the hold ends) */
typedef struct { bool sent; uint32_t t; } st_shut_t;
bool st_shut_edge(st_shut_t *s, bool want, bool bq_ok, bool coil_on, bool pressed, uint32_t now_ms);   /* every pass; true = pulse RST_SHUT now */
/* E_X2: the coil is on though nobody commands it. Every pass while it stands. REG2 off first (0x0098): it feeds U802, the low side of the coil, and unlike SHUTDOWN it leaves the BQ measuring.
   True = pulse RST_SHUT now: REG2 off didn't get through or didn't help, once per request. While the BQ stays silent with the coil on, again every ST_SHUT_GAP_MS; a BQ that answers gets
   REG2 off again instead (a pulse in soft shutdown would wake it, and the coil with it). Sends nothing with the coil off */
#define ST_REG2_DROP_MS 40                                                  /* REG2 off to coil released: about 14 ms calculated, and a delay may be one tick (10 ms) short */
bool st_x2_step(st_shut_t *s, const st_hal_t *h, bool bq_ok, uint32_t now_ms);
int st_ms_since(int64_t now_us, int64_t t0_us);                              /* whole ms, held at INT_MAX: as a plain int cast it turned negative after 24.86 days and switched off every settled check of st_monitor */
/* GPIO levels -> st_in_t bits. Schematic polarity (netlist 2026-12-02): SNS_GV14/SNS_RLY are BSS138 drains (Q803/Q1003, gate from X2 / relay drain via 47 k), so a HIGH node reads LOW at the pin
   (parts/self-test.md 5: "H = node high = GPIO low"); INV_STATE is pole B of K1101 to GND, "LOW = set" (s11 sheet note); LED_FLT is the eFuse's open-drain FLT, high = no fault; GV14_EN readback is the pin itself. */
uint8_t st_inputs_from_pins(bool sns_gv14, bool sns_rly, bool led_flt, bool inv_state, bool gv14_en);
/* BQ Safety Status A/B/C (0x03/0x05/0x07, TRM SLUUBY2B 12.2) -> what the firmware does (runtime-safety.md B1, spec review MAJOR 1, 2026-12-03).
   DSG side = the bits of the DSG FET Protections defaults 0xE4/0xE6/0xE2 (A: CUV OCD1 OCD2 SCD; B: UTD UTINT OTD OTINT OTF; C: HWDF OCDL SCDL OCD3): open + latch E_BQ.
   CHG side only (A: COV OCC; B: UTC OTC; C: COVL): a normal charge stop, relay off, no latch. Any other set bit (reserved, PTO): treated as DSG (fail open). */
typedef enum { ST_BQ_NONE = 0, ST_BQ_CHG_STOP, ST_BQ_DSG_FAULT } st_bq_class_t;
st_bq_class_t st_bq_class(uint8_t ssa, uint8_t ssb, uint8_t ssc);
#endif
