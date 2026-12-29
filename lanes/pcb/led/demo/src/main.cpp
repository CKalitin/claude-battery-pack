// LED board REV C demo on an ESP32-C6: fire, Pac-Man, Bad Apple, then again. The BOOT button jumps to the next one.
// Data = GPIO 2, wiring as in ../test. Light is limited to 0.9 A in total, on top of the 0.3 to 0.6 A the pixels draw when dark.
#include <Arduino.h>
#include <driver/spi_master.h>
#include <esp_heap_caps.h>
#include "anim.h"
extern const uint8_t film0[] asm("_binary_badapple_bin_start"), film1[] asm("_binary_badapple_bin_end");
const int PIN = 2, BTN = 9;
const size_t GAP = 160, LEN = GAP + N * 12 + GAP;      // SPI with DMA, 3.2 MHz, 4 SPI bits a data bit, as in ../test
static uint8_t *buf; static spi_device_handle_t dev;
static C px[N];
static inline void put(uint8_t *q, uint8_t v) {
  for (int i = 0; i < 4; i++, v <<= 2) q[i] = (v & 0x80 ? 0xE0 : 0x80) | (v & 0x40 ? 0x0E : 0x08);
}
void send() {
  uint32_t sum = 0; const uint32_t MAX = 45900;        // 0.9 A / 5 mA x 255
  for (int i = 0; i < N; i++) sum += px[i].r + px[i].g + px[i].b;
  const uint32_t k = sum > MAX ? MAX * 256 / sum : 256;
  for (int i = 0; i < N; i++) { uint8_t *q = buf + GAP + i * 12; put(q, px[i].g * k >> 8); put(q + 4, px[i].r * k >> 8); put(q + 8, px[i].b * k >> 8); }
  spi_transaction_t t = {}; t.length = LEN * 8; t.tx_buffer = buf; ESP_ERROR_CHECK(spi_device_transmit(dev, &t));
}
void show() { for (int i = 0; i < N; i++) px[i] = fb[MY[i]][MX[i]]; send(); }
bool pressed() { static bool was = false; const bool is = !digitalRead(BTN), edge = is && !was; was = is; return edge; }
bool until(uint32_t &t, uint32_t ms) { t += ms; while ((int32_t)(t - millis()) > 0) delay(1); return !pressed(); }   // false = skip

void setup() {
  pinMode(BTN, INPUT_PULLUP);
  buf = (uint8_t *)heap_caps_calloc(1, LEN, MALLOC_CAP_DMA);
  spi_bus_config_t b = {}; b.mosi_io_num = PIN; b.miso_io_num = b.sclk_io_num = b.quadwp_io_num = b.quadhd_io_num = -1; b.max_transfer_sz = LEN;
  spi_device_interface_config_t d = {}; d.clock_speed_hz = 3200000; d.mode = 0; d.spics_io_num = -1; d.queue_size = 1;
  ESP_ERROR_CHECK(spi_bus_initialize(SPI2_HOST, &b, SPI_DMA_CH_AUTO)); ESP_ERROR_CHECK(spi_bus_add_device(SPI2_HOST, &d, &dev));
  rs = esp_random() | 1; delay(100); clr(); show();
}
void loop() {
  uint32_t t = millis();
  memset(heat, 0, sizeof heat);
  for (int n = 0; n < 550; n++) { fireStep(n); show(); if (!until(t, 45)) break; }                    // 25 s
  t = millis(); uint32_t t0 = t;
  for (gameNew(); !gameOver() && millis() - t0 < 240000;) { gameTick(); gameDraw(); show(); if (!until(t, TICK)) break; }   // one game, 4 min at most
  t = millis(); bool go = true;
  for (int d = 3; d > 0 && go; d--) { digit(d); show(); go = until(t, 1000); }
  const uint32_t frames = (film1 - film0) / FILM_BYTES; t0 = millis();
  for (uint32_t f; go && (f = (millis() - t0) * FILM_FPS / 1000) < frames;) {                         // by the clock, so it stays with the music
    for (int i = 0; i < N; i++) px[i] = film(film0 + f * FILM_BYTES, i);
    send(); go = !pressed();
  }
}
