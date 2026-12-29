# Runtime safety specification, draft 2 (2026-12-03, firmware)

**Status: DRAFT 2.** Draft 1 reviewed by a fresh firmware-side reviewer 2026-12-03 (5 major, 6+ minor: folded in, tagged [fw review]).
**Earlier:** Draft 0 hardware-reviewed by pcb's reviewer, 2026-12-03 (`lanes/pcb/bms/design/reviews/fw-runtime-safety-2026-12-03.md`: 0 blocker, 6 major, 8 minor, 4 notes, all folded in below as [pcb Mn/mn/nn]). A fresh firmware-side review is still due. Not built, not tested. No code may implement a close path from this draft until it has passed an independent review and pcb has checked the hardware facts (rule in `../../plan.md`).
- Scope: everything after the boot self-test (`lanes/pcb/bms/design/selftest-spec.md` rev B, which stays the spec for boot checks).
- ⚠️ = unconfirmed. **Q-n** = question; the owner is given in §9.

## 1. What already protects the pack without firmware (never weakened by firmware)
Every row assumes boot check B1 passed: the OTP table (incl. Mfg Status Init FET_EN, FET_CTRL_EN, DSG FET Protections 0xE4/0xE6, CHG FET Protections 0x98/0xD5) reads back as written [pcb n1].
| Layer | Trip | Acts on | Source |
|---|---|---|---|
| BQ OTP CUV | 2.78 V for ≈ 2 s; recovers ≥ 3.04 V | DDSG low → GV14 opens | bq76952.md §7.3 row 21 |
| BQ OTP COV | 3.64 V for ≈ 250 ms; recovers ≤ 3.34 V | DCHG low → charger relay opens | row 22 |
| BQ OTC / UTC | 53 °C / ≈ 1 °C (BQ NTC 1-3) | DCHG | rows 23, 25 |
| BQ OTD / UTD | 60 °C / −20 °C ⚠️ | DDSG | rows 24, 26 |
| BQ OTINT | die over-temperature (Enabled Protections B 0x73) | DDSG **and** DCHG [pcb m3] | row 17 |
| BQ SHUTDOWN | 2.60 V for 5 s | REG1 off → buck off: the UV latch. **With USB plugged in the ESP32 stays up** (D302/D303 OR into the LDO): it then sees the BQ silent and must release RST_SHUT (state BQ_ABSENT_USB, all outputs low) [pcb m2] | rows 27-28 |
| Fuses | MRBF 250 A main, 50 A inverter, 30 A charger | power path | interface §1 |
| Two-FET ANDs | GV14 = GV14_EN AND DDSG; charger relay = CHG_RLY_EN AND DCHG | coils | B8, gv14-driver.md |
| Precharge hardware limit | AC-coupled pump: ≤ 6.5 ms after toggling stops | precharge path | B10 |
| Pull-downs at reset | GV14_EN R801 100 k → U801 (LV1T34 on +5 V) → Q801; CHG_RLY_EN R1001 100 k → U1001; PRE_EN1: GPIO46 strap pull-down + R904 100 k on Q903's base | **Requirement: any ESP32 reset, panic or brown-out opens the GV14** within its 12 ms release (pcb 2026-12-03, rev C netlist). The pull-downs alone don't do that: they act once the pin is released, and a panic or `esp_restart` on the S3 resets only the CPUs, so the pins stay as they were. There `safe_off.c` drops and releases them first (R4; every path and the open gaps: §11). If +5 V itself collapses the buffer outputs are undefined, but the gates then have no supply ⚠️ bench | pcb; esp32-pinmap.md |

**Not covered by hardware:** over-current below the fuses (BQ OCC/OCD/SCD are off: no SRP/SRN, afe.md), the D37 burst limit, NTC4/5 and board NTC (ESP32 ADC only), IMD, weld, charger stop on "full" or box air. **Those are firmware's job and the subject of this spec.**

## 2. States
| State | GV14_EN | Precharge | CHG_RLY_EN | Inverter remote | Enter | Leave |
|---|---|---|---|---|---|---|
| BOOT_TEST | low | test pulses only | test pulses only | init pulse (if K1101 fitted) | reset | pass → READY; fail → FAULT |
| READY | low | off | low | off (latched) | test passed, or opened cleanly | close request (§4) → PRECHARGE; idle timeout (10 min) → SLEEP, but not before the weld check at 15 min while LOAD+ is still up: the warning then shows for 10 min, off at about 25 min. A normally charged bus decays below that and can't hold the pack awake |
| PRECHARGE | low | on, ≤ 0.6 s per attempt, one retry per press, and a new press within 60 s of the last attempt gets no fresh retry (R911 heat) | low | off | §4 guard true | done → CLOSING; timeout → FAULT(E_PRE) |
| CLOSING | **high** | on, **≥ 20 ms after GV14_EN** (operate time) | low | off | precharge done | coil drive (X2) low within 5 ms and, at the next full scan, PACK ≥ B+ − 1 V with current consistent → CLOSED; else FAULT(E_CLOSE) [pcb M1] |
| CLOSED | high | off | low | on: one pulse on entering CLOSED, one off pulse in the step that leaves it, whatever the reason (2026-12-24; the close guard already wants every cell ≥ 3.00 V) | X2 confirmed | any §5 trip → OPENING; lid button pressed, any length, or a website open → OPENING |
| CHARGING (sub-state of CLOSED) | high | off | **high** | per §6 | §6 guard | §6 stop → CLOSED |
| OPENING | low | off | low | off | trip or request | coil drive X2 high within 50 ms → READY or FAULT; X2 still low → apply the X2 row of §5 (closed evidence → E_X2 + SHUTDOWN; none → E_GV14, open coil) [fw review minor] |
| FAULT | low | off | low | off | any latched fault | clear rules §7 → BOOT_TEST |
| SLEEP | low | off | low | off | idle, or button off | RST_SHUT ≥ 1 s → BQ SHUTDOWN (board unpowered) |

Rules:
- **R1.** Every write of GV14_EN goes through one output module. Pulses only in BOOT_TEST, ≤ 50 µs, far below the ≤ 20 ms operate time [pcb n2]. A steady high only in CLOSING or CLOSED, and only while `st_close_allowed()` and every §4 guard still hold, re-checked every loop. (Today the self-test and the HAL's `h_set`/RMT write the pin directly: phase 3 changes that.)
- **R1a.** After any reset (panic, watchdog, brown-out) every output is low before the first SPI transfer to the BQ (first line of `hal_esp`; a BQ that hears SPI again may raise DDSG), and the firmware starts in BOOT_TEST and never re-closes without a new button request.
- **R1c. K1101 absent (rev C ships DNP, `CONFIG_BMS_K1101_FITTED` off):** there is no inverter-off step; C1 and U1 open the GV14 directly, and the GV14 breaks the full inverter current (≤ 40 A, well inside the 400 A chart) [pcb M3].
- **R1d. Rev C without K1101 cannot close with the inverter connected** (pcb 2026-12-03): CN301 open = inverter ON, so the NTS-400P starts on LOAD+ during precharge and idles at about 0.8 A; R911 10 Ω gives about 0.1 A near B+, so precharge times out (E_PRE, safe, contactor stays open). The fault text says "fit K1101 or disconnect the inverter" (PCB-19). With K1101 fitted (remote held off through precharge and close), the remote-off draw is **unknown** ⚠️: MEAN WELL NTS-400P-SPEC 2026-03-26 p.1 gives no figure for remote off; its "< 1 mA" off-mode current is with the DC input disconnected, and no-load (non-saving, default) is 10 W ≈ 0.8 A (main-battery read the table 2026-12-03). The precharge budget is about 6 mA (P3) / 0.1 A (done level): bench row 16b measures LOAD+ current with CN301 shorted. Until then E_PRE is the expected safe outcome if the draw is too high.
- **R1b.** Opening order for the current trip C1 and the UV trip U1 only: charger relay → inverter remote → GV14. Every other trip (X1, X2, B1, T1, B2) drops GV14_EN and CHG_RLY_EN at once; the inverter-off step must not delay them (sim review m5): its pulse starts in the same step, after GV14_EN is low, and runs on a timer (the GV14 breaks A1→A2 only, signal-wiring.md T19 ⚠️ numeric rating not in the repo).
- **R2.** Every output is recomputed from the state each loop (no "set and forget"). An unknown state means everything low. **Internal pull-ups on GPIO2 (SNS_RLY), GPIO4 (SNS_GV14), GPIO10 (BQ_ALERT), GPIO13 (INV_STATE)** are set at init and re-asserted every loop: none has an external pull-up on rev C, so without them these inputs float [pcb M5]. *Implemented 2026-12-24 in `h_inputs`: every loop with the core on, once a second with it off.*
- **R3.** The safety loop runs **every 10 ms** (core review 2, 2026-12-03: the core's precharge timers count loop steps; at 100 ms the pump re-arm (20 ms; 40 until 2026-12-24) and the 20 ms operate overlap stretch) in its own task with the highest app priority (main task, 6, set at the start of `app_main`; web server 5; only ESP-IDF's own Wi-Fi, TCP, timer and system tasks are higher). Wi-Fi, web and LED tasks may never block it.
  - *Longest pass while the BQ answers badly (computed on the host model 2026-12-25, `hosttest` scenarios `loop_bq_a` to `loop_bq_d`; not measured on hardware ⚠️).* A pass is one 10 ms loop including its wait:

    | BQ | Longest pass | What the loop does |
    |---|---|---|
    | silent | 12 ms | first failed read ends the sample: core fault E_SPI, contactor opens |
    | no answer to subcommands | 15 ms | 5 polls of about 1.3 ms, once; the link check latches E_SPI, contactor opens |
    | every transaction only at the 5th and last try | 64 ms | about 1.5 ms per transaction, no fault, contactor stays closed |
    | the last two together | 105 ms | the link check latches E_SPI, contactor opens |
    | healthy, but the shunt doesn't answer | 35 ms | re-init on every try; E_SHUNT, contactor open after 42 ms |
    | row 3 or row 4 and a dead shunt | 85 ms or 118 ms | contactor open after 143 ms or 156 ms, no watchdog reset (reviewer's runs) |

    Sources: tries, waits and polls from `hal_esp.c` (`bq_rw` 5 tries, `bq_answer` 5 × 1 ms); BQ times from TRM table 9-2, which calls them approximate. Not included: console output that blocks, flash writes, Wi-Fi. All are far under the 1 s watchdog. The third row is above the 10 ms of R3 for as long as the link is that bad: trips then come up to 64 ms later. No limit is set for it; the BQ's own protection doesn't depend on this loop.
- **R4.** Task watchdog 1 s ⚠️ on the safety task. On expiry the watchdog interrupt first drops every output (`safe_off.c`), then prints, panics and resets (§11). Panics are logged at the next boot (reset reason, B0).
  - *Implemented 2026-12-17 (found missing while refreshing the README):*
    - sdkconfig.defaults sets `CONFIG_ESP_TASK_WDT_PANIC=y` and `TIMEOUT_S=1`.
    - `app_main` subscribes the main (safety) task just before the boot test (`hal_wdt_start`), and the loop feeds it every 10 ms.
    - Self-test waits (`h_delay`) feed in 100 ms pieces, so a long planned wait is not a hang. A stuck SPI or BQ loop is not fed.
    - The idle tasks of both CPUs are watched at 1 s too, in all builds, bring-up included.
    - So two flash erases in a row (up to 0.5 s each) need a pause between them, not only a feed (found 2026-12-24 on the host model: a reset while two faults were logged in one pass, and a restart in place of the switch-off). `hal_wdt_rest` feeds and sleeps 2 ticks: after a slow fault-log write, and between the writes at switch-off.
    - **BQ left in CONFIG_UPDATE** (its protections are off there): at start the self-test leaves it and waits 300 ms for fresh values; if that fails, E_GPO and no close. While running, the once-a-second monitor takes CONFIG_UPDATE as a lost BQ: E_SPI, latched, contactor opens.
  - ⚠️ Bench checks:
    - Run ≥ 1 h with no USB host on the console; the USB-Serial-JTAG writes must not stall the loop.
    - Forced crash, hang and restart with the test build, yes or no, without a scope: §11.
    - Run the bring-up console's longest commands (RAM trial, OTP) without a reset.
  - *Review 1 (2026-12-17, 1 blocker, 3 majors), fixed:*
    - **B1:** the BQ SHUTDOWN hold (1.2 s) now feeds the watchdog. Unfed, the reset released RST_SHUT early, which could turn SHUTDOWN into a BQ reset and an E_X2 reboot loop.
    - **M2:** watchdog, interrupt-watchdog and panic resets now count with brown-outs. 3 in 60 s fail B0 (E_BOOT) before any coil pulse, and the reset reason is printed at boot.
    - **M3:** the 42 boot OTP reads feed the watchdog, it is fed after the boot test, and it is paused around Wi-Fi start (PHY calibration), when nothing is commanded.
  - Open:
    - ~~**M4:** reset-time state of GPIO44 and INV_SET/INV_RESET~~ **closed by pcb, 2026-12-17** (parts/inverter-remote.md, commit 9d811f20):
      - INV_SET and INV_RESET float in reset, but each drives a relay-driver FET (onsemi SZNUD3124LT1G, pcb 2026-12-24; was DMN61D8L-7) whose own 100 k gate-to-source resistor holds V_GS ≈ 0 V (threshold ≥ 1.3 V), so no coil pulse.
      - PRE_PUMP held high is AC-coupled: one edge gives ≤ 0.27 V, under the ~0.6 V V_BE, and bleeds with τ ≈ 11 ms. Q901 stays off on its 100 k pull-down anyway.
      - No board change. Not measured on the bench (MB-56).
    - NVS garbage collection could reach a few hundred ms (bench).
    - The console with no host is bounded (one 50 ms wait, then bytes drop; IDF 5.5).

## 3. Inputs and their freshness
| Input | Source | Fresh if | Stale → |
|---|---|---|---|
| Cell V ×4, stack, PACK (LOAD+) | BQ, CRC-checked | read ≤ 300 ms ago | FAULT(E_SPI) (st_link: 3 misses at 100 ms) |
| BQ safety status A/B/C, ALERT | BQ + GPIO10 ISR | ISR at once; status read ≤ 300 ms | E_SPI |
| BQ temps (NTC 1-3) | BQ | ≤ 1 s | E_SPI |
| NTC4, NTC5, board NTC (an invalid NTC logs as E_TEMP with the text "NTC invalid"; there is no separate E_NTC code) | ESP32 ADC1 | ≤ 1 s; **open = > 2.9 V or full-scale raw count** (the S3 ADC saturates near 2.9-3.1 V, so a 3.2 V limit would never see an open NTC) [pcb m5] | E_NTC |
| Pack current | Tesla shunt SPI frame (polled by the ESP32, command 0x41, 8 bytes, CRC-8; the module doesn't stream) | ≤ 200 ms ⚠️: the module's internal update rate isn't documented; bench: repeat reads until the value changes. Our own command echoed back (MOSI shorted to MISO) reads as a valid 0 mA; nothing else for 200 ms counts as a lost shunt (`sh_echo`). A frozen frame of any other content isn't noticed (open) | E_SHUNT: open (current limits can't be enforced) |
| Shunt OC flag | SH_OC (GPIO14) via R707 10 k / R708 18 k from the module's open-collector LM2903 | every loop | pull-up inside the module (R5 2.7 kΩ to +5 V, measured, shunt-spi-translator.md): about 2.9 V high at GPIO14; **polarity unknown ⚠️ bench** (pcb m4) |
| X2, relay node | GPIO4, GPIO2 (inverted, st_inputs_from_pins) | every loop | – |
| AC present | GPIO9 ADC | ≤ 1 s | treat as absent |
| IMD ratio | GPIO1 ADC | ≤ 10 s | M2 not_tested |

## 4. Close: guard and sequence
Guard (all must be true; each failure has its own reason in `/status`):
1. Boot self-test passed this power cycle. Every check is PASS, except the ones listed as allowed not_tested: **none yet**. Q-1: V1 with K1101 not fitted, M1/M2 before IMD calibration.
2. No latched fault; BQ Safety Status A/B/C all zero; Alarm Status 0x62 cleared by firmware (write 1s back after logging) and ALERT then high. ALERT stays low until 0x62 is cleared, so clearing is part of every fault clear [pcb M2].
   **B+ against LOAD+ (2026-12-25):** wherever LOAD+ (BQ PACK pin) is compared with B+, B+ is the **sum of the four cell readings** (± 10 mV each), not the BQ's stack reading (± 0.5 V, TI). That holds for guard 6, §4 steps 2 to 4, E_CLOSE, X1b, X2, the weld warning, self-test P3 and the console's `out gv14`. The PACK reading's own ± 0.5 V is taken out per board by the calibration `load_off` (bench check 30; ± 0.5 V, more is refused as a fault; missing = 0 and "not calibrated" in `/status` and on the page). One offset is enough: the LD pin is never read. The full and restart limits, 10.5 V and the displayed voltage still use the stack reading.
   **A cell without a reading** (0 or less, or over 5.5 V): a press is refused; from the first gate pulse until the pack starts to open it is E_SPI at once. Self-test P3 fails. The weld warning and the E_X2 evidence use the stack reading instead, so neither is lost.
   **A cell that reads wrong** (review, 2026-12-25: one cell falsely at 0.1 to 2 V pulled the sum down, and the contactor closed over up to 3.8 V):
   - **Before the coil is driven,** a cell under 3.00 V or over 3.60 V refuses the press or ends the precharge, without a latch. Not in CLOSING: the contacts may be made there, and a load may pull a nearly empty cell under 3.00 V (U1's job).
   - **The sum must agree with the stack reading within 0.6 V** (`ST_SUM_GAP_MV`): TI allows 500 mV on the stack and 4 × 10 mV on the cells; with 10 mV rounding that is 550 mV at rest (0 to 60 °C; below 0 and above 60 °C the cells are ± 15 mV each: 570 mV). So a cell wrong by 1.15 V is always seen, and with an exact stack reading one wrong by 0.6 V.
   - **Apart before the coil is driven:** refused or ended at once, no latch, with the reason. `out gv14` on the console is refused too.
   - **Apart while closing or closed:** E_CLOSE and X1b use the higher of the two, so they trip at least as soon as with the stack reading. After 1 s in a row (`PC_SUM_MS`) it is E_SPI, latched, open. The largest difference since the contactor closed (every valid sample, sign and time) is on the page, and its value in the log with such an E_SPI. Display only. Why not at once: cells are read every 63 ms, stack and PACK every 189 ms, so after a load step they are up to 252 ms apart. At 2 mΩ for the pack ⚠️ (4 × 0.5 mΩ, not measured) that is 0.35 V for 175 A and 0.6 V for 300 A, on top of the 0.55 V. In the host test (random steps up to 300 A, 2 and 4 mΩ, errors at TI's limits) the longest was 330 ms.
   - **What it can't see:** a cell that is wrong by less than that. Bounds, with LOAD+ exact (its own error, or a wrong `load_off`, comes on top): precharge can be called done up to **1.60 V** under the real B+ (old rule 1.50 V), and while closing or closed E_CLOSE and X1b let up to **2.10 V** pass (old 1.50 V). Worst case: a cell at 3.00 V reads 1.90 V and the stack 0.5 V low; closed, U1 opens after 5 s. Really open contacts under a load drop LOAD+ much further. (Exhaustive sweep by the second reviewer; the random search in `sim/fuzz_core.c`, 3 million cases, gets to 1.53 and 2.02 V.)
   - **Ripple can trip it falsely** (second review, simulated only, 100 % ripple assumed ⚠️): the inverter's 120 Hz input ripple can stand still against the BQ's 189 ms cycle if its clock is about 1.4 % fast or 3 % slow. With a stack reading 0.5 V off as well, E_SPI came at 80 A and 2 mΩ or 40 A and 4 mΩ, in 5 of 33 clock ratios; never at 40 A and 2 mΩ. It opens, the safe side. Bench: `bringup-fw.md`, item 13.
   - **One reading of 0 opens a closed pack at once.** Until 2026-12-25 it took U1 (5 s), or the BQ's own undervoltage trip. A garbled SPI read can't cause it: each byte has a CRC-8 and the echoed address, a bad frame is repeated, and a value needs three good frames whose two high bytes agree (`st_read16`). A 0 is therefore the BQ's own value: a cell tap that reads nothing, or a BQ that has just reset, and that has dropped the coil already. Whether noise on a tap can make the BQ itself report one single 0 is not known ⚠️ bench.
   **Not calibrated, host model:** a PACK error up to about ± 0.3 V works. Beyond it, closing again onto a charged bus is refused or ends in E_PRE; at + 0.5 V already the first close. It never closed over more than 1 V plus the error. So `load_off` is measured on every board before the pack image.
3. Every cell 3.00 ≤ V ≤ 3.60 V ⚠️ (3.00 = the UV re-qualify level, selftest-spec §5); stack ≥ **10.5 V** (gv14-driver.md: hot-coil pick-up margin).
4. Every temperature in the discharge window (§5 rows T1-T3).
5. Shunt fresh; |I| < 2 A ⚠️ with everything open (no current while open: else weld or bypass).
6. **LOAD+ held up (≥ B+ − 2 V) with everything open** (rewritten 2026-12-03 after the weld-rule review BLOCKER):
   - It is **not weld evidence** (pcb: no defined bus bleed, a charged bus can sit for minutes). Welds are found by current: guard 5, C3, the monitor's S1.
   - It is **not proof of a bus** either: an isolated PACK node behind an open F202 is also held up after a gate pulse or the boot P3 precharge, and skipping the gate would close the GV14 onto an empty bus (kA inrush).
   - So the open-fuse gate is skipped (precharge only tops up, "done" within **0.3 V ⚠️** of B+) only when (a) the last close was confirmed (`bus_good`; any fault clears it), or (b) **D2 is fitted** (100 kΩ across TP901–TP304, rev C hand-fit, `CONFIG_BMS_LOADP_BLEED`) and LOAD+ is still up **1 s** after the last open (t_last_open; a gate fault also counts as an open): with D2 the node decays in < 1 ms, a real bus in ≈ 470 s (pcb).
   - Otherwise the close is **refused without a latch** until LOAD+ falls under B+ − 2 V.
   - **LOAD+ > B+ + 0.3 V ⚠️** (an outside source on the output): refused, no latch; "done" also needs LOAD+ ≤ B+ + 0.3 V.
   - The gate is now **repeated 5 ms pulses** (max 8, each followed by the 400 ms PACK read), until LOAD+ holds above **3.0 V** (was one 10 ms pulse and 1.0 V, then 2.0 V). Re-review MAJOR, 2026-12-03: one 10 ms pulse through 10 Ω only fits 0.65–4.5 mF (4.7 mF reaches 19 % of B+ = 2.0–2.5 V; 0.5 mF reaches 86 %, over B+ − 2 V).
     - 0.5 mF: one pulse gives 63 % (≈ 8.3 V at 13.2 V), under B+ − 2 V.
     - 4.7 mF: ≈ 10 % of the remaining gap per pulse; over 3.0 V by pulse 3 at ≥ 13 V with no bleed, by pulse 5 at 10.5 V with the 1 k bench bleed.
     - An open-F202 node with D2 falls back to leakage (≤ 1.5 V, pcb) after every pulse, so it never passes 3.0 V: E_PRE_OPEN after 8.
     - "Jumped to B+" (≥ B+ − 2 V) after any pulse is E_PRE_OPEN at once, with one exception:
     - **LOAD+ partly charged at the request** (over 3.0 V, under B+ − 2 V; safety hunt X1, 2026-12-25): one pulse can lift a healthy 0.5 mF bus from 7.9 V to within 2 V of B+ (simulated), which latched E_PRE_OPEN. Now, if the first pulse ends between B+ − 2 V and B+ − 0.3 V, the pack does not close, without a latch, and says so with the voltage LOAD+ had. The bus must then be proven again (`bus_good` off). An open fuse has no capacitance and reads B+ after the pulse: E_PRE_OPEN, as fast as before (0.41 s without D2, 3.28 s with it, simulated).
       - ⚠️ Without D2, an open-fuse node that leaks over 0.3 V in the 0.4 s after the pulse gets the refusal instead of the latch. It never closes either way. Bench 16c measures the leak.
       - What the user sees: after a website or lid close the page shows "Not closed: LOAD+ was already at 8.4 V …" (`no_close` in `/api/live`) until the next try. If LOAD+ never falls (another source on the output), every try ends like that, or with "LOAD+ held up" above B+ − 2 V, and the text says to take everything off the output.
     - ⚠️ Without D2, an isolated node keeps each pulse's charge and could climb over 3.0 V; it still fails "jumped to B+" on the first pulse (no capacitance), which is the case the gate is for. Bench 16c measures both bands.
     - R911 energy: ≤ 8 × 10 ms burst × 21.3 W (14.6 V into 10 Ω) ≈ 1.7 J, under 10.7 J. A precharge time-out into a dead short at 14.6 V dumps 21.3 W × 0.6 s = 12.8 J per attempt. pcb, 2026-12-03: the 10.7 J in power-train.md is one time-out's energy, not a rating; the AC05 short-time overload is 10 × P for 5 s (50 W / 250 J, Vishay AC datasheet), so 0.6 s is fine, and the FETs see 0.29 W each vs ≈ 1.8 W derated. Keep ≤ 2 attempts per press then latch (body heating). The pump's turn-on delay isn't measured: about 1.5 to 7 ms works, outside that the close is refused with E_PRE_OPEN. Bench setup: no load under ~1 kΩ on LOAD+ during a close attempt.
   - Leakage margin is 2× (1.5 V vs 3.0 V) and leakage about doubles per 10 °C: bench 16c measures the open node at 60 °C.
   - ⚠️ CONFIG_BMS_LOADP_BLEED set on a board without D2 brings back the inrush hazard: bring-up step checks D2 (LOAD+ falls to < 1 V within 10 ms after a pulse with F202 pulled) before the setting is turned on.
   - A BQ ALERT during precharge (the ISR cut Q901) aborts the close to READY without a latch.
   - ⚠️ Contacts welded while feeding a load under 2 A are still not acted on. Since 2026-12-03 the pack **warns** (display only, `pc_weld_suspect` in `pc_live.c`, `/api/live` `warnings`): in READY or FAULT, LOAD+ ≥ B+ − 1 V (one-sided, so a source above B+ also warns) 15 min ⚠️ after the last open (a healthy bus decays with τ ≈ 470 s with no bleed, < 1 ms with D2). Bench 16a sets the time. The "follows B+'s changes" part is not built: an outside source on the output gives the same warning, which is also worth a look.
   - Planned (pcb idea): the boot P3 proves the bus from the precharge charge through the shunt (≈ 61 mC for 4.7 mF), so an open F202 fails P3 itself.
7. **The request is a short lid-button press after 1 s with the pack not active and the button up and untouched (web-control.md rule 6), or a confirmed request from the website** (Q-2 decided by Chris 2026-12-24, decisions.md D7; web-control.md: password, one-time code, same guards. Built and host-tested 2026-12-24, independent review passed 2026-12-24, ⚠️ never run on hardware).

Sequence:
1. PRECHARGE: PRE_EN1 high, the pump burst (45 ms) restarted every 20 ms in PRECHARGE; CLOSING starts one last burst at entry (every 40 ms until 2026-12-24: a late tick then left a gap of 5 to 16 ms in up to 4 of 10 re-arms, calculated). A restart ends the running burst first, so nothing is ever queued in the RMT driver (fixed 2026-12-24: a queued burst started by itself when the pump was stopped, and could outlive a hung CPU).
2. **Open-fuse gate (bench-checks row 16), band method.** pcb 2026-12-03: LOAD+ reaches only the BQ PACK pin (through R408), with no ESP32 ADC on it and no faster path. A healthy 4.7 mF bus charges in about 127 ms, which is less than one 189 ms PACK scan, so "still low at the first scan" can't work. Instead:
   - (Rewritten 2026-12-03, gate-button review; supersedes the single 10 ms pulse and 1.0 V band.) Pulse precharge for **PC_GATE_PULSE_MS = pump turn-on delay (PC_PUMP_DELAY_MS, 5 ms ⚠️ until bench 16a) + 5 ms effective on-time**, timed by the pump's RMT burst, not by the loop; then stop (Q901 off, pump idle);
   - wait until one complete PACK scan has started after the pulse ended (400 ms, ≥ 2 × 189 ms ⚠️);
   - PACK ≥ B+ − 2 V → E_PRE_OPEN at once; PACK > **3.0 V ⚠️** → pass; else pulse again, at most 8 pulses, then E_PRE_OPEN. Details and margins: guard 6 above.
   - Simulator, 2026-12-03 (test_core section 20, after the gate-delay review): 4.7 mF with a 1 k bleed and 0.5 mF with no bleed both pass at 14.2 V and 12.2 V (the sim's full and lowest closable stack; 12.0 V is the real floor, four cells ≥ 3.00 V) for real turn-on delays 2–6 ms. With no delay (10 ms fully on), 0.5 mF and no bleed overshoots B+ − 2 V: E_PRE_OPEN, GV14 never driven (fails safe). Reviewer's hand calculation: the 10 ms burst works for real delays of about 1.5–7 ms (0.5 mF overshoots below ~1.5 ms; 4.7 mF at 12.0 V with 1 k misses 3 V in 8 pulses above ~7.5 ms). **Bench 16d sets PC_PUMP_DELAY_MS** (a compile-time check keeps the burst ≤ 45 ms). A bus load ≤ 300 Ω (≥ 40 mA) never reaches 3 V: false E_PRE_OPEN, so the bench rig must not load LOAD+ harder than ~1 k during a close attempt.
   - Older single-pulse simulator numbers (one 10 ms pulse): 0.5 / 1 / 2.2 / 4.7 mF read 7.8 / 6.9 / 4.4 / 2.4 V. An open fuse reads about 0 V (node bleeds through ≤ 2 kΩ) or about 12.7 V (node holds, 10 MΩ).
   - ⚠️ **Blind spot:** an open fuse whose node bleeds through about 100 kΩ-1 MΩ can land inside the band. **Bench row 16a** (pcb, `bench-checks.md`, 2026-12-03) measures the LOAD_P node leakage and hold with F202 pulled, and the real bus capacitance. If the leakage falls in that range: a defined bleed on LOAD_P next rev (e.g. 100 k to GND), or a different gate.
   - With an ideal 10 Ω path a healthy 0.5 mF bus reads 11.1 V, above the band; the simulator's 7.8 V includes a pump turn-on delay. Bench row 16a also records that delay before the pulse length is fixed [pcb m7].
   - **Bench:** needs a real capacitor on LOAD+ (≥ 0.5 mF, ideally the real bus up to 4.7 mF); with none, LOAD+ jumps to B+ and every close latches E_PRE_OPEN (core review 2).
   - In band → the normal precharge (step 3) continues from that partial charge. Out of band → stop, no close, **E_PRE_OPEN** latched (new code: to add to `CODES[]` in phase 3).
3. Done when PACK ≥ B+ − 1 V **in a PACK scan that started after precharge began (≥ 400 ms in)**: an older value can show a bus the load has since drained (core review BLOCKER 1). Time-out **0.6 s** (R911 at a dead bus: 17.4 W × 0.6 s = 10.5 J) → stop. At most one retry per button press, then FAULT(E_PRE), latched (R911 energy ≤ 2 × 10.7 J, power-train.md §9).
4. CLOSING: GV14_EN high with the pump still running for ≥ 20 ms (GV14 operate time); coil drive X2 low within 5 ms (proves only that the coil is driven); then pump off, PRE_EN1 low. **Contact state is PACK and current, never X2** [pcb M1].
5. CLOSED: within 1 s, current and X2 consistent (S1, R1).

**Not measured, on purpose** (Chris, MB-56, 2026-12-29: "I don't want to do these tests"): how long the precharge pump rests at a re-arm, its last edge after a stop, and the LED rail's current at power-up ⚠️. A pump that is weaker or slower than calculated only makes the pack refuse to close (E_PRE_OPEN, or E_PRE); it never closes onto an empty bus.

## 5. Trips while closed (open = GV14_EN low, precharge off, charger relay low)
| ID | Condition | Delay | Action | Latched | Source |
|---|---|---|---|---|---|
| U1 | min cell < 2.90 V | 5 s ⚠️ (rides load sag) | inverter off, then open (K1101 fitted); open directly when K1101 is absent (R1c) | no: READY, close again needs min cell ≥ 3.00 V | UV ladder as revised by main-battery 2026-12-03 (2.90 V 5 s → inverter off → GV14; 2.80 BQ; 2.60 SHUTDOWN) |
| U2 | BQ CUV status set (Safety Status A bit 2: min cell < 2.78 V for ≥ 2 s, the BQ's own delay). **Never an instant firmware reading**, which would defeat the CUV delay and U1's ride-through on a load sag [fw review MAJOR 2] | per B1 | open (DDSG already has) | **yes** | B9, review m1 |
| O1 | max cell > 3.60 V ⚠️ | 1 s | charger relay off (stay closed) | no | COV 3.64 V in OTP |
| O2 | BQ COV status set (≥ 3.64 V for 250 ms; DCHG has already opened the relay) | per B1 | charger relay off, **no latch** (normal end of charge, B1). Only if the max cell is still rising 5 s after the relay is off (something else is charging the pack) → open the GV14, latched ⚠️ | no / yes | B1, pcb M6 |
| T1 | any cell NTC > 60 °C, or the board NTC > 70 °C ⚠️ | 2 s | open | yes | OTD 60 °C |
| T2 | any cell NTC < −20 °C | 2 s | open | yes | UTD |
| T3 | two NTCs disagree by > 10 K at rest | 10 s | warn; no close | no | B2 spread |
| C1 | discharge current > I_lim(T, SOC) (§8) | per §8 | open | no | D37 |
| C2 | charge current > 25 A ⚠️ (charger is 20 A) | 2 s | charger off | yes | NPB-360-12TB |
| G0b | X2 low with nothing commanded at boot (G0 fails) **and high once the BQ FET is forced off (G1 passes)**: Q801 short + healthy BQ closes the coil at power-up, no precharge. An open coil reads low at G0 and G1 alike, so it stays E_GV14 with no shutdown | at once: the self-test stops right after G1 **without gpo_restore**, so DDSG stays a low GPO and the coil stays off; main logs, then RST_SHUT ≥ 1 s, **retried while the coil is on** (`st_shut_edge`, 2026-12-24: with TS2 low the next edge ends the BQ's soft shutdown and may raise DDSG, so no edge once the coil is off) [fw review MAJOR 4, 5; implemented 2026-12-03, sim-tested, hand mutants killed] | REG2 off, log, then RST_SHUT ≥ 1 s if the coil is still on, same as E_X2 (found by the simulator 2026-12-03; today only E_X2 asks for SHUTDOWN). pcb 2026-12-03: same physics; SHUTDOWN drops REG2 and DDSG. If Q802 is also shorted nothing on the board can open it: the log says "fuse or manual disconnect only". Bench I6: DDSG drop time | yes | sim/README.md finding 2 |
| C3 | current ≠ 0 while the state is open (READY/FAULT) | 1 s | E_WELD | yes | S1 |
| X1 | coil drive X2 high while CLOSED (coil not driven: DDSG dropped, or a driver fault). **Decode Safety Status first** so a BQ trip logs E_BQ, not E_DROP [pcb m8] | 50 ms | GV14_EN low at once (it is also the only guard against a re-close without precharge when CUV or OTD recover on their own [pcb m8]) | yes | R1 |
| X1b | CLOSED but PACK < B+ − 1 V for 2 scans, or current inconsistent with the state: **contacts open although the coil is driven** (open coil or broken lead reads X2 low = "driven") [pcb M1] | 2 scans | GV14_EN low, E_DROP; a reconnecting lead must not re-close without precharge. Also the only sign of a **blown 50 A inverter fuse** (note below); the fault text names the causes and says to unplug the DC load and check that fuse before clearing or switching on again. **Known limit:** the fault is kept in RAM only, so after a power cycle it is gone and one press closes again. The dashboard then still names it ("After a power cycle" below); the lid button gives no hint | yes | pcb M1; main-battery 2026-12-24 |
| X2 | coil drive X2 low while open **and** evidence the contacts are closed (current > 2 A, or LOAD+ ≥ B+ − 1 V after the 60 s grace). Without that evidence: E_GV14 (open coil or lead), no SHUTDOWN [pcb M1; implemented in st_monitor 2026-12-03] | 50 ms | REG2 off at once, SHUTDOWN only if that isn't enough: "Coil or relay stuck on" below. A new core fault ends the 1 s monitor pass early, so this starts right after the trip | yes | selftest §5 E_X2 |
| X2b | **Phase 3, to implement:** before acting on X2 + closed evidence, discriminate as boot G1 does: turn DDSG off with **ALL_FETS_OFF() 0x0095** (TRM §5, host FET control; not DSG_PDSG_OFF 0x0093 or CHG_PCHG_OFF 0x0094: the TRM forbids them while the pins are in DDSG/DCHG mode, OTP review 2026-12-25). It drops DCHG too, so the charger relay opens as well: safe side, but a charge current that ends then proves nothing about the GV14, so only a discharge current counts ⚠️ bench, not by reconfiguring the pin as a GPO: that needs CONFIG_UPDATE, which stops all BQ measurement and protection (TRM §7.6) while current may be flowing [fw fixes review m3]. Wait 20 ms (release ≤ 12 ms). A load that stops by itself at that moment looks like "coil was energised": SHUTDOWN then is the safe side ⚠️. Current stops → the coil was energised: keep DDSG low, SHUTDOWN (E_X2). Current continues → contacts welded (an open coil can't hold them): **E_WELD, stay awake, no SHUTDOWN** (SHUTDOWN would end all monitoring while current flows) [fw review 2c] | 20 ms | as stated | yes | fw review 2c |
| B1 | ALERT, with **Alarm Enable 0x66 = 0xC000 (SSBC, SSA)**, written after every BQ reset, every CONFIG_UPDATE exit and every loop [pcb M2]. **The ISR drops only CHG_RLY_EN and PRE_EN1.** The loop reads Safety Status A/B/C: a **DSG-side** bit (A 0xE4, B 0xE6, C 0xE2 = the DSG FET Protections defaults; DDSG has already opened the GV14 in hardware) → everything low, E_BQ latched; **CHG-side only** (COV, OCC, OTC, UTC, COVL) → a normal charge stop: relay off, no latch (O1/O2, §6, pcb M6); an unreadable status counts as DSG (fail open). `st_bq_class`, exhaustively sim-tested [fw review MAJOR 1] | ISR + next loop | as stated | DSG: yes; CHG: no | TRM 12.2 |
| B2 | BQ link lost (3 × 100 ms) or CRC errors > 1 % | 0.3 s | open both | yes | st_link, st_rate |
| S1 | shunt frame bad or missing | the first one (10 ms); until 2026-12-24 this line said 200 ms, the code never did (FW-11) | open | **yes** (E_SHUNT latched: the safer side; core review 2). The text tells the user to hold the button 10 s and let go (off), wait 10 s and switch on again; hosttest `shunt_cycle` does exactly that | §3 |
| I1 | IMD alarm (calibrated board only) | 10 s | warn; no close until cleared ⚠️ | – | Q-5 |
| W1 | safety task watchdog | 1 s | every output low, then reset | logged | R4, §11 |

**Timers that one good sample can't reset (FW-10; ops, 2026-12-24; the owner can overrule).** Until 2026-12-25 one good reading restarted these timers, so a fault that came and went was never acted on. Now bad time counts fully, and good time winds the timer back at a quarter of its length (`PC_WIND_BACK`, `held()` in `pack_core.c`), never to zero. More than a fifth of the time bad trips in the end. A new close starts them afresh (B1 when the coil is first driven, O1 when a charge starts). Steady faults trip at the times above; U1, T1 and T2 one pass (10 ms) sooner than before.

Simulated (`sim/test_core.c`, `windback`), a pattern that repeats every second, seconds from the first bad reading to the trip:

| Timer | 25 % bad | 36 % | 50 % | 60 % | 80 % | 99 % | always |
|---|---|---|---|---|---|---|---|
| 5 s: cell under 2.90 V (U1) | 76 | 24 | 12.5 | 9.5 | 6.5 | 5.1 | 5.0 |
| 2 s: cell at 3.65 V (B1), temperature or bad sensor (T1, T2), charge current with the relay off, charge over 25 A (C2) | 28 | 9.2 | 4.5 | 3.5 | 2.5 | 2.0 | 2.0 |
| 1 s: cell over 3.60 V while charging (O1) | 12 | 4.2 | 2.2 | 1.5 | 1.2 | 1.0 | 1.0 |

- 4 s under 2.90 V, 1 s rest: opens after 6.2 s. 4 s of every 11 s: after 13.7 s. A 1 s dip every 10 s: never.
- No false trip in 24 simulated hours with pulsing loads and two charges, nor in 1 h with a sensor 0.8 K under its limit and 0.7 K of noise. Noise with the value on the limit trips.
- Against the old code, 200 000 random sequences of flickering faults on both: never later.
- **Other timers that one good sample still restarts, unchanged:** C1's 1 s over the burst limit (its budget counts every pulse anyway); C3 weld, 1 s (a welded contactor whose load pulses for less than 1 s is found by the LOAD+ warning only); cells against stack, 1 s (load steps set them apart for up to 0.33 s, those must not add up); X1, 50 ms, X1b, 400 ms, and the relay readback, 50 ms (already short, and LOAD+ is only read every 189 ms); "full" and "no charge current", 60 s (they end a charge, they protect nothing).

Every trip: log (code, 4 values) **after** the outputs are low, never before.

**Blown 50 A inverter fuse (main-battery, 2026-12-24).** LOAD+ is tapped on the inverter stud, after this fuse. With the fuse blown, precharge charges only the inverter side, and the contactor then closes onto a DC output that was not precharged. Simulated in `test_core.c` (`inverter_fuse`: 4.7 mF, the inverter's draw and a leak on LOAD+), not measured ⚠️:

| Inverter's draw | What the pack does |
|---|---|
| 0.3 A or 3 A already during precharge | never closes (E_PRE_OPEN or E_PRE); the same with a good fuse (R1d) |
| starts while the contactor is closing, 0.3 A | E_CLOSE; its text names the fuse too |
| 0.3 A, starts after the close | X1b opens the pack 0.44 to 0.61 s after the draw starts |
| 3 A, starts after the close | 0.42 to 0.59 s |
| none, 100 kΩ leak (D2) | opens after about 36 s |
| none, 10 MΩ leak | **known limit: still closed after 10 min** |

- **Known limit:** without a draw, nothing shows the blown fuse until LOAD+ has leaked down by 1 V. That time depends on the real leak ⚠️. Closed for 60 s without a trip counts as "dealt with" (below), so then the dashboard's note goes away with the fuse still blown.
- **After X1b the pack never closes again by itself:** only a clear and then a separate close request do it. Simulated: 11 min with the fuse still blown, 1 min more with it replaced, and 1 min after the clear.
- **After a power cycle** the dashboard says "Last fault before the restart: E_DROP. Before switching on, unplug the DC load and check the 50 A inverter fuse", also in the website's close question. **Display only** (`core/pc_last.c`): it never blocks a close.
  - It names a fault from the NVS log that nobody has dealt with: the newest E_DROP or E_CLOSE if there is one, else the newest fault. So a newer fault never hides the fuse advice. Self-test faults count too; only E_DROP and E_CLOSE come with advice.
  - The fuse is the first thing to check, not the only cause: E_DROP and E_CLOSE also come when the contactor opens or never closes, for example because its coil isn't driven.
  - Dealt with means one of two things. A clear (long press or website) covers every fault logged since the last clear or the start, but none from before the restart unless it was logged again. The pack closed for 60 s ⚠️ (default) without a fault covers every older one; each logged fault starts the 60 s again.
  - **What is logged:** each fault code once until the next clear, so faults that stand together can't fill the 32 entries. The core's own E_BOOT isn't logged while a self-test fault is latched: it only says that the latch opened the pack. The latched fault is logged instead, also when the 100 ms link check set it; a different monitor fault in the same pass is logged after it. Another BQ fault while E_BQ stands isn't logged: its Safety Status goes to the console only.
  - **Shown while faults stand** (front display, short press; `pc_last_show`): the core's E_DROP or E_CLOSE, else the self-test's latch, else the core's fault. E_X2 goes before all. ⚠️ Limits: a later latch behind a shown E_DROP or E_CLOSE doesn't wake the display, and if the core's own fault rises from E_DROP to E_WELD, only E_WELD is shown. A clear still covers both. The log has E_DROP too, unless it rose to E_WELD before the next 1 s pass.
  - "Dealt with" is a log entry with code 0 (`E_NONE` in `/log`); `v[0]` holds one bit per fault code it covers, −1 = all. So clearing a later fault doesn't hide an older one. Older firmware shows the entry as `E_NONE` and is otherwise unaffected.
  - It is written once, only at rest like the history (READY, every output off, button up for 1 s, no LED frame on its way), or while the pack switches itself off. If the power goes first, or the log is in use at the moment of switching off, the note is lost and the fault is named once more: the safe side.
- **Why there is no "inverter on, about 0 A" warning:** the inverter's idle draw is about 0.3 A ⚠️ (data sheet, no load: 10 W, about 0.8 A, or 1.3 W, about 0.1 A, in saving mode). All of these are under `PC_IDLE_MA` (2 A), and rev C can't tell whether the inverter is on. A healthy, idle inverter would look the same as a blown fuse.
- **Bench ⚠️, with the DC output unloaded:** pull the 50 A inverter fuse and close with the inverter off: how long until X1b opens the pack? Then switch the inverter on after the close and time it again. Measure the leak on the inverter side, and the inverter's draw when off, idle and in saving mode.

### Coil or relay stuck on (2026-12-25; ops's decision, round 6 L; pcb 2062)
REG2 supplies the low side of both coil drivers (U802 for the GV14, U1002 for the charger relay). Command 0x0098 switches it off and leaves the BQ measuring. Welded contacts don't care.
- **E_X2 (GV14 coil on without a command), `st_x2_step`:** REG2 off at once, before the log. After the log, X2 is read; still on: REG2 off again, 40 ms (about 14 calculated ⚠️), read again. Released: **no SHUTDOWN**, the pack stays awake with the alarm on the page and the front.
  - Still on, or the BQ doesn't answer: one RST_SHUT pulse of 1.2 s. After it, as long as the coil reads on and the BQ answers: REG2 off again every 100 ms, no second pulse (in soft shutdown a pulse wakes the BQ, and the coil with it).
  - Only while the BQ is silent and the coil on, the pulse repeats every 2.2 s, as before.
  - Cost: with a REG2 off that is acknowledged but doesn't help, the pulse starts up to 40 ms later than before. With one that helps, the contactor opens about 1 s sooner.
  - A BQ that resets brings REG2 back (from its OTP) and with it the coil: off again within about 0.1 s.
- **X2 low without a command and nothing shows closed contacts (`st_monitor`, 2026-12-29, pcb's question):** REG2 off in the same pass, 0.2 to 1.2 s after the command, wait 40 ms, read X2 again. High: the coil was really on (Q801 shorted), E_X2. Still low: the coil or its lead is open, E_GV14 as before.
  - Before, with less than 2 A flowing, the contactor stayed closed until LOAD+ proved it after the 60 s grace.
  - A lead that is back later: E_GV14 stays and can be cleared.
- **REG2 on again after a clear or /selftest (`st_reg2_back`, 2026-12-29, found in review):** an ESP32 restart forgets why REG2 was off, and with Q801 shorted REG2 on would close the contactor without precharge. So DDSG is first held low as a GPO, then REG2 on, then a 50 µs pulse of DDSG alone. X2 low: E_X2, REG2 off, no self-test. If DDSG can't be set, or the pulse gives no clear answer, REG2 stays off and the self-test fails; the next clear tries again. After this E_X2 the pins stay GPOs, so an ESP32 restart shows E_OTP. G2 in the self-test gives E_X2 for the same reason.
- **Charger relay coil on without a command, contactor open (`st_monitor`):** REG2 off and E_RLY latched, 0.2 s after the last command at the earliest, checked every second. Never while GV14_EN is on, and the GV14 never waits for it. If the write fails nothing else changes.
- **REG2 comes back on only after a clear,** just before the self-test that proves it, never at a start: with E_X2 that would close the contactor. A restart with REG2 off therefore shows E_REG2 until it is cleared.

### Which openings can break charge current (2026-12-25)
Charge current flows against the GV14's rated direction (§8), so where time allows the charger relay opens first.

| Opening | Charger relay first? | Time from the trip |
|---|---|---|
| Button, website or auto-off, U1, C1 (INV_OFF state) | yes | 20 ms once the relay node reads released. Node still driven: 70 ms and one 10 ms pass, then open anyway (this stays: a stuck relay must not hold the contactor). With K1101: 100 ms, the node isn't looked at |
| T1, T2 | yes, own branch | 20 ms, the node isn't looked at |
| X1, X1b, B1, 3.65 V, E_SPI, E_SHUNT, E_BOOT, O2 | no | at once, both in the same pass |
| Any charge stop with the relay node stuck on | – | E_RLY after about 0.1 s, then at once |

What the GV14 then has to break (all estimates ⚠️; the maker gives no figure for this direction):
- Voltage across the opening contacts: 4.4 V (charger at 14.4 V, pack at 10 V). At most 10 V, with the charger at its highest trip (20 V). The charger itself trips and latches at 16 to 20 V.
- Energy in the leads: 5.4 mJ (27 µH, 20 A).

## 5a. Lock after opening against charge current (2026-12-25, `core/pc_lock`; ops, round 6 N, its final rule and the correction after the review; the owner can overrule)
GIGAVAC gives no rating for breaking charge current, so the contactor counts as damaged after an opening in which the charger went on feeding it. **Every opening while charging starts as "to be checked", never as healthy, and leaves that state only on evidence.** With the GV14 open the shunt reads 0 whatever the charger relay does, so it is no evidence then.
- **"While charging"** starts with the charger relay commanded on, its node driven, or more than 2 A of charge current. It ends only when a valid shunt reading shows no more than 2 A at least 100 ms after the last of these, **with the GV14 still closed**. The 100 ms (40 until 2026-12-29; Chris wants no scope tests, MB-56): 20 for the relay to release (TE: 2 typical), 10 because the shunt's reply is one pass old, 70 for the module's own delay, which nobody states. Longer only means that more openings start as "to be checked". An opening in order takes 20 ms, and none is made to wait for this. So an ordinary button-off while charging is always checked, and one after charging has stopped is not.
- **Also to be checked at a start:** a reset while charging, or before the record of an opening was in flash (RAM that a reset doesn't clear ⚠️ bench); and every power loss without a switch-off, charging or not (`hours` in NVS says "in use" from each start until a switch-off, `core/pc_hours`).

| What the pack sees | Result |
|---|---|
| relay node driven 50 ms or more after the relay's command, or charge current over 2 A 100 ms or more after it (the shunt module may report late; 50 until 2026-12-29) (at the opening or in the 0.4 s after it) | locked |
| relay opened first (20 ms or more, node released), LOAD+ more than 0.3 V over B+ at 0.4 s | locked: contacts welded |
| both opened together, LOAD+ over B+ | to be checked: the charger may have lifted it in the last ms |
| node released, no shunt current, all else well | to be checked: proves nothing |
| to be checked, then for 250 ms AC_SENSE and LOAD+ (the two sides of the relay) 1.5 V apart or more ⚠️ (our choice), LOAD+ also that far from everything AC_SENSE read in that time (LOAD+ is up to 189 ms old, so a jump of one welded node would look like two), node released, shunt valid without charge current | relay shown open: free |
| to be checked, then in the precharge LOAD+ within 1 V of B+ for 250 ms, and the node driven or AC_SENSE less than 1.5 V away | locked: the GV14 was never driven |

- **The way out of "to be checked"** (the page and a refused press name it). It survives a restart; the GV14 stays off until then.
  - Charger unplugged: AC_SENSE falls while LOAD+ is still up: free in under a second. Both down: the next press runs the precharge, which lifts LOAD+. AC_SENSE stays down (free, it closes in the same go) or follows (locked).
  - Charger left plugged in: free once LOAD+ is 1.5 V under the charger's voltage. Calculated ⚠️: about 25 s in the middle of the charge, 50 s near full (14.2 V charger, 4.7 mF, time constant 470 s).
  - LOAD+ over 3.0 V at the press and nothing shown yet: refused with "Unplug the charger", no lock. The precharge couldn't tell the two apart there.
  - No AC_SENSE reading: it stays to be checked, it doesn't lock.
- **Counted, `healthy`:** openings by a fault, a protection or a reset, once the relay was shown open. An ordinary switch-off and a power loss are neither counted nor logged, unless they end in a lock. The 5th makes the page ask for a measurement at the next service, no lock. An accepted measurement sets it back to 0.
- **All in RAM first,** never before or as a condition for an opening. Log entry E_GV_CHG (current, age of the reading, LOAD+, cause, relay node, and whether healthy 0x400 or to be checked 0x800) and the NVS record follow with the outputs off, 0.4 s after the opening. A write that fails is tried again every minute, and once more at a switch-off. If that fails too, NVS keeps saying "in use", so the next start is to be checked.
- **While locked nothing closes,** from any source (guard in the core, again before the coil is driven; also no precharge). Page, log and readings go on. The front shows the code when nothing else is wrong.
- **It survives** restart, switch-off, crash and update. A record that can't be read, or is missing after one was written, also locks. A clear, the button and a self-test don't unlock.
- **Unlock:** only on the page, with password, question and the measured voltage drop and current of the contactor taken out, or of a new one (lanes/pcb/bms/design/parts/gv14-driver.md, section 14). 9.5 to 40 A; 0.05 to 0.40 mΩ ⚠️. Both values are logged. If the record can't be stored, it stays locked.
- **Gaps:**
  - A charge current of 2 A or less (the last of the charge), or a load that takes about as much as the charger gives, hides a welded relay from the shunt: charging "ends" although the relay is closed. The contactor then broke no charge current. The weld shows as soon as more than 2 A flows into the pack without a relay command (E_RLY, locked).
  - Charger plugged in during the 0.25 s in which a precharge is judged: a healthy relay can be locked.
  - A lock that never got into flash is only "to be checked" after a restart.
  - "In use" can't be written if the flash refuses it: a power loss then goes unseen. It is tried again every 3 s with the outputs off.
  - After a switch-off command that didn't cut the power, "in use" is missing for up to 3 s, with the contactor open: a close writes it first.
  - A dead AC_SENSE wire looks like an open relay. But it worked shortly before: without it charging never starts.
  - Not run on hardware: the RAM that outlives a reset, the relay's release time and the shunt module's delay are all ⚠️ bench.

## 6. Charging (charger relay)
- **8 h limit (2026-12-25; ops, round 6 D):** EVE version E, table 14 (sheet p. 24). The time with the relay commanded on is added up. At 8 h charging stops, without a fault, and the contactor stays closed. It goes on only after "Charge again" on the page.
  - **What resets it:** a charge that ended as full, or that press. Not: unplugging, an O1 stop, the dead-charger stop, clearing a fault, a restart. So short top-ups add up. An unplugged or dead charger counts until the relay opens: about 60 s at rest. **With a load of 0.5 A or more the relay stays on (M3 below), so those hours count as well:** in the simulated day (one hour of charging, then unplugged with a load) the 8 h ran out 7 h after the plug was pulled, and the next charge needed the press. Stricter than EVE asks; ⚠️ open whether to keep it.
  - **Over a restart** (`core/pc_hours`): the count is in RAM that a reset doesn't clear ⚠️ bench, and in NVS at switch-off. It is not written while the contactor is closed, because a flash write stops both cores, and with them every trip, for up to 500 ms. After a sudden power loss the count is unknown, so charging waits for the press.
Close the relay only when all hold: CLOSED; AC present (GPIO9, **read only while the relay is open**: with it closed AC_SENSE reads the battery bus [pcb M4]); every cell NTC between **2 °C** and **50 °C** ⚠️ (UTC 1 °C, OTC 53 °C in OTP); **board NTC TH1301 (GPIO8; the box-air NTC J209 was retired 2026-11-30, so this reads board temperature incl. R911, buck and FET heating)** under **45 °C, resume at 40 °C** ⚠️ (main-battery 2026-12-03; to re-confirm for a board sensor [pcb m6]); max cell < 3.55 V ⚠️; no charge fault latched.
- **AC_SENSE is trusted only when the relay is open as commanded AND as read back (SNS_RLY), for ≥ 200 ms ⚠️.** Found in the sim 2026-12-03: a relay closed by a shorted FET makes AC_SENSE read the battery, and trusting it would turn charging "on" and mask the relay-mismatch fault.
- Stop when "full": stack ≥ **14.1 V** (charger CV 14.2 V minus lead drop: in the sim the CV taper settles at 14.16 V with 2 A) and |I| < 5 A ⚠️ for 60 s (interface §1). Restart only below 13.3 V ⚠️ (no trickle cycling).
- **Dead charger while charging** [pcb M4]: AC_SENSE can't see AC loss with the relay closed. If I < +0.5 A ⚠️ (into the pack) for 60 s ⚠️ with stack < 14.2 V: open the relay, re-read AC_SENSE, re-close only if present (at most once per 10 min ⚠️).
- Relay readback: relay node (SNS_RLY) vs command. **First check Safety Status / Alarm Status XCHG:** a CHG-FET protection (COV, OTC, UTC, OTINT) dropping DCHG is a normal charge stop (CHG_RLY_EN low, no latch). Only an unexplained mismatch opens both, latched [pcb M6]. **Read in the same pass (FW-11, 2026-12-25; before, an ALERT not read yet put a real mismatch off to 250 ms):** in the 10 ms pass in which the relay is seen to drop without a command, `core_tick` reads Safety Status itself (about 1 ms on SPI ⚠️ calculated) and then judges.
  - A charge-side status: a normal stop. A discharge-side one, or no answer: E_BQ, at once.
  - Nothing set and no ALERT, or the relay stays off: E_RLY 50 ms after the drop, whatever ALERT says. It is read again in every pass until then, so a status that shows up late still counts.
  - An ALERT with no cause at all: our own interrupt dropped the relay. The same pass switches it on again and charging goes on. If it stays off: E_RLY as above.

- **Charge review 2026-12-03 (1 blocker, 4 majors), fixed:**
  - **B1, overvoltage whatever the relay command:** any cell ≥ **3.65 V ⚠️ for 2 s** → E_CHG, latched, contactor open (covers an external source on LOAD+, welded relay contacts the coil readback can't see, a COV after an O1/full stop). Charge current > **2 A for 2 s** (0.5 A until the re-review below) with the relay commanded off and settled (≥ 1 s) → E_RLY, latched (then C3 → E_WELD if it keeps flowing with everything open).
  - **M1, no relay cycling:** after an O1, BQ charge-side or cell-temperature stop, **no restart for 10 min ⚠️**; starts need cell NTCs **2 K inside** the stop window (4–48 °C). Sim: NTC chatter at 50.0/50.1 °C for 60 s gives ≤ 2 relay edges (was 545).
  - **M2, charger floats under 14.1 V:** if AC_SENSE reads present right after a dead-charger stop, the pack counts as **full** (restart below 13.3 V), not a 10 min retry loop. ⚠️ NPB CV tolerance and float stage not known.
  - **M3, load on mains:** "dead charger" needs |I| < 0.5 A (no net current either way), so a load above the charger's output no longer cuts it every 11 min. Trade-off: a charger that dies under such a load goes unseen until the load drops ⚠️.
  - **M4, opening order without K1101:** on C1/U1 while charging, the relay drops first and GV14_EN follows **≥ 20 ms ⚠️ later** (relay release time to confirm from the datasheet), so the GV14 never breaks charge current (R1b).
  - Open minors: the C2 latch clears only on reboot (by design, now written here); 200 ms AC_SENSE settle may still see the charger's output caps after AC loss ⚠️; the sim's OCV tops out at 3.557 V, so O1/COV/B1 are tested with fed values only.
- **Charge re-review 2026-12-03 (0 blockers, 1 major), fixed:** the off button now opens in the R1b order too (relay first, GV14 ≥ 20 ms later; inverter-off first with K1101); E_RLY needs **2 A** of charge current with the relay off (a −0.6 A shunt offset tripped it at 0.5 A; a welded relay pushes ≈ 20 A); an O1 stop counts as **full** until the stack is under 13.3 V (an imbalanced pack no longer cycles every 10 min: balancing's job); the float rule (M2) is a one-shot on the first trusted AC read after a dead stop and needs stack ≥ **13.8 V ⚠️** (a load that matched the charger at mid charge set "full"); holds clear when they expire (no comeback at the 49.7-day timer wrap); the 3.65 V debounce restarts at CLOSED entry. A DC source on the output studs latches E_RLY by design.
- **Re-review item 8 (older code), 2026-12-03:** T1/T2 while charging now drops the relay first and faults ≥ 20 ms later; the R1b wait also needs the relay read back released (else up to 10 s, then open anyway); a C2 latch clears at the next close (shown as the charge reason meanwhile). **Accepted, not changed:** B1 (DDSG has already opened the GV14 in hardware) and link loss (no valid data: open at once) still drop both together while charging; the coil readback can't see welded relay contacts ⚠️.
- **Implemented in the core 2026-12-03** (`charge()` in core/pack_core.c, sim-tested): start rules, O1, O2 (no latch; open + E_CHG latched if the max cell still rises 5 s after a BQ COV stop), C2 (charge-only latch: relay off, contactor stays closed), full + 13.3 V restart, 45/40 °C board pause, dead charger with a 10 min hold, relay readback after the BQ check. The relay opens first on C1/U1 (R1b).

## 7. Clearing a latched fault
- A long press that started with this fault already latched, after 1 s with the pack not active and the button up and untouched (web-control.md rule 6) (or a local USB command), or a confirmed request from the website (Q-3 decided by Chris 2026-12-24, decisions.md D8; web-control.md, independent review passed 2026-12-24, never run on hardware). Both use one path, `ctl_clears()` in core/pc_ctl.c.
- Never E_X2 (§8b). Refused unless every output is commanded off and reads back off, because the self-test has to run next.
- E_BQ (UV): min cell ≥ 3.00 V.
- After any clear: a full boot self-test before READY.
- The fault stays in the NVS log, followed by a "dealt with" entry (§5, after a power cycle).

## 8. Current limits (D37)
- **First use: current steps (2026-12-25; ops, round 6 C).** 40 A at every start; 80, 120, 150 and 175 A are set on the page, one at a time, with password and question, outputs off. Lower steps are free. Only in RAM: any restart, switch-off, crash or update is back at 40 A. A missing or unknown step counts as 40 A. Every change and every return to 40 A is in the log (E_STEP).
  - More than the step for 2 s: open, no latch (cause C1). The time runs back at a quarter of the speed below the step, so pulses add up.
  - **Never over 175 A for more than 1 s,** in any step: no 300 A bursts (`PC_BURST_CAP_A`). The heat budget below is still counted with the fuse's 300 A.
  - 175 A only with a known charge level of at least 20 % and every cell at 0 °C or more. In the lower steps the 157 A limit stays as it was: over it, open at once.
  - **EVE's table 12** (continuous discharge, version E, docs/power-train.md), straight lines between its points ⚠️ ours, coldest and warmest sensor: over it, the current may flow up to 30 s from rest, at once after a start (budget used up). Charge part only down to the 5 % row (80 A at 25 °C); charge unknown: temperature part only.
  - The page shows the present limit and its reason, and warns from 90 % ⚠️ (our choice).
- Envelope: I_lim = 2 × 105 A × C_MAP(T, SOC), from EVE PBRI-LF105-D06-01 rev E Table 13 (30 s pulse) and Table 12 (continuous). The fuse allows **300 A for ≤ 30 s (fuse-limited; decided by Chris, MB-21 "Decision: A", 2026-12-03)** and 175 A continuous (SB175).
- Method: an I²t-style budget, (I² − I_cont²) × time, full at 30 s of the burst limit; open when it runs out. It opens the pack only while the current is above the continuous limit.
- **The budget runs in every state, in real time** (main-battery's heat study, 2026-12-24; before, every close reset it, and off and on gave a fresh 30 s: about 200 °C at the main fuse after 30 min in the model, nothing measured). It recovers at I_cont² × time: at 0 A 58 s from full with 175 A, 72 s with 157 A (the lowest limit); at 170 A about 1033 s; at the limit itself not at all. It never blocks a close or a current within the continuous limit.
  - After a restart the budget counts as used up, because what flowed before is not known: a burst has to wait, 175 A is carried at once. Clearing a fault keeps it.
  - No current reading: no recovery. A step counts as 1 s at most.
  - A wait above 400 A (at most 10 s) adds to it: after 10 s at 500 A, about 130 s of rest at 175 A, 161 s at 157 A.
- **No burst below the 175 A step:** the burst map gets the charge level as unknown there, so both limits are 157 A and the budget is 0. ⚠️ Open: C1 then opens 10 ms after the current passes 157 A, not after the 1 s above the limit (`PC_OVER_MS`). Safe side, but any short inrush above 157 A opens the pack.
- **GV14 breaking (Sensata GV14 datasheet, created 28-Apr-2022, p. 2 "DC Power Switching Cycles" and p. 3 notes; copy at /tmp/chris-review/w/gv/gv14.pdf, read 2026-12-03):**
  - 24 V curve: about 1,000,000 cycles near 0 A, about 100,000 cycles at 400 A. Our pack is ≤ 14.6 V, lower than either curve, so ≤ 400 A breaks should be easier than charted (extrapolation ⚠️).
  - **The chart stops at 400 A.** Breaking 400-500 A is not rated by the datasheet ⚠️. Carry: about 500 A for several hundred seconds with 4/0 (p. 2 carry chart), so carrying the 30 s burst is fine.
  - Rated for current A1(+) → A2(−) only: "There are cases where the contactor will interrupt power in the opposite direction but please contact GIGAVAC to confirm suitability" (p. 3). Charge current (≤ 20 A) flows the other way, so the charger relay opens first (R1b) and the GV14 only breaks charge current as a back-up.
- **Burst cap = the lower of EVE Table 13 and what the 250 A MRBF main fuse carries.** main-battery 2026-12-03, Blue Sea 5189 MRBF trip curve (`/home/claude/reviews/mrbf_250_tcc_bluesea.png`, independent reviewer; Eaton's curve unread ⚠️): 500 A opens in about 10 s nominal (0.2 s at the fast edge), 400 A in 40-60 s. A 300 A, 30 s burst is likely but not guaranteed by the main fuse. Blue Sea's 5189 curve ends at 135 % (338 A), where the fast edge is about 5 s and typical about 500 s; 300 A is 120 %, outside the curve. The fuse may open early, which is safe but ends the discharge. No temperature derating is published. **Cap: 300 A for ≤ 30 s** (Chris, MB-21 "Decision: A", 2026-12-03: 300 A / 30 s with the 250 A MRBF, no hardware change), i.e. min(EVE Table 13, 300 A). The 500 A hardware rating in interface/D37 is being corrected by main-battery. **Open-command lockout at |I| > 400 A applies to the current trip C1 only** (or the datasheet value): above the rated break, the fuse does the job for an over-current. Every other trip (temperature, X2, ALERT, link loss, UV) still opens at once at any current, because a fault that needs the GV14 open beats contact wear. The BQ's DDSG opens it above 400 A regardless (sim review M4).
- **Implemented (core, 2026-12-03):** above 400 A the GV14 waits at most **10 s ⚠️** (the MRBF opens 500 A in about 10 s) with the inverter off, while every immediate trip (B1, link, self-test, X1, temperature) still opens at once. SOC unknown uses the most conservative quoted row, **0.75C (Table 13, 10 % SOC) = 157 A**; continuous current is derated by table 12 since 2026-12-25 (above).
- **Proposed method (Q-6):** trip so that the GV14 never has to break more than 400 A: inverter off first (≤ 40 A), then open the GV14 while |I| ≤ 400 A. If |I| > 400 A, wait for it to fall below 400 A or for the burst budget to run out; the MRBF 250 A main fuse is the backstop. ⚠️ needs a fuse-curve check against 500 A / 30 s (main-battery).
- When SOC is unknown (no coulomb count since boot): use the most conservative row ⚠️.

## 8a. Accepted gaps (fw review 2c, 2026-12-03)
- An energised coil with no load and LOAD+ unreadable (F202 blown, or the BQ link dead) stays E_GV14 and is not shut down. Accepted: with no current nothing is at risk, and the first > 2 A on the shunt turns it into E_X2. Needs the shunt alive: a dead shunt is E_SH and blocks every close.
- G0b has one sim case and no host mutant; the ESP-side code (ALERT ISR, alarm read/clear, mask writes, SHUTDOWN retry) is compile-only. Covered by bench rows, not by tests ⚠️.

## 8b. From the fixes re-review (2026-12-03)
- E_X2 overrides any earlier latch (the only code that asks for SHUTDOWN), and never clears while the ESP32 runs: only a power cycle. `/selftest` over HTTP is refused while anything is latched. A latched fault clears only through a long press or the website's two-step clear (§7, decisions.md D8), never through a single HTTP request. [fw fixes review M1, M2; host-tested, 2 mutants killed]
- Safety Status A/B/C is read **every loop**, not only on ALERT: the BQ latches Alarm Status on a rising edge, so a standing CHG-side bit (UTC all winter, OTC, COV) hides the edge of a DSG fault in the same group (UTD, OTD, CUV) [fw fixes review M3].
- Accepted ⚠️: repeated re-closes each inside 60 s never let the LOAD+ weld check run (it needs 60 s open); the current-while-open check S1 still does. Each SHUTDOWN pulse blocks the loop for about 1.2 s (nothing else matters then).

## 9. Questions
| Q | Question | Owner |
|---|---|---|
| Q-1 | Which boot checks may stay not_tested at close (V1 with K1101 DNP; M2 before calibration)? | Chris |
| Q-2 | Decided 2026-12-24: the website may close too (D7) | done |
| Q-3 | Decided 2026-12-24: yes, behind an "are you sure" step (D8) | done |
| Q-4 | ~~UV ladder order~~ answered by main-battery 2026-12-03: the 2.75 step was a v14 leftover; interface §1 changes to 2.90 (5 s) → inverter off → GV14 | closed |
| Q-5 | IMD alarm: block close, open, or warn? | Chris |
| Q-6 | D37 burst limit: with the cap now 300 A (below the 400 A rated break), firmware can open the GV14 itself on an over-current trip. Remaining question for Chris: open at the cap, or warn first? main-battery is bringing the 500 A → 300 A change to him | Chris (via main-battery's morning issue first) |
| Q-7 | ~~Early LOAD+ measurement~~ pcb 2026-12-03: none on rev C. Replaced by the band method in §4 (bench values open) | closed |
| Q-8 | ~~Thermostat limit~~ main-battery 2026-12-03: pause 45 °C, resume 40 °C ⚠️. Sensor: TH1301 on the board top edge (pcb 2026-12-16: the box-air probe P17/J9 is gone); a TH1301-to-box-air offset is to be set on the bench ⚠️ | closed (provisional) |

## 10. Randomised invariant test (`fw/sim/fuzz_core.c`, v2 2026-12-03 after the weld-fuzz review)
Seeded random 60 s sequences, 10 ms steps, against `pc_step`. Healthy inputs with held fault **episodes** (0.5–6 s): high cell, hot or cold NTC, BQ discharge fault, lost sample or shunt, > 400 A, off press, BQ alarm, wrong coil or relay readback, LOAD+ jumps. Most sequences close and stay closed (CLOSED is about 60 % of steps). After every step:
- R2: READY, OPENING and FAULT drive nothing.
- R1b: the charger relay only in CLOSED, and only with GV14 on.
- GV14_EN rises only out of PRECHARGE or CLOSING, and never on a BQ discharge fault or a missing sample or shunt.
- READY is left only on a close press with a passed self-test, a good sample and no BQ alarm.
- B1: GV14 on with a cell ≥ 3.65 V for 2.5 s → GV14 off. T1: a cell NTC ≥ 60 °C for 3 s → GV14 off. Off press → GV14 off within 1 s. Exempt only while |I| > 400 A (and one step after).
- Q901 continuously on ≤ 2 × the precharge time-out + 0.2 s (R911 energy). INV_OFF ≤ the 10 s break wait + 1 s.
- Every rule counts its exposure; the run fails if any rule was exercised fewer than SEQ/10 times (3000 sequences: B1 94 k, T1 275 k, off press 1.3 k, GV14 rises 14 k).
- Teeth: an ignored off press gives 138 failures in 300 sequences.

**Found by v2 and fixed in the core:** a cell going over 3.60 V during precharge or CLOSING could see GV14 for CLOSING time + 2 s, because the B1 timer restarted at CLOSED. Now precharge aborts (no latch) on a cell over 3.60 V, and the B1 timer starts at CLOSING entry.

## 11. What opens the contactor on every reset path, and the bench test (2026-12-24, safety hunt H1)
Requirement (§1): coil off at once, contacts released within 12 ms. **Nothing here has run on hardware.** `esp/main/safe_off.c` writes about a dozen registers from IRAM: outputs low, pins off the RMT, output drivers off. GV14_EN, CHG_RLY_EN, PRE_EN1, PRE_PUMP, LED_EN, INV_SET, INV_RESET. RST_SHUT is left alone. It runs before the IDF's own code through the linker's `--wrap`, and again first thing in the next start.

"Noticed" = longest time from the cause to the first reaction. "Then" = from there to the pins low (calculated ⚠️, not measured: MB-56); add 12 ms for the contacts (GIGAVAC, maximum).

| Path | Who drops GV14_EN, CHG_RLY_EN, PRE_EN1 | Noticed | Then | Evidence |
|---|---|---|---|---|
| Panic (bad access, illegal instruction) | `safe_off`, wrapped `xt_unhandled_exception` | at once | < 0.1 ms | panic_handler.c:304 |
| abort(), assert | the same | at once (`ESP_ERROR_CHECK` prints first: a few ms ⚠️) | < 0.1 ms | newlib/abort.c |
| Stack overflow | the same, through the panic or abort | at once: a hardware watchpoint on the last 32 bytes of the running task's stack, and a guard word in functions with text buffers (since 2026-12-25). ⚠️ A jump over those 32 bytes is seen only by the marker bytes at the next task switch, if at all | < 0.1 ms | `CONFIG_FREERTOS_WATCHPOINT_END_OF_STACK`, `CONFIG_COMPILER_STACK_CHECK_MODE_NORM` |
| Cache error, double exception, panic inside the panic handler | `safe_off`, wrapped `panicHandler`; a second panic runs it again | at once | < 0.1 ms | panic_handler.c:291 |
| Task watchdog (loop hangs, interrupts on) | `safe_off`, first call of the watchdog interrupt, before it prints | 1 s | < 0.1 ms | task_wdt.c:478 |
| Hang with interrupts off, either CPU, up to level 3 | `safe_off`, wrapped `panicHandler` (interrupt watchdog, stage 1) | 0.3 s | < 0.1 ms | int_wdt.c:135, highint_hdl.S:108 |
| Hang at interrupt level 4 or above on CPU 0 | hardware: interrupt watchdog stage 2, system reset, releases the pins, pull-downs | 0.9 s | < 0.1 ms | int_wdt.c:136 |
| RTC watchdog (panic handler stuck) | already low since the panic; 10 s later a system reset | - | - | panic_handler.c:225 |
| Bootloader hang (bootloader watchdog 9 s), crash before `hal_esp` | already low (dropped by whatever caused the restart); dropped again by the start hook | - | - | bootloader_init.c:84 |
| `esp_restart`, OTA reboot, OTA rollback | `safe_off`, wrapped `esp_restart`, before the Wi-Fi shutdown handlers. OTA: only with the contactor open (ota.md) | at once (OTA answers the page for 0.5 s first) | < 0.1 ms | esp_system.c:43 |
| Brown-out | hardware: the interrupt does a system reset, which releases the pins | at the threshold | ⚠️ under 1 ms | brownout.c |
| Power loss, EN pin, reset over USB, flashing over USB | hardware: chip or system reset releases the pins; +5 V collapse ⚠️ bench (§1) | at once | < 0.1 ms ⚠️ | datasheet 4.1.3.2 (pcb) |
| Panic with a debugger attached | `safe_off` before the debugger stops the chip | at once | < 0.1 ms | panic.c:353 |

**Open gaps, not accepted (firmware can't cover them):**
- **Debugger halt or breakpoint while running:** the pins stay as they are for as long as it is halted. No debugger on a pack that can close.
- **A fault that keeps feeding the watchdog** while the core no longer decides (or frozen CPU clocks): no limit. The BQ still opens the coil on its own faults, nothing else does. A BQ host watchdog is proposed (pcb, gv14-driver.md 7a), Chris decides.
- **Hang:** the contactor stays closed 1 s (loop), 0.3 s or 0.9 s (interrupts off), by the watchdog settings.

### Bench test: before the board ever drives the contactor in the pack
The real opening time with resistors in place of the coils. Not yet run.

**Build and flash** (on the server): `heavy-run bash lanes/firmware/fw/esp/mkbuild.sh rt`, then `cd ~/.cache/bms-fw-build/rt && ~/.venvs/pio312/bin/pio run -t upload` with the board on USB. Never flash `rt` on a pack. Console: `pio device monitor`, type the command, Enter.

**Set-up:**
1. Cell simulator on the flex, supply 12.8 V, limit 2 A. No cells. This is step 15 of pcb's bringup.md, after the OTP write; main-battery's plan runs it before. The commands are the same ⚠️ (a host test with the OTP written follows).
2. 12 Ω 20 W on J204 (contactor), 91 Ω on J206 (charger relay). Never the real contactor.
3. For the `gv14` commands: 1 kΩ 0.5 W from B+ to LOAD+, bench bank off. Without it the command is refused.
4. Shunt unplugged. An LED with 1 kΩ in series across the 12 Ω (or 91 Ω), and a phone filming it together with the console. No scope. **No lamp:** cold, it draws several times its rated current, too much for the charger relay's FETs (0.47 A) and the 2 A supply limit. A multimeter is too slow for `abort` and `restart`, where the load is on for only about 0.1 s.
5. After every reset: `bq id`, `bq ram`, then the crash command. It switches the output on, waits 0.1 s, then crashes. For `gv14` DDSG must be high.

| Case | Type (then again with `rly` and `pre` in place of `gv14`) | Must go off by itself; expected within (not measured) | Reset reason on the console |
|---|---|---|---|
| Crash | `crash abort gv14` | 1 ms ⚠️ | 4 |
| Restart | `crash restart gv14` | 1 ms ⚠️ | 3 |
| Restart after an update | `crash ota gv14` (same calls as the page's update button) | 0.5 s + 1 ms ⚠️ | 3 |
| Hung loop | `crash loop gv14` | 1.0 s (R4, W1) | 6 |
| Interrupts off, CPU 0 | `crash cs0 gv14` | 0.3 s ⚠️ | 5 |
| Interrupts off, CPU 1 | `crash cs1 gv14` | 0.3 s ⚠️ | 5 |
| Core reset by the watchdog | `crash core gv14` | 0.9 s ⚠️ | 5 |

- **Pass** (Chris, MB-56, 2026-12-29: "I don't really care if how fast the pack switches off so long as it does switch off"): the load goes off by itself, stays off through the whole restart until the next command, and the reset reason is the one in the table.
- **Also fail:** the film shows the LED still on when the restart's first lines appear.
- **What this can't show:** the exact time, for example whether a crash (reasons 3 and 4) opened within 1 ms or 20. The host tests check that order on the real `safe_off.c`; the time itself stays calculated ⚠️. The expected times are the watchdogs' settings (1.0 s: R4; 0.3 s and 0.9 s: `CONFIG_ESP_INT_WDT_TIMEOUT_MS=300`, second stage 600 ms later).
- `pre` switches itself off after 0.5 s: with `loop`, `core` and `ota` that comes first. Look there only that LOAD+ stops rising and nothing comes on again.
- A load that is still on after about 2 s: supply off, stop, don't fit the contactor.

### Bench test with the pack firmware: the images that hang by themselves
The test above uses the bring-up console. This one runs the pack firmware itself. Not yet run. It is step 21b (5) of bringup.md; the `rt` test above is step 15. Same set-up (resistors for the coils, cell simulator, **no cells, no real contactor**), but with the shunt connected. An LED with 1 kΩ on each load and a phone film, no lamp, no scope. Bench bank 4.7 mF on the output, or the precharge ends in E_PRE_OPEN or E_PRE.
- **Take the 5 kΩ off the bank.** The contacts never close here, so nothing feeds the bank. With 5 kΩ LOAD+ falls 1 V before the 2 s are over: E_DROP opens and the image never hangs (host model: 2 s works from 7 kΩ up).
- **Drain the bank before every press, and within 60 s after the pins went low:** 1 kΩ across it for 20 s, LOAD+ under 1 V, then take the 1 kΩ off. Charged, it makes the firmware refuse the press and skip the self-test's precharge part; the self-test tries that part again every 60 s. No E_WELD comes from it.

Build: `heavy-run bash lanes/firmware/fw/esp/mkbuild.sh hang` (or `hangint`, `hangpre`), flash from that folder. Console and dashboard say **TEST IMAGE, NOT FOR USE**. Flash the normal image afterwards.

| Image | Hangs | Must go off by itself; expected within (not measured) |
|---|---|---|
| `hang` | main loop, 2 s after every close | 1.0 s (R4), reset reason 6 |
| `hangint` | the same with interrupts off | 0.3 s ⚠️, reset reason 5 |
| `hangpre` | main loop, 50 ms into every precharge | PRE_EN1 1.0 s, reset reason 6: it stays high until the watchdog. Judge it by LOAD+ (TP901, multimeter): it stops rising, at about 11 V with a 12.8 V supply ⚠️ (calculated by pcb) |

**Pass only with the reset reason of the table on the console after the restart:** 6 for `hang` and `hangpre`, 5 for `hangint`. Pins that go low without it were opened by a fault, and prove nothing about the watchdog.

1. Short press. `hang` and `hangint`: once without and once with mains present (the charger relay closes 0.2 s after the close, on the host model).
2. Then touch nothing for 60 s. GV14_EN and CHG_RLY_EN stay low, apart from the self-test's pulses of at most 50 ms right after the restart.
3. Press again: it closes (`hangpre`: it precharges). LOAD+ was still up at the restart, so the self-test repeats its precharge part about 60 s later; until 1 s after that a press is refused. Drain the bank once more after that repeat.
4. Wait more than 60 s between hangs: the third watchdog reset within 60 s gives E_BOOT (R4 M2).

## 11a. BQ host watchdog (FW-9; decided by ops on 24 December 2026, Chris can overrule)
Only on a board with the second OTP table (bq76952.md 7.4) and an `HWD=1` image: the BQ opens both outputs after 2 s without a valid frame. It covers an ESP32 that is stuck or dead with GV14_EN high. **Not proven on hardware: bench check 23 decides.**
- Traffic: the main task reads the BQ at least every 100 ms. Longest silence in the host model with every flash erase at its maximum of 500 ms (`hwd_gap`; ⚠️ estimates, the flash and Wi-Fi times are assumed): start with Wi-Fi 1.2 s, closed 9 ms, writing the fault log 0.52 s, at rest with history erases 0.80 s, self-test with its CONFIG_UPDATEs 0.80 s, firmware update 6 ms. ⚠️ Bench: how long the Wi-Fi start really takes; over 2 s it would end in a false E_BQ at every start.
- Between two flash writes in a row the firmware reads one BQ register (`hal_wdt_rest`): switch-off, contactor record, 8 h count, logs. Without it these left the BQ silent for over 2 s, and the next press met a false E_BQ. Switch-off now (`hwd_off`): 1.0 s ⚠️ estimate, and that is the SHUTDOWN pulse itself. Outputs are off before the first write.
- Start: with a long wake press or after a long reset HWDF is already set. The start waits until the bit is gone from Safety Status C, at most 3 s (pcb's number ⚠️; the TRM gives none), then clears the alarm latches (bit 15 of 0x62 stays set otherwise), then tells the state of ALERT. Still set after 3 s: E_BQ, no close.
- Text on the console: `fault E_BQ: host watchdog, the BQ heard nothing for 2 s`. In the fault log: Safety Status C with bit 1.
- `on` and `on-hwd` both refuse the other board with E_OTP (`table_wrong`).
