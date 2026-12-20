# Decoupling and filter-cap placement sweep, 2026-12-07 (Chris: "Are all decoupling capacitors placed close to their corresponding pins? Do a sweep check.")

Boards: BMS rev C1 + IMON (`bms/hw/bms.kicad_pcb`, commit 0521f8e7, the NextPCB NX-board16 set), LED REV C (`led/revc/led.kicad_pcb`, 48be3122, NextPCB NX-board17), flex (`flex/flex.kicad_pcb`: no capacitors or ICs, nothing to check).

Method:
- `skills/pcb-design/scripts/decap_sweep.py`: for every 2-pad capacitor with one pad on GND, the nearest IC pin on its other net. Pad centre to pad centre, so edge to edge is ≈ 0.5–1 mm less.
- `bms/hw/gen/decap.py` (the existing gate): for every IC supply pin, the nearest cap, with limit 3 mm.
- Targets: skills/pcb-design/references/layout.md. 100 nF ≤ 1 mm edge, 1 µF ≤ 3 mm, 10 µF ≤ 5 mm, bulk ≤ 15 mm. The datasheet's own guidance wins.

## BMS rev C1
Gate `decap.py`: **0 supply pins beyond 3 mm**. The 4 that are accepted:
- U401.34 BQ_REG2 C415 3.3 mm
- U303.2 LDO out C311 3.2 mm
- U701.8, the OE input, not a supply
- U501 module, which has its own decoupling; C501 at 2.2 mm

Full sweep (centre to centre):
```
C305    22u 16V  +5V                    -> U801.5      41.58 mm  GNDvia  1.33 mm
C306    22u 16V  +5V                    -> U801.5      39.79 mm  GNDvia  1.33 mm
C1003   100n 50V /AC_SENSE_ADC          -> U501.17     20.39 mm  GNDvia  0.92 mm
C1301   100n 50V /BOARD_NTC_ADC         -> U501.12     17.41 mm  GNDvia  0.92 mm
C1302   100n 50V /FLEX_NTC4_ADC         -> U501.6      16.45 mm  GNDvia  0.92 mm
C1303   100n 50V /FLEX_NTC5_ADC         -> U501.7      14.07 mm  GNDvia  0.92 mm
C404    220n 50V Net-(U401-VC1)         -> U401.15     10.35 mm  GNDvia  0.92 mm
C405    220n 50V Net-(U401-VC0)         -> U401.16      9.41 mm  GNDvia  0.92 mm
C303    4.7u 50V +BATT                  -> U301.3       6.89 mm  GNDvia  1.22 mm
C410    1u 50V   Net-(Q401-C)           -> Q401.2       6.22 mm  GNDvia  1.17 mm
C503    1u 50V   /5. MCU/EN             -> U501.3       5.24 mm  GNDvia  0.95 mm
C1206   10n 50V  /LED_IMON              -> U501.5       5.17 mm  GNDvia  4.90 mm
C1202   22u 16V  +5V                    -> U1201.4      5.00 mm  GNDvia  1.60 mm
C406    1u 50V   Net-(U401-BAT)         -> U401.47      4.99 mm  GNDvia  1.43 mm
C502    10u 16V  +3V3                   -> U501.2       4.36 mm  GNDvia  1.17 mm
C302    4.7u 50V +BATT                  -> U301.3       4.14 mm  GNDvia  1.22 mm
C414    1n 50V   /4. CELL MONITOR/DFETO -> U401.30      3.99 mm  GNDvia  0.92 mm
C1204   22u 16V  /LED_5V_SW             -> U1201.5      3.92 mm  GNDvia  1.73 mm
C412    1n 50V   /4. CELL MONITOR/TS1   -> U401.21      3.69 mm  GNDvia  1.23 mm
C415    2.2u 10V /BQ_REG2               -> U401.34      3.28 mm  GNDvia  0.92 mm
C413    1n 50V   /4. CELL MONITOR/TS3   -> U401.23      3.27 mm  GNDvia  2.44 mm
C307    47n 50V  Net-(U301-SS)          -> U301.7       3.18 mm  GNDvia  0.95 mm
C311    22u 16V  +3V3                   -> U303.2       3.17 mm  GNDvia  1.35 mm
C310    1u 50V   /3. POWER/V_LDO        -> U303.3       2.95 mm  GNDvia  1.17 mm
C1305   100n 50V /IMD_ADC               -> U501.39      2.85 mm  GNDvia  0.92 mm
C411    22n 50V  /4. CELL MONITOR/REGIN -> Q401.3       2.69 mm  GNDvia  0.92 mm
C1203   47n 50V  Net-(U1201-dVdt)       -> U1201.1      2.66 mm  GNDvia  2.52 mm
C408    4.7u 16V Net-(U401-REG18)       -> U401.24      2.59 mm  GNDvia  1.17 mm
C409    2.2u 10V /BQ_REG1               -> U401.35      2.57 mm  GNDvia  0.92 mm
C407    100p 50V Net-(U401-BAT)         -> U401.47      2.56 mm  GNDvia  1.18 mm
C603    10n 50V  VBUS                   -> U601.5       2.49 mm  GNDvia  0.93 mm
C802    100n 50V /BQ_REG2               -> U802.5       2.28 mm  GNDvia  0.92 mm
C801    100n 50V +5V                    -> U801.5       2.28 mm  GNDvia  0.92 mm
C1201   100n 50V +5V                    -> U1201.4      2.25 mm  GNDvia  1.18 mm
C501    100n 50V +3V3                   -> U501.2       2.21 mm  GNDvia  0.92 mm
C1205   100n 50V /LED_5V_SW             -> U1202.5      1.98 mm  GNDvia  0.92 mm
C702    100n 50V +5V                    -> U701.14      1.96 mm  GNDvia  0.92 mm
C701    100n 50V +3V3                   -> U701.1       1.96 mm  GNDvia  0.92 mm
C1002   100n 50V /BQ_REG2               -> U1002.5      1.89 mm  GNDvia  0.92 mm
C301    100n 50V +BATT                  -> U301.3       1.84 mm  GNDvia  1.00 mm
C1001   100n 50V +5V                    -> U1001.5      1.69 mm  GNDvia  0.92 mm
C904    100n 50V Net-(D901-K)           -> (no IC on net) 
C308    22u 16V  Net-(C308-Pad1)        -> (no IC on net) 
```
Reading it:
- **Decoupling (100 nF at each IC supply pin): all at 1.8–2.3 mm centre to centre**, i.e. adjacent (≈ 1 mm edge).
- **REG18 (C408, 4.7 µF) at 2.6 mm**: BQ76952 SLUSE13B §18.1 asks for "as close to the REG18 pin as possible". ✓
- **Buck TPS62933 (U301)**: HF input C301 at the pins (loop ≈ 1.8 × 0.8 mm) ✓. Bulk C302 at 4.1 mm and C303 at 6.9 mm, via the In2 plane (review N7). Output caps C305/C306 at 4.8 mm from L301 and 7.3 / 9.0 mm from U301 GND. Checked item by item against SLUSEA4D §12.1 in `pcb23-c1-buck-review.md` (rows 29–30 PASS).
- **eFuse U1201 IN (C1202, 22 µF) at 5.0 mm**: at the 10 µF ≤ 5 mm limit.
- **These are filter caps, not decoupling, and sit further away:**
  - cell-input RC filters C401–C405 (20 Ω / 220 nF) at 8–15 mm from U401 VC pins (judged "nothing to do" in phase-4 layout review);
  - BAT filter C406 (1 µF) at 5.0 mm;
  - ESP32 ADC filters C1003 / C1301–C1303 at 14–20 mm;
  - LED_IMON C1206 at 5.2 mm.
  - See the per-IC datasheet audit for whether any datasheet asks for these at the pin.
- C305/C306 show "→ U801" only because U801 is the nearest IC on +5V. Their job is the buck output (above).

## LED REV C
- 617 pixel caps (100 nF, one per SK6805-EC20): **582 within 2 mm, 33 at 2–3 mm, 2 at 3.0–3.2 mm** centre to centre of their own LED's VDD pin.
- Bulk C618/C619 (22 µF) at 4.8 mm.
- Each GND pad has a GND via within 0.8–1.5 mm, except C360 (2.6 mm) and C579 (3.2 mm), which reach GND through the pour.
