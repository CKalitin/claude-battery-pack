// LED board REV C demo on an ESP32-C6: fire, Pac-Man, Bad Apple, then again. The BOOT button jumps to the next one.
// Control page: join the Wi-Fi "LED-board" (open, no internet, only drives the LEDs), then http://192.168.4.1
// Data = GPIO 2, wiring as in ../test. Light is limited to 0.9 A in total, on top of the 0.3 to 0.6 A the pixels draw when dark.
#include <Arduino.h>
#include <driver/spi_master.h>
#include <esp_heap_caps.h>
#include <WiFi.h>
#include <WebServer.h>
#include "anim.h"
#include "film.h"
#include "page.h"
extern const uint8_t film0[] asm("_binary_badapple_bin_start"), mp0[] asm("_binary_music_mp3_start"), mp1[] asm("_binary_music_mp3_end");
const int PIN = 2, BTN = 9;
const size_t GAP = 160, LEN = GAP + N * 12 + GAP;      // SPI with DMA, 3.2 MHz, 4 SPI bits a data bit, as in ../test
static uint8_t *buf; static spi_device_handle_t dev;
static C px[N];
enum { ALL, FIRE, PAC, FILM, OFF };
static volatile int want = ALL, part = FIRE, bright = 100;   // want: what the page asked for; part: what is on now
static volatile bool changed = false; static volatile uint32_t filmT0;
static inline void put(uint8_t *q, uint8_t v) {
  for (int i = 0; i < 4; i++, v <<= 2) q[i] = (v & 0x80 ? 0xE0 : 0x80) | (v & 0x40 ? 0x0E : 0x08);
}
void send() {
  uint32_t sum = 0; const uint32_t MAX = 45900;        // 0.9 A / 5 mA x 255
  for (int i = 0; i < N; i++) sum += px[i].r + px[i].g + px[i].b;
  uint32_t k = 256 * bright / 100; if (sum * k > MAX * 256) k = MAX * 256 / sum;
  auto s = [k](uint8_t v) { const uint32_t o = (v * k + 128) >> 8; return (uint8_t)(o > 255 ? 255 : o); };
  for (int i = 0; i < N; i++) { uint8_t *q = buf + GAP + i * 12; put(q, s(px[i].g)); put(q + 4, s(px[i].r)); put(q + 8, s(px[i].b)); }
  spi_transaction_t t = {}; t.length = LEN * 8; t.tx_buffer = buf; ESP_ERROR_CHECK(spi_device_transmit(dev, &t));
}
void show() { for (int i = 0; i < N; i++) px[i] = fb[MY[i]][MX[i]]; send(); }
bool pressed() { static bool was = false; const bool is = !digitalRead(BTN), edge = is && !was; was = is; return edge; }
bool until(uint32_t &t, uint32_t ms) {                 // waits for the next step; false = go to another part
  t += ms; if ((int32_t)(millis() - t) > 200) t = millis();
  while ((int32_t)(t - millis()) > 0) delay(1);
  if (pressed()) { want = ALL; return false; }
  return !changed;
}
static WebServer web(80);
static void pick(int m) { want = m; changed = true; }
void musicTask(void *) {                                // own server, so the buttons work while the music is being sent
  static WebServer s(81);
  s.on("/music.mp3", [] { s.sendHeader("Access-Control-Allow-Origin", "*"); s.send_P(200, "audio/mpeg", (const char *)mp0, mp1 - mp0); });
  s.begin();
  for (;;) { s.handleClient(); delay(5); }
}
void webTask(void *) {
  web.on("/", [] { web.send_P(200, "text/html", PAGE); });
  web.on("/state", [] { char s[64]; snprintf(s, sizeof s, "{\"m\":%d,\"p\":%d,\"b\":%d}", want, part, bright); web.send(200, "application/json", s); });
  web.on("/set", [] {
    if (web.hasArg("b")) bright = constrain(web.arg("b").toInt(), 20, 300);
    if (web.hasArg("m")) { filmT0 = millis(); pick(constrain(web.arg("m").toInt(), 0, 4)); }
    web.send(200, "text/plain", "ok");
  });
  web.on("/film", [] {                                 // the phone says where its music is
    filmT0 = millis() - constrain(web.arg("ms").toInt(), 0, 600000);
    if (part != FILM || want != FILM) pick(FILM);
    web.send(200, "text/plain", "ok");
  });
  web.on("/key", [] { steer(constrain(web.arg("d").toInt(), 0, 3), millis()); if (part != PAC) pick(PAC); web.send(200, "text/plain", "ok"); });
  web.onNotFound([] { web.sendHeader("Location", "/"); web.send(302, "text/plain", ""); });
  web.begin();
  for (;;) { web.handleClient(); delay(2); }
}

void setup() {
  pinMode(BTN, INPUT_PULLUP);
  buf = (uint8_t *)heap_caps_calloc(1, LEN, MALLOC_CAP_DMA);
  spi_bus_config_t b = {}; b.mosi_io_num = PIN; b.miso_io_num = b.sclk_io_num = b.quadwp_io_num = b.quadhd_io_num = -1; b.max_transfer_sz = LEN;
  spi_device_interface_config_t d = {}; d.clock_speed_hz = 3200000; d.mode = 0; d.spics_io_num = -1; d.queue_size = 1;
  ESP_ERROR_CHECK(spi_bus_initialize(SPI2_HOST, &b, SPI_DMA_CH_AUTO)); ESP_ERROR_CHECK(spi_bus_add_device(SPI2_HOST, &d, &dev));
  rs = esp_random() | 1; delay(100); clr(); show();
  Serial.begin(115200);
  WiFi.mode(WIFI_AP); const bool ok = WiFi.softAP("LED-board"); WiFi.setTxPower(WIFI_POWER_11dBm);
  xTaskCreate(webTask, "web", 8192, 0, 1, 0); xTaskCreate(musicTask, "music", 8192, 0, 1, 0);
  delay(1500); Serial.printf("wifi %s, page http://%s\n", ok ? "up" : "FAILED", WiFi.softAPIP().toString().c_str());
}
void loop() {
  static int next = FIRE;
  changed = false;
  part = want == ALL ? next : want;
  next = part >= FILM ? FIRE : part + 1;
  Serial.printf("part %d, heap %u\n", part, (unsigned)ESP.getFreeHeap());
  uint32_t t = millis(); const uint32_t t0 = t;
  if (part == FIRE) {
    memset(heat, 0, sizeof heat);
    for (int n = 0; want == FIRE || n < 550; n++) { fireStep(n); show(); if (!until(t, 45)) return; }  // 25 s, or until told
  } else if (part == PAC) {
    for (gameNew(); !gameOver() && (want == PAC || millis() - t0 < 240000);) { gameTick(millis()); gameDraw(); show(); if (!until(t, TICK)) return; }
  } else if (part == FILM) {
    if (want == ALL) { for (int d = 3; d > 0; d--) { digit(d); show(); if (!until(t, 1000)) return; } filmT0 = millis(); }
    for (uint32_t f; (f = (uint64_t)(millis() - filmT0) * FILM_FPS / 1000) < filmFrames(film0);) {       // by the clock, so it stays with the music
      filmTo(film0, f);
      for (int i = 0; i < N; i++) px[i] = film(filmNow, i);
      send(); t = millis(); if (!until(t, 1)) return;
    }
    filmT0 = millis();
  } else { clr(); show(); while (until(t, 100)) {} }
}
