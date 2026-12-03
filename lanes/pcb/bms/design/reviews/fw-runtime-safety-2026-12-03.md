# Review: lanes/firmware/fw/spec/runtime-safety.md (draft 0) against BMS rev C hardware
Reviewer: pcb's reviewer, 2026-12-03. Netlist: kicad-cli export of rev C bms.kicad_sch → /home/claude/pcb-work/fwspec-review/bms.xml. Nothing was written to the repo.

**Totals: 0 BLOCKER · 6 MAJOR · 8 MINOR · 4 NOTE.**

## MAJOR

**M1 · §2 CLOSING/CLOSED, §5 X1/X2, §4.4–4.5: "X2" is the coil-drive node, not the contact state.**
- Evidence: GV14_X2 = J204.2 (coil low side) = Q801 drain. R807 47 k feeds the Q803 gate (D802 18 V zener to GND, no gate-to-source resistor), and Q803 sinks SNS_GV14 on GPIO4. Nothing on the board senses the contacts.
- X2 falls within µs of GV14_EN high, before the contacts' ≤ 20 ms operate time. So "X2 low within 50 ms → CLOSED" only proves the coil is driven.
- An open coil (J204 unplugged or a broken lead) leaves X2 floating low through FET I_DSS and zener leakage. self-test.md G0 says the same.
  - In CLOSED: a coil-lead break reads as "closed" while the contactor is open, so X1 never trips. If the lead reconnects, the contactor re-closes with no precharge.
  - In READY: the same break fires §5 row X2, which forces SHUTDOWN for a fault that SHUTDOWN can't fix.
- Fix:
  - Rename X2 to "coil drive".
  - Add a continuous CLOSED check: PACK (LOAD+) < B+ − 1 V for 2 scans, or current inconsistent with the state → drop GV14_EN, E_DROP.
  - Before an E_X2 SHUTDOWN, run the G0b discrimination (DDSG forced off, plus LOAD+ and current) to tell an open coil from a shorted FET.
  - Keep the pump running ≥ 20 ms after GV14_EN goes high. Step 4 currently stops it at "X2 low".

**M2 · §3, §5 B1, §4 guard 2: the ALERT mask is not set the way the spec assumes.**
- Evidence:
  - Default Alarm Mask (0x926D) is not in the bq76952.md §7.3 OTP list.
  - TRM §13.3.4.1: default 0xF800, which includes MSK_SFALERT and MSK_PFALERT. It reloads at every BQ reset and on exit from CONFIG_UPDATE.
  - TRM p. 163: ALERT is the OR of the latched Alarm Status bits (0x62) and stays asserted until the host writes 1s back.
- Safety alerts fire when a threshold is first crossed, before any delay. A brief load sag below 2.78 V therefore pulls ALERT low and B1 opens at once. That defeats both the 2 s CUV delay and U1's 5 s ride-through.
- Guard 2 (ALERT high) can never pass unless firmware clears 0x62.
- Fix:
  - Write AlarmEnable 0x66 = 0xC000 (SSBC | SSA) after every BQ reset and after every config exit, or add 0x926D to OTP.
  - Clear 0x62 explicitly as part of fault clearing.
  - Name the bits B1 acts on.

**M3 · §2, R1b, U1, §8 Q-6: the inverter-off step can't happen on rev C.**
- Evidence: K1101 has the DNP flag set in the netlist.
- "Inverter off, then GV14" (U1, R1b) and "inverter off first (≤ 40 A), then open" (Q-6) are impossible on this board. The GV14 always breaks the full inverter current.
- Fix: add a K1101-absent branch that skips the inverter step and opens the GV14 directly, and size C1/U1 so the break stays ≤ the 400 A chart. Q-6 should state this.

**M4 · §6 / §3 "AC present": AC_SENSE reads the battery while the charger relay is closed.**
- Evidence: J206.5 → 100 k + 100 k → GPIO9, with 15 k to GND. ad-dividers.md §1: with the relay closed, the node is the battery bus.
- §3's "stale → treat as absent" can't see AC loss during CHARGING. The relay stays closed on a dead charger indefinitely, because the "full" rule needs stack ≥ 14.2 V.
- Fix:
  - Use AC_SENSE only while the relay is open.
  - While charging, if I < +0.5 A ⚠️ for 30–60 s and stack < 14.2 V: open the relay, re-read AC_SENSE, and re-close only if it reads present.

**M5 · §3 inputs: internal pull-ups the spec depends on are never stated.**
- Evidence: none of these inputs has an external pull-up in the netlist:
  - SNS_GV14 (GPIO4): Q803, open drain.
  - SNS_RLY (GPIO2): Q1003, open drain.
  - BQ_ALERT (GPIO10): open drain (OTP 0x82), behind R512 1 k.
  - INV_STATE (GPIO13) on K1101.8. inverter-remote.md describes a 10 k to 3V3, but it isn't in the netlist.
- Without pull-ups these inputs float, and the X1/X2 trips and B1 read garbage.
- Fix: R2 sets the internal pull-ups on GPIO2, 4, 10 and 13 at init and re-asserts them every loop, along with the outputs.

**M6 · §6 relay readback: a normal BQ charge stop becomes a latched fault.**
- Evidence: COV, OTC, UTC and OTINT all drop DCHG, so Q1002 opens the relay while CHG_RLY_EN is still high (CHG FET Protections A/B defaults 0x98/0xD5).
- SNS_RLY then disagrees with the command, and §6's "mismatch → open both, latched" fires. An ordinary end-of-charge or temperature stop latches a fault and opens the GV14.
- Fix: when Safety Status shows a CHG-FET protection (or Alarm Status XCHG is set), treat it as a charge stop. Latch only an unexplained mismatch.

## MINOR

- **m1 · §1 "Pull-downs at reset" (row is correct):**
  - Verified: R904 100 k on Q903's base, GPIO46 weak pull-down at reset, R801 and R1001 100 k, gate pull-downs R803 and R806 100 k. GPIO41 (MTDI) has IE only at reset, with no pull.
  - Problem: esp32-pinmap.md still says PRE_EN1 has "no external pull-down". That note is stale (pcb's file to fix).
- **m2 · §1 SHUTDOWN "REG1 off → ESP32 and buck off" is false with USB plugged in.**
  - Evidence: V_LDO is diode-ORed (D302 from the buck, D303 from USB VBUS) into U303 TLV1117. The ESP32 stays up through SHUTDOWN, finds the BQ dead (E_SPI), and keeps GPIO16 driving RST_SHUT high.
  - Fix: release RST_SHUT once SHUTDOWN is pending (Battery Status SDM), and handle "BQ absent, USB-powered" as its own state.
- **m3 · §1:** OTINT is enabled (Enabled Protections B 0x73) and drops both DDSG and DCHG, but the table leaves it out. Add the row.
- **m4 · §3 SH_OC:** the spec says "active-low only if the module pulls up". shunt-spi-translator.md says the module has R5 2.7 kΩ to +5 V (measured), polarity unknown. That gives ≈ 2.9 V high at GPIO14 through R707 10 k / R708 18 k. Fix: "pull-up present, polarity unknown → bench".
- **m5 · §3 NTC freshness window "0.1–3.2 V":** the ESP32-S3 ADC saturates near 2.9–3.1 V (calibrated range 0–2900 mV), so an open NTC (3.3 V) never reads above 3.2 V and is never detected. Fix: treat full-scale raw counts, or > 2.9 V (≈ −40 °C with the 33 k bias), as open.
- **m6 · §6 and T1, "box air (TH1301)":** TH1301 is the board NTC (BOARD_NTC_ADC, GPIO8). The box-air NTC (J209 / GPIO5) was retired on 2026-11-30. The 45/40 °C charge pause therefore reads board temperature, which includes heating from R911, the buck and the FETs. Fix: relabel it and have main-battery re-confirm the limit.
- **m7 · §4.2 band gate:** with ideal 10 Ω charging at 12.8 V, a healthy 0.5 mF bus reads 11.1 V and a 1 mF bus 8.1 V. The simulator gives 7.8 V and 6.9 V, presumably because of a pump turn-on delay of a few ms. If the real delay is shorter, the 0.5 mF bus reads above the B+ − 2 V edge and falsely latches E_PRE_OPEN. Fix: bench row 16a also records the real delay between the first pump edge and Q902 turning on.
- **m8 · §5 X1 vs BQ faults:**
  - Any DDSG drop (CUV, OTD, UTD, OTINT) shows as X2 high, so E_DROP is logged before B1 decodes the cause. Fix: decode Safety Status first so the right code is logged.
  - CUV recovers on its own at ≥ 3.04 V, and OTD at 55 °C. If GV14_EN is still high at that moment, the GV14 re-closes with no precharge. X1 dropping GV14_EN within 50 ms is the only guard; say so explicitly.

## NOTE

- **n1:** the §1 hardware layer exists only once the OTP is verified (self-test B1): Mfg Status Init FET_EN, FET_CTRL_EN, DSG FET Protections A/B 0xE4/0xE6 (include CUV, OTD, UTD), CHG FET Protections A/B 0x98/0xD5 (include COV, OTC, UTC). State that the §1 rows assume B1 passed.
- **n2:** R1 "far below the 75 ms pick-up": 75 ms is how long the pick-up current flows. The operate time is ≤ 20 ms. A 50 µs pulse is fine against either.
- **n3:** the 100 k NSS pull-up described in esp32-pinmap.md and shunt-spi-translator.md isn't in the netlist. With the ESP32 in reset, SH_NSS sits low through the TXU0304's ≈ 5 MΩ input pull-down. Harmless, but the docs are wrong.
- **n4:** GPIO47 (CHG_RLY_EN) and GPIO48 (INV_RESET) are in the VDD_SPI domain. They run at 3.3 V only because GPIO45 is strapped low. Keep that strap.

## Verified (netlist and datasheets)
- **GV14 driver:** GV14_EN = IO41 → U801 (VCC +5 V) → R802 1 k → Q801 (upper). DDSG → U802 (VCC BQ_REG2) → R805 100 Ω → Q802 (lower). D801 BAS116 runs from MID to the Q801 gate. Coil X1 = +BATT through F201 5 A T.
- **Charger relay:** CHG_RLY_EN = IO47 → U1001 (+5 V) → Q1001. DCHG → U1002 (REG2) → Q1002.
- **Precharge:**
  - PRE_EN1 = IO46 → R903 10 k → Q903 (R904 100 k) → Q901.
  - PRE_PUMP = IO44 (U0RXD) → R909 1 k → C903 10 nF → BAT54S → C904 → Q904 → Q902.
  - Then R911 10 Ω 5 W → LOAD_P.
- **Other ESP32 pins:** RST_SHUT = IO16 (R409 100 k pull-down, R511 1 k series). ALERT = IO10. SNS_GV14 = IO4. SNS_RLY = IO2. SH_OC = IO14. AC_SENSE = IO9 (ratio 15/215). IMD = IO1 (2.2 M + 2.2 M / 1.8 M / 200 k; R1311 is 1.8 M in the netlist). Shunt SPI: SCK IO37, MOSI IO36, NSS IO38, MISO IO35.
- **LOAD_P (board side of F202 2 A):** connects only to R408 → BQ PACK, D902, R911 and TP901. Q-7's "no ESP32 LOAD+ ADC" is correct.
- **PACK scan period 189 ms:** TRM §4.1.1 Table 4-2 (63 ms loop, PACK on every third loop). Power Config 0x2882 has LOOP_SLOW = 0 and CB_LOOP_SLOW = 0.
- **OTP values:**
  - CUV 55 → 2.78 V, delay 604 → 2.0 s, recovery 3.04 V.
  - COV 72 → 3.64 V, recovery 3.34 V.
  - OTC/UTC and OTD/UTD as stated in the spec.
  - Shutdown 2.60 V for 5 s.
  - DDSG/DCHG 0xAA, hi-Z in SHUTDOWN; REG2 is off in SHUTDOWN, so Q802 and Q1002 are held off by their gate pull-downs.
- **G0b:** with both Q801 and Q802 shorted, only F201 or a manual disconnect stops the coil. SHUTDOWN doesn't remove +BATT.
- **Other:** K1101 has the DNP flag. Shunt command 0x41, 8 bytes, CRC-8 (docs/tesla-shunt.md). GV14 operate ≤ 20 ms / release ≤ 12 ms (gv14-driver.md from GV141BAX.pdf). Pump release ≤ 6.5 ms (precharge-fets.md; not re-derived).

## Estimated, not measured
- R911 energy into a short: 14.6² / 10 × 0.5 s = 10.7 J (matches the spec).
- m7's band arithmetic.
- That an open coil floats X2 low, from leakage values (agrees with self-test.md).

## Not checked
- §8: GV14 break and carry charts, MRBF trip curve.
- Charger model and the 25 A C2 limit.
- Interface fuse ratings.
- How self-test drives DDSG as a GPO and restores it without CONFIG_UPDATE side effects.
- Which polarity (open or closed) of NTS-400P CN301 means inverter off.
- That the TRM default CHG/DSG FET protection masks actually stay at their defaults in the written OTP (relies on self-test B1).
