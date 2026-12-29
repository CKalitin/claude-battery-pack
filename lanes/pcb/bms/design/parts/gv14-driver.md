> **Rev B (2026-11-30, review pass 3 E1):** the BQ FET is the LOWER one (Q802) and its buffer runs from BQ REG2; the ESP32 FET is the upper one (Q801) with the 1 k and BAS116. The roles in the text below are swapped.

# GV14 coil driver: 2 × Infineon BSZ146N10LS5 in series, each gate from its own TI SN74LV1T34

**Pick:** two 100 V N-FETs in series from J4-X2 to GND. FET A's gate comes from the ESP32 and FET B's from the BQ76952 DDSG, each through its own 3.3 V → 5 V buffer. This is the hardware AND. A BAS116 across the upper FET's gate-source protects V_GS (review m7). **No external clamp of any kind on the coil.**

## 1. Coil facts (Sensata GV14, Rev 28-Apr-2022, `GV141BAX.pdf`)
| Item | Value |
|---|---|
| Coil B | 12 V, max 16 V; pick-up max 8 V; drop-out max 0.5 V (table values) |
| Pick-up current | **3.9 A max for 75 ms** (nominal 12 V, 25 °C), then one coil is switched out internally: **0.23 A hold** |
| Pick-up, our worst case | **5.2 A** at 14.6 V, coil −10 °C (R −14 %), 0.17 Ω path: 14.6/(12/3.9 × 0.862 + 0.17) (review m14). J3 B+ ≈ 6.5 A for 75 ms with the buck and relay; **size J3 and J4 traces for 5.5 A** |
| Suppression | **"Internal transient voltage suppressor… No external diodes should be added across the coil."** Coil back-EMF **55 V** ⚠️ (listed value, treated as the clamp) |
| Timing | operate ≤ 20 ms, release ≤ 12 ms |
| Note 7 | Voltage must be applied as a step (no slow ramp) → hard switching, no PWM |
| Polarity | X1 +, X2 − (red / black leads) |

**Consequence:** when the switch opens, X2 rises to **B+ + 55 V** = 69.6 V (14.6 V), 75 V at 20 V, ≈ 80 V with B+ at the 24.4 V TVS clamp. **The FETs need ≥ 100 V.** The sizing list's SMAJ24A and any drain-to-ground TVS are removed: a clamp below 55 V + B+ would override the internal suppressor and slow the release, which is what the datasheet forbids.

## 2. Topology candidates
| Option | Parts | One FET shorted | Verdict |
|---|---|---|---|
| Two series FETs, gates driven straight from 3.3 V | 2 | other still controls | ✗ no stocked 100 V FET found with R_DS(on) guaranteed at ≤ 3.3 V (upper FET only gets ≈ 3 V) |
| 5 V AND gate + one 100 V FET | 2 | **coil stays on** | ✗ one short defeats both signals |
| **Two series FETs, one 5 V buffer each** | 4 | other still controls | **✓** |
| One AND gate + two series FETs on the same output | 3 | still one point of failure at the gate | ✗ |
| Cascode: two 30 V FETs + one 100 V FET with gate at 5 V | 3 | 100 V FET short exposes the others to 80 V | ✗ mid-node transient needs analysis |
| P-FET on X1 + N-FET on X2 | 2 + level shift | other still controls | ✗ needs a 100 V P-FET too, X1 switched |
| Smart low-side switch (40–60 V clamp) | 1–2 | — | ✗ clamp below the coil's 80 V |

## 3. FET candidates (100 V; DigiKey API 2026-11-27)
| Part | R_DS(on) max @ 4.5 V | V_th max | Package / KiCad | Stock | Verdict |
|---|---|---|---|---|---|
| **BSZ146N10LS5ATMA1** | **20.8 mΩ** | 2.3 V, plateau ≈ 3.2 V | PG-TSDSON-8 FL 3.3 × 3.3 / ⚠️ custom | in stock | **✓** |
| DMN10H170SFG-13 | 133 mΩ | 3.0 V, plateau ≈ 4.1 V | PowerDI3333-8 / `Package_TO_SOT_SMD:Diodes_PowerDI3333-8` ⚠️ | in stock | ✗ plateau too close to the 4.4 V the upper FET gets |
| SiS892ADN (Vishay) | 33 mΩ @ 10 A (DigiKey parameters) | 3.0 V | PowerPAK 1212-8 | in stock | ⚠️ alternate, datasheet not audited |
| IRLML0100 (SOT-23) | 235 mΩ | 2.5 V | SOT-23 | in stock | ✗ 3.9 A in SOT-23, I²R ≈ 5 W for 75 ms |
| SSM3K361R, DMN10H220L, DMT10H072 | — | — | — | not stocked | ✗ |

## 4. Identity
| Item | FET (×2) | Buffer (×2) |
|---|---|---|
| MPN | BSZ146N10LS5ATMA1 | SN74LV1T34DBVR |
| Datasheet | Infineon Rev. 2.3, 2021-03-17 | SCLS743E (rev. Feb 2024) |
| Lifecycle | "Active and preferred" (infineon.com, 2026-11-27) | ACTIVE (ti.com) |
| Footprint | ⚠️ custom PG-TSDSON-8 FL (Infineon land pattern) | `Package_TO_SOT_SMD:SOT-23-5`: 1 NC, 2 A, 3 GND, 4 Y, 5 VCC |

## 5. Circuit
```
X1 (B+ from J3) ── coil ── X2 ── D[Q801, ESP32]S ── MID ── D[Q802, BQ]S ── GND
GPIO41 GV14_EN ─┬─ A [U801, VCC +5V] Y ─1k─┬─ G(Q801), 100k G→GND (to GND, not source)
                └─100k→GND                 └──|◄── MID   (D801 BAS116: anode MID, cathode gate)
BQ DDSG ────────┬─ A [U802, VCC BQ_REG2] Y ─100Ω─ G(Q802), 100k G→GND
                └─100k→GND
100 nF at each buffer
```
Q801 (upper) source = lower drain, ≈ 0.1 V at pick-up → V_GS ≈ 4.9 V ✓.

**Upper gate (review m7):** during the 70–80 V kick the mid node rises capacitively while the gate is ground-referenced: estimated V_GS −17…−19 V against ±20 V. The BAS116 holds V_GS ≥ −0.9 V and passes the mid-node charging current into the buffer through **1 kΩ** (was 100 Ω: C_oss ≈ 400 pF at ≈ 0.7 V/ns gave ≈ 0.2–0.3 A peak against the LV1T34's ±20 mA; 1 kΩ keeps it ≤ 20 mA for a gate node up to ≈ 25 V; recheck R3); the upper FET then blocks the whole X2 voltage (≤ 80 V on a 100 V part ✓). The review suggested a 15 V zener in the same position: its forward diode clamps identically, and the positive side can't exceed the 5 V buffer, so the BAS116 (already on the BOM, ≤ 5 nA) does the job. A shorted clamp diode holds V_GS = 0 (coil can't close: safe). Not measured (Chris, 29 Dec: no scope tests).

## 6. BQ76952 DDSG setup (SLUUBY2B §6.7, §13.3.2.17); stored in OTP ([bq76952.md](bq76952.md) §7)
`Settings:Configuration:DDSG Pin Config` = **0xAA**: PIN_FXN = 10 (alternate = DDSG), OPT5 = 1 (**active-low: DDSG low when DSG is disabled**), OPT3 = 1 (drive from REG1), OPT1 = 1 (drive high).
- On a blank part, and in SHUTDOWN, the pin is high-impedance → buffer input pulled low → coil off ✓ (TRM p. 61).
- ⚠️ DDSG follows **protection faults** that would disable DSG. Whether a host FET-off command also drives it isn't stated: bench-test.

## 7. Levels, power-up and failure states
| Check | Value | |
|---|---|---|
| LV1T34 V_IH at V_CC 4.5–5 V | 2.03 V max | ESP32 V_OH ≥ 2.64 V ✓; DDSG V_OH ≈ 0.9 × REG1 ≥ 2.9 V ⚠️ (spec given at REG1 5 V) |
| Input tolerance | 7 V abs, independent of V_CC | ✓ |
| LV1T34 V_OH at 5 V, 20 µA | ≥ V_CC − 0.1 | gate ≈ 4.9 V ✓ |
| 5 V rail off | output undriven, 100 k gate pull-down | off ✓ |
| ESP32 held in reset (EN low), core reset, brown-out, unpowered | pin released, 100 k input pull-down | off ✓ (avoid GPIOs with power-up high glitches ⚠️) |
| **ESP32 CPU reset only (`esp_restart`, panic), hung, or stopped by a debugger** | **the pin keeps its last level; the pull-down does nothing** | **stays on if it was on**: see §7a (corrected 2026-12-24) |
| Q802 (BQ) shorted, or U802 stuck high | the ESP32 still opens the coil | ✓ |
| Q801 (ESP32) shorted, or U801 stuck high | **the coil closes uncommanded** while the BQ sees no fault (DDSG is high then); the BQ opens it on any protection | ⚠️ accepted, bench-checks (L2) |
| X2 to GND, or X2 to LOAD+ with a load attached | coil energised or chattering, neither FET can stop it | ⚠️ spacing 1.25 / 1.10 mm on the board (L1, F1) |

## 7a. If the ESP32 hangs or resets with its pins high (2026-12-24, asked by `firmware`)
**Rev C as configured today: nothing opens the contactor or the charger relay for good in this case, unless a BQ protection happens to trip.** The proposed fix is a BQ setting, not a part.

| Case | GV14_EN / CHG_RLY_EN | Contactor and charger relay |
|---|---|---|
| Hung with GPIO41 and 47 high, or stopped by a debugger | stay high | **stay closed** |
| `esp_restart` or panic | stay high until the firmware sets them: ESP-IDF ends both in a CPU-only reset (`esp_restart_noos`, S3 port) | **stay closed** until then |
| Core reset: brown-out handler, or a timer watchdog's second stage | released ("digital GPIOs" are reset, chip datasheet §4.1.3.2) | open ✓ |
| EN held low | released, no internal pull-up on GPIO41 or 47 (chip datasheet Table 2-1) | open ✓ |
| Download mode | the boot straps are read at a chip reset, which releases the pins | open ✓; ⚠️ bench a download started over USB |
| +3V3 lost, +5 V up | ESP32 unpowered, inputs pulled low | open ✓ ⚠️ bench |
| +5 V lost | U801 and U1001 have no supply, gates pulled low | open ✓ ⚠️ bench the ramp down |
| BQ alive, ESP32 silent | as the ESP32 left them | **stay closed**: the BQ's host watchdog is off (`Enabled Protections C` = 0x00). `Auto Shutdown Time` does not help: it only acts if there was no valid communication since the wake |

**BQ host watchdog (HWD): decided, ⚠️ not tested.** Chosen by ops on 24 Dec 2026, settled by Chris on 29 Dec (FW-9): "We're not wiring anything by hand, but if the battery chip comes off and we can't talk to it, obviously that's a failure situation and unsafe". Not in the OTP table until bench check 23 has passed. No added chip on this board, also if check 23 fails: then the fix goes into the next revision (`../rev-d-backlog.md` D14). TRM §5.2.16: no communication for the set time is a fault that turns off DSG and CHG.
- `Enabled Protections C` 0x9263: 0x00 to **0x02** (HWDF). `HWD Delay` 0x92B2, 2 bytes: 60 s default to **2 s** (firmware polls every 100 ms).
- The two action masks already include HWDF by default: `CHG FET Protections C` 0x9267 = 0x56, `DSG FET Protections C` 0x926B = 0xE2. Read them back.
- Works from RAM for a trial, then OTP. No board has been programmed yet.
- ⚠️ Bench: that HWDF drives the DDSG and DCHG **pins**. TRM §6.7 says they follow faults that would disable DSG and CHG, but names no HWD example.
- It recovers when valid communication returns. So the firmware must set GV14_EN and CHG_RLY_EN low **before its first SPI transfer**, or the contactor closes again without precharge.
- **Coming back:** TI gives no time for the HWD recovery (§5.2.16: "when valid communications are received"). Its timing table (§6.9, Table 6-9) says protection recovery is checked once a second and Alarm Status every 250 ms in NORMAL mode, so expect up to about 1.25 s ⚠️ bench 23. The ALERT latch does **not** clear by itself: bit 15 (SSBC) of Alarm Status is in the default mask 0xF800, latches when HWDF sets, and stays until the host writes a 1 to it (0x62).
- **Firmware's answer (24 Dec, from its code, not tested):** while closed the BQ is never silent for more than about 0.1 s, so 2 s has room. But HWDF would latch E_BQ today and can already be set at start-up, so firmware must handle it first. Order: firmware, RAM trial (bench check 23), then the OTP rows.
- Not covered: an ESP32 that still talks to the BQ but decides wrongly; the BQ in CONFIG_UPDATE (it stops monitoring); Q802 or U802 failed on.

**For the next board revision only, if the bench says no** (hand-wiring it to rev C is ruled out by Chris, 29 Dec): TI TPS3828-33 (SOT-23-5, open-drain reset, watchdog 0.9 / 1.6 / 2.5 s, SLVS165O): RESET to EN (TP501), WDI to spare GPIO40 or 42, plus 3V3 and GND. Four connections. A floating WDI is ignored, so download mode should still work ⚠️. An AC-coupled pump on both enables needs about 5 parts and a cut track per channel, and a Schmitt-input buffer in place of the LV1T34: not recommended.

## 8. Electrical checks
| Item | Value | |
|---|---|---|
| V_DS 100 V vs 80 V worst | 80 % | ✓ (69.6 V = 70 % at 14.6 V) |
| V_GS ±20 V | 5.1 V max; upper ≥ −0.9 V (BAS116) | ✓ |
| I pulse 5.2 A vs I_D 44 A | | ✓ |
| Loss at pick-up (hot R ≈ 1.5 × 20.8 mΩ) | 5.2² × 0.031 = 0.84 W per FET for 75 ms | ✓ |
| Hold loss | 0.23² × 0.031 = 1.6 mW | ✓ |
| Gate charge 9.5 nC through 1 kΩ (upper) / 100 Ω (lower) | ≈ 6 µs / 0.2 µs turn-on | ✓ still a step for a 20 ms coil |
| I_DSS ≤ 1 µA @ 100 V, 25 °C | sleep budget | ✓ |

**Pick-up voltage at the coil, pack 10.0 V** (⚠️ estimated path resistances): ATM 5 A fuse ≈ 18 mΩ, 4 Micro-Fit contacts ≤ 40 mΩ, coil leads 2 × 0.38 m 20 AWG ≈ 26 mΩ, harness 18 AWG ≈ 8 mΩ, board ≈ 20 mΩ, FETs ≤ 62 mΩ → ≈ 0.17 Ω → 0.68 V → **9.3 V ≥ 8 V** ✓. With a hot coil (+14 % at 60 °C, pick-up ≈ 9.1 V ⚠️) the margin is only 0.2 V at 10 V: firmware shouldn't close below ≈ 10.5 V.

## 8a. If the kick is higher than the listed 55 V, or the GV14's suppressor is missing (29 Dec 2026, on paper)
Chris, 29 Dec 2026 (MB-56): "I don't really care if how fast the pack switches off so long as it does switch off … I don't want to do these tests". So the kick is not measured; this is the check instead. Datasheet: BSZ146N10LS5 Rev. 2.3, Table 2 (30 mJ single pulse at 20 A), Table 4 (at least 100 V), Diagram 13. The coil's inductance isn't in Sensata's datasheet, so the last two rows are estimates ⚠️.

| Case | Result |
|---|---|
| Suppressor higher than listed | no stress on the transistor up to 100 V on X2 at 25 °C (about 98 V at −10 °C): the suppressor may be about 85 V instead of 55 V at B+ 14.6 V, 87 V at 12.8 V ✓ |
| Suppressor missing, opened after the pull-in (0.23 A, every normal opening) | Q801 itself clamps at 100 V or a little more: 23 W at the start, falling to zero. Junction at most about 55 K above its case (2.4 K/W), so it should survive ⚠️. Diagram 13 extrapolated from 1 A down to 0.23 A: about 4.6 ms allowed at 100 °C, enough for a coil up to about 1.7 H |
| Suppressor missing **and** opened in the first 75 ms (4.2 A, up to 5.2 A) | **not shown to survive.** Diagram 13 allows about 0.28 ms at 25 °C and 0.04 ms at 100 °C, that is a coil of at most about 6 mH and 1 mH. A 3 Ω pull-in coil is likely more ⚠️ |

**Which transistor takes it:** Q801 (upper, ESP32) in both ways of opening. Q802 only sees a few volts while Q801 holds.

**If Q801 fails shorted:** the coil stays on or comes back, because DDSG stays high. X2 then reads low without a command. `st_monitor` switches REG2 off 0.2 to 1.2 s after the command, whatever the current (firmware, on master since 29 Dec 2026, host-tested, ⚠️ not run on hardware), so Q802 opens the coil. 40 ms later it reads X2 again: high means the coil was on, `E_X2`; still low means an open coil or lead, `E_GV14`. Until that change a load under 2 A could keep the contactor closed for up to 60 s. After a clear, REG2 comes back only with DDSG held low, and a 50 µs pulse of DDSG alone checks Q801 first, so a clear can't close the contactor on a shorted Q801. The self-test finds it too (G0b, G2). **If Q802 is shorted,** the ESP32 still opens the coil through Q801, but only the self-test sees it (G1).

**G1 and G2 don't run before every close.** They run in the self-test: at every start, on `/selftest`, and after a fault is cleared. Opening and closing again without a restart uses the old result. It stays so (firmware and pcb, 29 Dec): a shorted Q801 shows at once as above; only a shorted Q802 stays hidden, until the next start, and it takes a second fault before that matters. Repeating G1 would cost two CONFIG_UPDATEs, with the BQ blind, right before the outputs go on.

**An external TVS:** never across the coil (Sensata). From X2 to ground it would be allowed only if it stays off below B+ + 55 V (80 V at the 24.4 V clamp), and with 100 V transistors there is hardly a part that starts above 80 V and holds under 100 V. Next revision only: `../rev-d-backlog.md` D15.

## 9. Self-test
- No indicator LED (Chris, 2026-11-27). `SNS_GV14` senses X2 (BSS138 gate sense): both-FET short, single-FET short (each tested alone), open coil and shorted coil. Procedure in [self-test.md](self-test.md); DDSG is driven as a GPO during the test.
- 5 A ATM: 6.5 A (130 %) for 75 ms at the worst pick-up, far below its opening time ✓.
- No output test points or force hooks (Chris); firmware reads the node.

## 10. Layout
Power loop J3 → J4 → Q_BQ → Q_ESP → GND: size for 5.5 A (≥ 2 mm traces). Creepage on X2 ≥ 80 V: ≥ 0.6 mm to logic.

## 11. Open
- ⚠️ Draw the TSDSON-8 footprint.
- ⚠️ Bench: DDSG behaviour, pick-up at 10 V hot, 50 µs test pulses. The X2 waveform and the upper FET's V_GS are not measured (29 Dec); paper check in §8a.
- ⚠️ Intent §4 says "coil kick clamped": met by the GV14's internal TVS; update wording.

## 12. A fan across the coil line: NOT BUILT, dropped 24 Dec 2026
**Not an open change.** Asked by `main-battery` and dropped the same day: the fan would hide an open coil, and its black lead would extend X2.
Fan CFM-8015CF-130-301 between J4 pin 1 (+BATT, behind F201) and pin 2 (GV14_X2), 1 A fuse and 2 × 1N4007 in its red lead. From the netlist, datasheets and arithmetic; nothing measured.

| Question | Answer |
|---|---|
| Release, at least one good diode | not slowed: the diode blocks both the 55 V kick and a coasting fan (1000 V part) |
| Release, both diodes shorted | ⚠️ not safe to assume. The fan maker only says 10 min of reversed polarity does no damage. A coasting fan would push current through the coil in the holding direction, and the GV14 may hold down to 0.5 V |
| Drive | steady on or off, no PWM; 50 µs self-test pulses only |
| Coil sense | ⚠️ an open coil reads healthy: Q803 needs only 0.85 to 1.5 V on X2, and the fan passes microamps. It is then found after precharge, as `E_CLOSE`; not even then while the charger holds LOAD+ up (found by firmware) |
| Fan short | a 1 A Schurter SPT 5x20 Pigtail (T, 1500 A at 300 VDC, melting I²t 1.1 A²s) opens before F201 (97.5 A²s). Closest point: 10 A in the fan during pick-up, at most 150 ms against more than 150 ms (about 0.4 s interpolated) |
| Other outputs | none that fits: J205 and J202 are 5 V, J206 pin 3 is the charger relay |
| New risk | ⚠️ the black lead is X2. If it touches pack −, the contactor closes and neither Q801 nor Q802 can open it. No fuse helps |
| Fan on LOAD+ instead | ⚠️ 0.17 to 0.26 A through R911 (10 Ω) is 1.7 to 2.6 V, and firmware wants LOAD+ within 1.0 V of B+: precharge would time out |

## 13. Breaking charge current, against the marked direction (24 Dec 2026, asked by `firmware`)
- **Sensata gives no number for A2 to A1.** Its cycle curve is for A1(+) to A2(-); for the other direction it says there are cases where it will break, and to ask GIGAVAC (rev 28-Apr-2022, application notes). Making and carrying: direction doesn't matter.
- Rated direction for comparison: about 800 000 cycles at 20 A (read off the 24 V curve, p. 2, interpolated).
- **Why 20 A of charge current should be mild ⚠️ (reasoning, not tested):** once open, the contacts see charger minus battery, not 14 V: about 1 to 2 V at the charger's set 14.4 V, at most about 10 V (20 V highest charger trip, 10 V lowest pack). That is under the roughly 12 V a contact arc usually needs. The energy left in 27 µH, the maker's test limit, is about 5 mJ at 20 A.
- So: acceptable as a rare fallback when the charger relay hangs, not as the normal way to stop a charge. No test (check 33 withdrawn, below). Firmware's reviewer agrees with the voltage and the energy (24 Dec); the wait stays 0.07 s.
- **Opening the GV14 doesn't make the output dead.** With a welded charger relay, LOAD+, the outlet and the inverter stay live from the charger. Only the mains plug ends that.
- **It isn't only the hung relay:** a relay fault (`E_RLY`) and the temperature trips (T1, T2) drop both outputs at once, so the GV14 may also be the one that breaks the charge current then.
- **The readback can mislead:** an open wire to the relay's coil also reads as "driven", because nothing on the board pulls that node up (the same is true of the GV14's X2).
- **No answer from GIGAVAC on file** (repo, private notes and mail searched, 24 Dec). Nobody has asked them yet.
- **Why no test (24 Dec, with `main-battery`):**
  - Voltage left to hold an arc: 14.4 V charger setting minus the pack, so at most 4.4 V with a 10 V pack. Worst case 20 V (top of the charger's trip band) minus 10 V = 10 V, and only for a moment.
  - Lowest voltage that holds an arc: fine silver 12 V, silver cadmium oxide 10 V (TE, [contact arcing](https://www.te.com/en/products/relays-and-contactors/electromechanical-relays/intersection/contact-arc-phenomenon.html) and [contact life](https://www.te.com/en/products/relays-and-contactors/electromechanical-relays/intersection/relay-contact-life.html); ⚠️ read through a page summary, for ordinary relays). ⚠️ Sensata doesn't give the GV14's contact material or its gas.
  - The wiring's stored energy can still draw a short arc: 27 µH × 20 A / (10 V − 4.4 V) is about 0.1 ms. The direction of the current matters for blowing out a lasting arc, and here there is none to blow out.
  - The worst case has no margin against the 10 V figure. Accepted because it needs a hung relay and the charger at its trip limit together, and the result would be contact wear, not a contactor that can't open ⚠️ (judgement).
- **LOAD+ after such an opening is not measured either ⚠️.** The charger is meant to settle at 14.4 V, but MEAN WELL gives no overshoot. Bounds: its trip at 16 to 20 V, which latches off (NPB-360 sheet 2026-07-06); the inverter switches off at 16.5 ± 0.3 V (NTS-400P sheet), and what its input survives above that isn't published; on the board D902 clamps from 16.7 to 18.5 V behind F202 (2 A). Any later test: charger and a separate 12 V battery on the bench, never the pack.

## 14. Measuring the contacts with the GV14 out of the pack (24 Dec 2026, asked by `firmware` and `main-battery`)
Only after the GV14 has opened against charge current (§13). In the pack, A1 and A2 can't be reached safely with current flowing (`main-battery`). A new contactor is measured the same way before it goes in. ⚠️ Written from the sheet, not tried.

**Two sources, not one:**
- Contacts: the plan's bench supply (Korad KA3010D, 10 A), directly across A1 and A2.
- Coil: a 12 V DC adapter, 5 A or more. **Not on the plan; buy it only if this ever happens.**
- **Why not one supply with a load resistor:** the supply gives 10 A in all and the coil takes 0.23 A of it, so the contacts stay under 10 A; it needs a load of about 125 W that isn't on the plan; and if the supply reaches its limit its voltage drops, the coil may let go, and the contacts open under current.
- With the supply set to 2 V there is far too little voltage for an arc, whatever goes off first.

**Steps**
1. The GV14 alone on the bench, nothing else on its studs. Korad off, set to **2 V, 10 A**.
2. Korad to A1 (+) and A2 (−) with ring lugs under nuts. The meter's two clips go on the **bare stud ends**, not on the lugs or nuts. Meter on its mV range.
3. Adapter into the mains first, then clip it to the coil: red to +, black to −. The coil must get its voltage at once, not as a slow rise (sheet, note 7). It clacks.
4. Korad still off: write down the mV (zero reading).
5. Korad on. It must show 10 A at well under 2 V. If it sits at 2 V, the contacts are open or a lug is loose.
6. After about 10 s write down mV and A. **Korad off**, then the coil off.
7. Do it three times. The value is mV minus the zero reading, divided by A. Type in the highest.

**Limit:** 0.40 mΩ, so 4.0 mV at 10 A (sheet: 0.4 maximum, 0.3 typical; above the maximum it counts as worn out). Above it: new contactor. Under 0.05 mΩ: the clips aren't on both studs. A meter error of 0.5 mV is 0.05 mΩ here, so a value of 0.35 to 0.40 is a pass with no margin: measure again with another meter, or replace it.
