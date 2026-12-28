// Claude battery pack, front LED board REV C: 617 x SK6805-EC20 in one chain, G R B, 800 kbit/s, no clock.
// Wiring: +5 V to J1 pin 1, data to J1 pin 2, GND to F1's far pad (J1 pins 3 and 4 are dead until F1 is fitted).
// GND is shared with this controller. Give the LED board 5 V before or together with the controller.
// Library "Adafruit NeoPixel": Teensy 4.1 data = pin 2; ESP32-C6 data = GPIO 2 (GPIO 4 is a strapping pin there); original ESP32 data = GPIO 4.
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
#else
#include <Adafruit_NeoPixel.h>
#if defined(__IMXRT1062__) || defined(CONFIG_IDF_TARGET_ESP32C6)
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
