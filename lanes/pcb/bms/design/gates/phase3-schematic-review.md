# Phase 3 gate: BMS schematic review (independent)

**Reviewer:** `pcb-review-schematic` (Opus, fresh context: artifacts, datasheets and the pcb-review skill only). **Date:** 2026-11-29.
**Board:** BMS board, rev A, git **69b7b78** (`lanes/pcb/bms/hw/bms.kicad_sch` + 12 sheets; spec `hw/gen/s*.py`). 4 layers, 1.6 mm (intent §6): no stack-up-dependent verdicts in this review.
**Criteria:** datasheets in `design/datasheets/` (named per finding), `intent.md` (signed off 2026-11-29), `decisions.md` B1–B12, owner rules in `CLAUDE.md`, `owner-style-chris.md`. In-house thresholds are labelled as such.
**Method:** every IC pin and every value re-derived from the datasheet (pin tables, abs max, equations); every B+ → GND path in SHUTDOWN summed; every actuator traced from GPIO/BQ pin to coil in reset, blank-BQ, dead-5 V and USB-only states. Rendered pages checked at 50–110 dpi. kicad-happy run and each finding judged (§9). Netlist = spec is taken as proven (brief).
After 69b7b78 the author committed d021d93 (Mini-Fit MPN format 0039301022 etc., 301k → Panasonic ERJ-2RKF3013X). Both are correct fixes; nothing below depends on them.

## 0. Verdict
**0 BLOCKER, 2 MAJOR, 5 MINOR, 13 NOTE.** 71 items judged, 2 failed at MAJOR and 5 at MINOR level; 8 areas not judged (§10).
The circuit is sound: every IC is wired to its datasheet, both hardware ANDs and the precharge time limit hold with no firmware, and the sleep sum is 4.7 µA typical. The two MAJORs are about how the board is used and connected, not the copper: a bring-up instruction that breaks a BQ76952 abs max, and a connector change that hasn't reached the harness contract. Fix both before ordering. The design is ready for layout once M2's pin maps are agreed with main-battery.

| # | Rank | One line |
|---|---|---|
| M1 | MAJOR | The OTP bring-up note on sheet 4 powers TP_BAT only. That leaves REGIN unpowered, so REG1 reads 0 V, and the note then says to overdrive REG1 with 3.3 V. That is 3.0 V over the REG1 abs max (V_REGIN + 0.3 V) on the one IC that holds the protections in OTP. |
| M2 | MAJOR | All harness headers became Mini-Fit Jr 5569 (2×1 / 2×2 / 2×4, 30 µ" gold), but `spec/interface.md`, `docs/harnesses.md`, `decisions.md` B2, `intent.md` §3/§6 and `parts/connectors.md` still say Micro-Fit 3.0 1×N. As specified, the harnesses won't mate. |
| m1 | MINOR | SN74LV1T34DBVR carries two Value strings, which splits one MPN into two BOM lines (4 + 2). |
| m2 | MINOR | SNS_GV14 / SNS_RLY need the ESP32 internal pull-up. Only the sheet notes say so; `esp32-pinmap.md`, the firmware's table, doesn't. |
| m3 | MINOR | The sleep budget table (`parts/README.md`) still omits the 2 × BSS138 I_GSS and the TS2-path ESD leakage (R8 of the phase-1 recheck): summed maximum 10.9 µA, not 10.6 µA. |
| m4 | MINOR | Root sheet: the blocks are tiny on A2, there is no pack-voltage boundary and no link to the review documents (owner style). |
| m5 | MINOR | The PDF page order isn't the sheet order (1, 2, 3, 6, 4, 7, 13, 5, 8–12). |

---

## 1. MAJOR findings

### M1. The OTP bring-up note breaks the BQ76952 REG1 abs max and can't power the ESP32
- **Where:** sheet 4 (CELL MONITOR), the note under the BAT block: "board only, J1/J3 unplugged. 11.3 V / 100 mA → TP_BAT and TP_VC16 … if TP_REG1 stays 0 V, overdrive with 3.3 V (≤ 3.6 V)". Also `parts/bq76952.md` §7.2 step 2, decisions **B12**, intent §8 ("REG1 (also the B12 overdrive fallback)") and intent §4 OTP row ("10–12 V on BAT and VC16 (test pads)").
- **Rule and source:** BQ76952 SLUSE13B §7.1: REG1 input range is VSS − 0.3 V to **min(VSS + 6 V, V_REGIN + 0.3 V)**; BREG minimum is **max(VSS − 0.3, V_REGIN − 0.3)**. REGIN comes only from the REG0 NPN (Q401), and Q401's collector is fed from **+BATT** through D402/R410 (sheet 4 spec: `sh.conn("+BATT", (sh.d_col, 1))`), not from BQ_BAT.
- **Computed effect:**
  1. With the supply on TP_BAT and J3 unplugged, +BATT = 0 V, so the Q401 collector is unpowered → REGIN = 0 V → REG1 = 0 V whatever the REG0 default is. The note's own check therefore always "fails".
  2. The note then has 3.3 V applied to REG1 with REGIN = 0: **3.0 V over** the REG1 limit (0.3 V). Current flows from REG1 into REGIN, and BREG (0 V through R411) ends up 2.7 V below its minimum. The part at risk is the BQ7695204, the only part that holds the protections in OTP.
  3. The buck's VIN is +BATT = 0 V, so overdriving REG1 (= buck EN) powers nothing. The ESP32 can only run from USB-C, which the note doesn't mention.

  `bq76952.md` §7.2 step 1 is right (11.3 V to **J3-1** and TP_VC16), so the sheet note contradicts the audit. The overdrive in step 2 is wrong in both places. Since USB-C was added (J10 → TPS2116 → LDO), the fallback isn't needed: the BQ talks SPI with REG1 off (digital I/O from REG18, MISO through U402 at V_IH 1.42 V).
- **Fix (by type of run):**
  - Schematic note on sheet 4: "11.3 V / 100 mA to J3-1 (B+) and TP_VC16, − to TP_GND. TP_BAT ≈ 10.5 V (window 10–12 V). If TP_REG1 is 0 V, power the ESP32 from USB-C and write REG0 Config / REG12 Config over SPI. **Never drive TP_REG1** (abs max V_REGIN + 0.3 V)."
  - Same text in `bq76952.md` §7.2 step 2. Rewrite B12's fallback as "USB-C powers the ESP32", and change intent §4 (OTP row) and §8 (TP_REG1 = probe only).
  - TP_REG1 stays as a probe point. Silk "REG1 probe".
- **To do.**

### M2. The connector family changed on the board but not in the harness contract
- **Where:** sheet 2 (J2–J9: Molex 5569 Mini-Fit Jr right angle 39-30-1022 / -1042 / -1082, gold, pegs; Chris 2026-11-29 "mini fits for everything", commit ed5ba52) against:
  - `spec/interface.md` l. 60: "Micro-Fit 3.0, 43650 right-angle on the board, 43645 on the cables", J3 1×4, J5 1×3, J6 1×3;
  - `docs/harnesses.md` l. 68–80 (main-battery): "J3 is 43650-0400 (1×4)", Micro-Fit crimps, insulation ≤ 1.85 mm;
  - `decisions.md` **B2**: Micro-Fit 3.0, with "Mini-Fit Jr (2.8× area)" recorded as the loser;
  - `intent.md` §3 ("Micro-Fit 3.0 unless noted") and §6 (≤ 12 mm with mated plugs, tails ≤ 2.5 mm);
  - `parts/connectors.md` §1–4 (Micro-Fit audit; Mini-Fit appears only as the J2 option, flagged "✗ over the 12 mm limit").
- **Rule and source:** CLAUDE.md "spec/interface.md is the single source of truth for shared numbers … pcb writes spec/requests/…"; the owner's rule to document every exploration (losing option, sources, traps); intent §6 envelope. Molex 55690002-SD (`039300020_sd.pdf`): 39-30-10**x2** = 5569-xxA2**G**-210, **30 µ" select gold**; 13.8 mm mated height; tails 3.6 ± 0.76 mm below the seating face.
- **Computed effect:**
  - A harness built to the contract (Micro-Fit 3.0 mm, 1×4/1×3/1×2) **cannot mate** with the 4.2 mm 2×2/2×1 headers.
  - Pin-1 geometry differs: in a 2×2, J3-2 LOAD+ now sits beside J3-4 CHASSIS.
  - J5 gains a fourth pin (second GND) and J6 an unused pin 4, neither of which is in any harness table.
  - Envelope: 13.8 mm mated is over the 12 mm in intent §6 (main-battery lowered the board 2 mm for J2 only, harnesses.md H1). Tails up to **2.76 mm** below a 1.6 mm board exceed the 2.5 mm rule.
  - B1's 95 × 55 mm area proof used Micro-Fit footprints.
  - The H1 crimp 39-00-0039 is listed as tin ⚠️; connectors.md's own rule is "don't mix gold and tin" against a 30 µ" gold header.
- **Fix:**
  1. `decisions.md` **B13** (Chris 2026-11-29): Mini-Fit Jr everywhere. Record the losing option (Micro-Fit, B2) and the consequences (pitch, height, tails, area, gold).
  2. Update intent §3/§6 and `parts/connectors.md` (per-header MPN, mated height, tail length, current per contact, plating).
  3. Write `spec/requests/pcb-connectors-minifit.md` with every header's MPN and pin map, and message main-battery. Pin maps:
     - J3 2×2: 1 B+, 2 LOAD+, 3 GND, 4 CHASSIS;
     - J4 2×1: 1 X1/B+, 2 X2;
     - J5 2×2: 1 5V_SW, 2 DATA, 3 GND, 4 GND;
     - J6 2×2: 1 coil 86 (B+), 2 coil 85, 3 AC_SENSE, 4 n.c.;
     - J7, J8, J9 2×1 as sheet 2.
  4. Ask main-battery for: gold 5556 crimps for H2–H9 and H1; confirmation that the 2 mm board drop covers all nine headers and the 2.76 mm tails over the 3 mm (or 4 mm) standoffs.
  5. Re-run the 95 × 55 placement before layout freeze.
- **To do.**

---

## 2. MINOR findings
| # | Where | Finding, rule, effect | Fix |
|---|---|---|---|
| m1 | Sheets 8, 10 (U801, U802, U1001, U1002: Value "SN74LV1T34"); sheets 4, 12 (U402, U1202: Value "SN74LV1T34DBVR") | The same MPN has two Value strings, so the BOM has two lines (4 + 2) for one part. PCBWay quotes and sources per line (owner rule: one clean MPN BOM) | Use Value "SN74LV1T34DBVR" in `s08_contactor.buffer()`. To do |
| m2 | Sheets 8, 10 (Q803, Q1003 open drain to GPIO8/9); `esp32-pinmap.md` rows 8, 9 | The sense needs a pull-up. Only the sheet notes say "internal pull-up". The firmware pin table ("in, self-test") doesn't, and the internal pull-up is off at reset. Without it the line floats when the BSS138 is off and self-test reads at random (checklist §11) | Add "internal pull-up ON (≈ 45 kΩ)" to the pin map, or fit 100 kΩ to 3V3 as on SNS_PRE (2 × 0402, no other change). To do |
| m3 | `parts/README.md` sleep table | It omits BSS138 I_GSS ±0.1 µA × 2 (gates at B+ through 47 k, onsemi BSS138LT1G DS) and the TPD1E10B09 leakage on the TS2 path (100 nA max at 5 V, TI DS) | Add both rows: summed 25 °C maximum **10.9 µA**, typical 4.7 µA (§5). To do |
| m4 | Root sheet (A2) | The blocks fill about 25 % of the page and their port text is unreadable when printed. There is no pack-voltage (B+/LOAD+/X2/X) boundary and no link to `design/` or `gates/`. owner-style-chris.md "Top sheet = block diagram … HV in a dashed box … link to the design-review document" | Root on A3, a dashed "PACK VOLTAGE / COIL KICK ≤ 150 V" box around sheets 8–10, and a text link to `design/intent.md` and this review. To do |
| m5 | `render/schematic.pdf` | Page order 1, 2, 3, 6, 4, 7, 13, 5, 8, 9, 10, 11, 12: hierarchy order, not sheet number. Chris reads sheets by number | Sort the sheet symbols on the root (or the PDF pages) by sheet number. To do |

## 3. NOTES
| # | Note |
|---|---|
| n1 | **LMR60430 L301 3.3 µH** matches TI Table 8-2 (1 MHz, 5 V, 3 A: 3.3 µH, 44 µF, RT 33.2 k for the B variant). That is 0.97 × the "at least twice L_min" TI "strongly recommends" (Eq. 9: L_min = 0.34 × 5 / 1 MHz = 1.7 µH → 3.4 µH), and 1.55 × L_min at −20 %. Pass by Table 8-2. Bench: load step 0.2 → 2.5 A at 10 and 14.6 V. 4.7 µH (SRP5030TA-4R7M, same footprint) is the fallback. Nothing to do now |
| n2 | **SI2319DDS V_GS = −19.2 V at the 24.4 V TVS clamp** (100k/(100k+27k) × 24.4 V) against ±20 V: 0.8 V margin. SMAJ16A (26 V clamp) would break it, so keep SMAJ15A. SMAJ15A I_R is specified 1 µA at 15 V and 25 °C: include 60 °C in the sleep bench test (storage limit) |
| n3 | **R1005 47 k 0805 on CHG_RLY_X:** ≈ 135–150 V ⚠️ stacked clamps. RC0805 working voltage is 150 V and overload 300 V, so the transient is within rating. If the bench shows > 150 V, use 1206 (200 V) |
| n4 | **No overvoltage protection on +5V:** a high-side short in U301 puts B+ on TPS2116 (6 V abs), TXU0304 (6.5 V), TLV1117LV (6 V), the shunt module and, through the LDO, the ESP32. Common single-point practice; the B+ side stays protected by the BQ. Accepted unless Chris wants a crowbar |
| n5 | **J2-1 +5V to the shunt is unfused:** a harness short makes the buck hiccup. GV14 opens (both buffers lose V_CC, 100 k gate pull-downs) = fail-safe, but the ESP32 reboots repeatedly while the short lasts. Optional: a 0.5 A PTC or 1 Ω 0603 in J2-1 |
| n6 | **Flex fault injection:** a flex short from an NTC line to a cell tap pushes ≤ (14.6 − 2.1)/1 k = 12.5 mA into BQ TS1/TS3/DFETOFF (injection limit unpublished ⚠️) and ≤ 1.1 mA into ESP32 ADC pins (10 k). For the flex owner: route NTC lines away from taps, as J1's pin order already does |
| n7 | **Precharge is ESP32-only** (PRE_EN1 + PRE_PUMP); a BQ fault doesn't block it. Energy-limited (≤ 1.46 A, ≤ 0.5 s, AC05 50 W/5 s) and the hardware time limit holds (B10). Accepted design |
| n8 | **Inverter remote has one GPIO per coil, no second signal.** Acceptable: the inverter only has power through the GV14 (GV14_EN AND DDSG). Intent §4 already defines its no-firmware state as "unchanged" |
| n9 | With 3V3 off, AC_SENSE_ADC (≤ 1.0 V at 14.6 V, 215 k) and IMD_ADC (0.46 V, 200 k) sit on unpowered ESP32 pins: < 3 µA, and drawn from the charger side or already counted in the IMD current. Harmless |
| n10 | ⚠️ A short pulse on BQ_RST_SHUT resets the BQ (SLUUBY2B: "a partial reset … reset using the RST_SHUT pin"). Whether REG1 drops during that reset (which would power-cycle the board through buck EN) is unstated. Firmware: use the RESET subcommand, keep the pin for SHUTDOWN (≥ 1 s), bench-check once |
| n11 | GV14 upper gate (R802 1 k): Crss × ≈ 0.7 V/ns at the kick can lift the gate. Self-limiting because GV14_MID only feeds Coss and D801. Covered by the existing ⚠️ scope item (V_GS, MID) |
| n12 | Two 1 nF MPNs (GRM1555C1H102JA01D C0G × 2, GRM155R71H102KA01D X7R × 3): the C0G part can serve the TS filters too, one line fewer. Optional |
| n13 | ⚠️ J1-6/J1-12 "GND" on the flex: confirm they return only the NTCs and aren't bonded to cell 1− on the flex. If bonded, the R406 100 Ω tie is bypassed (R2 of the phase-1 recheck) and part of the board return (≈ 0.2 A at pick-up, est.) flows through FH12 contacts rated 0.5 A |

---

## 4. Datasheet compliance per IC
✓ = pass at the worst case named. All abs max checks use B+ 20 V design / **24.4 V TVS clamp**, X2 ≤ B+ + 55 V (≤ 80 V), X ≤ 150 V ⚠️.

| # | Part | Check (source) | Result |
|---|---|---|---|
| 1 | U401 BQ7695204 | All 48 pins vs SLUSE13B Table 6-1: VC15…VC3 = pins 1–13 tied, VC2 14, VC1 15, VC0 16, VSS 17, SRP 18 / SRN 20 → VSS, NC 19 / 44, TS1 21, TS2 22, TS3 23, REG18 24, ALERT 25, SCL 26, SDA 27, HDQ 28, CFETOFF 29, DFETOFF 30, DCHG 31, DDSG 32, RST_SHUT 33, REG2 34 nc, REG1 35, REGIN 36, BREG 37, FUSE 38 → VSS, PDSG 39 / PCHG 40 nc, LD 41 → VSS, PACK 42, DSG 43 / CHG 45 nc, CP1 46, BAT 47, VC16 48 | ✓ |
| 2 | U401 | Cell inputs (Table 16-3): cells on VC1, VC2, VC3, VC16; unused VC4–VC15 shorted to adjacent VC3; VC0 to VSS via R and C; Vcell Mode 0x8007 | ✓ |
| 3 | U401 | CP1 → BAT ("if not used", Table 16-3) and pump off (OTP row 15; otherwise +200 µA awake) | ✓ |
| 4 | U401 / Q401 | REGIN 22 nF (15–27 nF, §7.11; CL05B223 50 V: > 7 nF after bias ✓); BREG: no cap (≤ 150 pF), 10 MΩ to VSS draws 0.55 µA awake; FCX491A V_CEO 40 V vs 24.4 V; pins B1/C2/E3 = Q_NPN_BCE; dissipation (24.4 − 5.5) × 5 mA ≈ 95 mW at the clamp, 46 mW at 14.6 V | ✓ |
| 5 | U401 | REG18 4.7 µF 16 V X7R (1.8–22 µF, §7.10) | ✓ |
| 6 | U401 | REG1 2.2 µF 10 V X7R 0603 (≥ 1 µF; ≈ 1.3 µF at 3.3 V ⚠️ typical bias curve). Load: buck EN + 100 k = 33 µA | ✓ |
| 7 | U401 | REG1 overdrive fallback (TP_REG1) vs abs max V_REGIN + 0.3 V | **✗ M1** |
| 8 | U401 | TS1/TS3/DFETOFF: 1 k + 1 nF; τ ≈ 19 k × 1 nF = 19 µs < 5 % of 3 ms (DS p. 65 rule) ✓; 0x07 decode = thermistor, 18 k, cell protection (TRM Table 13-14 layout) | ✓ |
| 9 | U401 | TS2 wake: SHUTDOWN V_OH 4.5–6 V through 4.6 MΩ (§7.6); wake 0.7–1.1 V falling. Button → 1 k → 0 V ✓. D404 (anode BUTTON, cathode TS2; BAS116 pin 1 A, 3 K ✓) can only source into TS2, so a dead 3V3 never pulls TS2 low ✓. Pressed: BUTTON ≈ 0.5–0.6 V < V_IL 0.825 V ✓. TPD1E10B09 100 nA × 4.6 MΩ = 0.46 V drop → TS2 ≥ 4.0 V ✓ | ✓ |
| 10 | U401 | PACK 10 k from LOAD+ (DS p. 70); LD → VSS (Table 16-3, no FET drivers); FUSE → VSS; PACK abs 85 V vs 24.4 V | ✓ |
| 11 | U401 / U402 | SPI on SCL/SDA/HDQ/CFETOFF ✓; CS 100 k pull-up, MISO 100 k pull-down ✓; U402 on 3V3: V_IH 1.39 V (SCLS743E §6.5) vs REG18 1.6 V min ✓; all BQ digital pins 6 V abs, independent of REG1 ✓ | ✓ |
| 12 | U401 | DDSG/DCHG 0xAA decoded against TRM Table 13-14: PIN_FXN 2, OPT5 = 1 active-low, OPT3 = 1 REG1 drive, OPT1 = 1 push-pull, OPT0 = 0 (external 100 k). Hi-Z when blank or in SHUTDOWN → off | ✓ |
| 13 | U401 | RST_SHUT 100 k pull-down; GPIO16 power-up glitch is low-level only (chip DS v2.2 Table 2-2) | ✓ |
| 14 | U301 LMR604305SBRAKRQ1 | Orderable (SNAS875E Table 4-2, B variant 5 V fixed); RAK pins 1 VIN, 2 PGND, 3 SW, 4 BOOT, 5 PG, 6 FB, 7 MODE, 8 RT, 9 EN (Table 5-1) | ✓ |
| 15 | U301 | RT 33.2 k: B variant 32.8 k = 1 MHz (EC table) → ≈ 0.99 MHz; Table 8-2 says 33.2 k | ✓ |
| 16 | U301 / L301 | ΔI = (14.6 − 5) × 0.342 / (3.3 µH × 1 MHz) = 1.0 A p-p (1.14 A at 20 V). Isat 8 A (Bourns: −20 %) ≥ HS limit 7.5 A max ✓. L vs 2·L_min: n1 | ✓ |
| 17 | U301 | C_IN 100 n + 2 × 4.7 µF 50 V (Table 8-4: 0.1 + 4.7 µF, ≥ 50 V) ✓; C_OUT 2 × 22 µF 16 V X7R (Table 8-2: 44 µF rated) ✓; C_BOOT 100 n 50 V ✓; VIN abs 42 V vs 24.4 V ✓; UVLO-B 3.7 V max vs 10 V ✓ | ✓ |
| 18 | U301 | EN = REG1 3.3 V ≥ 1.35 V ✓. Off: I_EN-LKG 665 nA max × 100 k = 67 mV < V_EN(F) 0.9 V min ✓. MODE → GND = auto PFM ✓. PG open drain, n.c. ✓ | ✓ |
| 19 | U302 TPS2116 | Pins (SLVSFG1A Table 5-1) ✓; priority mode = MODE tied to VIN1 (§7.3.1) ✓; switch-over 1.0 V × 401/100 = 3.68–4.33 V (V_REF 0.92–1.08) ✓; ST n.c. (open drain) ✓; reverse blocking 42 mV ✓ | ✓ |
| 20 | U302 | VIN2 abs 6 V vs VBUS hot plug 5.85 V simulated ⚠️ (scope, already listed) | ✓ ⚠️ |
| 21 | U303 TLV1117LV33 | DCY pins 1 GND, 2 OUT (tab), 3 IN ✓; V_IN 5.0 V ≤ 5.5 V ✓, abs 6 V; ceramic-stable ✓; 1.7 V × 0.5 A = 0.85 W × 62.9 K/W → +53 K ✓ (in-house: hot spot to be confirmed at layout) | ✓ |
| 22 | U501 ESP32-S3-WROOM-1U-N8 | 31 module pins vs module DS v1.8 pin table: every GPIO number matches esp32-pinmap.md; GND 1/40/41, 3V3 pin 2 | ✓ |
| 23 | U501 | Straps (DS Table 4-1/4-3/4-4): GPIO0 10 k pull-up; GPIO3 100 k pull-up; GPIO45 WPD + R502 100 k → VDD_SPI 3.3 V and LED eFuse off; GPIO46 WPD + 110 k to GND through R903/R904 → download only with GPIO0 low ✓ | ✓ |
| 24 | U501 | EN 10 k / 1 µF (τ 10 ms); USB D−/D+ on GPIO19/20 (module pins 13/14) through 22 Ω ✓; GPIO47/48 at 3.3 V (N8, not R8V) ✓; ADC only on GPIO1–7 = ADC1 ✓; 100 n + 10 µF at pin 2 + 22 µF LDO ✓ | ✓ |
| 25 | J601 / U601 | USB4105: VBUS A4/A9/B4/B9, CC1 A5 / CC2 B5 each 5.1 k Rd, D+ A6/B6, D− A7/B7, SBU n.c. ✓. USBLC6-2SC6: 1/6 I/O1, 3/4 I/O2, 2 GND, 5 VBUS ✓. VBUS C ≈ 4.8 µF ≤ 10 µF (USB 2.0) ✓ | ✓ |
| 26 | U701 TXU0304PW | SCES935A Table 6-1: A1–A3 inputs → B1Y–B3Y outputs (NSS, SCK, MOSI), B4 → A4Y (MISO); NC 6/9 open; OE 10 k to VCCA = enabled; VCCA 3V3, VCCB 5V; Ioff / V_CC < 100 mV → Hi-Z ✓; 100 Ω on all four B lines ✓ | ✓ |
| 27 | SN74LV1T34 × 6 | Supply and side: U801, U802, U1001, U1002 on +5V (gates), U402 on +3V3 (MISO in), U1202 on LED_5V_SW (dies with the LEDs). V_IH 2.03 V at 4.5–5 V ≤ ESP32 2.64 V and DDSG/DCHG ≥ 2.7 V (REG1 min 3.0 × 0.9) ✓; V_I recommended ≤ 5.5 V, abs 7 V, independent of V_CC ✓; 100 k input pull-downs ✓ | ✓ |
| 28 | U1201 TPS259530 | DSG pins (SLVSE57C): 1 dVdt, 2 EN/UVLO, 3/4 IN, 5 OUT, 6 FLT, 7 ILM, 8 + pad GND ✓. Variant 0 = latch-off, active-high EN, 5.7 V clamp ✓. I_LIM = 2000/787 + 0.04 = **2.58 A** (Eq. 6; spread ≈ ±7 %: 2.40–2.76 A) ✓. dVdt: 42000/47000 pF = 0.89 V/ms → 5.6 ms ✓. EN 1.13–1.27 V, 100 k pull-down, never floating ✓. FLT 10 k to 3V3 ✓ | ✓ |
| 29 | Q801/Q802 BSZ146N10LS5 | Pins S 1–3, G 4, D 5–8 = TSDSON-8 ✓; V_DS 100 V vs 80 V at the TVS clamp ✓; V_GS upper ≥ −0.9 V (D801), lower 0…5 V vs ±20 V ✓; 5.2 A × 31 mΩ (hot) = 0.84 W for 75 ms ✓ | ✓ |
| 30 | DMN61D8L × 4 | Pins G1 S2 D3 ✓. Relay pair: internal 60 V clamps, V_GS ±12 V (upper −0.9…4.9 V via D1001 + R1002 10 k); internal G-S network (I_GSS 90 µA at 5 V) holds the gates off with no buffer drive ✓. Latch pair: gate from 3.3 V GPIO, R_DS 2.4 Ω at 3 V × 28 mA ✓; 100 k + internal pull-downs ✓ | ✓ |
| 31 | Q901/Q902 SI2319DDS | Pins G1 S2 D3 ✓; V_GS = −0.787 × V_S: −7.9 V at 10 V, −11.5 V at 14.6 V, −19.2 V at 24.4 V vs ±20 V (n2) ✓; V_DS −40 V ✓; 1.46² × 75 mΩ = 0.16 W ✓ | ✓ |
| 32 | BSS138 × 3 + MMSZ5248B | Gate ≤ 18.9 V (+ tempco ≈ 19.4 V) vs ±20 V ✓; zener current ≤ 1.3 mA (X2 80 V) / 2.8 mA (X 150 V), ms only ✓; 47 k 0805 at 150 V (n3) ✓ | ✓ |
| 33 | Q903/Q904 MMBT3904 | Pins B1 E2 C3 ✓; Q903 I_B (3.3 − 0.7)/10 k = 0.26 mA for I_C ≤ 0.12 mA ✓; I_CEX 50 nA ✓ | ✓ |
| 34 | D901 BAT54S | KiCad pins 1 A / 2 K / 3 common = onsemi: D_a GND → common (clamps the 10 nF low), D_b common → reservoir ✓ | ✓ |
| 35 | K1101 EE2-5TNUH-L | Set coil 1(+)/12(−), reset 6(+)/7(−), pole A COM 4 / NO 5 → CN301, pole B COM 9 GND / NO 8 → INV_STATE, NC 3/10 open (KEMET R7002 p. 3, p. 9 note 4) ✓; 5 V × 178 Ω = 28 mA ✓ | ✓ (footprint pads: §10) |
| 36 | D301/D902 SMAJ15A | V_WM 15 V ≥ 14.6 V; V_BR 16.7 V min (≈ 16.2 V at −10 °C); V_C 24.4 V at 16.4 A below every abs max on B+/LOAD+ (BQ 85, buck 42, FCX 40, SI2319 V_GS 20, DMN 60) ✓; I_R 1 µA (sleep) | ✓ |
| 37 | D403/D1202 TPD1E10B09, D1201 SS14 | ±9 V class on ≤ 5 V lines, 100 nA ✓; SS14 cathode on LED_5V_SW, anode GND (catches the cable's negative spike) ✓ | ✓ |

## 5. Sleep current (BQ in SHUTDOWN, 3V3 and 5V off, LOAD+ at 0 V), 25 °C, B+ 14.6 V
| Path from +BATT (or the cells) to GND | Typ [µA] | Max [µA] | Source |
|---|---|---|---|
| U401 I_SHUTDOWN (incl. TS2 source) | 1.0 | 3.1 | SLUSE13B §7.5 |
| IMD R1309 + R1310 + R1311 + R1312 = 6.4 MΩ | 2.28 | 2.28 | 14.6 / 6.4 M |
| U301 I_Q-SD (EN 67 mV) | 0.7 | 1.0 | SNAS875E |
| D301 SMAJ15A at 14.6 V | ≪ 1 | 1.0 | Vishay DS (at 15 V) |
| Q901 I_DSS → R912 22 k bleed; Q903 I_CEX via R901/R902 | ≈ 0.01 | ≈ 1.05 | Vishay, onsemi |
| Q801 + Q802 I_DSS (through the coil, X2 at B+) | ≈ 0.01 | 1.0 | Infineon |
| Q1001 + Q1002 I_DSS (through the 90 Ω coil) | ≈ 0.01 | 0.5 | DS37630 (12 V) |
| D802, D1002 zeners at 14.6 V (spec at 14 V ⚠️) | ≈ 0.02 | 0.2 | Diodes DS |
| Q803, Q1003 I_GSS (gates at B+ through 47 k) | ≈ 0 | 0.2 | onsemi (**missing in README, m3**) |
| D403 TPD1E10B09 on BTN_IN (fed from TS2's 5 V) | ≈ 0.001 | 0.1 | TI (**missing, m3**) |
| Q401 I_CBO (base held by R411) | ≪ 0.1 | 0.1 | Diodes DS |
| B+ MLCC insulation (C301–C303, C406, C410) | ≈ 0.01 | 0.3 | ≥ 500 MΩ·µF |
| **Total** | **≈ 4.0–4.7** | **≈ 10.9** | |

**Verdict:** intent §4 "≤ 10 µA typical" ✓ (≈ 4.7 µA). The summed 25 °C maxima are 0.9 µA over, as intent already states; measure on the bench at 25 °C and 60 °C (n2). Zero-current paths, checked: TPS2116, LDO, TXU0304, all LV1T34s, the eFuse, the latch relay, AC_SENSE (charger side only), the pump, the NTC biases, the PR1 divider (all on dead rails) and LOAD+ (0 V).

## 6. Safety logic and no-firmware states
| # | Actuator | Signals (hardware AND) | Blank BQ / SHUTDOWN | ESP32 in reset or blank | 5 V rail dead | Glitch / pull-up at reset | Result |
|---|---|---|---|---|---|---|---|
| 1 | GV14 (sheet 8) | Q801 ← DDSG (U801), Q802 ← GV14_EN (U802), in series | DDSG hi-Z → R801 → off | GPIO37 IE only, no pull → R804 → off | buffers unpowered → R803/R806 gate pull-downs → off | GPIO37 not in Table 2-2, no WPU | ✓ |
| 2 | Precharge (sheet 9) | Q901 ← PRE_EN1 DC, Q902 ← PRE_PUMP AC-coupled (C903 10 n → BAT54S → C904) | n/a (ESP32 only, n7) | GPIO46 WPD + 110 k → off; GPIO38 IE, static → Q902 off | not needed (B+ biased) | a single edge moves the reservoir < 0.25 V ≪ the ≈ 1.06 V needed to turn Q904 on (≈ 5 edges at 10 kHz ≈ 0.5 ms); release τ ≈ 100 n × 57 k ≈ 5.7 ms ✓ (B10 ≤ 1 s) | ✓ |
| 3 | Charger relay (sheet 10) | Q1001 ← CHG_RLY_EN (U1001), Q1002 ← DCHG (U1002), in series | DCHG hi-Z → R1003 → off | GPIO42 (MTMS) IE only → off | DMN internal G-S network → off | MTMS has no WPU (only MTCK, note 7) | ✓ |
| 4 | Inverter remote (sheet 11) | one GPIO per coil (n8) | — | GPIO40/41 IE only + R1101/R1102 → no pulse; latch keeps its state | coils unpowered | MTDO/MTDI no WPU | ✓ (as designed) |
| 5 | LED rail (sheet 12) | LED_EN | — | GPIO45 WPD + 100 k → eFuse off | — | strap must be 0: ✓ | ✓ |
| 6 | USB-only (BQ asleep or absent) | +5V off → every gate buffer, the eFuse and the latch coils unpowered; firmware holds outputs off (intent m11) | | | | | ✓ |

The AND truth tables are drawn on sheets 8, 9 and 10 ✓. CUV/COV auto-recovery re-closing with firmware still asserting the enable is a firmware latch rule, already recorded (intent §4, review m1/R6). Not reopened.

## 7. Power tree, start-up, USB-only, back-feed
| # | Check | Result |
|---|---|---|
| 1 | Start-up: button → TS2 → BQ NORMAL → REG0/REG1 (-04 preset ⚠️ B12) → buck EN (1.25 V) → 5 V soft-start → TPS2116 VIN1 (> 3.68–4.33 V) → LDO → ESP32 EN RC 10 ms | ✓ |
| 2 | Shutdown: BQ SHUTDOWN → REG1 off → buck off. GV14 opens twice over (DDSG hi-Z and buffer V_CC). TS2 can't see a falling edge from the dying 3V3 (D404) | ✓ |
| 3 | USB-only: VBUS → U302 VIN2 → LDO only. No path from VBUS to +5V (U302 reverse blocking), to B+, or to the LEDs. 3V3 back-feed into the sleeping BQ through the CS/ALERT pull-ups: those pins are 6 V tolerant regardless of REG1 ✓. TXU0304 and LV1T34 inputs Ioff ✓ | ✓ |
| 4 | Both sources: VIN1 wins; USB host never back-fed (RCB) | ✓ |
| 5 | 5 V budget: LED ≤ 2.76 A (I_LIM max) + ≈ 0.45 A board = 3.2 A < valley limit 3.4 A min (≈ 3.9 A output with ripple): a shorted LED cable keeps +5V up and the eFuse latches thermally ✓. Continuous LED cap 2 A in firmware | ✓ |
| 6 | B+ transients: hot-plug of J3 and the coil di/dt into the 9.4 µF ceramics (harness ≈ 0.4 µH ⚠️: 5.2 A → ≈ 1.1 V bump) are clamped by D301; precharge FETs held off by C901/C902 on hot-plug ✓; reverse J3 polarity: D301 conducts forward and the 5 A ATM opens (no reverse protection; J3 keyed) | ✓ |
| 7 | Brown-out at GV14 pick-up: ≈ 6.5 A × ≈ 50 mΩ ⚠️ → B+ at the board ≥ 9.6 V at a 10 V pack; buck UVLO 3.7 V, BAT ≥ 4.7 V ✓ | ✓ |
| 8 | Bring-up isolation R303 0 Ω (5 V → TPS2116 VIN1) as intent §8 | ✓ |
| 9 | OTP bench supply path | **✗ M1** |

## 8. Values recomputed
| # | Item | Recomputed | Claimed | Result |
|---|---|---|---|---|
| 1 | IMD r₀ | (1.8 + 0.2) / (4.4 + 2.0) = **0.3125**; ADC = 0.1 × V_chassis = 0.456 V at 14.6 V (0 dB, < 0.95 V); ratio spread with 1 % parts ±0.0043 < 0.02 alarm band | 0.3125 | ✓ |
| 2 | NTC bias (33 k / 10 k B3434, 3.3 V) | −10 °C: 46.3 k → 1.93 V; 25 °C: 0.77 V; 60 °C: 2.98 k → 0.27 V; 80 °C: 0.16 V. Filter 10 k / 100 n = 1 ms | ntc.md | ✓ (12 dB attenuation) |
| 3 | AC_SENSE | 15 / 215 = 0.0698 → 1.02 V at 14.6 V, 1.70 V at 24.4 V | ad-dividers | ✓ |
| 4 | OC divider | 5 × 18 / (2.7 + 10 + 18) = 2.93 V ≥ V_IH 2.475 V; short to 5.3 V → 3.41 V < 3.6 V | same | ✓ |
| 5 | PR1 switch-over | 3.68–4.33 V | 3.7–4.3 V | ✓ |
| 6 | Buck RT, EN | §4 rows 15, 18 | | ✓ |
| 7 | eFuse I_LIM, dVdt | 2.58 A, 0.89 V/ms | same | ✓ |
| 8 | Precharge gate divider | V_SG = 0.787 × V_B+ (100 k / 127 k); turn-on τ ≈ 21 k × 1.5 nF = 32 µs, turn-off 150 µs | sheet 9 | ✓ |
| 9 | Pump | per-edge step C_c/(C_c + C_r) = 0.09; ≈ 5 edges to 1.06 V; ≥ 120 µA capability at 10 kHz vs ≈ 41 µA load; release ≈ 5.7–8 ms | sim ≤ 1.5 / 6.5 ms | ✓ |
| 10 | Gate resistors | GV14 upper 1 k (≤ 20 mA into U801 at a 25 V MID), lower 100 Ω; relay upper 10 k ((75 − 0.9 − 4.9)/10 k = 6.9 mA; 0.5 W for ≈ 2 ms in 0805: within short-time overload), lower 100 Ω | audits | ✓ |
| 11 | Cell filter / balancing | 20 Ω + 220 nF; I_bal ≈ 3.6 / (40 + ≈ 25) Ω ≈ 55 mA (abs 100 mA); 60 mW in ERJ-PA3 (0.25 W) | ≈ 50 mA | ✓ |
| 12 | REG0 collector | R410 100 Ω: 5 mA → 2.5 mW; REG1 short 80 mA → 0.64 W in a 0.5 W 0805, brief (R9, accepted) | | ✓ |

## 9. BOM and kicad-happy
**MPNs (78 lines, 217 parts):** every MPN exists for the stated value and package, as far as I could check from datasheets, maker codes and the author's DigiKey check of 2026-11-29. Yageo RC codes decode correctly (RC0402FR-0710ML, RC0603JR-070RL …); Murata GRM31CZ71C226ME15L is X7R(Murata) 22 µF 16 V 1206 (datasheet); TDK C3216X7R1H475K160AE, Samsung CL10B224KB8NNNC / CL10B225KP8NNNC / CL05B223KB5NNNC / CL21B106KOQNNNE, Panasonic ERJ-PA3F/ERJ-P06F, Vishay CRCW and AC05000001009JAC00 (10.0 Ω), SMAJ15A-E3/61, SS14-E3/61T, MMSZ5248B-7-F, onsemi *LT1G parts, BSZ146N10LS5ATMA1, SI2319DDS-T1-GE3, LMR604305SBRAKRQ1 (orderable, Table 4-2). Molex 39-30-10x2 = 5569-xxA2G-210, 30 µ" gold, pegs (drawing): see M2 for the crimp plating. No wrong MPN found. Line splitting: m1, n12.
**Voltage and dielectric:** every MLCC at ≥ 2× its DC working voltage (cell filters 50 V; B+ parts 50 V at 24.4 V; 5 V parts 16 V; REG1 10 V at 3.3 V). C0G where timing matters (C901/C902, C407). The 220 n 25 V and 2.2 µ 25 V entries in `common.CAPS` are unused.
**kicad-happy** (`analyze_schematic.py`, 104 findings: 5 errors, 3 warnings, 96 info). All judged:
| Finding | Verdict |
|---|---|
| PP-001 U303 VI "no DC path" | false positive: fed by U302 VOUT (power mux) |
| PP-001 U401 BAT "no DC path" | false positive: +BATT → D401 → R407 |
| VM-001 × 3 (CHG_RLY_EN, GV14_EN, LED_EN "5 V/3.3 V crossing") | false positive: those are inputs of the LV1T34s (5.5 V-tolerant translators) and the eFuse EN; no 5 V output reaches the ESP32 |
| PU-001 U302 MODE "missing pull-down" | false positive: MODE tied to VIN1 = priority mode (datasheet §7.3.1) |
| UC-004 VBUS 0.1 µF | false positive: 100 n plus 4.7 µF behind the 1.8 Ω damper (≤ 10 µF USB limit) |
| DS-002 "no datasheets directory" | tool path issue: datasheets are in `design/datasheets/` |
| DO-DET "U303 missing capacitors" | false positive: C310/C311 22 µF |
| BM-DET "16-cell" | expected: 4 cells used, VC4–VC15 tied (Vcell Mode 0x8007) |
| Sleep audit (3V3 pull-ups ≈ 1.5 mA) | not applicable: 3V3 is off in SHUTDOWN (§5) |
| VD-004 × 11 (50 V caps on 5 V) | intentional single 100 n line; fine |

## 10. Readability (owner style)
Sheets are numbered and titled; designators carry a 100-per-sheet offset; actives carry MPNs; truth tables and calculations sit beside the circuits (sheets 8–10 especially good); repeated channels are drawn identically (`stack_draw`); datasheet URLs are filled in. Raised: m4, m5. The sheet-4 OTP note is part of M1.

## 11. Counts
- **Judged: 71** (§4: 37, §5: 1, §6: 6, §7: 9, §8: 12, §9: 3 groups, §10: 3).
- **Deviations: 7** (2 MAJOR, 5 MINOR) + 13 notes. 0 BLOCKER.
- **Not judged (8):**
  1. Footprint land patterns and pad numbering of the custom footprints (RAK0009A, PG-TSDSON-8 FL, DSG0008A, SOT-89) and of `Relay_DPDT_Kemet_EE2_NUH_DoubleCoil` and the USB4105 against their makers' drawings: pin numbers only were checked, against the symbols;
  2. layout, creepage (X2 ≥ 80 V, X ≥ 150 V), thermal;
  3. the flex (J1 GND bonding, n13) and the J2 harness pin map (Chris to confirm);
  4. MLCC DC-bias curves beyond the cited spot values;
  5. bench-only items (clamp waveforms, VBUS ring, DDSG behaviour, zener leakage at 14.6 V, REG0 default of the -04);
  6. firmware;
  7. the main-battery side of the harnesses;
  8. PCBWay stock on the order date.

## 12. To do for the author
1. **M1:** fix the sheet-4 OTP note, `bq76952.md` §7.2 step 2, B12 and intent §4/§8: supply on J3-1 + TP_VC16, USB-C for the ESP32, **never drive TP_REG1**.
2. **M2:** add B13, update intent §3/§6 and `connectors.md`, write `spec/requests/pcb-connectors-minifit.md` with the pin maps above, message main-battery (gold crimps, the 2 mm board drop for all headers, tails), re-run the 95 × 55 placement.
3. m1–m5 (cheap); optional n5, n12.
4. Re-review after M1 and M2: a document check only, no circuit change expected.
