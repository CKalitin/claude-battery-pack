# BMS rev C1 bring-up, in order (updated 2026-12-24; not yet run on a board)

Board only until step 9: **no pack, no GV14, no relay** before it. Read bench-checks.md first (it holds the assumptions and the destructive test). Every step: stop on a failure, write the value and the date. ⚠️ = number from a datasheet or estimate, not yet seen on a board. Do not plug or unplug any connector live. One exception: J208 (button), a dry contact carrying under 0.2 mA.

Tools: current-limited supply, DMM, oscilloscope (step 15 only, see below), USB-C lead, cell simulator on a **spare flex** (below), 12 V resistor loads for GV14 (12 Ω 20 W) and relay (91 Ω), sacrificial board for I3.

**Cell simulator: a spare flex, no flat cable or breakout** (24 Dec 2026). It has the right plug, contact side and pinout by design. ⚠️ Not yet tried.
- Solder TH1-TH5 on it as on the pack's flex (`../../flex/hand/README.md`). Leave one off until step 8's open-NTC check is done.
- 4 × 1 kΩ in series across the rings: T1 to T2, T2 to T3, T3 to T4, T4 to T5 (CELL0 to CELL4). Wires or M3 screws and nuts in the ring holes.
- Supply minus to T1 and J203 pin 6, plus to T5 and J203 pin 2. Connect with the supply off.
- Keep this flex's copper fuse necks intact: the neck-opening test uses the other spares.

**Oscilloscope: only step 15 really needs one** (24 Dec 2026), so a borrowed one is enough. Any scope of about 1 MHz or more with a x10 probe rated 100 V or more (the kick should last around a millisecond ⚠️ estimate).
- **Needed, step 15:** the voltage on X2 when the real GV14 coil switches off. A multimeter is too slow, and the 55 V clamp inside the GV14 is only a listed value. Do this before the contactor is used in the pack. In the same session, time the GV14 contacts opening (for step 23).
- **Step 5 (USB plug-in peak):** scope if there is one. Otherwise check 3V3 with the meter after each plug-in and write "peak not measured" (simulated 5.17 V against 6 V).
- **Step 14 (precharge):** no scope. Peak current = B+ / R911: measure R911 with the meter (10 ohm). The console prints the LOAD+ curve.
- **Step 17 and bench check 9 (relay K1101):** no scope. The relay latches, so a stray pulse long enough to matter flips it: set it each way, reset and power-cycle the board, and check with the meter on J207 that it hasn't changed.
- **Bench check 16d (pump delay):** no scope if 16c (a) passes at both 0.5 and 4.7 mF.

| # | Do | Pass | If not |
|---|---|---|---|
| 00 | **Before any power:** mark every plug with its header number, then offer the smaller plugs to the bigger headers (`connector-pinout-check.md` section 4), nothing connected. Do it as soon as the headers are soldered | every plug marked; what the real parts allow is written down | a smaller plug that seats: keep it away from that header |
| 0a | **Fit relay K1101 (EE2-5TNUH-L) first of all the hand-soldered parts**, before Q1101, Q1102 and the plugs: PCBWay leaves it off and its pads already carry solder. Hot air, not an iron: the leads end under the body, only 0.40 mm of pad shows. Flux; pin 1 to the board's pin 1; low airflow; Kapton over the small parts around it. KEMET's limits, measured **on the board at the leads** (not the dial): 240 °C maximum, 70 s maximum above 220 °C. Practise on one of the spare boards. Then fit Q1101, Q1102 (JW6) and the rest. ⚠️ Not yet tried | before Q1101/Q1102 go on: 178 Ω ± 10 % from pad 1 to 12 and from 6 to 7; no short from 4 to 5 to anything else; all ten joints wetted, body flat | without K1101 the inverter counts as "on" and precharge can't finish: keep the inverter unplugged until it is fitted |
| 0 | Underside: every conducting tail cut to 0.7 mm maximum, solder included, checked with a gauge (steps in `../hw/fab-notes.md`, "Hand-soldering at home"). Inspect: polarity (D301, D302, D303, D902, D1201, U401 pin 1, J201 lever), no bridges at U401, U501, U301; DMM ohms: B+ to GND, +5V, +3V3, LOAD+ to GND, REG2 (C415) to GND, CHASSIS to each | no short: > 1 kΩ on every rail (B+ reads through the IMD divider, MΩ) | find it |
| 1 | B+ 12.0 V, limit 50 mA, nothing else. Button not pressed | draw < 1 mA; +5V 0 V, REG1 0 V (SHUTDOWN) ⚠️ | BQ or TVS |
| 2 | USB only, no B+ | +3V3 3.20-3.40 V; V_LDO ≥ 3.9 V at a 4.40 V source; +5V < 0.3 V; B+ < 0.1 V; LED rail off; both gates < 0.1 V (bench 4, 5b) | back-feed: stop |
| 3 | USB only: flash the ESP32, console on USB-JTAG, UART0 log off. Build with `CONFIG_BMS_K1101_FITTED` on once K1101, Q1101 and Q1102 are fitted (default off: the relay is then neither driven nor tested); same for the pack build | enumerates; IDF "hello"; boot from flash after a reset | IO0/EN pads |
| 4 | USB only: read SH, BQ SPI idle, GPIO33/40/42 (open) levels | firmware sees the BQ silent and holds every output low | |
| 5 | Plug in: USB 4.75 V low, hot-plug short and long cables | LDO VIN peak < 6 V (sim 5.17 V) | bench 5 |
| 6 | B+ 12.0 V (J3 pin 2, GND 6), press the button | REG1 3.30-3.45 V, +5V 4.9-5.1 V, +3V3 3.28-3.35 V; BAT pad ≈ 11.3 V; V_LDO ≈ 4.6 V; draw < 150 mA with Wi-Fi off | |
| 7 | BQ SPI, cold start, blind: write MISO_REG1 = 0x60, SWAP_TO_SPI 0x7C35, read back | reads valid, CRC clean, device number 0x7695 ⚠️ | bench 1, 13: lower clock (≤ 500 kHz) |
| 8 | **RAM trial** (bq76952.md 7.2): 12.8 V, cell simulator; write 0xED then 0xFD, registers of 7.3 except OTP | REG2 4.5-5.5 V at C415; DDSG and DCHG high with no fault; open NTC → DCHG low; tap < 2.78 V 2 s → DDSG low; < 2.60 V 5 s → SHUTDOWN | fix the list; **never write OTP until this passes** |
| 9a | **Wrong-OTP test (RAM only, before step 9, first board):** write 0x0D to 0x9236 in RAM, GV14 and relay loads fitted, run the boot test | firmware reports `E_OTP_REG2`, no pulse, no close; then 0xFD in RAM: boot test passes. Also cut REG2 (0x0098, REG2 off): `E_REG2`, G3 and C3 both fail | firmware fix before any OTP write |
| 9 | **OTP write** (4 × 1 kΩ simulator on J1, 11.3 V on B+ and VC16; firmware gates on the simulator rise check: balance cell 1, cells 2-4 rise ≥ 0.5 V (≈ 3.69 V), B+ 10-12 V, then OTP_WR_CHECK and a typed confirmation) | OTP_WR_CHECK byte 0 = 0x80; write result OK; readback 0xFD at 0x9236 | stop |
| 10 | Off ≥ 5 s, simulator on, 12.8 V: repeat 8 from OTP, ESP32 held in reset | same results from OTP alone | |
| 11 | **Coil off until REG2 is 5 V:** with REG2 measured at U802.5 and U1002.5 first 0 V, then 4.5-5.5 V, command GV14_EN and CHG_RLY_EN each time | off at 0 V; on only at ≥ 4.5 V with DDSG/DCHG high. (The board cannot measure REG2 itself: firmware uses the register and G3/C3) | stop |
| 11b | Interlock I1, I2, I4 (bench-checks): REG2 5 V at U802.5/U1002.5; SHUTDOWN: both off; REG2 off with GV14_EN pulsed: X2 high | as listed | reject board |
| 12 | **NTCs:** TH1301 and the spare flex's five, all at a measured room temperature | TH1301 and NTC4/5: 0.77 V at 25 °C, 0.86 V at 21 °C, ± 0.03; BQ's three: about 2.4 °C below room, ± 2 (1 kΩ series makes them read cold) | open ≈ 3.3 V, short 0 V |
| 13 | **Self-test** (selftest-spec.md) with a 12 Ω load on J4 instead of the GV14, 91 Ω on J6 | G0-G4, C0-C4, P1-P4 as tabled | no load connection until fixed |
| 14 | **Precharge:** P1-P4; then Q901 + pump into a 4.7 mF ⚠️ + 1 kΩ load at LOAD+ | LOAD+ to ≥ B+ − 1 V in < 0.5 s, peak 1.4 ± 0.2 A, R911 < 60 °C; pump static leaves LOAD+ < 0.1 V | R911 is 21 W if driven steadily: stop on > 0.5 s |
| 15 | **Contactor path:** 12 Ω load on J4, GV14_EN and DDSG | off with either low; on only with both; X2 ≤ B+ + 80 V (**scope**) with the real GV14 coil, contacts unloaded | stop |
| 16 | **Charger relay** with 91 Ω, AC_SENSE 0, 7.3 and 14.6 V | off with either low; AC_SENSE ADC 1.02 V ± 5 % at 14.6 V, 0.51 V ± 5 % at 7.3 V, < 0.05 V at 0 V (range 0-1.1 V; ± 5 % = 1 % divider pair ± 2 %, calibrated ADC ± 2-3 %, supply ± 0.5 %) | |
| 17 | Inverter remote: 20-50 ms pulses, 1000 cycles | INV_STATE matches every time | bench 8 |
| 17a | **Open-fuse gate and bleed**, on the bench bus with 0.5 mF, then 4.7 mF (25 V or more) and 1 kΩ on LOAD+: bench checks 16, 16a (a), 16c. Fit R_BLEED for 16c; epoxy it only after 16c passes. Checks 16a (b) and 16b need the inverter: do them in the pack, before the first close with the inverter connected | firmware refuses to close with F202 pulled; 16c values as listed | no close with the inverter connected |
| 18 | LED: 1 A resistor on J5, rail on/off, short | rail 4.8-5.1 V; FLT low on a short, 3V3 does not dip; 2 A max | |
| 19 | Shunt (J202) bench supply, 500 kHz, OC flag: polarity | valid frames; write the polarity down (unknown) | bench 11 |
| 20 | IMD: calibrate r0, chassis lead on/off, 2.2 MΩ faults | bench 10, 10a, 10b | alarm stays off until stored |
| 21 | Sleep: SHUTDOWN current from B+ 12.8 V at 25 °C | ≤ 10 µA typ ⚠️ (11 µA datasheet-max sum) | find the leak |
| 22 | Pack: J202-J207 first, B+ live on J203, then J201 (flex); its live fingers stay under Kapton until then. **J208 (button) goes in after J201**, button not pressed while plugging; J208 may be plugged and unplugged with J201 in, B+ live, asleep or awake, contactor open. The board can only be woken by the button, so for steps 22 and 23 plug C07 in loose (button not yet in the lid), then unplug it and plug it again with the lid. Taking apart: hold the button 10 s (contactor open, board off), J208 out with the lid, Z-strap out, then J201 out before J202-J207. **Every time the Z-strap or B+ ring goes back on, J201 must be out first and goes in again last** (J201 in: the inrush pulls the BQ's VC0 below its −0.3 V limit for a few µs, `sim/strap-hotplug/`); taking the strap out with J201 in is fine, contactor open and board off. Count the J201 cycles: 20 rated. Cells in range, then repeat 8 read-only, then 13 | all pass with LOAD+ < 1 V | do not close the contactor |
| 22a | **IMD calibration in the pack** (bench check 10a): healthy pack, chassis lead on, mains and USB unplugged, store r0. A value stored on the bench in step 20 does not count | r0 within 0.02 of 0.3125 | don't store it; the alarm stays off |
| 23 | First close of the GV14, unloaded, precharge first | self-test G-steps pass; LOAD+ = B+; no arc sound; release ≤ 25 ms ⚠️ (from step 15's scope session) | open by button |
| 24 | Wi-Fi, lid closed, stub antenna PRO-EX-348 on the lid (moved from the rear plate, MB-53): signal at the place the pack will sit, against the old whip if it is at hand | page loads and stays connected ⚠️ no dBm limit set | fallback: 31 mm wire straight out of one grill hole (PCB-36, option C) |

**Not covered here:** E1 under +5 V overvoltage (bench I3, sacrificial board), ALL_FETS_OFF (I5), RST_SHUT recovery (I6), IMD with real converters, 60 °C runs.
