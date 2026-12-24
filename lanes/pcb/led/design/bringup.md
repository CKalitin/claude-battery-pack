# LED board bring-up (draft, nothing built yet)

Use a bench supply, not the pack: 5.0 V, current limit as stated. Board: REV C, 617 pixels. `../revc/led_map.csv` gives pixel number → row k, column j, position.

| # | Step | Expect |
|---|---|---|
| 1 | Unpowered: J1-1 to J1-3 resistance | not a short (caps charge) |
| 2 | J1 pin order against the cable and J205: 1 5 V, 2 DATA, 3 and 4 GND; F1 pin 2 to LED ground continuity, F1 pin 1 to J1-3 | match, before any power |
| 3 | 5.0 V, limit 2.5 A, DATA tied low through 1 kΩ | dark (both datasheets), ≈ 0.3 to 0.6 A; any light or more than 0.8 A: stop and note it; 5 V at the last pixel ≥ 4.5 V |
| 4 | Send all-black | ≈ 0.31 to 0.62 A (617 × 0.5 or 1 mA; `parts/led.md`), still dark |
| 5 | Pixel 1 only, then 2, ... walk the chain | one pixel at a time, in the order of led_map.csv; the first that stays dark marks the break |
| 6 | Red, green, blue each at 10 % | colour order G R B right |
| 7 | 15 % white (10 W cap) for 10 min, fan on | supply ≈ 2.0 A; hottest LED < 80 °C limit; 5 V droop between J1 and the far corner < 0.25 V |
| 8 | Scope DIN of pixel 1 with the 196 mm cable and 100 + 820 Ω | edges < 100 ns, low ≤ 0.3 VDD, high ≥ 0.7 VDD |
| 9 | With the real BMS: LED_EN on, data within 10 ms, then off | eFuse does not trip at switch-on |
| 10 | **IMD check, LED GND to chassis.** Bench supply at 14.6 V as the pack (current-limited), chassis and board as in the pack, IMD running. Inject a known resistor LED GND to chassis (steps: 100 kΩ, 10 kΩ, 1 kΩ, 100 Ω, then a short) and record the threshold and latch time | alarm latches; the threshold matches the IMD calculation ⚠️ (not derived here) |
| 11 | **IMD check, B+ to chassis.** Same, B+ to chassis through the same resistors, LED GND to chassis still connected at 1 kΩ | alarm latches before the second fault closes; contactor opens |
| 12 | Cross-mating: LED cable 2×2 plug offered to J203, J206 (2×3) and J204, J207, J208 (2×1), **unpowered** | by the Molex drawings it **can** enter column 1 of J203 and J206 without latching properly, and none of the 2×1 (corrected 2026-12-24, `../../bms/design/connector-pinout-check.md` section 4). Record what the real parts do; label the plugs either way |
