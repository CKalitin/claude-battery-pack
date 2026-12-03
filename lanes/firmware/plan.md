# Firmware plan (draft 2026-12-03)

Map of what exists: `README.md`. The short version: a host-tested boot self-test exists, and nothing that runs the pack does. Rev C boards are in carts, not ordered: PCBWay quotes about 7 Dec finish if ordered now; NextPCB 14-27 working days.

## Principles
1. **Hardware protects; firmware decides.** The BQ OTP (UV 2.80, SHUTDOWN 2.60, COV, temperature) and the two-FET ANDs work with a dead ESP32. Firmware adds the stricter limits and the sequencing, and never weakens a hardware limit.
2. **One writer per output, with bounds.** Today GV14_EN is written in three places: the self-test pulses (`selftest.c`, 50 µs, with DDSG_HI for G3 and I1r), the HAL's `h_set` and its RMT pulse (`hal_esp.c`). `st_close_allowed()` is only a yes/no check; it drives nothing. Phase 3 puts every write behind one output module: pulses only in BOOT_TEST and bounded far below the 75 ms coil pick-up; a steady high only in CLOSING/CLOSED with the guard re-checked every loop.
3. **Fail open, and never re-close on its own.** Unknown, untested, stale or out-of-range data means "open". NOT_TESTED is never a pass. Any ESP32 reset, panic or brown-out drops GV14_EN (pull-downs), so it opens the contactor under load; after any reset the firmware starts in BOOT_TEST and waits for a new close request. The watchdog restarts into that state, never resumes.
4. **What firmware cannot do, said plainly.** A shorted upper FET (Q801) or a stuck buffer (U801) closes the coil while the BQ sees no fault; firmware can then only detect it (X2 low with no command) and send the BQ to SHUTDOWN (bench I6). Whether a BQ FET-off command drops DDSG is unproven (bench I5). Runtime weld and stuck-closed detection (X2, current while open, LOAD+) run every loop, not only at boot.
5. **No close over Wi-Fi; Wi-Fi can't open a loaded pack by accident.** HTTP reads, and may request an open with authentication. `POST /selftest` is refused while closed (it is today: the guard needs everything commanded off). Closing needs a button press (proposed; Chris to confirm). Note: `st_close_allowed()` returning true without the button (`test_host.c`) means "the pre-conditions hold", not "close now"; B31's held button is only for an untested precharge pair.
6. **Opening order under load:** charger relay off → inverter off → GV14, because the GV14 is rated to break in one direction only (A1→A2, GV14 rev 28-Apr-2022 p. 6, `signal-wiring.md` T19) and charge current probably flows the other way ⚠️. No numeric break rating is in the repo: the datasheet must be read before any rule depends on breaking under load.
7. **Portable core, thin HAL.** Safety logic is plain C with no ESP-IDF calls, so it runs in the host simulator. The HAL only moves bits.
8. **Spec → host tests + mutants → independent review → bench**, for every safety module, in that order. Nothing safety-related is called done or shown to Chris without the review.

## Phases
| Phase | Work | Safety | Done when | Needs |
|---|---|---|---|---|
| 0 | Doc map, plan, fw moved | – | this issue | – |
| 1 | **Runtime safety spec** `fw/spec/runtime-safety.md`: states (SLEEP, BOOT_TEST, READY, PRECHARGE, CLOSED, CHARGING, FAULT), every transition and its guard, cell and temperature limits with sources, the fault table (code, trigger, action, latch, clear), the current-limit method for D37, the close sequence incl. bench-checks gate 16 (open F202), precharge 0.5 s time-out with at most one retry per button press then a latched fault (R911 energy ≤ 2 × 10.7 J, power-train.md), no close below 10.5 V (coil pick-up margin, gv14-driver.md), UV latch with re-enable at min cell ≥ 3.00 V, BQ data staleness (189 ms scan) | yes | spec reviewed by a fresh reviewer and by pcb for hardware facts | pcb answers; Chris for a few choices |
| 2 | Whole-pack host simulator (cells, BQ registers and ALERT, shunt, coils, LOAD+ capacitance, AC) | test tool | runs the existing self-test unchanged | – |
| 3 | Safety core in C: state machine, close sequence, limits, ALERT as an interrupt with clear-and-read, BQ fault decode, latch and re-qualify, watchdogs | yes | host tests per spec row; mutation score; independent review | phases 1-2 |
| 4 | Charging: relay rules (GV14 closed, AC present, 2 °C < T < upper limit, a firmware cell OV stop below the BQ's 3.64 V, imbalance and IMD actions, box-air thermostat, about 45 °C in converters.md), full detection, balancing policy | yes | as phase 3 | thermostat limit (main-battery) |
| 5 | Measurement: shunt calibration and sign from a known current (tesla-shunt.md), per-group resistance (open cell in a pair), coulomb count + OCV correction, SOH, energy ledger, D37 limits by SOC and temperature | feeds limits | host tests against recorded profiles | bench data |
| 6 | Telemetry API (stable JSON, history ring buffer) + **web dashboard** in `web/` ("extremely beautiful", dark, red accent), served from flash; desktop mock-up runs against the simulator | no | Chris approves the look from screenshots | Chris's taste |
| 7 | LED display: SOC digits + fill bar, fault codes, power cap in code (2 A peak, 5 W typical) | cap: yes | host tests on frame power | LED-board protocol (pcb) |
| 8 | OTA with rollback and **signed images (secure boot)**; HTTP authentication beyond WPA2; sleep and auto-off; NVS calibration store | yes | host + build | – |
| 9 | Bring-up firmware for bringup.md steps 3-21: one build per step, RAM trial before any OTP write, OTP writer gated behind a build flag | yes | pcb reviews against bringup.md | boards arrive |
| 10 | Bench, then pack: first close only after every bring-up gate passes | yes | Chris at the bench | boards, Chris |

Order: 1 → 2 → 3 run tonight and tomorrow (they don't need boards). 6 can run beside them because it only reads data. 9 must be ready before the boards land.

## Questions for Chris (each becomes its own `issue ask` once the spec makes it concrete)
1. Lid button meanings: off vs clear-fault vs precharge override (three docs disagree).
2. May anything close the contactor except the lid button? (Plan: no.)
3. D37: firmware can only enforce the 500 A / 30 s limit by opening the contactor under load, or by turning off the inverter. The SB175 DC output has no other limiter. Is opening under load acceptable, or does the limit become a warning only? (Asked once the GV14 datasheet's break rating has been read.)
4. Auto-off: after how long idle with no load should the pack go to SHUTDOWN?
5. Dashboard: a look to start from.

## Risks
- The ALERT stub means today's build must not close. Phase 3 removes that.
- REG2 voltage isn't measurable on rev C (hand check at bring-up I1).
- E_WELD grace from boot may false-latch if LOAD+ bleeds slowly (bench).
- The host model and the code share an author. The independent review and the bench are the checks against that.
