# Bench checks for bring-up (rev B, started 2026-11-30)

Each line is an assumption the simplification pass (simplification.md) leans on. Fill in the result and date.

## First: the GV14 and charger-relay interlock (E1, REG2)
- **Before OTP the coil cannot close, by design:** the BQ-side buffers (U802, U1002) run from BQ REG2, and REG2 is off until OTP sets REG12 Config REG2V = 5.0 V and REG2_EN = 1. Do not read this as a fault, and do not bridge REG2.
- **Residual after E1:** a +5V overvoltage (shorted buck) may turn the ESP32-side FETs on (Q801, Q1001) and kills the ESP32. The BQ still opens both outputs on any protection. It does not stop an unrequested close while the BQ sees no fault.

| # | Check | Pass if | If it fails |
|---|---|---|---|
| I1 | After OTP: REG2 at TP of C415, and U802/U1002 output high level | 4.5-5.5 V, gate drive ≥ 4.5 V | separate 5 V source for the BQ buffers |
| I2 | BQ in SHUTDOWN, then unpowered: GV14 and relay coils | both off, REG2 ≈ 0 V | stop, review |
| I3 | ⚠️ **Destructive, sacrificial board only:** no pack, GV14 replaced by a resistor load on a current-limited supply; force +5V to 7.5-8 V from a current-limited bench supply (it exceeds the 7.0 V buffer and 6 V LDO limits and will probably kill the ESP32 and U801). Run with the BQ off (REG2 off), then with REG2 on and a BQ fault active (DDSG and DCHG low) | coil load stays off both times | stop, review |

## The rest
| # | Check | Pass if | If it fails |
|---|---|---|---|
| 1 | MISO buffer removed: from a **cold start**, before OTP, the ESP32 writes MISO_REG1 blind, then sends SWAP_TO_SPI() 0x7C35 (SLUSE13B §14.3), then reads back. Repeat after OTP and a reset: does the OTP value apply without 0x7C35? | reads are valid with no buffer; keep R415 until proven | fit a buffer again in the next rev |
| 2 | Precharge mid-node bleed removed: LOAD+ with the contactor open, both channels off, board at 60 °C | LOAD+ stays below the 1 V "low" threshold | add a bleed on LOAD+ |
| 3 | Precharge self-test through LOAD+ (BQ PACK): P1, P2, P4, P3 order | a shorted Q901 or Q902 (bridged by hand) is reported | restore the mid-node sense |
| 4 | Schottky OR (D302, D303): +5V with USB only; VBUS with the pack on and no cable | +5V low enough that no output turns on (SS14 reverse leakage ≤ 0.2 mA at 25 °C, 40 V; 6 mA at 100 °C); VBUS not above 5.5 V | add a bleed, or put the mux back |
| 5 | VBUS hot plug, short and long cable, USB alone, no pack | LDO VIN < 6 V (ngspice 2026-11-30, 22 u / 1 R / 1 u: 5.17 V worst of four cables; VBUS 5.46 V). Note: plug-in charge ≈ 17 µF, above the USB 10 µF rule | clamp, or smaller bulk (9 µF gives 5.53 V in the same sim) |
| 5b | USB alone, no pack: flash, reset, run Wi-Fi. Measure +5V, BQ pins SCLK/MOSI/CS/ALERT/RST_SHUT, pack rails, GV14/relay gates | 3V3 stays in spec; +5V and B+ see only diode leakage; BQ pins ≤ 3.3 V (abs max VSS + 6, rail-independent, SLUSE13B 7.1); all outputs off | firmware holds SPI pins low with the BQ silent; add a bleed on +5V |
| 6 | 3V3 during Wi-Fi TX on USB 4.75 V | no brown-out (about 4.25 V into the LDO) | lower-drop diodes |
| 7 | TH1301 against a reference air sensor, board at full load | a fixed offset works for the thermostat | restore the box NTC connector |
| 8 | INV_STATE and LED_FLT on ESP32 internal pull-ups; pole B reads reliably at 73 µA | 1000 set/reset cycles with no bad read | external 10 k |
| 9 | INV_SET/RESET with no external pull-downs (DMN61D8L has 100 k inside) through power-up and brown-out | no coil pulse | fit pull-downs |
| 10a | **REQUIRED before the IMD alarm is armed: one-point calibration.** With a known-healthy pack, chassis lead on, AC and USB unplugged, store r0. Firmware keeps the alarm disabled (and says so) until a stored value exists. Why: the ±0.02 band is 25.6 mV at the ADC, below the 27.4 mV uncalibrated error sum (ad-dividers.md), so an uncalibrated threshold means nothing. R1311 = 1.8 M: nominal 0.3125 (the 2026-11-30 board file still says 2.2 M: 0.3529) | stored r0 within 0.02 of nominal for the fitted R1311 | wrong R1311, leakage, or a real fault: do not store, find it |
| 10b | Known faults: 2.2 MΩ chassis to the 0.25 node, then to 0.5 | both alarm (1.8 M limit: 2.92 and 11.5 MΩ) | calibration or threshold |
| 10 | Chassis ring on H201: resistance to the rear plate; IMD with the lead lifted | ≤ 1 Ω; firmware notices an open lead. Method to prove: 60 Hz on IMD_ADC while charging (C1305 attenuates it ≈ 7x: 26 k against 1.8 M, so ≈ 14 mV per volt of chassis AC). A 10 M GPIO resistor to CHASSIS does **not** detect an open lead at DC (it reads the same on board), only a change of capacitance | if not visible: second chassis lug or an isolated test source; decide then |
| 11 | Shunt OC flag polarity (unchanged open item) | known | — |
| 12 | GPIO44/43 (RXD0/TXD0) open: ROM log is not reachable without the pads | accepted; USB console only | — |
