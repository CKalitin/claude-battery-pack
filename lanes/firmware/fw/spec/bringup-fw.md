# Bring-up firmware: a console build for bringup.md steps 3–21 (draft 2, 2026-12-16: pcb's answers folded in)

Plan phase 9: "one build per step, RAM trial before any OTP write, OTP writer gated behind a build flag". Instead of one image per step, a single **bring-up build** (`CONFIG_BMS_BRINGUP=y`, never the pack build) takes typed commands on the USB-JTAG console. The step order and pass values are pcb's (`lanes/pcb/bms/design/bringup.md`, draft 2026-11-30); this file only says what the firmware does for each step and what it refuses.

## Rules the console enforces
1. **Every output starts low and returns low.** Boot drives GV14_EN, CHG_RLY_EN, PRE_EN1, the pump, INV and LED_EN low before the console opens (step 4).
2. **Every output command is timed.** No output stays on past its cap; the console drops it on its own:
   | Output | Cap | Why |
   |---|---|---|
   | PRE_EN1 + pump (Q901) | 500 ms, then 10 s off before the next | R911 is 21 W if driven steadily (bringup 14); runtime-safety R911 budget |
   | GV14_EN | 5 s | 12 Ω test load is 12 W; long enough to read DDSG gating (step 15) |
   | CHG_RLY_EN | 5 s | 91 Ω load (step 16) |
   | INV pulse | 20–50 ms per pulse | bringup 17 |
   | LED_EN | 10 s | 1 A test resistor (step 18) |
3. **One output at a time**, except the pairs a step names (step 15: GV14_EN with DDSG; step 11: GV14_EN or CHG_RLY_EN with REG2 changes).
4. **Not with cells.** Before the first output, REG2, RAM-trial, test or OTP command the console balances cell 1 and requires cells 3 and 4 each to rise ≥ 0.5 V within 2 s (pcb, 2026-12-16, review M3; changed 2026-12-24). Behind the 4 × 1 kΩ simulator they rise about 1 V (12.8 V: 3.2 → 4.18 V; 11.3 V: → 3.69 V); real cells move < 10 mV. Cell 2 is not judged: the BQ also pauses balancing on cells adjacent to the one measured (TRM SLUUBY2B §10.2). During the check COV (0x9278) is 90 (4.55 V) in RAM; the old value (72 or 86) is then restored and read back. A COV trip is never proof. If the check is cut short, every output and OTP command is refused until a BQ reset, then `bq id`. Not seen: a live swap of J201 while J203 powers the BQ. The result is latched until a BQ reset (Battery Status POR, bit 3), which also clears the device-number and RAM-trial results. Also refused: any cell > 3.7 V, stack > 14.0 V, ALERT low, no BQ sample; these repeat every 10 ms while an output runs and drop it. Before the baseline the console sends SLEEP_DISABLE (0x009A), waits 1.5 s and requires SLEEP_EN, SLEEP, POR and CFGUPDATE in Battery Status all 0; otherwise it refuses with the reason. The whole check takes about 3 to 10 s.
5. **OTP write only in a separate build** (`CONFIG_BMS_BRINGUP_OTP=y`), and only after, in the same power-up:
   - the device number read 0x7695 ⚠️ (step 7),
   - a RAM trial wrote and read back every row of bq76952.md §7.3 (step 8),
   - the operator types `otp write 9236` (the REG0/REG12 address, so it can't be typed by habit),
   - B+ reads 10.0–12.0 V (§7.1) with the 4 × 1 kΩ simulator on J1 (pcb changed step 9 on 2026-12-16), and the rise check of rule 4 has passed (ALERT is not checked here),
   - `OTP_WR_CHECK` byte 0 = 0x80.
   Any miss: refused with the reason. The write is irreversible (OTP bits only go 0 → 1).
6. **Nothing runs on its own.** No command repeats, no auto-close, no Wi-Fi (radio off in this build).
7. **`out gv14` only onto a charged bus:** LOAD+ from B+ − 1 V to B+ + 1 V and B+ at least 10.5 V, read fresh. B+ is the sum of the four cells (± 10 mV each) and must agree with the stack reading within 0.6 V, or a cell reads wrong; LOAD+ reads ± 0.5 V until `load_off` is stored. A higher outside source is caught for certain only above B+ + 1.55 V. After `pre`, an open F202 can leave an isolated node near B+, which this rule can't tell from a charged bus. `pre` starts only with LOAD+ under 1 V. On the bench that means 1 kΩ (0.5 W) from B+ to LOAD+, bench bank off. The `crash … gv14` command of the reset-test build obeys it too.
8. **`test`, `bq id` and `shut` clear the simulator proof** (each can hide a BQ reset): run `bq id` and `bq ram` again, and the simulator check repeats itself, before the next output.
9. **`reg2 on/off` is remembered** until a BQ reset and sent again as the last step before each output (90 to 100 ms wait after off); if that fails, the output is refused. `bq cfgupdate` only enters and leaves CONFIG_UPDATE, all outputs off, and does not re-apply it: measure REG2 at U802.5.
10. **Every answer is one of two** (2026-12-25, pcb): an output or crash command prints one line starting `REFUSED: ` with the reason, or one starting `ON: ` with the output's name, printed only after the pin was read back high. The end prints `OFF: ` with the name, the reason (`cap`, `stop`, or what dropped it) and the time on. A crash ends without `OFF: `. So "0 V on the load" counts as a result only below an `ON: ` line. Every other refusal of the console, a mistyped command included, starts with `REFUSED: ` too.

## Which build
| Build | For |
|---|---|
| `mkbuild.sh bu` | every step but 8 and 9: no OTP writer inside |
| `mkbuild.sh buotp` | steps 8 and 9 only, one power-up |
| `HWD=1 mkbuild.sh buotp` | the same with the host-watchdog table (bq76952.md 7.4), folder `buotp-hwd`. Only after bench check 23 has passed |
| `mkbuild.sh rt` | crash and restart tests (runtime-safety.md §11), before or after the OTP write |

`K1101=1` in front of the command builds any of them for the fitted inverter relay, in its own folder (`bu-k1101`, `buotp-k1101`, `rt-k1101`); step 17 and, for the coil gates, bench check 9 need it. The first lines on the console name the OTP writer, K1101 and the OTP table (`normal, no host watchdog, 42 registers` or `WITH HOST WATCHDOG 2 s, 43 registers`): read them before anything else.

## Scripted steps (pcb, 2026-12-16)
Each step command prints the raw values **and PASS/FAIL against bringup.md's window**, and a FAIL in a step marked "stop" (7, 14) ends the run. Windows (portable table `BU_WIN`): step 7 device number 0x7695; step 12 TH1301 0.77 ± 0.03 V, NTC4/5 0.77 ± 0.02 V, BQ 22.6 ± 2 °C; step 14 LOAD+ ≥ B+ − 1 V by 500 ms (else Q901 off at once, stop) and pump static LOAD+ < 0.1 V; step 16 AC_SENSE 1.02 V ± 5 % at 14.6 V, 0.51 V ± 5 % at 7.3 V and ≤ 0.05 V at 0 V (pcb: two points so a wrong resistor or attenuation fails). A raw `rd` command stays for debugging.

## Commands, by bringup.md step
| Step | Command | Firmware does | Prints |
|---|---|---|---|
| 3 | (boot) | IDF hello, build id, reset reason | `bringup <git id> reset=<why>` |
| 4 | `in` | read SH, ALERT, button, GPIO33/40/42, every sense input; outputs held low | each level |
| 6 | `adc` | REG1-side ADC reads: PACK, LOAD+, AC_SENSE, NTC4/5, TH1301 | mV each |
| 7 | `bq id` | blind MISO_REG1 = 0x60, SWAP_TO_SPI 0x7C35, read device number, CRC error count | number, CRC errors |
| 8 | `bq ram` | CONFIG_UPDATE, write §7.3 rows in order (Vcell Mode first), read each back, exit | row by row: wrote / read / ok |
| 8 | `bq st` | Safety Status A/B/C, Alarm Status, FET status (DDSG, DCHG) | flags |
| 9 | `otp check` / `otp write 9236` | rule 5 | each gate, then result |
| 9a | `bq reg2wrong` | write 0x0D to 0x9236 in RAM only, then run the boot test | expected `E_OTP_REG2` |
| 11, 11b | `reg2 on` / `reg2 off`; `out gv14` / `out rly` | REG2 via 0x0098; output on for its cap | input levels during |
| 12, bench 36 | `ntc`, `ntc <room in 0.1 °C>` | TH1301, NTC4, NTC5, BQ TS1/TS3/DFETOFF. With the room temperature (`ntc 215` = 21.5 °C, 5 to 40 °C) also each BQ reading minus what it should be, with all three cell NTCs fitted and at that temperature | mV and °C; error within ±1.0 °C: PASS. The fixed windows are for 25 °C and don't count then |
| 13 | `test` | the full boot self-test (selftest.c, unchanged) | the JSON report |
| 14 | `pre` | one precharge pulse burst ≤ 500 ms, LOAD+ sampled every 10 ms | LOAD+ curve |
| 15 | `out gv14` | as above, DDSG read before and during | levels |
| 16 | `out rly`; `ac` | relay on for its cap; AC_SENSE | levels, mV |
| 17 | `inv <n>` | n set/reset pulse pairs, INV_STATE checked each time; cells, ALERT and `stop` are looked at before each pulse, and an early stop ends with an off pulse | mismatches |
| 18 | `led on` / `led off` | LED_EN for its cap, FLT read | FLT level |
| 19 | `shunt` | 20 frames | current, OC flag |
| bench 28 (b) | `shut time` | USB power needed. The pulse of `shut`; SNS_GV14 sampled every 1 ms for 5 s from the rising edge; nothing is sent to the BQ. Allowed with the coil on (Q801 bridged) | at the end: the coil at the edge, each change with its time (20, then a count), the coil after 5 s, the longest time between two samples; and, read before the edge, whether the BQ's host watchdog is on: it can drop the coil by itself at about 2 s, so an off from then on doesn't prove the pulse. `bq id` is needed again |
| bench 28 (b) | `shut reg2off` | the same, but after the pulse the pack's own E_X2 step (`st_x2_step`) every 100 ms: REG2 off (0x0098) while the coil reads on. Nothing during the 1.2 s pulse, as in the pack | also each send, acknowledged or not, and how long after it the coil went off; when the pack would have pulsed again (not done here) |
| bench 23 | `bq hwd` | after a full `bq ram`: writes 0x9263 = 0x02 and 0x92B2 = 2 in RAM. Refused if 0x9238 isn't 0 (could switch REG1, and so the ESP32, off). The idle console reads the BQ every 0.1 s, so the watchdog runs out only when the ESP32 is held in reset | 0x9238, 0x9263, 0x92B2, 0x9267 (0x56) and 0x926B (0xE2), then `host watchdog trial: on, 2 s` or `FAILED` |
| bench 27, 32 (a) | `shunt rate [minutes]` (10 if left out, 1 to 60) | one read every 10 ms through the pack build's own shunt function, on counted ticks: a missed slot is skipped, never made up for. Any key stops it. Outputs off. Nothing talks to the BQ meanwhile | every 60 s one line; at the end reads made and planned, good, bad CRC, missing (every read in one of the three, with their sum), counter repeats, longest standstill, jumps of more than one, lowest and highest raw mA, mean and longest time between reads, then `shunt rate: PASS`, `FAIL` or `STOPPED, no verdict` |
| 20 | `imd` | IMD ADC only (r0 store is a later step) | mV |
| 21 | `off` | BQ SHUTDOWN | (board goes dark) |
| bench 28 | `shut` | all outputs low, then BQ SHUTDOWN (RST_SHUT high 1.2 s), with the wake button held to see the soft shutdown | what is left: levels, and whether the BQ still answers |

Steps 0–2, 5, 10, 22 and 23 need no firmware command (meter or the pack build).

`shunt rate` passes only with the full length, at least 99 % of the planned reads, no bad CRC and no missing reply. After a bad frame the driver starts the module again (about 20 ms ⚠️ calculated), as in the pack build, so each one also costs about two reads and shows as a jump of the counter. A reply is "missing" when all bytes are 0x00 or 0xFF, or a clean frame that answers something else. A counter that stands still for exactly 16 counts can't be seen. How often the module counts is not known ⚠️: repeats and jumps are printed, not judged.

### What stays in the BQ's RAM
The OTP write burns the BQ's RAM as it stands. `otp check` and `otp write` first write this build's table, so whatever the table names is right. Checked command by command (2026-12-25), and `bu_otp_clean` in hosttest runs them all and compares the whole OTP:
| Command | Leaves in RAM | Put back by |
|---|---|---|
| `bq hwd` | 0x9263, 0x92B2 | 0x9263 by the table, 0x92B2 **not** by the normal one. So the OTP step first reads 0x9263, 0x92B2 and 0x9238 and refuses unless they are 0, 60, 0 (HWD build: 2, 2, 0). Way out: switch the BQ off and on |
| `bq reg2wrong` | 0x9236 = 0x0D | the table; the RAM proof is cleared too |
| simulator check | 0x9278 (COV) while it runs | itself; if cut short, the OTP step is refused |
| `test` | 0x9301, 0x9302 | itself and the table |
| `bq id` | 0x923C = 0x60 | the table |
| `bq cfgupdate`, `reg2 on/off`, balancing, `shut` | no data memory | |

## Portable part (host-tested)
`selftest/st_bringup.{h,c}`: command parsing, the cap table, rule 3 (one output), rule 4 (cell/stack/ALERT refusal) and rule 5's gate sequence as a pure state machine. The ESP glue (`esp/main/bringup.c`) only calls the HAL. Host tests check every refusal and every cap; mutants as for the rest of selftest.

## Status
- Portable core done: `selftest/st_bringup.{h,c}`, `make test_bringup` **88 checks, 0 failures**; `mutate.py` bring-up mutants all killed (155 in all, the same 4 old survivors).
- ESP glue written (`esp/main/bringup.c` + bring-up HAL in `hal_esp.c`, Kconfig `BMS_BRINGUP`, `BMS_BRINGUP_OTP`): pio build SUCCESS with -Werror (bring-up + OTP 85.1 % flash; normal builds unchanged 83.5 / 85.2 %). Not run on hardware; independent review pending.

## Review 1 (fresh reviewer, 2026-12-16): 0 blockers, 5 majors
- M1 fixed: while an output is on only `stop` and quick reads run (`in adc rd bq st ac imd`); nothing that blocks can hold an output past its cap, and `inv`, `bq ram`, balancing can't start beside one.
- M2 fixed: `test` and `bq reg2wrong` obey the halt and the cell/ALERT gate, and count as a precharge (10 s cooling from the end of the self-test).
- M4 fixed: the RAM trial writes REG12 Config 0xED, then the table's 0xFD (bringup.md step 8).
- M5 fixed: step 14 judges the smallest B+ − LOAD+ seen during the 500 ms (samples every 20 ms during the burst; BQ PACK pin refreshes every 189 ms), and only when the burst ended at its cap. The pump-static check is `pre static` (Q901 on, pump pin held high, LOAD+ must stay < 0.1 V for the 500 ms; added 2026-12-16).
- M3 fixed with pcb's method: the rise check of rule 4 (cells 2 to 4 then, 3 and 4 since 2026-12-24), latched until POR; step 9 now runs on the simulator.
- Re-review (2026-12-16): M1, M2, M4, M5 closed; one new MAJOR (COV trip accepted with OTP thresholds) fixed as above; two minors fixed (`bq reg2wrong` checks cooling before writing RAM; fresh B+ sample taken right before CONFIG_UPDATE, since the BQ stops measuring inside it, TRM §7.6). Third check: clean apart from that minor, now fixed.
- Minors noted: an esp_timer backstop now drops every output 50 ms past its cap even if the console loop hangs (added 2026-12-16; the pump also stops by itself in ~100 ms ⚠️); `bq id`/RAM-trial flags survive a BQ reset while USB keeps the ESP32 up; `led on` doesn't send the black frame first.

## pcb's answers on the ⚠️ items (2026-12-16)
- Blind SPI: sequence confirmed (bq76952.md §8, B11, E3); now waits 12 ms after SWAP_TO_SPI, and `bq id` proves it by reading 0x7695 (FAIL and stop otherwise).
- Security: `bq id` reads Battery Status SEC1:0 (TRM 12.2.16); if not FULLACCESS it sends TI's default keys (unseal 0x0414, 0x3672; full access 0xFFFF, 0xFFFF; TRM 0x9257-0x925D) and re-reads. RAM trial, `bq reg2wrong` and OTP are refused unless FULLACCESS (`bu_mark_sec`, 88 host checks).
- **Inverter remote polarity: a bug in the shared HAL, fixed.** `h_inv(true)` pulsed the SET coil, i.e. remote OFF, while the self-test (V1) and the runtime core both mean `true` = inverter on. So the core's "inverter off before opening" would have pulsed RESET and left the inverter ON. Now `on` = RESET coil = CN301 1-2 open = INV_STATE high; `off` = SET = shorted = remote off = INV_STATE low (pcb inverter-remote.md). `inv` does one RESET first (the relay may ship flipped). Second review: the input bit `IN_INV_STATE` is set when the pin is LOW (st_inputs_from_pins), so self-test V1, `inv` and the simulator read it backwards; all three now treat a set bit as "remote off" (selftest 184/0, core 198/0, fuzz 6 M steps clean). Only built in with K1101 fitted (`CONFIG_BMS_K1101_FITTED`, default off), so no shipped default build drove it.

## Calibration checklist (bench; console build, outputs off)
`cal show` lists every field, its value and whether it was measured. `cal <name>=<int>` saves one field, and `cal <name>=clear` returns it to its default. A value is kept only if the flash write succeeds. Both are refused while any output is on, so run them with everything off. An out-of-range value is refused: then find the cause, never work around it. The pack build reads the stored values at boot. `/status` shows `"cal":{"mask":…,"rejected":…,"load_cal":…}`, and a rejected store is logged at boot as `WARNING cal`.

| Field | When (pcb bringup.md) | How | Enter |
|---|---|---|---|
| `rail_3v3` (mV) | step 6, B+ 12 V | Measure +3V3 (not REG1, which sits on the same line of step 6) with a DMM to 1 mV. | The reading, if it is 3300–3350 mV (step 6 band). Below 3300 mV, store nothing: the 3300 default then reads the NTCs slightly hot, which is safe. Above 3350 mV, step 6 has failed: stop. |
| `shunt_off` (mA) | after shunt step 19 (frames and polarity checked), no current through the shunt | Run `shunt` 3 times and average the **raw** mA (20 frames each). | The average, rounded. Range ±300 mA. A bigger offset means a fault: check the shunt wiring and the Kconfig sign. |
| `shunt_gain` (ppm) | after `shunt_off`, **on the bench, not in the pack**: `shunt` is refused while any output is on, so the GV14 can't carry the current | Put the Tesla shunt module in its own loop: a current-limited bench supply in constant-current mode at 5 A (Chris's supply gives no more, 2026-12-29), a load, and a **reference shunt of 0.5 % or better** in series (a DMM clamp is ±2–3 % ⚠️, most of the ±3 % window, so it is not good enough). Average the raw reading; `cal_mA` = raw − shunt_off. | Measure at 5 A, then swap the two leads on the shunt and measure at 5 A again: 1,000,000 × (I_ref1 + I_ref2) / \|raw1 − raw2\|, rounded (currents without sign, raw with sign). The offset cancels, and the 10 A span leaves about ±1 % at worst ⚠️: 0.5 % from the 50 mA steps of the reading, 0.5 % from the reference. Range 970,000–1,030,000 (±3 %). Outside that, the shunt model or I_ref is wrong. |
| `ntc_off` (0.1 °C) | pack assembled, lid on, at rest ≥ 1 h | Put a reference thermometer in the box air near the board. Run `adc` and read TH1301 in 0.1 °C. | (air − TH1301) in 0.1 °C. Range ±15 °C. Display only (dashboard "BOX AIR"), never used by protection. |
| `load_off` (mV) | bench check 30 (pcb/bms/design/bench-checks.md): bench supply and simulator, all outputs off, bank off, short wire from B+ to LOAD+; take the wire off again at once | DMM on TP901 (LOAD+) at 11.3 V and 13 V. `adc` prints "PACK pin raw … mV". | Raw minus DMM, the mean of the two points. Range ±500 mV; more means a fault, find it. The two points should agree: a difference that grows with the voltage is a gain error, which this value can't remove ⚠️. Every board, before the pack image. **Then check it:** `adc` again; LOAD+ must match the DMM within 50 mV at both voltages (a wrong sign doubles the error). |
| `imd_r0` (ppm) | step 20, known-good pack, chassis lead on | Not defined yet: the ratio and its unit come from bench 10/10a. Until then the store accepts only 0. | Pending ⚠️. Until it is stored, the IMD alarm stays off. |

**What a calibration at its limits costs** (sim/test_core.c, sim/test_temp.c):
- Every current limit (idle, C2, 175 A, 300 A, 400 A) still trips within 3.1 % + 0.3 A of its value.
- Time-based limits stretch by the same factor. At gain 0.97, a real 300 A burst runs about 33 s instead of 30 s, and up to 180 A continuous is allowed against the SB175's 175 A.
- The 3V3 rail error at the board's 70 °C trip is ≤ 0.5 K uncalibrated and ≤ 0.1 K calibrated. ADC error (about 1–2 K ⚠️) comes on top and is not modelled.

`adc` now also prints NTC4, NTC5 and TH1301 in 0.1 °C, using the stored rail. It also prints the box-air estimate once `ntc_off` is stored.

## Open
- ⚠️ 0.5 V rise threshold and the 2 s window: pcb's numbers; confirm on the first board at step 8.
- ⚠️ 0x7695 on the -04: pcb believes every BQ76952 variant reads it (not re-read in the TRM). On a mismatch the console prints the value and refuses.

## To do before the boards arrive (about 11 Jan 2027; pcb's review of the bring-up, 2026-12-24; after the safety hunt)
1. **Done 2026-12-25** (`mkbuild.sh pack`; settings file `~/.config/bms-fw/pack.conf`, mode 600; the build stops if a setting is missing, doubled or a placeholder). At the start it prints one line, `settings: contactor core ON, K1101 fitted, LOAD+ bleed not fitted, shunt sign +1, Wi-Fi password set, website password set`. Was: `mkbuild.sh`: a pack build that takes `BMS_CORE_BENCH`, `BMS_K1101_FITTED`, `BMS_LOADP_BLEED`, `BMS_SHUNT_SIGN` and the two passwords from a private file outside the repo, and prints the settings at boot (for the passwords only "set" or "placeholder"). Bring-up steps 21a to 23 wait for it.
2. ~~`bu` without the OTP writer, and a separate build for steps 8 and 9~~ Done 2026-12-25: `bu` and `buotp`, see "Which build".
3. ~~Simulator check after OTP leaves ALERT low~~ Done 2026-12-24: COV can't trip during the check, so ALERT is no longer cleared. Host-tested, not run on hardware.
4. ~~A test build that hangs the safety loop on command~~ Built 2026-12-24: `mkbuild.sh rt`, command `crash <abort|loop|cs0|cs1|core|restart|ota> <gv14|rly|pre>`; how to run it: runtime-safety.md §11 (not yet run on hardware).
5. ~~LOAD+ after each gate pulse~~ Done 2026-12-25: `open-fuse gate: LOAD+ after each pulse 820 1590 … mV (B+ 12800 mV)`, the values the gate judged, on the serial console within about 2 s after the precharge has ended or failed.
6. Insulation monitor: read the ADC in the pack build, store `imd_r0`, raise the alarm (bring-up step 25, blocked until then). pcb's nominal ratio 0.3125, band 0.02.

7. Open-fuse gate with a partly discharged bus: **done 2026-12-25** (X1, runtime-safety.md §4 guard 6). If the first pulse lifts a bus that held over 3.0 V past B+ − 2 V but not up to B+ − 0.3 V, the close is refused without a latch and the page says why and when to try again. It never closes on that evidence. ⚠️ Bench: the voltage range where this happens (calculated: from 7.9 V up at 0.5 mF, 11.0 V at 4.7 mF, pack at 13.2 V).
8. From pcb's bring-up review (message 1702, 2026-12-24):
   - ~~With item 5, also print "gate skipped"~~ Done 2026-12-25: `open-fuse gate skipped, LOAD+ 12650 mV (B+ 12800 mV)`.
   - Bench check 16 (open fuse): boot with F202 in, pull it after the self-test, wait 2 s, ask for a close, expect E_PRE_OPEN. Booted with F202 out, P3 fails first and the gate is never reached.
   - Add steps 21a, 21b, 22a and 25 to this file.
   - ~~FW-9, BQ host watchdog~~ Firmware side built 2026-12-25 (decided by ops on 24 December 2026; Chris can overrule): `bq hwd`, the second OTP table and `HWD=1`, and the start-up wait (runtime-safety.md §11a). Not in any OTP before bench check 23.
9. From main-battery's one-night build plan (message 1713, 2026-12-24). New limits: build only after Chris's yes, which main-battery asks for:
   - First-use limit: opens above 40 A after 2 s (proposed), shunt reading, on by default and when the stored setting is missing or unreadable, cleared only by a two-step command on the page with the outputs off.
   - Charge timer: stops the charger after 8 h of charging. Open: the exact wording of EVE rev E 4.3.2, and what allows the next charge.
   - Not promised: per-pair resistance as proof of a tight joint. 0.1 mΩ on one cell's joint raises its pair by only about 0.02 mΩ, about 1 mV at 40 A.
10. Calibration in the assembled pack (pcb message 1737, 2026-12-24): the console build must never be connected to real cells, so `ntc_off` can't be measured with its `adc` command there. The pack build needs its own way to show the uncalibrated reading of every ADC sensor. Change the calibration table with it.
11. **Release conditions for the pack image** (coordinator, 2026-12-24):
   - Host tests of the ESP-side files catch every removal of a safety-relevant line. **Not fully met** (2026-12-25): every removal in `hosttest/mutate_glue.py` is caught or has a written reason, but that list is chosen by hand. Not testable on the host: the race between the web server on one CPU and a close on the other (`io_close_begin`), and anything that depends on real timing. `safe_off` in IRAM is checked on the built image (`esp/check_iram.py`, run by `mkbuild.sh`).
   - The burst budget survives open, close and restart (done in the core: runtime-safety.md §8, `sim/test_core.c`).
   - After a crash the bench shows only that the outputs go off by themselves, not how fast (runtime-safety.md §11; Chris, MB-56).
   - The 175 A step must not be used until main-battery's temperature run 13.11 (inverter idle, no airflow) has passed at 150 A.
   - The highest step can be lowered after that run (`STEPS` in core/pack_core.c). The model gives about 140 A without airflow.
12. LOAD+ against B+ (2026-12-25): B+ is now the sum of the cells, and `load_off` takes out the PACK reading's error. Without it, an error over about 0.3 V makes a healthy pack refuse or end in E_PRE (runtime-safety.md §4): measure it on every board before the pack image. Limits unchanged.
13. Cells against the stack reading (2026-12-25): note the sum of the cells minus the stack reading on every board at rest (`adc` prints both), and at full inverter load over at least 10 min. The pack opens with E_SPI when they are over 0.6 V apart for 1 s. At rest over 0.5 V: a fault, find it. Under load the largest gap should stay well below 0.6 V ⚠️ (inverter ripple, runtime-safety.md §4).
14. Charge level over a switch-off (main-battery, 2026-12-25; to build before the 175 A step is used, with a fresh review). 175 A needs a known charge, and that is only in RAM: the pack cools with the contactor open, goes to sleep after 10 min, and has forgotten it. Plan, as for the 8 h count (`core/pc_hours`): stored at switch-off only, "in use" at every start, so a power loss or a crash without the RAM copy gives "unknown", never an old number. Open: how long a stored level may be trusted. Until then: keep the page open while the pack cools (reading it holds the pack awake with the contactor open). Only a real full stop (14.1 V rule) makes the charge known at full, not a stop on one pair at 3.60 V.
15. Bench check 35 (c), pack build (2026-12-25): each time the charger relay is switched off with the contactor closed, the console prints `charger relay off at <mA> of charge current, contactor closed: node released after <n> ms, 2 A or less after <n> ms`. In 10 ms passes, so each number is up to 10 ms too high; -1 = not seen within 1 s. The page has no command that ends a charge without opening the contactor: the line comes when a charge ends by itself. Only an end above 2 A counts, such as one pair at 3.60 V or the 45 °C board pause; a full charge has tapered to under 5 A and may be under 2 A. The first number is the relay's coil node, not its contacts.
16. Bench check 35 (b), pack build (2026-12-25): once a contactor "to be checked" is shown to be all right and that is stored, the console prints `contactor: charger relay shown open, stored: it may close again`. Wait for it with the contactor open before a hang run: cleared by the press itself, the result isn't in flash yet at the crash, and the restart says "to be checked" although the RAM survived.
17. BQ silence (2026-12-25), every pack-type build: about 1 s after the start the console prints `BQ: longest time without a frame over the Wi-Fi start <n> ms (host watchdog: 2000)`, and later each new longest time from 500 ms up. Read it on the pack board itself, whichever list it carries, over at least 10 starts (bring-up 21a), before it goes into the pack: under 1500 ms, and on a 7.4 board no start may end in E_BQ. The count starts just before the Wi-Fi start, so the time from an ESP32 reset to the first BQ frame isn't in it (outputs off then). The host model assumes 1.2 s; nothing has been measured.
18. Temperature offsets (bench check 36): `gen_otp.py` takes 0x91CC, 0x91CE and 0x91D0 as three more rows of 7.3 (1 byte, signed, 0.1 °C; 45 and 46 registers), and refuses a value that doesn't fit its register. The RAM trial, `otp check` and the boot check use the generated table, so they follow by themselves. The firmware must not correct the reading a second time.
19. Bench check 35 (c) in the closed pack (2026-12-25): the last charger relay result above 2 A is also on the web page, Analysis, at the end of the line "Since it was built: …" (`rly_off` in `/api/live`), and is kept over a switch-off (NVS `rlyoff`, written with the outputs off). A stop at 2 A or less, or one cut short by the contactor opening within 1 s, is not kept.
