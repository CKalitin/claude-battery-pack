# Moved

The BMS firmware moved to `lanes/firmware/fw/` on 2026-12-03 (owner: firmware agent, agreed with pcb). Hardware design docs stay in `../design/`.

## Required by rev C1 (PCB-23, Chris "Decision: A", 2026-12-04)
- LED output limited to **5 W continuous** (1 A at 5 V); 10 W only in short bursts, until a bench test (2.45 A on +5V for 30 min, U301 TPS62933 < 125 °C) allows 10 W continuous. Not enforced by any firmware yet.

## Pending front-panel option C (main-battery, 2026-12-04; only if Chris picks C)
- Top pixel row k33 (10 pixels) becomes the 10-segment charge bar behind the moved slot; the matrix uses rows 0-32.
- Option D (617 px, ≤50 % lit): cap LED current on LED_IMON (GPIO5, ADC1_CH4, 0 dB) at 1.3 A continuous / 1.9 A bursts; bursts short (U301 junction). ⚠️ Bench: if SK6805s flash at power-up, 617 × 6 mA ≈ 3.7 A trips the eFuse at every enable: check, and if so soft-start (data low before EN, or dVdt cap).
