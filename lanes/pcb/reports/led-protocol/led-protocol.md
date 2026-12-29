# WS2812 needs one wire because every rising edge restarts the clock

You asked what protocol the LED board speaks and what a microcontroller (MCU) needs to speak it. It is WS2812, also sold as NeoPixel, and it does something that looks impossible at first: it sends data down a single wire with no clock, to 617 LEDs in a row, and none of them has an address.

The trick is that every bit brings its own clock edge. A bit is a frame 1.2 µs long, and it always starts with the wire going high. That rising edge tells the LED to start timing. About 0.6 µs later, halfway through the frame, it looks at the wire. If the wire is still high, the bit is a 1. If it has already dropped, the bit is a 0. Then the LED waits for the next rising edge and starts over.

![](fig/read.png)

The look at 0.6 µs was measured on the original WS2812, while the datasheets for our LED, the SK6805-EC20, give only the pulse widths.

The pulses are too short for ordinary code, so a hardware unit inside the MCU makes them, and DMA feeds it from memory with little work for the CPU. The demo on your desk uses the SPI unit of an ESP32-C6. The battery's own board, the BMS, uses the RMT unit of an ESP32-S3.

## Starting a bit late is harmless, ending it late isn't

Because the LED starts over on every bit, timing errors never add up. A UART (serial port) receiver has to stay in step for almost ten bits after one start edge, so the two clocks may differ by only about 5 %. A WS2812 receiver only has to stay in step for 0.6 µs, so a cheap oscillator inside the LED is good enough.

It also means the MCU may pause between two bits. If the next bit starts 0.5 µs late, the wire stays low 0.5 µs longer, and the LED waits. Its timer starts at the edge, whenever the edge comes, so the late bit is read correctly.

![](fig/late.png)

The falling edge has no such freedom, because it carries the data. A 0 should fall 0.3 µs after it rises. If it falls 0.4 µs late, the wire is still high when the LED looks, and the 0 becomes a 1. That LED then shows a wrong colour until the next picture.

The datasheets say how much error the falling edge may have. A pulse of 0.2 to 0.4 µs is always read as a 0, and one of 0.7 to 1.0 µs always as a 1. Between them the result isn't guaranteed, which fits a look at about 0.6 µs. The BMS sends 0.3 and 0.9 µs, so each pulse can be 0.1 µs too long or too short and still be safe.

![](fig/windows.png)

The wait for the next edge has a limit too. From one rising edge to the next may take 1.2 to 20 µs. After 200 µs of low, the LEDs take it as the end of the picture. Between those two the datasheets promise nothing, so the MCU should avoid it.

## Each LED takes 24 bits, green first

Once the LED can read a bit, a colour is 24 of them in a row: one byte each for green, red and blue, from 0 (off) to 255 (full). The highest bit of each byte goes first. At 1.2 µs a bit, one LED takes 28.8 µs.

![](fig/pixel.png)

Green comes before red, so a program that shows red where you asked for green is sending the bytes in the wrong order.

## The LEDs form a chain, so none needs an address

The LED counts bits, and that count replaces the address. Each LED sits between two wires, data in and data out. The first LED keeps the first 24 bits it receives and sends everything after them out to the second. The second LED therefore sees its own 24 bits first and does the same, so the place in the chain decides which bits an LED gets.

![](fig/chain.png)

Every LED must also know when to start counting from zero again, and a long low tells it. This low is called the reset. It has to last at least 200 µs for our LEDs, which is far longer than any pause between bits. After it, every LED shows its new colour and holds it, so the wire can rest until the next picture.

An LED sends the pulses on with fresh, clean edges, so the signal doesn't fade over 617 LEDs. The price is that every bit passes through every earlier LED. If one LED fails, those after it can freeze, go dark or show wrong colours, and the MCU can't tell, because no wire leads back. A full picture is 617 × 28.8 µs, or 17.8 ms, and with the reset that allows about 55 pictures a second.

You asked about a bus, and this is where the WS2812 differs from one. On a bus such as I²C, every device hears the same wire and answers to its own address.

| | Wires | How a device is chosen | Reply |
|---|---|---|---|
| **WS2812** | data | place in the chain | none |
| **I²C** | clock, data | address | yes |
| **SPI** | clock, data out, data in, select | its own select wire | yes |
| **UART** | one each way | two devices only | yes |

## The demo uses SPI and the BMS uses RMT

The MCU may start a bit late, but it must end a pulse within about 0.1 µs of the right moment. That is one or two clock cycles on a 16 MHz Arduino Uno, and one interrupt at the wrong time ruins it. So the job goes to a peripheral, a hardware unit that makes the pulses by itself. DMA, a second unit, copies the data to it from memory while the CPU does something else.

![](fig/peripherals.png)

**The demo on your desk uses SPI.** SPI normally sends bits together with a clock. We leave the clock unconnected and use only the data output, at 3.2 million bits a second, so each SPI bit lasts 0.31 µs. Four of them make one LED bit: 1110 is high for 0.94 µs and is a 1, and 1000 is high for 0.31 µs and is a 0. The LED bit is then 1.25 µs long, slightly more than on the BMS. All of this is within the limits, though the 1 is only 0.06 µs from its upper one. This is the SPI2 unit of the ESP32-C6, with data on GPIO 2, and it has driven all 617 LEDs since 28 December 2026.

**The BMS uses RMT.** This unit was made for infrared remote controls, and it plays a list of levels and times. Our list counts in ticks of 0.1 µs: 9 high and 3 low for a 1, 3 high and 9 low for a 0. The CPU writes the list into a buffer that holds 1.2 ms of pulses, a half at a time, and DMA plays it out. A short delay from Wi-Fi therefore doesn't disturb the picture. The BMS can't use SPI for this, because the ESP32-S3 has two SPI units for general use and both are taken: one talks to the battery monitor chip, the other to the current sensor.

The SPI version has lit all 617 LEDs on the real board. The RMT version hasn't run on a BMS yet. Nobody has measured the pulses of either with a scope, so the widths here are the settings in our code.

## Other microcontrollers have other ways to make the pulses

An STM32 often uses a timer: one cycle lasts 1.2 µs, and DMA loads a new pulse width for every bit. A Raspberry Pi Pico has PIO, tiny processors that only move pins, and four instructions are enough for this protocol. An MCU with neither can count its own instructions, which is called bit-banging, but its CPU can then do little else. The methods differ most in memory:

| For our 617 LEDs | Memory for one picture | CPU while sending |
|---|---|---|
| **SPI and DMA** (our demo) | 7.4 KB | free |
| **RMT and DMA** (our BMS) | 1.9 KB and a 4 KB buffer | refills the buffer |
| **PIO and DMA** (Pico) | 2.5 KB | free |
| **Timer and DMA** (STM32) | 14.8 KB or more | free |
| **Bit-banging** (Uno) | 1.9 KB | busy |

The colours alone take 1.9 KB. SPI needs four times that, because every LED bit becomes four.

## A 3.3 V signal is too weak for a 5 V LED

Pulses with the right timing must also have the right voltage. The LED is only sure to see a high at 70 % of its supply voltage, so with a 5 V supply it may need 3.5 V. An ESP32 gives 3.3 V, which often works but isn't guaranteed.

The BMS fixes this with a level shifter, a small buffer chip that takes 3.3 V pulses in and sends 5 V pulses out. Only the first LED needs it, because each LED sends full pulses to the next. The demo has no such chip. Its supply is set to 4.5 V, so the LED needs only 3.15 V, and 3.3 V is just enough.

![](fig/path.png)

A resistor in series with the data wire damps ringing on the cable. The LED maker suggests about 500 Ω. We have 100 Ω on the BMS and 820 Ω on the LED board. The grounds of the two boards must be joined as well, or the LED has nothing to measure the pulse against.

## Sources

- LED timing, voltage and chain: OPSCO SK6805-EC20 datasheets, revision A2 (2021) and A1 (2025). They differ slightly, and this report uses the stricter value of the two. Memory, picture times and the UART limit are calculated.
- When the WS2812 looks at the wire: [measurements by Tim (cpldcpu)](https://cpldcpu.github.io/2014/01/14/light_ws2812-library-v2-0-part-i-understanding-the-ws2812), for the original WS2812.
- RMT: [Espressif's RMT documentation](https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32s3/api-reference/peripherals/rmt.html), and our own firmware.
- PIO: [Raspberry Pi's WS2812 example](https://github.com/raspberrypi/pico-examples/tree/master/pio/ws2812).
- Timer and DMA on STM32: [a worked example by Tilen Majerle](https://github.com/MaJerle/stm32-ws2811-ws2812-ws2812b-ws281x-tim-pwm-dma-timer).
