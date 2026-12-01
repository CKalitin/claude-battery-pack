# Pixel: Inolux IN-PI20TAT5R5G5B (datasheet v1.3, 2024-06-03)

| | Inolux IN-PI20TAT5R5G5B ✓ chosen | Würth 1312020030000 |
|---|---|---|
| Datasheet | read | maker's server refused the download, **not read** |
| Current per colour | 5 mA (order code "5") | ⚠️ spec's 86 W full white implies ≈ 55 mA per pixel |
| 309 pixels full white | 309 × (15 + 1) mA = 4.9 A = 25 W; the eFuse stops it at 2.39-2.78 A | 86 W |
| DigiKey | active, in stock (2026-11-30), about half the price | active, in stock |
| Size | 2.0 × 2.0 × 0.65 mm | 2020 |

Facts from the datasheet: pins 1 VDD, 2 DOUT, 3 GND, 4 DIN; land 0.8 × 0.7 mm at ±0.65, ±0.60 (p 2, 0.5 gaps); VIH 0.7 VDD, VIL 0.3 VDD; IDD 1 mA typ; data 800 kHz, T ≥ 1.2 µs, reset > 80 µs, order G R B; 100 nF per pixel (p 7); 200 Ω-2 kΩ in series with the input (p 7); 80 °C max operating; **240 °C peak reflow**, 72 h after opening, bake 60 °C 24 h (tell the fab).

Consequences:
- Idle 309 mA = 1.5 W whenever the rail is on, before any light.
- **Power-up lights the blue die of every pixel** (p 1): 309 × (5 + 1) = 1.85 A until the first frame. Under the 2.39 A eFuse minimum, so it starts; firmware must send black at once (a frame is 309 × 24 × 1.25 µs = 9.3 ms).
- Input series R: the BMS has 100 Ω; the maker wants 200 Ω-2 kΩ → add 220 Ω at the first pixel ⚠️ check the edge with the 196 mm cable (320 Ω × ≈ 30 pF ≈ 10 ns, fine).
- Firmware cap: 10 W peak = 2.0 A − 0.31 idle = 1.69 A of light = 37 % of full white; 5 W typ = 0.69 A = 15 %.
- C on the 5 V rail: 309 × 100 nF = 31 µF + 2 × 22 µF = 75 µF (before derating); inrush at 0.89 V/ms ≈ 0.07 A ✓ (closes led-link §7).
- One chain: one dead pixel blanks the rest after it. Accepted, no second data pin on J5.
