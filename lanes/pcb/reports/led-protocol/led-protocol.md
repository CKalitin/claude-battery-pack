# One wire runs all 617 LEDs

The LED board has one data wire and no clock, and this explains how that works and what a microcontroller (MCU) needs to drive it. The protocol is called WS2812, or NeoPixel. The MCU sends a train of pulses, and **the width of each pulse is the bit**. Every LED takes the first 24 bits it sees as its own colour and passes the rest to the next LED. The timing is too fast for ordinary code, so the MCU normally uses a peripheral that makes pulses by itself: SPI, a timer with DMA, RMT on an ESP32, or PIO on a Raspberry Pi Pico.

![](fig/bits.png)

For our board one bit takes 1.2 µs, one LED 28.8 µs, and all 617 LEDs 17.8 ms. That allows about 55 new pictures a second.

## The LED reads a bit by timing the pulse

Every bit starts with the wire going high. The LED has its own small oscillator, and it measures how long the wire stays high. A fall after 0.2 to 0.4 µs is a 0. A fall after 0.7 to 1.0 µs is a 1. Between those two the result isn't guaranteed.

You can also picture it as one look at the wire, about 0.6 µs after the rising edge, in the middle of the bit. If the pulse was short, the wire is already low: a 0. If it was long, the wire is still high: a 1. For the original WS2812, people who measured the chip concluded that it works like this. The datasheets of our LED don't say how it decides or at what moment. They only give the allowed pulse widths, so the switch from 0 to 1 lies somewhere between 0.4 and 0.7 µs.

This is why no clock wire is needed. Each rising edge restarts the measurement, so a small error in one bit doesn't carry over to the next, and the MCU and the LED never have to agree on an exact speed.

The high time is strict and the low time is loose. If the MCU is late to start the next bit, the wire just stays low a little longer, and the LED waits. The low must last at least 0.8 µs after a 0 and 0.2 µs after a 1, and the whole bit may take 1.2 to 20 µs. If the MCU is late to end a pulse, a 0 turns into a 1 and the colour is wrong.

## Each LED takes 24 bits, green first

One LED needs three bytes: green, red, blue, in that order, each from 0 (off) to 255 (full). The highest bit of each byte goes first.

![](fig/pixel.png)

If a program shows red where you asked for green, it is sending red first. In most LED libraries the setting for our board is called GRB.

## The LEDs form a chain, not a bus

On a true bus such as I²C, every device hears the same wire and answers to its own address. Here every LED sits between two wires: data in and data out. The first LED keeps the first 24 bits. Everything after that it sends on through its output, with fresh, clean edges. The second LED then sees its own 24 bits first, and does the same.

![](fig/chain.png)

So an LED has no address. Its place in the chain decides which bits it gets. Because each LED rebuilds the pulses, the signal doesn't get weaker over 617 LEDs.

**The frame ends with silence.** When the wire stays low for long enough, every LED shows its new colour and gets ready to take 24 bits again. This low is called the reset. Our LEDs need at least 200 µs, and we send 300 µs. After that the wire can rest: each LED holds its colour until the next frame.

**Nothing comes back.** The MCU gets no reply and no error check. If one LED fails, those after it can freeze, stay dark or show wrong colours, and the MCU can't tell. To change one LED, you resend the data for every LED before it as well.

| | Wires | How a device is chosen | Reply |
|---|---|---|---|
| **WS2812** | data | place in the chain | none |
| **I²C** | clock, data | address | yes |
| **SPI** | clock, data out, data in, select | its own select wire | yes |
| **UART** | one each way | two devices only | yes |

## The MCU needs hardware that makes the pulses

A short pulse lasts 0.3 µs. On a 16 MHz Arduino Uno that is 5 clock cycles, and one interrupt at the wrong moment ruins it. The usual answer is to give the job to a peripheral, and to let DMA feed it. DMA is a unit that copies data from memory to a peripheral without the CPU.

![](fig/peripherals.png)

- **SPI:** send 4 fast SPI bits for each LED bit, 1000 for a 0 and 1110 for a 1. At 3.2 MHz each SPI bit is 0.31 µs. Only the data output is wired, and the clock pin stays unused. Many MCUs can do this, if their SPI can run at 3.0 to 3.3 MHz.
- **Timer with PWM:** run the timer at 1.2 µs per cycle, and let DMA load a new duty for each bit: 25 % for a 0, 75 % for a 1. This is common on STM32.
- **RMT, on most ESP32 chips:** this unit plays a list of levels and times. It was made for infrared remote controls and fits this protocol well.
- **PIO, on the Raspberry Pi Pico:** a tiny processor that only moves pins. A four-instruction program reads the colour bits and makes a short or long pulse for each.

Without such a unit, the CPU can time each pulse by counting its own instructions. This is called bit-banging. It works, but the CPU can do little else during a frame.

| For our 617 LEDs | Memory for a full frame | CPU during a frame |
|---|---|---|
| **Bit-banging** (Uno) | 1.9 KB | busy |
| **PIO and DMA** (Pico) | 2.5 KB | free |
| **SPI and DMA** | 7.4 KB | free |
| **Timer and DMA** (STM32) | 14.8 KB or more | free |
| **RMT** (ESP32) | 1.9 KB and a 4 KB buffer | refills the buffer |

The colours alone take 1,851 bytes, almost all of an Uno's 2,048. The test program for the Uno therefore works out each colour while it sends it. The timer needs a lot of memory because every single bit becomes a duty value of at least one byte. A smaller buffer, refilled in halves while it plays, avoids that. Our RMT code does this. The Adafruit library for the ESP32 doesn't, and takes 59 KB for a frame.

## A 3.3 V MCU also needs a level shifter

With a 5 V supply, our LEDs may need 3.5 V to see a high. An Uno gives 5 V. An ESP32 or a Pico gives 3.3 V, which often works but isn't guaranteed. A small buffer chip that runs from 5 V and accepts 3.3 V at its input fixes this. Only the first LED needs it, because each LED sends 5 V pulses to the next.

A resistor in series with the data wire damps ringing on the cable and protects the first LED's input. The grounds of the MCU and the LED board must be joined, or the LED has nothing to measure the pulse against.

![](fig/path.png)

## Our battery uses an ESP32-S3 with RMT and DMA

The BMS board drives the LEDs from an ESP32-S3. Its RMT unit runs at 0.1 µs per tick: 3 high and 9 low for a 0, 9 high and 3 low for a 1. DMA feeds it from a buffer that holds 1.2 ms of pulses, so a short delay from Wi-Fi doesn't disturb the picture. A buffer chip on the BMS lifts the signal to 5 V, and there is a 100 Ω resistor on the BMS and an 820 Ω one on the LED board.

The S3 has two SPI units for general use, and both are taken: one talks to the battery monitor chip, the other to the current sensor. This LED code hasn't run on a BMS board yet.

**The demo on the desk uses SPI with DMA instead.** It runs on an ESP32-C6, from its SPI2 unit at 3.2 MHz with data on GPIO 2. A 0 is high for 0.31 µs, a 1 for 0.94 µs, and a bit takes 1.25 µs, so a picture takes about 19 ms. The first test program used RMT through the Adafruit library, but its 0 was 0.4 µs long, right at the limit. The SPI version has driven all 617 LEDs since 28 December 2026. The pulse widths come from the settings in the code; nobody has measured them with a scope.

## Sources

- LED timing, voltage and chain: OPSCO SK6805-EC20 datasheets, revision A2 (2021) and A1 (2025). They differ slightly, and this report uses the stricter value of the two. Memory and frame times are calculated.
- RMT: [Espressif's RMT documentation](https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32s3/api-reference/peripherals/rmt.html), and our own firmware.
- How the WS2812 decides: [measurements by Tim (cpldcpu)](https://cpldcpu.github.io/2014/01/14/light_ws2812-library-v2-0-part-i-understanding-the-ws2812), for the original WS2812, not for our LED.
- PIO: [Raspberry Pi's WS2812 example](https://github.com/raspberrypi/pico-examples/tree/master/pio/ws2812).
- Timer and DMA on STM32: [a worked example by Tilen Majerle](https://github.com/MaJerle/stm32-ws2811-ws2812-ws2812b-ws281x-tim-pwm-dma-timer).
