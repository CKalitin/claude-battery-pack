// Claude battery pack, front LED board REV C: 617 x SK6805-EC20 in one chain, G R B, 800 kbit/s, no clock.
// Wiring: +5 V to J1 pin 1, data to J1 pin 2, GND to F1's far pad (J1 pins 3 and 4 are dead until F1 is fitted).
// GND is shared with this controller. Give the LED board 5 V before or together with the controller.
// ESP32-C6: data = GPIO 2 (GPIO 4 is a strapping pin there), no library.
// Library "Adafruit NeoPixel": Teensy 4.1 data = pin 2; original ESP32 data = GPIO 4.
// Uno or Nano (ATmega328P): data = D6, no library
// (617 pixels need 1851 bytes, too much of its 2 KB, so each colour is made up while it is sent).
// Kept dim on purpose: about 0.1 A on top of the 0.3 to 0.6 A the pixels draw when dark.
#include <Arduino.h>
const uint16_t N = 617;
const uint8_t DIM = 8, DOT = 40;                       // of 255. DOT is one pixel only

#if defined(__AVR_ATmega328P__)
#if F_CPU != 16000000L
#error "needs a 16 MHz Uno or Nano"
#endif
void begin() { DDRD |= _BV(6); PORTD &= ~_BV(6); }
static void sendByte(uint8_t b) {                      // cycles counted: 16 = 1 us
  uint8_t n = 8;
  __asm__ volatile(
    "1: cli              \n"                           // an interrupt may stretch the low part only
    "   sbi %[port], 6   \n"
    "   nop \n nop       \n"
    "   sbrs %[b], 7     \n"
    "   cbi %[port], 6   \n"                           // a 0 is high for 5 cycles, 0.31 us
    "   nop \n nop \n nop \n nop \n nop \n nop \n nop \n"
    "   cbi %[port], 6   \n"                           // a 1 is high for 13 cycles, 0.81 us
    "   sei              \n"
    "   lsl %[b]         \n"
    "   nop \n nop \n nop \n nop \n"
    "   dec %[n]         \n"
    "   brne 1b          \n"                           // one bit: 25 cycles, 1.56 us
    : [b] "+r"(b), [n] "+d"(n) : [port] "I"(_SFR_IO_ADDR(PORTD)));
}
static inline void px(uint16_t, uint8_t r, uint8_t g, uint8_t b) { sendByte(g); sendByte(r); sendByte(b); }
void show() { delay(1); }                              // low for over 0.25 ms = end of frame
#elif defined(CONFIG_IDF_TARGET_ESP32C6)
// SPI with DMA instead of the NeoPixel library: that one refills a 48-bit-pulse memory by interrupt every 24 pulses (30 us), and a
// late refill breaks the frame. Here the whole frame goes out by DMA. 3.2 MHz, 4 SPI bits a data bit:
// 0 = 1000 = 0.31 us high, 1 = 1110 = 0.94 us high, bit 1.25 us. All inside both datasheets.
#include <driver/spi_master.h>
#include <esp_heap_caps.h>
const int PIN = 2;
const size_t GAP = 160, LEN = GAP + N * 12 + GAP;      // 160 zero bytes = 0.4 ms low before and after the frame
static uint8_t *buf; static spi_device_handle_t dev;
void begin() {
  buf = (uint8_t *)heap_caps_calloc(1, LEN, MALLOC_CAP_DMA);
  spi_bus_config_t b = {}; b.mosi_io_num = PIN; b.miso_io_num = b.sclk_io_num = b.quadwp_io_num = b.quadhd_io_num = -1; b.max_transfer_sz = LEN;
  spi_device_interface_config_t d = {}; d.clock_speed_hz = 3200000; d.mode = 0; d.spics_io_num = -1; d.queue_size = 1;
  ESP_ERROR_CHECK(spi_bus_initialize(SPI2_HOST, &b, SPI_DMA_CH_AUTO)); ESP_ERROR_CHECK(spi_bus_add_device(SPI2_HOST, &d, &dev));
}
static inline void put(uint8_t *q, uint8_t v) {
  for (int i = 0; i < 4; i++, v <<= 2) q[i] = (v & 0x80 ? 0xE0 : 0x80) | (v & 0x40 ? 0x0E : 0x08);
}
static inline void px(uint16_t i, uint8_t r, uint8_t g, uint8_t b) { uint8_t *q = buf + GAP + i * 12; put(q, g); put(q + 4, r); put(q + 8, b); }
void show() { spi_transaction_t t = {}; t.length = LEN * 8; t.tx_buffer = buf; ESP_ERROR_CHECK(spi_device_transmit(dev, &t)); delay(1); }
#else
#include <Adafruit_NeoPixel.h>
#if defined(__IMXRT1062__)
const int PIN = 2;
#else
const int PIN = 4;
#endif
Adafruit_NeoPixel strip(N, PIN, NEO_GRB + NEO_KHZ800);
void begin() { strip.begin(); }
static inline void px(uint16_t i, uint8_t r, uint8_t g, uint8_t b) { strip.setPixelColor(i, r, g, b); }
void show() { strip.show(); delay(1); }
#endif

void all(uint8_t r, uint8_t g, uint8_t b) { for (uint16_t i = 0; i < N; i++) px(i, r, g, b); show(); }

void setup() { begin(); delay(100); all(0, 0, 0); }

void loop() {
  all(0, 0, 0);   delay(2000);                         // all dark
  all(DIM, 0, 0); delay(2000);                         // all red
  all(0, DIM, 0); delay(2000);                         // all green
  all(0, 0, DIM); delay(2000);                         // all blue
  for (uint16_t p = 0; p < N; p++) {                   // one white dot along the chain, about 15 s
    for (uint16_t i = 0; i < N; i++) { const uint8_t v = i == p ? DOT : 0; px(i, v, v, v); }
    show();
  }
}
