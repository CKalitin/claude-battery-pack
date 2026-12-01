# LED board bring-up (draft, nothing built yet)

Use a bench supply, not the pack: 5.0 V, current limit as stated. `hw/led_map.csv` gives pixel number → row k, column j, position.

| # | Step | Expect |
|---|---|---|
| 1 | Unpowered: J1-1 to J1-3 resistance | not a short (caps charge) |
| 2 | J1 pin order against the cable and J205: 1 5 V, 2 DATA, 3 and 4 GND; F1 pin 2 to LED ground continuity, F1 pin 1 to J1-3 | match, before any power |
| 3 | 5.0 V, limit 2.5 A, DATA tied low through 1 kΩ | blue everywhere at first (datasheet p 1), ≤ 1.9 A; 5 V at the last pixel ≥ 4.5 V |
| 4 | Send all-black | ≈ 0.31 A (309 × 1 mA) |
| 5 | Pixel 1 only, then 2, ... walk the chain | one pixel at a time, in the order of led_map.csv; the first that stays dark marks the break |
| 6 | Red, green, blue each at 10 % | colour order G R B right |
| 7 | 37 % white (10 W cap) for 10 min, fan on | supply ≈ 2.0 A; hottest LED < 80 °C limit; 5 V droop between J1 and the far corner < 0.25 V |
| 8 | Scope DIN of pixel 1 with the 196 mm cable and 100 + 820 Ω | edges < 100 ns, low ≤ 0.3 VDD, high ≥ 0.7 VDD |
| 9 | With the real BMS: LED_EN on, data within 10 ms, then off | eFuse does not trip at switch-on |
