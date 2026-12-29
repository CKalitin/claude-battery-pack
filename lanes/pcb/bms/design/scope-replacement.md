# Can an ESP32-C6 replace the oscilloscope? (29 Dec 2026)
Asked by main-battery after Chris asked why a scope is needed (MB-56). **Judgement: yes for every limit in the plan, once the logger has passed its own check. No test is dropped.** ⚠️ Nothing built or tried yet; the crash timings are for firmware to confirm.

## What the C6 can see
- ADC: 83 kS/s with ESP-IDF (`soc_caps.h`), one sample every 12 µs, one converter, so one analog channel at full speed. Error at most ± 40 mV of 3.3 V after calibration (C6 datasheet, Table 5-6).
- Digital pins: edges timed to some microseconds.

## Measurements

| What | Limit | How | Enough? |
|---|---|---|---|
| X2 when the GV14 coil switches off (step 15) | B+ + 80 V = 92.8 V, about 68 V expected | ADC, 390 kΩ over 10 kΩ (1:40), 1 nF across the 10 kΩ | yes: about ± 1.6 V from the ADC, ± 2 V from 1 % resistors, against 25 V of margin. 1 nF gives 10 µs, against a kick of about 1 ms ⚠️ |
| GV14 contacts open after X2 rises | 12 ms, pack 25 ms | same channel, plus a digital pin on A1 | yes |
| Charger relay release, bounces included (35 a) | 20 ms | digital pins on CHG_RLY_EN and pin 30 | yes |
| Crash or hang to GV14_EN, CHG_RLY_EN, PRE_EN1 low (9, 21b (5)) | 1 ms, 0.3 s, 1.0 s | digital pins, start from J202 pin 6 | yes |
| DDSG, DCHG after a command (31) | 1 ms | digital pins, start from BQ_CS | yes |
| REG2 fall to 0.5 V (29) and its return (28 b) | 30 ms | ADC, 100 kΩ over 100 kΩ | yes |
| PUMP_RES under 0.5 V after a reset; hangpre on LOAD+ | 0.5 V; 45 ms | ADC through a divider | yes |
| No pulse at the K1101 coils (9) | none | already without a scope: the relay latches | yes |

## Loading and protection
- **X2:** 400 kΩ takes 0.2 mA at 70 V, against 230 mA in the coil. It doesn't change the kick.
- **C6 if the kick is higher than listed:** the pin reaches 3.3 V only at 132 V on X2. Above that the 390 kΩ limits the current: 0.2 mA at 200 V. The 100 V transistors are the part at risk, with a scope just as well.
- **GV14_EN, CHG_RLY_EN, PRE_EN1:** 1 MΩ in series at the probe tip. GV14_EN and CHG_RLY_EN have 100 kΩ to ground, PRE_EN1 10 kΩ and 100 kΩ in series next to a transistor base that needs about 0.6 V. A C6 pin that pulls up while it starts can then lift them to 0.3 V at most, so it can't switch an output on. Delay about 15 µs. Without the 1 MΩ it could: 45 kΩ inside the C6 against 100 kΩ gives over 2 V.
- **J202 pin 6 (5 V), BQ_CS, A1, pin 30 (12.8 V):** 100 kΩ or more in series, a divider for the 12.8 V ones.
- Ground: the C6 joins the same black ring as a scope's clip, and nowhere else.

## What it can't see
- **Spikes under about 20 µs on X2.** The coil's own suppressor sets the level for the whole kick, and that is what the limit is about. A shorter spike carries at most 0.23 A × 100 V × 20 µs = 0.5 mJ. ⚠️ Compare with the avalanche rating of BSZ146N10LS5.
- The upper transistor's gate voltage during the kick (`parts/gv14-driver.md` §5) and the USB plug-in peak (step 5). Neither is a pass or fail item in the plan; both need a real scope and stay "not measured".

## Before it counts: check the logger itself
1. Supply on the X2 divider at 12.8 V and at the supply's highest voltage: logger and multimeter agree within 3 %.
2. The C6 makes its own pulses of 100 µs, 1 ms and 0.3 s on another pin: it must measure each within 5 % and find the right peak.
3. Every record says whether it triggered and how many samples it holds. No trigger is "not tested", never a pass.

## To do
- firmware confirms or corrects the crash rows. Then pcb writes the logger, and it is reviewed before use.
- Parts: 390 kΩ, 10 kΩ, 100 kΩ, 1 MΩ, all 1 %, and 1 nF.
