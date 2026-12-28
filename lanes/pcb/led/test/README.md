# LED board test with an ordinary microcontroller (28 Dec 2026)

Tests all 617 pixels without the BMS board, and before J1 and F1 are fitted. Wiring: `led_test_wiring.png`. Program: `led_test/led_test.ino`.

- **Protocol:** one wire, 800 kbit/s, WS2812 type, 24 bits a pixel in the order G R B, 617 SK6805-EC20 in one chain (`../design/parts/led.md`).
- **Ground goes to F1's pad farther from J1.** Without F1, J1's holes 3 and 4 connect to nothing else (net GND_IN).
- **Before power:** hole 1 to that pad isn't a short.
- **Supply:** 5 V, best a bench supply with its limit at 1 A, otherwise a small adapter of 1 to 2 A, not a big one: without F1 nothing on the board limits the current, and all pixels at full white would draw about 10 A (`main-battery`, 28 Dec). Grounds joined. Supply on first, then the microcontroller. Expected 0.3 to 0.6 A dark, about 0.1 A more in a colour (calculated). Over 1 A, or something hot: off.
- **Data level:** a pixel may need 3.5 V at 5.0 V supply (0.7 VDD). An Uno or Nano gives 5 V. An ESP32's or Teensy's 3.3 V usually works but isn't guaranteed ⚠️; a silicon diode in the +5 V wire (about 4.3 V at the board, 3.0 V needed) fixes that.
- **Pass:** dark; all red; all green; all blue; then one white dot along the whole chain, pixel 1 (top right, seen from the front) to 617 (`../revc/led_map.csv`). Everything after a bad pixel stays dark or shows wrong colours.
- **Chris has a Teensy 4.1 and an ESP32-C6** (28 Dec). Use the Teensy, data on pin 2: the Adafruit library sends 0.25 and 0.80 µs high in a 1.25 µs bit, inside both datasheets. The C6 (GPIO 2) gets 0.4 µs for a 0, exactly the limit. Both give 3.3 V, so the note on the data level applies to both. Wiring with the diode: `led_test_teensy.png`; why it helps: `led_test_levels.png` (`figs_teensy.py`).
- **ESP32-C6 full wiring:** `led_test_esp32c6.png` (`fig_esp32c6.py`). Flashed and verified 28 Dec 16:30; the Teensy has a short on its 3.3 V and is going back.
- **Checked:** Uno, Teensy 4.1, ESP32-C6 and original ESP32 builds compile (`platformio.ini`). Uno pulses counted in the machine code: "0" 0.31 µs, "1" 0.81 µs. **Not yet run on a board.**
- **Photo of 28 Dec:** one assembled board, all 617 pixel places have an LED. Solder joints can't be judged from it.
