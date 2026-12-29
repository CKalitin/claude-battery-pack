// LED board REV C demo on an ESP32-C6: fire, Pac-Man, Bad Apple, then again. The BOOT button jumps to the next one.
// Control: one line at a time over USB, from ../web/server.py: "m 3" part (0 all, 1 fire, 2 Pac-Man, 3 film, 4 off, 5 Snake, 6 Pong, 7 Breakout, 8 Alien, 9 Runner, 10 Firefly, 11 Night Shift, 12 Battle, 13 Sand, 14 Starship), "b 120" brightness in %,
// "f 5000" the music is at 5000 ms, "k 1" arrow (0 up, 1 left, 2 down, 3 right), "p 500" and "q 500"
// the finger of the bottom and top player, 0 to 1000, "j 1" and "j 0" the button pressed and let go,
// "w 1234" a line of wall in the sand puzzle, "l 3" its level, "g 0", "g 1", "g 2" stop, pour, clear (see sandLine),
// "h 0", "h 1", "h 2" stand, run left, run right, "?" only asks. All but p, q, j and h are answered with "s part-asked part-on brightness score score".
// Data = GPIO 2, wiring as in ../test. Light is limited to 0.9 A in total, on top of the 0.3 to 0.6 A the pixels draw when dark.
#include <Arduino.h>
#include <driver/spi_master.h>
#include <esp_heap_caps.h>
#include "anim.h"
#include "film.h"
#include "cfilm.h"
extern const uint8_t film0[] asm("_binary_badapple_bin_start"), star0[] asm("_binary_starship_bin_start");
const int PIN = 2, BTN = 9;
const size_t GAP = 160, LEN = GAP + N * 12 + GAP;      // SPI with DMA, 3.2 MHz, 4 SPI bits a data bit, as in ../test
static uint8_t *buf; static spi_device_handle_t dev;
static C px[N];
enum { ALL, FIRE, PAC, FILM, OFF, SNAKE, PONG, BREAKOUT, ALIEN, RUNNER, FIREFLY, NIGHT, BATTLE, SAND_, STAR };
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
static void pick(int m) { want = m; changed = true; }
static void command(const char *s) {
  const long v = atol(s + 1);
  if (*s == 'm') { filmT0 = millis(); pick(constrain(v, 0, 14)); }
  else if (*s == 'b') bright = constrain(v, 20, 300);
  else if (*s == 'f') { filmT0 = millis() - constrain(v, 0, 600000); if (part != FILM || want != FILM) pick(FILM); }
  else if (*s == 'p' || *s == 'q') { finger(*s == 'q', constrain(v, 0, 1000), millis()); return; }
  else if (*s == 'h') { walk(constrain(v, 0, 2), millis()); return; }
  else if (*s == 'w') { if (part == SAND_) sandSay(0, constrain(v, 0, 2 * 714 * 714 - 1)); return; }
  else if (*s == 'l') sandSay(1, constrain(v, 0, LEVELS - 1));
  else if (*s == 'g') sandSay(2, constrain(v, 0, 2));
  else if (*s == 'j') { act(v, millis()); return; }
  else if (*s == 'k' && part == NIGHT) hopKey(constrain(v, 0, 3), millis());
  else if (*s == 'k' && part == SNAKE) snakeKey(constrain(v, 0, 3));
  else if (*s == 'k') { steer(constrain(v, 0, 3), millis()); if (part != PAC) pick(PAC); }
  else if (*s != '?') return;
  Serial.printf("s %d %d %d %d %d\n", want, part, bright, part >= SNAKE ? scoreA : 0, part >= SNAKE ? scoreB : 0);
}
void usbTask(void *) {
  static char line[32]; int n = 0;
  for (;; delay(3)) while (Serial.available()) {
    const char c = Serial.read();
    if (c == '\n') { line[n] = 0; if (n) command(line); n = 0; }
    else if (n < 31) line[n++] = c;
  }
}

void setup() {
  pinMode(BTN, INPUT_PULLUP);
  buf = (uint8_t *)heap_caps_calloc(1, LEN, MALLOC_CAP_DMA);
  spi_bus_config_t b = {}; b.mosi_io_num = PIN; b.miso_io_num = b.sclk_io_num = b.quadwp_io_num = b.quadhd_io_num = -1; b.max_transfer_sz = LEN;
  spi_device_interface_config_t d = {}; d.clock_speed_hz = 3200000; d.mode = 0; d.spics_io_num = -1; d.queue_size = 1;
  ESP_ERROR_CHECK(spi_bus_initialize(SPI2_HOST, &b, SPI_DMA_CH_AUTO)); ESP_ERROR_CHECK(spi_bus_add_device(SPI2_HOST, &d, &dev));
  rs = esp_random() | 1; delay(100); clr(); show();
  Serial.begin(115200);
  Serial.setTxTimeoutMs(20); xTaskCreate(usbTask, "usb", 4096, 0, 1, 0);
}
void loop() {
  static int next = FIRE;
  changed = false;
  part = want == ALL ? next : want;
  next = part >= FILM ? FIRE : part + 1;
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
  } else if (part == STAR) {                           // again and again; scores: seconds gone and seconds in all
    const uint32_t n = cfilmFrames(star0); bool on = true;
    while (on) {
      uint32_t f = (uint64_t)(millis() - filmT0) * CFILM_FPS / 1000; if (f >= n) f = 0, filmT0 = millis();
      if (cfilmTo(star0, f, px)) send(); scoreA = f / CFILM_FPS; scoreB = n / CFILM_FPS;
      t = millis(); on = until(t, 5);
    }
    cfilmEnd();
  } else if (part >= SNAKE) {                          // these go on until something else is picked
    part == SNAKE ? snakeNew() : part == PONG ? pongNew() : part == BREAKOUT ? breakNew() : part == ALIEN ? alienNew() : part == RUNNER ? runnerNew() : part == FIREFLY ? (scoreB = 0, fireflyNew()) : part == NIGHT ? (scoreB = 0, nightNew()) : part == BATTLE ? battleNew() : sandNew();
    do {
      const uint32_t now = millis();
      if (part == SNAKE) { snakeTick(); snakeDraw(now); } else if (part == PONG) { pongTick(now); pongDraw(); } else if (part == BREAKOUT) { breakTick(now); breakDraw(); } else if (part == ALIEN) { alienTick(now); alienDraw(now); } else if (part == RUNNER) { runnerTick(now); runnerDraw(now); } else if (part == FIREFLY) { fireflyTick(now); fireflyDraw(now); } else if (part == NIGHT) { nightTick(now); nightDraw(now); } else if (part == BATTLE) { battleTick(); battleDraw(now); } else { sandTick(); sandDraw(now); }
      show();
    } while (until(t, TICK));
  } else { clr(); show(); while (until(t, 100)) {} }
}
