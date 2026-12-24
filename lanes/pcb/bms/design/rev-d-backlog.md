# BMS rev D backlog (started 2026-12-03)

Changes found after rev C was frozen for fab. None blocks building rev C; each is either worked around in firmware or on the bench, or needs a bench result first. Collected here so a rev D starts from one list. Nothing here is decided: a rev D needs Chris's go.

| # | Change | Why (source) | Rev C workaround | Decide after |
|---|---|---|---|---|
| D1 | Pull-up to 5 V on SH_OC_5V before the R707/R708 divider | Shunt OC output is open collector; rev C has no pull-up on our side, so it relies on one inside the module ⚠️ (fw Q5, 2026-12-03) | Firmware ignores SH_OC if it reads low with no current | Bench: SH_OC level at zero current |
| D2 | Defined bleed on LOAD_P (e.g. 100 k to GND) | Node leakage 100 k–1 M puts an open F202 inside firmware's band gate (fw Q-7) | **Fitted on rev C by hand (2026-12-03):** 2512 100 k (RC2512FK-07100KL) flat across TP901-TP304, staked; reviewed (no blocker/major; FET leakage up to 15 µA at 70 °C could hold an open node at 1.5 V: bench 2, else 47 k) | Rev D: real 0603 footprint |
| D3 | K1101 fitted at the fab, or its function moved to a part the fab can place | Without K1101 the inverter starts during precharge and precharge can't finish (bench 16b, PCB-19) | Chris hand-fits K1101 with hot air | Lead time of K1101 at the fab |
| D4 | External pull-ups on SNS_GV14, SNS_RLY, BQ_ALERT, INV_STATE | Rev C relies on ESP32 internal pull-ups set at init (fw safety review M5) | hal_esp enables internal pull-ups | None: cheap, do it |
| D5 | NSS 100 k pull-up to 3V3 on the translator A side | Docs promised it; rev C omits it (fw safety review n3) | Harmless: module answers only clocked requests | None |
| D6 | Contact-state sense for the GV14 (e.g. LOAD+ comparator to an ESP GPIO, faster than the 189 ms BQ scan) | X2/SNS_GV14 shows coil drive, not contacts (fw safety review M1); LOAD+ only via BQ PACK | Firmware uses current and LOAD+ after a full scan | Bench timing of the close |
| D7 | AC_SENSE ahead of the charger relay | Reads the battery while the relay is closed, so AC loss is invisible while charging (fw safety review M4) | Firmware: low charge current → open relay → re-read | None |
| D8 | Lower J208 button wetting current only if a silver-contact button is ever used | ≈ 0.15 mA pressed; silver needs mA | Prototype uses the silver PV1F240SS (C07 final, cables rev M): watch for missed presses on the bench; gold-contact PV1 if it misbehaves | Bench: press reliability over the build |
| D9 | U303 LDO output cap C311: direct F.Cu ground to the LDO GND pin (now via the plane, 9.5 mm) | PCB-25 audit m1 (TI LDO layout section, layout-guidelines.md) | Works through the In1 plane | None: cheap |
| D10 | USB D+/D− as a 90 Ω pair, matched length, GND via beside each signal via, no B.Cu run over +BATT or a gap | PCB-25 m2 | Full speed (12 Mb/s) is insensitive at 15–21 mm | None |
| D11 | eFuse U1201 power path ≥ 1.5 mm (TI: 2× full load) | PCB-25 m3 | 0.8 mm F.Cu fine at the 2 A budget | None |
| D12 | Swap D1201 and C1204 so the output Schottky sits at U1201 OUT | PCB-25 m4 | 22 µF between them absorbs the cable energy | None |
| D13 | Fan output with its own switch and fuse, plus a speed (tachometer) input to the ESP32 | The inverter stops its fan in power saving mode, so a DC-only load gets no airflow, and nobody sees a failed fan (main-battery, 2026-12-24). Not from the coil line: `parts/gv14-driver.md` §12 | None on rev C; 175 A must stay survivable without airflow (main-battery's rule) | A fan version with the speed signal (Same Sky lists one, `-20`); a free GPIO; supply at 14.6 V against the fan's 13.2 V limit |
