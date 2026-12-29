# The WS2812 LED protocol: the length of each pulse is the bit, and each LED keeps the first 24 bits it sees

The protocol has no official standard name. Everyone calls it the **WS2812 protocol**, after the LED that made it common, or NeoPixel, which is Adafruit's brand name for the same thing. Our LED, the SK6805-EC20, speaks it too. Its datasheet gives no name, only a description: a "single-line" code that is "unipolar return-to-zero", meaning that every bit starts high and returns to low before the next one. It is not 1-Wire, a different protocol used by temperature sensors.

The desk demo's ESP32-C6 produces it with its **SPI2** peripheral. The final BMS, on an ESP32-S3, uses the **RMT** peripheral.

## One bit

There is one data wire and no clock wire, so the LED takes its timing from the rising edge, the moment the voltage goes from low to high. Each rising edge starts a short wait, timed by an oscillator inside the LED. When the wait ends, the LED reads the wire. If it is still high, the bit is a 1. If it has already dropped, the bit is a 0.

![](fig/bits.png)

*Five bits from the BMS. The dots use the original WS2812's 0.6 µs.*

Your 0.6 µs is right for the original WS2812 family, whose answer flips from 0 to 1 between 0.56 and 0.63 µs. Our LED's datasheet doesn't give that moment. It gives limits instead: the high part of a 0 may last at most 0.4 µs, and the high part of a 1 must last at least 0.7 µs. So the LED decides somewhere between the two, and pulses that end outside that gap are read correctly.

![](fig/window.png)

*When the pulse may end. The black lines are the BMS's pulses, 0.3 µs for a 0 and 0.9 µs for a 1.*

The 1.2 µs between rising edges is the shortest our LED allows, and the longest is 20 µs. The microcontroller may therefore start a bit late, but not early. Every edge restarts the wait, so a small timing error in one bit is gone by the next.

## Which bits belong to which LED

One LED needs 24 bits: eight for green, eight for red and eight for blue, highest bit first. Each group of eight is a brightness from 0 to 255.

The LEDs are not all connected to the same wire, so this is a chain and not a bus. The microcontroller's wire ends at LED 1. A second wire runs from LED 1's output to LED 2's input, and so on to LED 617. LED 2 sees only what LED 1 sends it.

So there isn't one long buffer that takes a bit in and pushes a bit out. LED 1 simply counts. It stores the first 24 bits and holds its output low while it does so. From bit 25 onwards it stores nothing and repeats every bit on its output. It doesn't wait for the rest of the message: each bit goes on to LED 2 as it arrives, at most 0.5 µs later.

![](fig/boundary.png)

*The moment LED 1 is full. The delay is drawn as 0.3 µs; the datasheet gives only the maximum. The lower wire shows each pulse as it leaves LED 1's pin.*

The edges into LED 1 are rounded because the wire and LED 1's input act as a small capacitor. The signal has to charge and discharge it through a resistor on the LED board, 820 Ω, so the voltage climbs and falls gradually.

LED 1 doesn't pass that rounded pulse on. It makes a new one of the right length with its own output, so each pulse starts sharp again and damage doesn't build up along the chain. The wire to LED 2 is a small capacitor too, so in reality its edges are also a little rounded. But it is much shorter and has no resistor in it, so the drawing leaves that out.

LED 2 follows the same rule. The first 24 bits that reach it are bits 25 to 48 of the original message, and it keeps them without knowing that anything came before. No LED knows its position, and the message contains no addresses. Order alone decides who gets what.

![](fig/chain.png)

*Three LEDs receiving two pictures. Each box is 24 bits. Every wire carries one box fewer than the wire before it.*

## The wait period

A full LED would go on repeating forever, so something must tell it to start counting again. That is the wait period you asked about. When the wire stays low for long enough, every LED does two things: it puts its stored 24 bits on show, and it sets its count back to zero. This is called the **reset**.

Our LED needs a pause of at least 200 µs. A pause between 20 µs, the longest allowed bit, and 200 µs is undefined. In the middle of a picture it could act as a reset, and the remaining bits would then start again at LED 1.

The whole board changes almost together, because LED 1's wire also carries everyone else's bits and goes quiet only after the last one. For 617 LEDs the message is 617 × 24 = 14,808 bits. At 1.2 µs each that is 17.8 ms, and with the BMS's 300 µs reset it allows at most 55 pictures per second.

## What the microcontroller needs

It needs one output pin and nothing to receive with, since the LEDs never answer. The hard part is timing. For 18 ms, every pulse must end on the correct side of a gap only 0.3 µs wide, with no long pause. If software switches the pin itself, the processor can do nothing else, and one interruption can spoil a pulse.

So the job goes to a **peripheral**, a circuit inside the chip that runs beside the processor. It must time the pin in steps of about 0.3 µs or finer, and it must never run out of data. The second usually means **DMA** (direct memory access), hardware that copies data from memory to the peripheral without the processor. Neither chip has a peripheral made for WS2812, so each board borrows one built for something else.

![](fig/peripherals.png)

*Two ways to make the same 1 and 0.*

**Desk demo: SPI2 with DMA.** SPI is an ordinary serial port that sends bits from memory on a data pin, in step with a clock pin. Here the clock pin isn't connected. Each SPI bit lasts 0.3125 µs, and four of them make one LED bit: 1110 looks like a 1 and 1000 looks like a 0. The cost is memory, 7,404 bytes per picture. This has worked on the real LED board since 28 December 2026.

**Final BMS: RMT with DMA.** RMT stands for Remote Control Transceiver, and it was built to send infrared remote-control signals. Its memory holds a list of levels and durations, here counted in ticks of 0.1 µs, so a 1 is simply "high for 9, low for 3". The demo's SPI method isn't available here, because other chips already use the S3's two general SPI units.

RMT has one weak point. Each LED bit takes 4 bytes in the list, or about 59 kB for the whole picture, so the buffer holds only about 1,000 bits and the processor refills it half at a time. Half is 500 bits, or 0.6 ms. If the processor is later than that, RMT sends the old contents again, and LEDs show wrong colours. This firmware hasn't run on hardware yet, so test that first, with the rest of the BMS busy.

On paper, both boards' pulses and resets are inside the datasheet's limits. Nobody has yet put an oscilloscope on either board. The place to look is LED 1's input, after the series resistors, which round the edges: a 0 should be high for less than 0.4 µs and a 1 for more than 0.7 µs.

## Why the demo's LEDs run at 4.5 V

Timing is half of what LED 1 needs. The other half is a voltage it recognises as high. It has no fixed number for that: it compares the data wire with its own supply, and calls the wire high only above 70% of that supply. So a lower supply also lowers the voltage the data wire has to reach.

An ESP32 pin gives 3.3 V. With the LEDs on 5 V, LED 1 needs 70% of 5 V, which is 3.5 V. The pin can't reach that, so nothing guarantees that LED 1 sees the pulses. With the LEDs on 4.5 V, it needs 70% of 4.5 V, which is 3.15 V. Now 3.3 V is enough, with 0.15 V to spare. That is why the demo's supply is set to 4.5 V.

![](fig/voltage.png)

*The voltage LED 1 needs, and the voltage it gets.*

The BMS solves it from the other side. Its LEDs stay on 5 V, and a buffer chip raises the data signal from 3.3 V to 5 V. Either way only LED 1 needs this care, since each later LED is driven by the one before it, which runs on the same supply.

## Sources

- Datasheets for our LED, both by Opsco: SK6805-EC20-001, rev. A1, 2025, and SK68XX-EC20, rev. A2, 2021 (in Chinese). Where they differ, this report uses the stricter limit.
- When the original WS2812 decides: measured by Tim, author of the light_ws2812 library, in [Understanding the WS2812](https://cpldcpu.github.io/2014/01/14/light_ws2812-library-v2-0-part-i-understanding-the-ws2812), 2014.
- [Espressif's RMT documentation](https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32s3/api-reference/peripherals/rmt.html) for the ESP32-S3: RMT's purpose, its list format, and what a late refill does.
- The two boards: our own firmware and circuit. Waveforms, picture times, memory sizes and voltages are calculated, not measured. The NeoPixel brand, how SPI and DMA work, and the output voltages of the ESP32 and the LEDs are general knowledge.
