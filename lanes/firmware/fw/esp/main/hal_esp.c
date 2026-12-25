/* ESP-IDF 5 side of the self-test (rev B pins: ../../../../pcb/bms/design/parts/esp32-pinmap.md). NOT RUN ON HARDWARE. "TBD" needs the bench.
   BQ7695204 SPI: 24-bit frames (R/W + 7-bit address, data, CRC-8 poly 0x07 init 0), answer in the NEXT frame (TRM SLUUBY2B 8.3). */
#include "esp_task_wdt.h"
#include "selftest.h"
#include <string.h>
#include <limits.h>
#include "driver/gpio.h"
#include "driver/rmt_tx.h"
#include "driver/spi_master.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_adc/adc_cali.h"
#include "esp_adc/adc_cali_scheme.h"
#include "esp_attr.h"
#include "esp_rtc_time.h"
#include "esp_system.h"
#include "esp_rom_sys.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "nvs_flash.h"
#if CONFIG_BMS_HWD
#include "otp_table_hwd.h"
#else
#include "otp_table.h"
#endif
#include "pc_led.h"
#include "pins.h"
#include "shunt_proto.h"
#include "st_boot_aux.h"

#define RMT_HZ 10000000u                                    /* 0.1 us per tick */
#define PUMP_HZ 10000u                                      /* precharge-fets.md: 10 kHz 50 %, bursts <= 50 ms, re-armed only inside the supervised window */
#define GPO_CFG 0x29u                                       /* TRM table 6-5: GPO, REG1 drive, push-pull (self-test.md) */
#define ALT_CFG 0xAAu
#define DM_DCHG 0x9301u
#define DM_DDSG 0x9302u
static spi_device_handle_t s_bq; static rmt_channel_handle_t s_pump; static rmt_encoder_handle_t s_copy; static adc_oneshot_unit_handle_t s_adc; static portMUX_TYPE s_mux = portMUX_INITIALIZER_UNLOCKED; static bool s_ok;

static uint8_t crc8(const uint8_t *p, size_t n) { uint8_t c = 0; while (n--) { c ^= *p++; for (int i = 0; i < 8; i++) c = (uint8_t)((c & 0x80) ? (c << 1) ^ 7 : c << 1); } return c; }
static uint32_t s_total, s_bad;                              /* BQ transactions and failures since the last read */
static int64_t s_heard, s_quiet;                               /* last good frame from the BQ, longest time without one (us) */
uint32_t hal_bq_quiet_ms(bool clear) { const uint32_t v = (uint32_t)(s_quiet / 1000); if (clear) s_quiet = 0; return v; }
void hal_spi_counts(uint32_t *t, uint32_t *b) { *t = s_total; *b = s_bad; s_total = s_bad = 0; }
bool hal_bq_alert(void) { return !gpio_get_level(P_ALERT); }                                        /* open drain, active low */
/* ALERT as an interrupt (2026-12-03, firmware; runtime-safety.md B1; replaces the 1 Hz poll as the fast path). The ISR only OPENS: CHG_RLY_EN and
   PRE_EN1 low (no SPI, no logging). The main loop then reads why (Alarm Status 0x62, Safety Status A/B/C 0x03/0x05/0x07), logs it, latches E_BQ and clears
   the BQ latch by writing the bits back (TRM SLUUBY2B 12.2.17: "Write a bit high to clear the latch"). Default Alarm Mask 0xF800 (TRM 13.3.4.1) = SSBC, SSA,
   PF, MSK_SFALERT, MSK_PFALERT; firmware sets Alarm Enable 0xC000 (SSBC | SSA) instead: see hal_bq_alarm_mask. While RMT owns GV14_EN during a 50 us self-test pulse gpio_set_level does nothing there; the pulse ends by itself. Not run on hardware. */
static volatile uint32_t s_alert_isr;
/* Not IRAM_ATTR: gpio_set_level lives in flash and the ISR service is installed without ESP_INTR_FLAG_IRAM, so this ISR waits out flash writes (NVS) (spec review).
   It drops only CHG_RLY_EN and PRE_EN1: whether a BQ event is a discharge fault or a normal charge stop is decided in the loop (spec review MAJOR 1); DDSG opens the
   GV14 in hardware for every DSG-side fault anyway. */
static void alert_isr(void *a) { (void)a; gpio_set_level(P_CHG_RLY, 0); gpio_set_level(P_PRE_EN1, 0); s_alert_isr++; }
uint32_t hal_bq_alert_count(void) { return s_alert_isr; }
static bool xfer(uint8_t rw_addr, uint8_t data, uint8_t rx[3]) {
    uint8_t tx[3] = {rw_addr, data, 0}; tx[2] = crc8(tx, 2); spi_transaction_t t = {.length = 24, .tx_buffer = tx, .rx_buffer = rx}; return spi_device_polling_transmit(s_bq, &t) == ESP_OK;
}
/* one command, read back in the next frame; a frame whose CRC is wrong, or 0xFFFF.., is retried (TRM: HFO not ready, or no data yet) */
static bool bq_rw(bool wr, uint8_t addr, uint8_t d, uint8_t *out) {
    uint8_t rx[3]; s_total++;
    for (int k = 0; k < 5; k++) {
        if (!xfer((wr ? 0x80 : 0) | addr, d, rx)) return false;
        esp_rom_delay_us(60);                               /* TBD: TRM command times 50-500 us */
        if (!xfer((wr ? 0x80 : 0) | addr, d, rx)) return false;
        if (rx[0] == ((wr ? 0x80 : 0) | addr) && crc8(rx, 2) == rx[2]) { const int64_t t = esp_timer_get_time(); if (s_heard && t - s_heard > s_quiet) s_quiet = t - s_heard; s_heard = t; if (out) *out = rx[1]; return true; }
        esp_rom_delay_us(200);
    }
    s_bad++; return false;
}
static bool bq_rd(uint8_t a, uint8_t *v) { return bq_rw(false, a, 0xFF, v); }
static bool bq_wr(uint8_t a, uint8_t v) { return bq_rw(true, a, v, NULL); }
static bool bq_sub(uint16_t s) { return bq_wr(0x3E, (uint8_t)s) && bq_wr(0x3F, (uint8_t)(s >> 8)); }
bool hal_bq_alarm_read(uint16_t *alarm, uint8_t ss[3]) {    /* Alarm Status 0x62/0x63; Safety Status A 0x03, B 0x05, C 0x07 (TRM 12.1) */
    uint8_t lo = 0, hi = 0; if (!bq_rd(0x62, &lo) || !bq_rd(0x63, &hi)) return false; *alarm = (uint16_t)(lo | hi << 8);
    return bq_rd(0x03, &ss[0]) && bq_rd(0x05, &ss[1]) && bq_rd(0x07, &ss[2]);
}
bool hal_bq_alarm_clear(uint16_t bits) { return bq_wr(0x62, (uint8_t)bits) && bq_wr(0x63, (uint8_t)(bits >> 8)); }   /* only after the fault is logged */
static uint8_t dm_len(uint16_t a) { for (size_t i = 0; i < sizeof OTP / sizeof *OTP; i++) if (OTP[i].a == a) return OTP[i].n; return a == 0x92B2 ? 2 : 1; }   /* 0x92B2: HWD Delay, only in the HWD table but read by both builds */
void hal_wdt_feed(void);
/* wait until the BQ has answered subcommand or data-memory address a: 0x3E/0x3F read 0xFF until then (TRM 3.1). Most take 400 to 660 us (table 9-2, "approximate"), so up to 5 polls 1 ms apart.
   A busy wait on purpose: one tick is 0 to 10 ms, too short on some starts (E_OTP on a healthy board), and two would stretch the 10 ms loop to 30 */
static bool bq_answer(uint16_t a) {
    for (int k = 0; k < 5; k++) { uint8_t e, f; esp_rom_delay_us(1000); if (!bq_rd(0x3E, &e) || !bq_rd(0x3F, &f)) return false; if ((uint16_t)(e | f << 8) == a) return true; }
    return false;
}
static bool bq_dm_read(uint16_t a, uint16_t *v) {
    hal_wdt_feed();                                                        /* 42 of these in the boot OTP check (WDT review M3) */                                                    /* little endian, 1 or 2 bytes */
    if (!bq_sub(a)) return false;
    uint8_t x, y = 0; if (!bq_answer(a) || !bq_rd(0x40, &x)) return false;   /* address must read back, else data is stale */
    if (dm_len(a) == 2 && !bq_rd(0x41, &y)) return false;
    *v = (uint16_t)(x | y << 8); return true;
}
static bool bq_dm_write(uint16_t a, uint8_t v) {            /* only inside CONFIG_UPDATE */
    if (!bq_sub(a) || !bq_wr(0x40, v)) return false;
    uint8_t ck = (uint8_t)~(uint8_t)((a & 0xFF) + (a >> 8) + v); return bq_wr(0x60, ck) && bq_wr(0x61, 5);      /* checksum then length 4 + 1 */
}
/* Alarm Enable (0x66, R/W, TRM 12.1 / 13.3.4.1): 0xC000 = SSBC | SSA only, i.e. faults AFTER their delays. The default 0xF800 also has MSK_SFALERT (safety
   ALERTS fire on the first threshold crossing, before the delay), which would make the ALERT ISR open on a short sag and defeat the 2 s CUV delay (pcb review M2,
   2026-12-03). The default reloads at every BQ reset and CONFIG_UPDATE exit, so this is written after each exit and once per main loop. ⚠️ bench */
#define ALARM_ENABLE 0xC000u
bool hal_bq_alarm_mask(void) { return bq_wr(0x66, (uint8_t)ALARM_ENABLE) && bq_wr(0x67, (uint8_t)(ALARM_ENABLE >> 8)); }
/* 2 ticks = 10 to 20 ms (TRM: 2 ms in, 1 ms out). Until 2026-12-24 the way out was pdMS_TO_TICKS(5), which is 0 ticks at 100 Hz: no wait at all */
static bool bq_cfg(bool enter) { if (!bq_sub(enter ? 0x0090 : 0x0092)) return false; vTaskDelay(2); return enter || hal_bq_alarm_mask(); }

static bool pins_are(uint8_t dchg, uint8_t ddsg) { uint16_t a = 0, b = 0; return bq_dm_read(DM_DCHG, &a) && bq_dm_read(DM_DDSG, &b) && a == dchg && b == ddsg; }
static bool pins_cfg(uint8_t dchg, uint8_t ddsg) { bool ok = bq_cfg(true) && bq_dm_write(DM_DCHG, dchg) && bq_dm_write(DM_DDSG, ddsg); ok = bq_cfg(false) && ok; return ok && pins_are(dchg, ddsg); }
/* CFGUPDATE stops the BQ's protections, so this runs only with the contactor open (the caller's duty: st_boot) */
static bool drive_lower(uint8_t outs, bool on) {           /* false = a command failed (sim review M2: an ignored failure let I1r pass without testing anything). ⚠️ 0x2808/0x2818/0x2807/0x2817: no TRM page cited yet */
    bool ok = true;
    if (outs & OUT_DDSG_HI) ok = bq_sub(on ? 0x2818 : 0x2808) && ok;
    if (outs & OUT_DCHG_HI) ok = bq_sub(on ? 0x2817 : 0x2807) && ok;
    return ok;
}
static void h_led(void *c, bool en, bool frames);
/* Precharge pump symbols: static, the driver may read them after the caller has returned */
static const DRAM_ATTR rmt_symbol_word_t s_sym_run = {.level0 = 1, .duration0 = RMT_HZ / PUMP_HZ / 2, .level1 = 0, .duration1 = RMT_HZ / PUMP_HZ / 2}, s_sym_high = {.level0 = 1, .duration0 = 10, .level1 = 1, .duration1 = 10};
static rmt_channel_handle_t chan(int gpio) {
    rmt_tx_channel_config_t c = {.gpio_num = gpio, .clk_src = RMT_CLK_SRC_DEFAULT, .resolution_hz = RMT_HZ, .mem_block_symbols = 48, .trans_queue_depth = 16}; rmt_channel_handle_t h = NULL; ESP_ERROR_CHECK(rmt_new_tx_channel(&c, &h)); ESP_ERROR_CHECK(rmt_enable(h)); return h;
}
static uint8_t inputs_raw(void) {
    /* polarity in st_inputs_from_pins (host tested): SNS pins are inverted by Q803/Q1003, INV_STATE low = set. Before 2026-12-02 the raw levels were used: a healthy board failed G0 and a closed coil read as open */
    return st_inputs_from_pins(gpio_get_level(P_SNS_GV14), gpio_get_level(P_SNS_RLY), gpio_get_level(P_LED_FLT), gpio_get_level(P_INV_STATE), gpio_get_level(P_GV14_EN));
}
/* A 50 us pulse ended by hardware. The RMT channel is made for the pulse and deleted after it: while an RMT channel owns a pin, gpio_set_level does nothing. */
/* 2026-12-03 (sim review m4): gpio_reset_pin turned the internal pull-up ON before the low was driven: about 45 k against the board's 100 k pull-down, about 2.3 V,
   possibly above the LV1T34 threshold for a moment (stretching a coil pulse). Now: output latch low first, then gpio_config with both pulls off. ⚠️ bench: scope GV14_EN after a pulse */
static void pin_low(int p) {
    gpio_set_level(p, 0);
    const gpio_config_t c = {.pin_bit_mask = 1ULL << p, .mode = GPIO_MODE_INPUT_OUTPUT, .pull_up_en = GPIO_PULLUP_DISABLE, .pull_down_en = GPIO_PULLDOWN_DISABLE, .intr_type = GPIO_INTR_DISABLE};
    gpio_config(&c); gpio_set_level(p, 0);                  /* INPUT_OUTPUT: readback */
}
static int h_pulse(void *c, uint8_t outs, int us, int read_at_us) {
    /* 2026-12-03 (firmware, found building the pack simulator): EVERY pulse that drives a coil FET puts DDSG/DCHG in GPO mode and holds the lower FET low
       unless commanded. Before, G1/C1 (ESP FET only) ran with DDSG/DCHG still in protection mode (0xAA), which is HIGH on a healthy BQ: Q802/Qr2 conducted,
       X2 went low and a healthy board failed G1/C1 (and the coil saw a 50 us pulse). Fail-safe, but the self-test could never pass. Not run on hardware. */
    uint8_t r = 0; bool lower = outs & (OUT_GV14_EN | OUT_CHG_RLY_EN | OUT_DDSG_HI | OUT_DCHG_HI), valid = false;
    if (lower) { if (!(pins_are(GPO_CFG, GPO_CFG) || pins_cfg(GPO_CFG, GPO_CFG)) || !drive_lower(OUT_DDSG_HI | OUT_DCHG_HI, false) || !drive_lower(outs, true)) { drive_lower(OUT_DDSG_HI | OUT_DCHG_HI, false); pins_cfg(ALT_CFG, ALT_CFG); return -1; } esp_rom_delay_us(2000); }   /* the pins follow about 500 us after the command (TRM table 9-2). No CONFIG_UPDATE when the pins are GPOs already: leaving it may switch REG2 on again (I1r) */
    const rmt_symbol_word_t s = {.level0 = 1, .duration0 = (uint32_t)us * 10, .level1 = 0, .duration1 = 10}; const rmt_transmit_config_t t = {.loop_count = 0}; rmt_encoder_handle_t enc = NULL; rmt_copy_encoder_config_t ec = {}; ESP_ERROR_CHECK(rmt_new_copy_encoder(&ec, &enc));
    rmt_channel_handle_t g = NULL, y = NULL; if (outs & OUT_GV14_EN) g = chan(P_GV14_EN); if (outs & OUT_CHG_RLY_EN) y = chan(P_CHG_RLY);
    if (!g && !y) { esp_rom_delay_us((uint32_t)read_at_us); r = inputs_raw(); valid = true; }
    for (int k = 0; k < 3 && !valid; k++) {
        const int64_t t0 = esp_timer_get_time();
        if (g) ESP_ERROR_CHECK(rmt_transmit(g, enc, &s, sizeof s, &t));
        if (y) ESP_ERROR_CHECK(rmt_transmit(y, enc, &s, sizeof s, &t));
        portENTER_CRITICAL(&s_mux);                         /* only the wait and the read: no driver call in here */
        while (esp_timer_get_time() - t0 < read_at_us) { }
        r = inputs_raw(); const int64_t dt = esp_timer_get_time() - t0;
        portEXIT_CRITICAL(&s_mux);
        valid = dt <= read_at_us + 5;                       /* a late sample would miss the pulse: retry (TBD: RMT start latency on the bench) */
        if (g) rmt_tx_wait_all_done(g, 10);
        if (y) rmt_tx_wait_all_done(y, 10);
        if (!valid) vTaskDelay(pdMS_TO_TICKS(2) ? pdMS_TO_TICKS(2) : 1);
    }
    if (g) { rmt_disable(g); rmt_del_channel(g); pin_low(P_GV14_EN); }
    if (y) { rmt_disable(y); rmt_del_channel(y); pin_low(P_CHG_RLY); }
    rmt_del_encoder(enc); if (lower) drive_lower(OUT_DDSG_HI | OUT_DCHG_HI, false);
    return valid ? r : -1;                                  /* -1 = no usable sample: st_boot counts it as a failure on every step, including the ones that expect a low */
}
static bool h_cfg_mode(void *c) { (void)c; uint8_t v; return bq_rd(0x12, &v) && (v & 1); }   /* Battery Status bit 0 CFGUPDATE (TRM table 12-17). A failed read counts as a bad transaction like any other */
static bool h_restore(void *c) { (void)c; return pins_cfg(ALT_CFG, ALT_CFG); }
static bool h_otp(void *c, uint16_t a, uint16_t *v) { (void)c; return bq_dm_read(a, v); }
static uint16_t h_otp_expect(void *c, size_t i, uint16_t *a) {                                      /* every row of bq76952.md 7.3 (gen_otp.py) */
    (void)c; if (i >= sizeof OTP / sizeof *OTP) { *a = 0; return 0; } *a = OTP[i].a; return OTP[i].v;
}
/* ADC1, curve-fitting calibration per attenuation (made once). NTC inputs reach 1.93 V (ntc.md): 6 dB (about 0-1600 mV, +-10 mV) first, 12 dB (0-2900, +-50 mV) only above 1500 mV. IMD stays at 0 dB (esp32-pinmap.md). -1 = no reading, never a plausible value */
static adc_cali_handle_t s_cal[3]; enum { CAL_0, CAL_6, CAL_12 };
static const adc_atten_t ATT[3] = {ADC_ATTEN_DB_0, ADC_ATTEN_DB_6, ADC_ATTEN_DB_12};
static int adc_at(int ch, int k) {
    adc_oneshot_chan_cfg_t ac = {.atten = ATT[k], .bitwidth = ADC_BITWIDTH_12}; int raw = 0, mv = 0;
    if (adc_oneshot_config_channel(s_adc, (adc_channel_t)ch, &ac) != ESP_OK || !s_cal[k] || adc_oneshot_read(s_adc, (adc_channel_t)ch, &raw) != ESP_OK) return -1;
    return adc_cali_raw_to_voltage(s_cal[k], raw, &mv) == ESP_OK ? mv : -1;
}
static int adc_rd(void *c, int k) { return adc_at((int)(intptr_t)c, k); }
static int adc_mv(int ch) { return st_adc_two(adc_rd, (void *)(intptr_t)ch); }
static void cal_init(void) { for (int k = 0; k < 3; k++) { adc_cali_curve_fitting_config_t c = {.unit_id = ADC_UNIT_1, .atten = ATT[k], .bitwidth = ADC_BITWIDTH_12}; if (adc_cali_create_scheme_curve_fitting(&c, &s_cal[k]) != ESP_OK) s_cal[k] = NULL; } }
/* brown-out resets in the last 60 s (st_boot_aux.c): RTC memory, RTC clock. Unproven: that both survive a brown-out reset on the S3 */
static RTC_NOINIT_ATTR st_br_t s_br;
static int s_brown;
static void brown_init(void) {                                             /* brown-outs AND watchdog or panic resets count: 3 in 60 s fail B0, so a reset loop stops pulsing the coils (WDT review M2) */
    const esp_reset_reason_t why = esp_reset_reason();
    const bool bad = why == ESP_RST_BROWNOUT || why == ESP_RST_TASK_WDT || why == ESP_RST_INT_WDT || why == ESP_RST_WDT || why == ESP_RST_PANIC;
    if (why != ESP_RST_POWERON && why != ESP_RST_SW) printf("boot: reset reason %d (%s)\n", (int)why, why == ESP_RST_TASK_WDT ? "task watchdog" : why == ESP_RST_INT_WDT ? "interrupt watchdog" : why == ESP_RST_PANIC ? "panic" : why == ESP_RST_BROWNOUT ? "brown-out" : "other");
    s_brown = st_br_boot(&s_br, why == ESP_RST_POWERON, bad, esp_rtc_get_time_us());
}
static bool bq_i16(uint8_t a, int *v) { return st_read16(bq_rd, a, v); }
static int ntc_mv_of_bq(int dk) { return dk - 2231; }       /* BQ temperatures are 0.1 K: 25 C (2981) -> 750, -40 C -> 100. The B2 window alone is not enough: a shorted NTC reads ~99 °C (1495) inside it, so B2 also fails any channel pc_temp can't convert */
static bool s_high_bad;                                     /* the static level was refused: no valid sample until the pump is stopped, so P4 can't pass on a pin that was never high */
static int s_load_off;                                      /* this board's PACK reading error, mV (st_cal.h load_off); 0 = not measured */
void hal_load_offset(int mv) { s_load_off = mv; }
static bool h_sample(void *c, st_sample_t *s) {             /* cells 1, 2, 3, 16 (Vcell Mode 0x8007): the BQ's cell inputs 1-3 and 16 */
    (void)c; memset(s, 0, sizeof *s); if (s_high_bad) return false; static const uint8_t CELL[4] = {0x14, 0x16, 0x18, 0x32}, TS[3] = {0x70, 0x74, 0x6C}; int v;
    for (int i = 0; i < 4; i++) { if (!bq_i16(CELL[i], &v)) return false; s->cell_mv[i] = v; }
    if (!bq_i16(0x34, &v)) return false;
    s->pack_mv = v * 10;                                    /* userV = 10 mV by default (DA Configuration: TO CHECK against OTP) */
    if (!bq_i16(0x36, &v)) return false;
    s->load_mv = v * 10 - s_load_off;                       /* PACK pin = LOAD+ through 10 k, refreshed every 189 ms, +-0.5 V without the calibration */
    for (int i = 0; i < 3; i++) { if (!bq_i16(TS[i], &v)) return false; s->ntc_mv[i] = ntc_mv_of_bq(v); }
    for (int i = 0; i < 2; i++) s->ntc_mv[3 + i] = adc_mv(5 + i);                                   /* FLEX_NTC4/5 on ADC1_CH5/6 */
    s->ntc_mv[5] = adc_mv(7); s->imd_ppm_from_r0 = INT_MAX; s->rail_3v3_ok = true; s->reset_brownouts = s_brown; return true;   /* IMD needs the stored r0 (bench); no 3V3 ADC exists on rev B */
}
/* At most one burst exists at a time. A second one in the driver's queue would start by itself at rmt_enable, that is right after a stop, and would outlive a hung CPU:
   so a re-arm ends the running burst and starts a new one (a gap of some microseconds in 10 kHz).
   Called by the main task, and in the bring-up build also by wd_fire (esp_timer task, same CPU, higher priority) at any point of the calls below. Harmless (rmt_tx.c, IDF 5.5):
   PRE_EN1 is low before wd_fire gets here, so Q901 is off whatever the pump does. The driver's state is atomic: a call that finds it changed returns an error and does nothing.
   The worst left over is the one burst the main task was starting; the hardware counts its loops and ends it within 45 ms. Nothing stays queued. */
static void pump_stop(void) { rmt_disable(s_pump); rmt_enable(s_pump); s_high_bad = false; }
static bool pump_burst(int loops) { const rmt_transmit_config_t t = {.loop_count = loops, .flags = {.queue_nonblocking = 1}}; pump_stop(); return rmt_transmit(s_pump, s_copy, &s_sym_run, sizeof s_sym_run, &t) == ESP_OK; }
static void pump_high(void) { const rmt_transmit_config_t t = {.loop_count = 0, .flags = {.eot_level = 1, .queue_nonblocking = 1}}; pump_stop(); s_high_bad = rmt_transmit(s_pump, s_copy, &s_sym_high, sizeof s_sym_high, &t) != ESP_OK; if (s_high_bad) printf("pump: static level refused\n"); }   /* stays high after the burst, no edges to couple */
static void h_set(void *c, uint8_t outs, bool on) {
    (void)c; if (outs & OUT_GV14_EN) gpio_set_level(P_GV14_EN, on); if (outs & OUT_CHG_RLY_EN) gpio_set_level(P_CHG_RLY, on); if (outs & OUT_Q901) gpio_set_level(P_PRE_EN1, on);
    if (!on && (outs & (OUT_PUMP_RUN | OUT_PUMP_STATIC))) { pump_stop(); gpio_set_level(P_PRE_PUMP, 0); }
    if (on && (outs & OUT_PUMP_RUN)) {                      /* one 45 ms burst; the caller re-arms every 20 ms; with a hung CPU the pump stops within 45 ms */
        pump_burst(450);
    }
    if (on && (outs & OUT_PUMP_STATIC)) pump_high();
    (void)s_ok;
}
static uint8_t h_inputs(void *c) {                         /* every loop: the four inputs without an external pull-up get the chip's own again (R2) */
    (void)c; static const uint8_t PU[] = {P_SNS_GV14, P_SNS_RLY, P_ALERT, P_INV_STATE}; for (size_t i = 0; i < sizeof PU; i++) gpio_pullup_en(PU[i]);
    return inputs_raw();
}
static TaskHandle_t s_wdt_task;                                           /* the safety task once subscribed to the task watchdog (runtime-safety R4) */
void hal_wdt_start(void) { s_wdt_task = xTaskGetCurrentTaskHandle(); esp_task_wdt_add(NULL); }
void hal_wdt_pause(bool p) { if (!s_wdt_task) return; if (p) esp_task_wdt_delete(NULL); else { esp_task_wdt_add(NULL); esp_task_wdt_reset(); } }   /* only around Wi-Fi start, with every output off */
void hal_wdt_feed(void) { if (s_wdt_task && xTaskGetCurrentTaskHandle() == s_wdt_task) esp_task_wdt_reset(); }
void hal_wdt_rest(void) { uint8_t v; hal_wdt_feed(); bq_rd(0x62, &v); vTaskDelay(2); }                 /* between two flash erases (up to 500 ms each): the idle task is watched too and runs only while this one waits. 2 ticks, 1 can be 0 ms. Outputs off only. The read is for the BQ: its host watchdog (bq76952.md 7.4) opens after 2 s without a word, and a switch-off makes several writes in a row */
static void h_delay(void *c, int ms) {                                     /* self-test waits: fed in 100 ms pieces, so a long wait is not a hang but a stuck one still is */
    (void)c; while (ms > 0) { const int k = ms > 100 ? 100 : ms; hal_wdt_feed(); vTaskDelay(pdMS_TO_TICKS(k) ? pdMS_TO_TICKS(k) : 1); ms -= k; } hal_wdt_feed();
}
static bool h_reg2(void *c, bool on) { (void)c; const uint8_t v = on ? 0xFD : 0xED; return bq_sub(0x0098) && bq_wr(0x40, v) && bq_wr(0x60, (uint8_t)~(uint8_t)(0x98 + v)) && bq_wr(0x61, 5); }   /* off = REG2_EN (bit 4) alone: the voltage bits 7-5 must not change while REG2 is on (TRM table 13-2). Was 0x0D until 2026-12-24 */
static bool h_button(void *c) { (void)c; return !gpio_get_level(P_BUTTON); }
/* Host balancing (spec/balancing.md; pcb fact check 2026-12-17, TRM SLUUBY2B p. 13, 85, 175): CB_ACTIVE_CELLS 0x0083, 16-bit mask, cell n = bit n-1,
   our cell 4 is on VC16 = bit 15 ⚠️ bench (write 0x8000, read back, CBSTATUS3). Runs for Cell Balance Interval (20 s default) after each write; 0 stops at once. */
static uint16_t bal16(uint8_t m4) { return (uint16_t)((m4 & 0x7) | ((m4 & 0x8) ? 0x8000 : 0)); }
bool hal_bq_balance(uint8_t m4) {
    const uint16_t v = bal16(m4); const uint8_t lo = (uint8_t)v, hi = (uint8_t)(v >> 8);
    return bq_sub(0x0083) && bq_wr(0x40, lo) && bq_wr(0x41, hi) && bq_wr(0x60, (uint8_t)~(uint8_t)(0x83 + 0x00 + lo + hi)) && bq_wr(0x61, 6);   /* checksum, length 6 (TRM p. 13) */
}
bool hal_bq_balance_read(uint8_t *m4) {                       /* what the BQ is really balancing: it stops on its own on a protection alert, CONFIG_UPDATE, PF, sleep */
    uint8_t d[2]; if (!bq_sub(0x0083)) return false;
    if (!bq_answer(0x0083) || !bq_rd(0x40, &d[0]) || !bq_rd(0x41, &d[1])) return false;   /* echo must match, else stale */
    const uint16_t v = (uint16_t)(d[0] | d[1] << 8); *m4 = (uint8_t)((v & 0x7) | ((v & 0x8000) ? 0x8 : 0)); return true;
}
bool hal_button(void) { return h_button(NULL); }                                                     /* pressed = low: J208.1 to GND pulls TS2 (R418 1 k) and, through D404, BUTTON (R419 100 k up); netlist 2026-12-02, phase3 review row 9 */
#if CONFIG_BMS_K1101_FITTED
static void inv_end(void *arg) { (void)arg; gpio_set_level(P_INV_SET, 0); gpio_set_level(P_INV_RESET, 0); }   /* esp_timer task: ends the coil pulse on time whatever the main task is doing */
static esp_timer_handle_t s_inv_t;
static bool h_inv(void *c, bool on) { (void)c; gpio_num_t p = on ? P_INV_RESET : P_INV_SET;   /* on = inverter ON = RESET coil = CN301 1-2 open (INV_STATE high); off = SET coil = shorted = remote off (INV_STATE low). pcb inverter-remote.md; was swapped before 2026-12-16 */
    if (!s_inv_t) { const esp_timer_create_args_t a = {.callback = inv_end, .name = "inv"}; if (esp_timer_create(&a, &s_inv_t) != ESP_OK) return false; }
    esp_timer_stop(s_inv_t);                                                /* the newest command wins: an off that comes during an on pulse must not be lost. Both coils off first, never both on */
    gpio_set_level(P_INV_SET, 0); gpio_set_level(P_INV_RESET, 0);
    gpio_set_level(p, 1);
    if (esp_timer_start_once(s_inv_t, 30000) != ESP_OK) { gpio_set_level(p, 0); return false; }   /* 30 ms, spec 20-50 ms: ended by the timer, not by a task delay */
#if CONFIG_BMS_BRINGUP
    vTaskDelay(pdMS_TO_TICKS(50));                                          /* the console's `inv` counts on the pulse being over. The pack image must not wait: it runs in the 10 ms loop */
#endif
    return true; }
#endif
/* LED chain: 617 x OPSCO SK6805-EC20 (front board REV C), G R B, high bit first, 10 MHz ticks: 0 = 0.3/0.9 us, 1 = 0.9/0.3 us, period 1.2 us, then 300 us low.
   Two datasheets, both must be met: SPC/SK68XX-EC20 A2 (2021) §12: T >= 1.2, T0H 0.2-0.4, T0L >= 0.8, T1H 0.58-1.0, T1L >= 0.2, reset > 80 us;
   SK6805-EC20-001 A1 (2025, the copy NextPCB sent) §10: T 0.9-20, T0H 0.2-0.4, T0L >= 0.7, T1H >= 0.7, T1L >= 0.2, reset >= 200 us. (Was 0.7/0.5 and 200 us: on the limits of A1.)
   Both say the LEDs stay dark at power-up (built-in reset) ⚠️ bench: if they flashed like the Inolux part, 617 x 6 mA = 3.7 A would trip the eFuse (2.39-2.78 A). */
#define LED_ON_US    12000                                  /* rail soft start 5.6 ms (led-link.md: data >= 10 ms after LED_EN) */
#define LED_FRAME_US (LED_N * 24 * 12 / 10 + 300 + 930)     /* 17.8 ms of data, reset, margin: 19 ms */
static uint8_t s_px[LED_N * 3]; static rmt_channel_handle_t s_led; static rmt_encoder_handle_t s_bytes, s_low;   /* s_low: its own copy encoder, s_copy belongs to the precharge pump */
static bool s_led_ok;                                       /* led_open worked. If not, the LED functions do nothing and the rail stays off */
static bool s_led_on; static int64_t s_led_free;            /* no new frame before this time (us) */
static void led_send(void) {                                /* queue s_px and the reset; never blocks: only called when nothing is queued */
    const rmt_transmit_config_t t = {.loop_count = 0, .flags = {.queue_nonblocking = 1}}; static const DRAM_ATTR rmt_symbol_word_t rst = {.level0 = 0, .duration0 = 1500, .level1 = 0, .duration1 = 1500};
    rmt_transmit(s_led, s_bytes, s_px, sizeof s_px, &t); rmt_transmit(s_led, s_low, &rst, sizeof rst, &t); s_led_free = esp_timer_get_time() + LED_FRAME_US;
}
static bool led_ready(void) {                               /* the clock first: the driver logs an error for every early look */
    if (esp_timer_get_time() < s_led_free) return false;
    if (rmt_tx_wait_all_done(s_led, 0) == ESP_OK) return true;
    rmt_disable(s_led); rmt_enable(s_led); s_led_free = esp_timer_get_time() + 2000; return false;   /* a frame that never ended (DMA starved by a flash write): restart the channel, try again in 2 ms.
       ⚠️ bench: what the LEDs show and draw then. Whole pixels of two capped frames mixed stay under the 2 A peak (617 + 2 x 383 mA), but a stream that stalls inside a byte could show other levels; the eFuse is the limit then */
}
static bool led_open(void) {                                /* once, from hal_esp(). false: no display, but the pack runs (a display fault must never disable it) */
    /* DMA (LED review M3): without it the 48-symbol ping-pong refill can starve during flash writes or Wi-Fi interrupts and tear a frame,
       which bypasses led_limit until the next frame. The 1024 symbols are two halves of 0.6 ms each, refilled by interrupt, whatever the chain length.
       ⚠️ S3: only one TX channel has DMA; the coil and pump channels don't need it. */
    rmt_tx_channel_config_t lc = {.gpio_num = P_LED_DATA, .clk_src = RMT_CLK_SRC_DEFAULT, .resolution_hz = RMT_HZ, .mem_block_symbols = 1024, .trans_queue_depth = 4, .flags = {.with_dma = 1}};
    rmt_bytes_encoder_config_t bc = {.bit0 = {.level0 = 1, .duration0 = 3, .level1 = 0, .duration1 = 9}, .bit1 = {.level0 = 1, .duration0 = 9, .level1 = 0, .duration1 = 3}, .flags = {.msb_first = 1}};
    rmt_copy_encoder_config_t cc = {};
    s_led_ok = rmt_new_tx_channel(&lc, &s_led) == ESP_OK && rmt_new_bytes_encoder(&bc, &s_bytes) == ESP_OK && rmt_new_copy_encoder(&cc, &s_low) == ESP_OK && rmt_enable(s_led) == ESP_OK;
    if (!s_led_ok) printf("LED driver failed to open: display off\n");
    return s_led_ok;
}
/* Display: one frame, already capped (core/pc_led). NEVER waits (it runs in the 10 ms tick): the first call switches the rail on, later ones return false
   until it is up and the previous frame is out, then the frame is queued (true). The driver sends it in the background. */
bool hal_led_show(const uint8_t *grb) {
    if (!s_led_ok) return false;
    if (!s_led_on) { gpio_set_level(P_LED_EN, 1); s_led_on = true; s_led_free = esp_timer_get_time() + LED_ON_US; return false; }
    if (!led_ready()) return false;
    memcpy(s_px, grb, sizeof s_px); led_send(); return true;
}
bool hal_led_sending(void) { return esp_timer_get_time() < s_led_free; }   /* rail coming up or a frame on its way (19 ms at most): no flash write now, it stalls the refill */
static void h_led(void *c, bool en, bool frames) {                      /* self-test and bring-up console: may wait. Rail with black frames only */
    (void)c; if (!s_led_ok) return;
    if (!en) { rmt_disable(s_led); rmt_enable(s_led); gpio_set_level(P_LED_EN, 0); s_led_on = false; return; }
    if (s_led_on) {                                                     /* already on (LED review M2: the self-test calls this every 20 ms): no wait, */
        if (frames && led_ready()) { memset(s_px, 0, sizeof s_px); led_send(); }   /* and a black frame only when nothing is queued */
        return;
    }
    gpio_set_level(P_LED_EN, 1); vTaskDelay(pdMS_TO_TICKS(LED_ON_US / 1000) + 1); memset(s_px, 0, sizeof s_px); led_send(); s_led_on = true;   /* 2 ticks = 10-20 ms; 1 tick could be 0 */
}
/* shunt: SPI mode 0, 500 kHz, CS manual with 10 us each side (shunt.c); replies come one frame late, so a first reply is discarded. "ma" is the module's own number before calibration */
static spi_device_handle_t s_sh; static bool s_sh_ok; static sh_echo_t s_echo; static uint8_t s_sh_rx[SH_LEN];   /* the last reply, also for `shunt rate` */
static bool sh_xfer(const uint8_t *tx, uint8_t *rx, size_t n) {
    uint8_t dummy[11] = {0}; spi_transaction_t t = {.length = n * 8, .tx_buffer = tx, .rx_buffer = rx ? rx : dummy}; gpio_set_level(P_SH_NSS, 0); esp_rom_delay_us(10); bool ok = spi_device_polling_transmit(s_sh, &t) == ESP_OK; esp_rom_delay_us(10); gpio_set_level(P_SH_NSS, 1); esp_rom_delay_us(50); return ok;
}
static bool h_shunt(void *c, int *ma, bool *oc) {
    (void)c; *oc = gpio_get_level(P_SH_OC);                 /* TBD: polarity of SH_OC (bench) */
    if (!s_sh_ok) { s_sh_ok = sh_xfer(SH_WAKE, NULL, sizeof SH_WAKE); esp_rom_delay_us(2000); for (int i = 0; i < 7 && s_sh_ok; i++) { s_sh_ok = sh_xfer(SH_INIT[i], NULL, SH_LEN); esp_rom_delay_us(2000); } if (s_sh_ok) { s_sh_ok = sh_xfer(SH_READ, NULL, SH_LEN); esp_rom_delay_us(2000); } }
    uint8_t *rx = s_sh_rx; memset(rx, 0xFF, SH_LEN); int32_t v = 0; if (!s_sh_ok || !sh_xfer(SH_READ, rx, SH_LEN) || !sh_parse(rx, &v) || sh_echo(&s_echo, rx, (uint32_t)(esp_timer_get_time() / 1000))) { s_sh_ok = false; return false; }   /* any bad frame: re-init next time */
    *ma = v; return true;
}

/* spec 5 (E_X2): RST_SHUT high > 1 s starts SHUTDOWN, which drops REG1 and REG2 (TRM SHUTDOWN section, bench-checks.md). ⚠️ bench I6: whether the 1 s completes while the ESP32 rail falls */
static void h_shutdown(void *c) { gpio_set_level(P_RST_SHUT, 1); h_delay(c, 1200); gpio_set_level(P_RST_SHUT, 0); }   /* fed: an unfed 1.2 s hold let the watchdog reset the ESP and release RST_SHUT early (WDT review B1) */
void safe_off(void);                                        /* safe_off.c */
st_hal_t hal_esp(void) {
    const uint64_t outs = 1ULL << P_GV14_EN | 1ULL << P_CHG_RLY | 1ULL << P_PRE_EN1 | 1ULL << P_LED_EN | 1ULL << P_INV_SET | 1ULL << P_INV_RESET | 1ULL << P_RST_SHUT | 1ULL << P_CS;
    safe_off(); gpio_set_level(P_RST_SHUT, 0); gpio_set_level(P_CS, 1);                                                     /* before the first SPI transfer: a BQ that answers again raises DDSG, which would close the contactor (gv14-driver.md 7a) */
    gpio_config_t o = {.pin_bit_mask = outs, .mode = GPIO_MODE_INPUT_OUTPUT}; gpio_config(&o);                              /* INPUT_OUTPUT: GV14_EN readback */
    /* internal pull-ups: SNS_GV14/SNS_RLY (open-drain BSS138, pinmap), LED_FLT (open drain), INV_STATE (s11 sheet note: the ESP32 pull-up wets pole B), ALERT (OTP 0x82 = active low, tri-state high, no BQ pull-up: TRM SLUUBY2B Table 13-8 p. 145; the netlist has no external pull-up on BQ_ALERT) */
    gpio_config_t i = {.pin_bit_mask = 1ULL << P_SNS_GV14 | 1ULL << P_SNS_RLY | 1ULL << P_LED_FLT | 1ULL << P_INV_STATE | 1ULL << P_ALERT, .mode = GPIO_MODE_INPUT, .pull_up_en = GPIO_PULLUP_ENABLE}; gpio_config(&i);
    gpio_set_intr_type(P_ALERT, GPIO_INTR_NEGEDGE); gpio_install_isr_service(0); gpio_isr_handler_add(P_ALERT, alert_isr, NULL);   /* ALERT: falling edge opens at once */
    gpio_config_t j = {.pin_bit_mask = 1ULL << P_BUTTON | 1ULL << P_SH_OC, .mode = GPIO_MODE_INPUT}; gpio_config(&j);   /* BUTTON: R419 100 k external; SH_OC: R707/R708 divider */
    spi_bus_config_t bus = {.mosi_io_num = P_MOSI, .miso_io_num = P_MISO, .sclk_io_num = P_SCLK, .quadwp_io_num = -1, .quadhd_io_num = -1}; spi_device_interface_config_t dev = {.clock_speed_hz = 1000000, .mode = 0, .spics_io_num = P_CS, .queue_size = 2};
    ESP_ERROR_CHECK(spi_bus_initialize(SPI2_HOST, &bus, SPI_DMA_CH_AUTO)); ESP_ERROR_CHECK(spi_bus_add_device(SPI2_HOST, &dev, &s_bq));
    gpio_set_level(P_SH_NSS, 1); gpio_set_direction(P_SH_NSS, GPIO_MODE_OUTPUT);
    spi_bus_config_t b2 = {.mosi_io_num = P_SH_MOSI, .miso_io_num = P_SH_MISO, .sclk_io_num = P_SH_SCK, .quadwp_io_num = -1, .quadhd_io_num = -1}; spi_device_interface_config_t d2 = {.clock_speed_hz = 500000, .mode = 0, .spics_io_num = -1, .queue_size = 2};
    ESP_ERROR_CHECK(spi_bus_initialize(SPI3_HOST, &b2, SPI_DMA_CH_AUTO)); ESP_ERROR_CHECK(spi_bus_add_device(SPI3_HOST, &d2, &s_sh));
    s_pump = chan(P_PRE_PUMP); rmt_copy_encoder_config_t e = {}; ESP_ERROR_CHECK(rmt_new_copy_encoder(&e, &s_copy)); const bool led = led_open();
    adc_oneshot_unit_init_cfg_t u = {.unit_id = ADC_UNIT_1}; ESP_ERROR_CHECK(adc_oneshot_new_unit(&u, &s_adc)); cal_init(); brown_init();
    st_hal_t h = {NULL, h_otp, h_otp_expect, h_sample, h_pulse, h_restore, h_set, h_inputs, h_delay, h_reg2, h_button,
#if CONFIG_BMS_K1101_FITTED
                  h_inv,
#else
                  NULL,                                                  /* K1101 not fitted (PCB-19): V1 stays not_tested, nothing latches */
#endif
                  led ? h_led : NULL,                                    /* no LED driver: L1 and P4L stay not_tested, nothing latches */
                  h_shunt, h_shutdown, h_cfg_mode}; return h;
}

/* ---- runtime safety core (CONFIG_BMS_CORE_BENCH) ---- */
int hal_ac_mv(void) { const int mv = adc_mv(8); return mv < 0 ? -1 : mv * 215 / 15; }   /* AC_SENSE: 100 k + 100 k over 15 k (ad-dividers.md §1): volts at J6-3; -1 = no reading */
bool hal_pump_ms(int ms) {                                   /* one burst of ms (<= 45) at PUMP_HZ: the core's gate pulse (PC_GATE_PULSE_MS, spec §4) */
    if (ms <= 0 || ms > 45) return false;
    return pump_burst((int)(ms * PUMP_HZ / 1000));
}

/* ---- bring-up console (CONFIG_BMS_BRINGUP, fw/spec/bringup-fw.md): thin, unguarded BQ access; every gate is in ../selftest/st_bringup.c ---- */
#if CONFIG_BMS_BRINGUP
bool hal_bu_blind_spi(void) {                               /* bringup 7: MISO driven from REG1 needs SPI Configuration 0x923C = 0x60, written before MISO can be read back.
                                                               ⚠️ sequence from bringup.md step 7 (CONFIG_UPDATE, 0x923C = 0x60, exit, SWAP_TO_SPI 0x7C35): pcb to confirm against the TRM */
    uint8_t rx[3]; static const uint8_t W[][2] = {{0x3E, 0x90}, {0x3F, 0x00}, {0x3E, 0x3C}, {0x3F, 0x92}, {0x40, 0x60}, {0x60, (uint8_t)~(uint8_t)(0x3C + 0x92 + 0x60)}, {0x61, 5},
                                                  {0x3E, 0x92}, {0x3F, 0x00}, {0x3E, 0x35}, {0x3F, 0x7C}};   /* SWAP_TO_SPI last: >= 10 ms after it before any read-back (pcb) */
    for (size_t i = 0; i < sizeof W / sizeof *W; i++) {
        if (!xfer(0x80 | W[i][0], W[i][1], rx) || !xfer(0x80 | W[i][0], W[i][1], rx)) return false;
        const int ms = i == 1 || i == 8 || i == 10 ? 12 : 2; vTaskDelay(pdMS_TO_TICKS(ms) + 2);   /* SET/EXIT_CFGUPDATE and SWAP_TO_SPI need time (comms re-initialise). One tick more than the time: the first is 0 to 10 ms */
    }
    return true;
}
bool hal_bu_sub_read(uint16_t sub, uint8_t *d, int n) {     /* subcommand with a data answer (e.g. DEVICE_NUMBER 0x0001, OTP_WR_CHECK 0x00A0, OTP_WRITE 0x00A1) */
    if (!bq_sub(sub)) return false;
    if (sub == 0x00A1) vTaskDelay(pdMS_TO_TICKS(200));       /* ⚠️ OTP_WRITE time: TRM to check; 200 ms margin */
    if (!bq_answer(sub)) return false;   /* still busy, or stale */
    for (int i = 0; i < n; i++) if (!bq_rd((uint8_t)(0x40 + i), &d[i])) return false;
    return true;
}
bool hal_bu_sub_write2(uint16_t sub, uint16_t v) {          /* subcommand with 2 data bytes, e.g. CB_ACTIVE_CELLS 0x0083 ⚠️ TRM page to cite */
    const uint8_t lo = (uint8_t)v, hi = (uint8_t)(v >> 8);
    return bq_sub(sub) && bq_wr(0x40, lo) && bq_wr(0x41, hi) && bq_wr(0x60, (uint8_t)~(uint8_t)((sub & 0xFF) + (sub >> 8) + lo + hi)) && bq_wr(0x61, 6);
}
bool hal_bu_cfg(bool enter) { return bq_cfg(enter); }

bool hal_bu_key(uint16_t k) { return bq_sub(k); }          /* security key word, little endian to 0x3E/0x3F (TRM 7.x key access) */
bool hal_bu_dm_write(uint16_t a, uint16_t v, uint8_t n) {   /* one §7.3 row, 1 or 2 bytes, inside CONFIG_UPDATE */
    if (n == 1) return bq_dm_write(a, (uint8_t)v);
    return hal_bu_sub_write2(a, v);                          /* same frame layout as a 2-byte subcommand write */
}
bool hal_bu_dm_read(uint16_t a, uint16_t *v) { return bq_dm_read(a, v); }
size_t hal_bu_rows(void) { return sizeof OTP / sizeof *OTP; }
void hal_bu_row(size_t i, uint16_t *a, uint16_t *v, uint8_t *n) { *a = OTP[i].a; *v = OTP[i].v; *n = OTP[i].n; }
bool hal_bu_i16(uint8_t a, int *v) { return bq_i16(a, v); }
void hal_bu_out(int which, bool on) {                       /* 0 none, 1 PRE (Q901 + pump), 2 GV14_EN, 3 CHG_RLY_EN, 4 LED_EN: the console calls this only as st_bringup allows */
    if (which == 1) { gpio_set_level(P_PRE_EN1, on); if (on) hal_pump_ms(45); else { pump_stop(); gpio_set_level(P_PRE_PUMP, 0); } }
    if (which == 2) gpio_set_level(P_GV14_EN, on);
    if (which == 3) gpio_set_level(P_CHG_RLY, on);
    if (which == 4) h_led(NULL, on, false);                                /* rail with a black frame first (LED review minor: was rail alone) */
}
void hal_bu_pre_static(void) {                              /* step 14: PRE_EN1 on, pump pin held high (no switching): Q901 must not conduct */
    gpio_set_level(P_PRE_EN1, 1); pump_high();
}
void hal_bu_shunt_raw(uint8_t rx[8]) { memcpy(rx, s_sh_rx, SH_LEN); }   /* what the last call of the shunt function saw; all FF = no reply */
bool hal_bu_pin(int which) { static const int8_t P[] = {P_PRE_EN1, P_GV14_EN, P_CHG_RLY, P_LED_EN}; return which >= 1 && which <= 4 && gpio_get_level(P[which - 1]); }   /* what the pin really does: the outputs are INPUT_OUTPUT */
void hal_bu_all_low(void) { const int p[] = {P_GV14_EN, P_CHG_RLY, P_PRE_EN1, P_LED_EN, P_INV_SET, P_INV_RESET}; for (size_t i = 0; i < sizeof p / sizeof *p; i++) gpio_set_level(p[i], 0);
                            s_led_on = false; pump_stop(); gpio_set_level(P_PRE_PUMP, 0); }   /* s_led_on: or the next `led on` would find the rail "already on" and leave it off */
int hal_bu_adc(int ch) { return adc_mv(ch); }
uint8_t hal_bu_inputs(void) { return inputs_raw(); }
#endif
