# Bench checks for bring-up (rev B, started 2026-11-30)

Each line is an assumption the simplification pass (simplification.md) leans on. Fill in the result and date.

## First: the GV14 and charger-relay interlock (E1, REG2)
- **Before OTP the coil cannot close, by design:** the BQ-side buffers (U802, U1002) run from BQ REG2, and REG2 is off until OTP sets REG12 Config REG2V = 5.0 V and REG2_EN = 1. Do not read this as a fault, and do not bridge REG2.
- **What the interlock is (review 4 L2): "ESP32 AND no fault", not two keys.** DDSG is high whenever the BQ sees no fault, so Q802 is on while the pack is awake and healthy. These single ESP32-side faults close the GV14 uncommanded, **without precharge**: Q801 drain-source or drain-gate short, U801 stuck high, GPIO41 stuck high, GV14_EN shorted to a high net, +5 V overvoltage. X2 shorted to GND energises the coil and nothing opens it; X2 to LOAD+ with a load attached puts the coil in series with that load (8.3-8.8 V at about 2 ohm against 8 V pick-up, reviewer) and nothing on the board stops it (pours now 1.25 mm away; keep the X2 lead from chafing on pack -).
- **E1 under +5 V overvoltage: NOT BOUNDED.** At about 14 V on +5V the LDO can fail short and **seven** lines reach the BQ: six SPI/control lines (1 k each) and BUTTON -> D404 -> TS2 **with no resistor** (next rev: 10 k between U501.20 and D404) (abs max VSS + 6 V). 1 k at the ESP32 end (about 8 mA per line) and 10 k in U301 EN limit it; BQ survival is not proven. I3 below must go to about 14 V, not 8 V, before anyone claims "the BQ still opens the coil".
- **TRM reading (SLUUBY2B, 2026-11-30):** Table 5-8 forbids 0x0093 DSG_PDSG_OFF, 0x0094 CHG_PCHG_OFF and 0x0097 FET_CONTROL when DDSG/DCHG are in that mode; **0x0095 ALL_FETS_OFF carries no such note**, but it is described only as disabling the four FET drivers, and section 6.7 says DDSG/DCHG report protection faults. So the TRM does **not** say DDSG goes low. Bench it; not enabled. RST_SHUT (section on SHUTDOWN): high for 1 s starts the sequence; the BQ waits FET Off Delay (default 0), disables its FETs, enters SHUTDOWN after Shutdown Command Delay (default 0; must exceed FET Off Delay), and then REG1/REG2 and DDSG are off. It is delayed while LD is above VWAKEONLD (LD is tied to VSS here). A low-to-high edge of RST_SHUT also exits soft shutdown and causes a partial reset, so a short pulse is not a shutdown. The recovery action (SNS_GV14 low with no command -> RST_SHUT high > 1 s) therefore looks valid but the ESP32 loses its rail: prove that the 1 s completes.

| # | Check | Pass if | If it fails |
|---|---|---|---|
| I1 | After OTP: REG2 at TP of C415, and U802/U1002 output high level | 4.5-5.5 V, gate drive ≥ 4.5 V | separate 5 V source for the BQ buffers |
| I2 | BQ in SHUTDOWN, then unpowered: GV14 and relay coils | both off, REG2 ≈ 0 V | stop, review |
| I3 | ⚠️ **Destructive, sacrificial board only:** no pack, GV14 replaced by a resistor load on a current-limited supply; force +5V in steps to about 14 V from a current-limited bench supply (it exceeds the 7.0 V buffer and 6 V LDO limits and will kill the ESP32, the LDO and U801). Run with the BQ off (REG2 off), then with REG2 on and a BQ fault active (DDSG and DCHG low) | coil load stays off both times | stop, review |

| I4 | REG2 independence in service: BQ turns REG2 off (REG12_CONTROL 0x0098), ESP32 pulses GV14_EN (50 us) with DDSG high | X2 stays high | REG2-to-+5V bridge: reject the board |
| I5 | ALL_FETS_OFF 0x0095 with DDSG in DDSG mode | record whether DDSG goes low | if yes, propose the two-key close sequence to Chris |
| I6 | Recovery: SNS_GV14 low with no command, RST_SHUT high > 1 s | BQ reaches SHUTDOWN, coil opens although the ESP32 rail drops | another path needed |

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
| 10a | **REQUIRED before the IMD alarm is armed: one-point calibration.** With a known-healthy pack, chassis lead on, AC and USB unplugged, store r0. Firmware keeps the alarm disabled (and says so) until a stored value exists. Why: the ±0.02 band is 25.6 mV at the ADC, below the 27.4 mV uncalibrated error sum (ad-dividers.md), so an uncalibrated threshold means nothing. R1311 = 1.8 M: nominal 0.3125 | stored r0 within 0.02 of nominal for the fitted R1311 | wrong R1311, leakage, or a real fault: do not store, find it |
| 10b | Known faults: 2.2 MΩ chassis to the 0.25 node, then to 0.5 | both alarm (1.8 M limit: 2.92 and 11.5 MΩ) | calibration or threshold |
| 10 | Chassis ring on H201: resistance to the rear plate; IMD with the lead lifted | ≤ 1 Ω; firmware notices an open lead. Method to prove: 60 Hz on IMD_ADC while charging (C1305 attenuates it ≈ 7x: 26 k against 1.8 M, so ≈ 14 mV per volt of chassis AC). A 10 M GPIO resistor to CHASSIS does **not** detect an open lead at DC (it reads the same on board), only a change of capacitance | if not visible: second chassis lug or an isolated test source; decide then |
| 11 | Shunt OC flag polarity (unchanged open item) | known | — |
| 13 | SPI: firmware at **500 kHz or less**; look at SCLK at U401.26 (1 k gives 33-55 ns edges est., TI gives t_R/t_F 30 ns) | CRC clean over temperature | lower clock or smaller resistors |
| 14 | PRE_PUMP static self-test (P1-P4) while LED data runs (pins 36 and 37 are adjacent) | no pump | bridge: reject |
| 12 | GPIO44/43 (RXD0/TXD0) open: ROM log is not reachable without the pads | accepted; USB console only | — |
| 15 | Pull F201, contactor open: board must be dead. Then with the contactor closed (load side fed): what stays alive, is the coil still held, R911 temperature (LOAD+ back-feeds +BATT through F202, R911 10 ohm, Q902/Q901 body diodes) | dead when open; behaviour recorded when closed (est. +BATT 10.7 V at 2.5 W) | firmware must detect it or the risk is accepted |
| 16 | Pull F202, boot and close command | firmware refuses to close. Today P1-P4 may pass: LOAD+ floats up and precharge "completes" | candidate: short precharge pulse (about 10 ms): with the inverter capacitors LOAD+ stays well below B+, with F202 open it reads full; timing and BQ 189 ms scan not proven |
| 17 | G-series, on a sacrificial board with a current-limited supply, 14.6 V through 1 k: AC_SENSE to BQ_DDSG, AC_SENSE to REG2, X2 to PRE_PUMP, BATT_IN to LOAD_IN, BATT_IN to +BATT | opens the contactor or refuses to close, no smoke; record what is destroyed | fault table |
| 18 | BQ SPI timeout (unplug SPI, or hold BQ in reset) while closed | both relays open at once (firmware: spec says CRC > 1 % over 10 s today, must be far faster) | firmware change before first close |
