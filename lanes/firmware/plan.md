# Firmware plan (draft 2026-12-03)

Map of what exists: `README.md`. The short version: a host-tested boot self-test exists, and nothing that runs the pack does. Rev C boards are in carts, not ordered: PCBWay quotes about 7 Dec finish if ordered now; NextPCB 14-27 working days.

## Principles
1. **Hardware protects; firmware decides.** The BQ OTP (UV 2.80, SHUTDOWN 2.60, COV, temperature) and the two-FET ANDs work with a dead ESP32. Firmware adds the stricter limits and the sequencing, and never weakens a hardware limit.
2. **One gate.** Exactly one function may set GV14_EN high (`st_close_allowed()` today). Every other path can only open.
3. **Fail open.** Unknown, untested, stale or out-of-range data means "open", never "assume fine". NOT_TESTED is never a pass.
4. **No close over Wi-Fi.** HTTP can read, run the self-test with everything open, and ask to open. Closing needs the lid button (proposed; Chris to confirm).
5. **Portable core, thin HAL.** Safety logic is plain C with no ESP-IDF calls, so it runs in the host simulator. The HAL only moves bits.
6. **Spec → host tests + mutants → independent review → bench**, for every safety module, in that order. Nothing safety-related is called done or shown to Chris without the review.

## Phases
| Phase | Work | Safety | Done when | Needs |
|---|---|---|---|---|
| 0 | Doc map, plan, fw moved | – | this issue | – |
| 1 | **Runtime safety spec** `fw/spec/runtime-safety.md`: states (SLEEP, BOOT_TEST, READY, PRECHARGE, CLOSED, CHARGING, FAULT), every transition and its guard, cell and temperature limits with sources, the fault table (code, trigger, action, latch, clear), the current-limit method for D37, the close sequence incl. bench gate 16 (open F202) | yes | spec reviewed by a fresh reviewer and by pcb for hardware facts | pcb answers; Chris for a few choices |
| 2 | Whole-pack host simulator (cells, BQ registers and ALERT, shunt, coils, LOAD+ capacitance, AC) | test tool | runs the existing self-test unchanged | – |
| 3 | Safety core in C: state machine, close sequence, limits, ALERT as an interrupt with clear-and-read, BQ fault decode, latch and re-qualify, watchdogs | yes | host tests per spec row; mutation score; independent review | phases 1-2 |
| 4 | Charging: relay rules (GV14 closed, AC present, T > 2 °C, not full, thermostat), full detection, balancing policy | yes | as phase 3 | thermostat limit (main-battery) |
| 5 | Measurement: shunt calibration, coulomb count + OCV correction, SOH, energy ledger, D37 limits by SOC and temperature | feeds limits | host tests against recorded profiles | bench data |
| 6 | Telemetry API (stable JSON, history ring buffer) + **web dashboard** in `web/` ("extremely beautiful", dark, red accent), served from flash; desktop mock-up runs against the simulator | no | Chris approves the look from screenshots | Chris's taste |
| 7 | LED display: SOC digits + fill bar, fault codes, power cap in code (2 A peak, 5 W typical) | cap: yes | host tests on frame power | LED-board protocol (pcb) |
| 8 | OTA with rollback; sleep and auto-off; NVS calibration store | partly | host + build | – |
| 9 | Bring-up firmware for bringup.md steps 3-21: one build per step, RAM trial before any OTP write, OTP writer gated behind a build flag | yes | pcb reviews against bringup.md | boards arrive |
| 10 | Bench, then pack: first close only after every bring-up gate passes | yes | Chris at the bench | boards, Chris |

Order: 1 → 2 → 3 run tonight and tomorrow (they don't need boards). 6 can run beside them because it only reads data. 9 must be ready before the boards land.

## Questions for Chris (each becomes its own `issue ask` once the spec makes it concrete)
1. Lid button meanings: off vs clear-fault vs precharge override (three docs disagree).
2. May anything close the contactor except the lid button? (Plan: no.)
3. D37: firmware can only enforce the 500 A / 30 s limit by opening the contactor under load, or by turning off the inverter. The SB175 DC output has no other limiter. Is opening under load acceptable (GV14 break rating to check), or does the limit become a warning only?
4. Auto-off: after how long idle with no load should the pack go to SHUTDOWN?
5. Dashboard: a look to start from.

## Risks
- The ALERT stub means today's build must not close. Phase 3 removes that.
- REG2 voltage isn't measurable on rev C (hand check at bring-up I1).
- E_WELD grace from boot may false-latch if LOAD+ bleeds slowly (bench).
- The host model and the code share an author. The independent review and the bench are the checks against that.
