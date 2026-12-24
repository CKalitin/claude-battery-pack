# Host tests of the chip-facing files

`main.c`, `hal_esp.c`, `safe_off.c`, `bringup.c`, `web.c` and the NVS files are compiled by path, unchanged, against stub ESP-IDF headers, and run on a model board on the PC. Faults go in at the pins, on the BQ and shunt buses and in the pack, never at the core's inputs. **Nothing here has run on hardware.**

| File | What |
|---|---|
| `stub/` | the ESP-IDF calls these files use |
| `model.c`, `model.h` | simulated time (100 Hz tick, task priorities), resets and watchdogs, pins with their pull-downs, RMT, BQ76952 (CRC, one-frame-late answers, data memory, CONFIG_UPDATE, POR, protections with delays, alarm latch, DDSG/DCHG, SHUTDOWN), shunt, ADC, flash, HTTP server; cells, bus capacitor, precharge, contactor, charger relay, K1101, NTCs, button |
| `tests.c` | the scenarios. Each limit is the spec's, with the paragraph beside it |
| `build.py` | builds a variant from the real `CMakeLists.txt`, `Kconfig.projbuild` and `sdkconfig.defaults` |
| `mutate_glue.py` | removes one protection at a time, in a snapshot of the sources; every removal must make a scenario fail |

Run: `make` (all variants), `make mutants`. One scenario with a trace: `build/hosttest -v build/on.so x1`.

Variants: `on` (core on), `off` (core off), `k1101` (inverter relay and LOAD+ bleed fitted), `neg` (shunt sign −1), `bu` (bring-up console), `rt` (reset test).

A full run of the scenarios takes about 30 s, the mutants about 12 min (4 processes, 2026-12-24).

## Scenarios that fail on purpose (2026-12-24)
| Scenario | What it shows |
|---|---|
| `reset_phase` | `bq_dm_read` waits one tick, which is 0 to 10 ms. When that is under the BQ's load time (0.4 ms in the model ⚠️), a healthy board latches E_OTP at the start: 2 of 50 start phases |
| `reg12_reload` | only if the BQ applies REG12 Config again on leaving CONFIG_UPDATE ⚠️: then every healthy board fails with E_I1R. Bench question |
| `inv_on_again` | K1101 build: the inverter is switched off before the precharge and never on again |

## Rules
- A scenario that misses the spec is a finding about the firmware. Don't widen the limit.
- Scenarios that fail on the real code can't catch a mutant; `mutate_glue.py` names them.
- An edit that finds its place zero or several times, or doesn't compile, is an ERROR. Correct it whenever the source changes.
- A mutant may survive only with a reason in `mutate_glue.py`; where two guards cover each other, a paired edit removes both and must be caught.

## What the model can't show ⚠️
- Real timing: BQ measurement and command times, contactor and relay times, RMT start-up, flash stalls and Wi-Fi start are data-sheet numbers or guesses.
- Contact bounce, arcs, noise on the pins and buses, brown-out, a supply that sags.
- Two CPUs: every task shares one here. Races between the cores, stack sizes, memory.
- The panic and restart code of ESP-IDF itself: the model calls the wrapped functions, the chip has to show that the linker and the interrupt levels do.
- Whether leaving CONFIG_UPDATE applies REG12 Config again (the TRM doesn't say). `hw.reg12_reload` shows what happens if it does.
