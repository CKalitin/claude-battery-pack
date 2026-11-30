# Bench checks for bring-up (rev B, started 2026-11-30)

Each line is an assumption the simplification pass (simplification.md) leans on. Fill in the result and date.

| # | Check | Pass if | If it fails |
|---|---|---|---|
| 1 | MISO buffer removed: before OTP, the ESP32 writes MISO drive = REG1 blind, then reads back | reads are valid with no buffer | fit a buffer again in the next rev |
| 2 | Precharge mid-node bleed removed: LOAD+ with the contactor open, both channels off, board at 60 °C | LOAD+ stays below the 1 V "low" threshold | add a bleed on LOAD+ |
| 3 | Precharge self-test through LOAD+ (BQ PACK): P1, P2, P4, P3 order | a shorted Q901 or Q902 (bridged by hand) is reported | restore the mid-node sense |
| 4 | Schottky OR (D302, D303): +5V with USB only; VBUS with the pack on and no cable | +5V low enough that no output turns on (SS14 reverse leakage ≤ 0.2 mA at 25 °C, 40 V; 6 mA at 100 °C); VBUS not above 5.5 V | add a bleed, or put the mux back |
| 5 | VBUS hot plug, short and long cable | LDO VIN stays below 6 V (TPS2116 sim was 5.7 V; new network not simulated) | raise the damper or add a clamp |
| 6 | 3V3 during Wi-Fi TX on USB 4.75 V | no brown-out (about 4.25 V into the LDO) | lower-drop diodes |
| 7 | TH1301 against a reference air sensor, board at full load | a fixed offset works for the thermostat | restore the box NTC connector |
| 8 | INV_STATE and LED_FLT on ESP32 internal pull-ups; pole B reads reliably at 73 µA | 1000 set/reset cycles with no bad read | external 10 k |
| 9 | INV_SET/RESET with no external pull-downs (DMN61D8L has 100 k inside) through power-up and brown-out | no coil pulse | fit pull-downs |
| 10 | Chassis ring on H201: resistance to the rear plate; IMD with the lead lifted | ≤ 1 Ω; firmware notices an open lead or the check is added to service | — |
| 11 | Shunt OC flag polarity (unchanged open item) | known | — |
| 12 | GPIO44/43 (RXD0/TXD0) open: ROM log is not reachable without the pads | accepted; USB console only | — |
