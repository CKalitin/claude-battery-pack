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

Variants: `on` (core on), `off` (core off), `k1101` (inverter relay and LOAD+ bleed fitted), `neg` (shunt sign −1), `bu` and `buotp` (bring-up console without and with the OTP writer), `buotp-hwd` and `on-hwd` (host-watchdog table; `on-hwd` also runs every scenario of `on` with a BQ that opens after 2 s without a valid frame), `rt` and `rt-k1101` (reset test), `hang`, `hangint`, `hangpre` (test images that hang by themselves, runtime-safety.md §11).

A full run of the scenarios takes about 30 s, the mutants about 12 min (4 processes, 2026-12-24).

## Scenarios that fail
None (2026-12-24). Found by these scenarios and fixed the same day:

| Scenario | What it showed |
|---|---|
| `reset_phase` | `bq_dm_read` waited one tick, which is 0 to 10 ms. When that was under the BQ's load time (0.4 ms in the model ⚠️), a healthy board latched E_OTP at the start: 2 of 50 start phases. Now it polls 0x3E/0x3F |
| every start | the wait after a GPO subcommand was `pdMS_TO_TICKS(1)`, which is 0 ticks. With the TRM's 500 µs in the model, a healthy board failed at G3 (E_REG2). Now 2 ms |
| `reg12_reload`, `reg12_bridge` | if the BQ applies REG12 Config again on leaving CONFIG_UPDATE ⚠️, every healthy board failed with E_I1R. I1r now takes the pins before it switches REG2 off, so it passes either way and still finds a bridge from REG2 to +5 V |
| `inv_on_again`, `inv_close`, `inv_off_fault`, `inv_off_mid` | K1101 build: the inverter was switched off before the precharge and never on again |

## Rules
- A scenario that misses the spec is a finding about the firmware. Don't widen the limit.
- Scenarios that fail on the real code can't catch a mutant; `mutate_glue.py` names them.
- An edit that finds its place zero or several times, or doesn't compile, is an ERROR. Correct it whenever the source changes.
- A mutant may survive only with a reason in `mutate_glue.py`; where two guards cover each other, a paired edit removes both and must be caught.

## What the model can't show ⚠️
- Real timing: BQ measurement and command times, contactor and relay times, RMT start-up, flash stalls and Wi-Fi start are data-sheet numbers or guesses.
- Contact bounce, arcs, noise on the pins and buses, brown-out, a supply that sags.
- Two CPUs: every task shares one here. Races between the cores (a close and an update at the same moment: `io_close_begin`), stack sizes, memory.
- Guesses in the model: a console line that blocks for 50 ms when the watchdog prints, and a shunt that needs 2 ms between the first request and the first answer.
- The panic and restart code of ESP-IDF itself: the model calls the wrapped functions, the chip has to show that the linker and the interrupt levels do.
- Whether leaving CONFIG_UPDATE applies REG12 Config again (the TRM doesn't say). `hw.reg12_reload` runs both answers.
- How fast REG2 falls after it is switched off: 10 ms here, a guess.
