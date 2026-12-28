# Pack simulator (plan phase 2)

`make && ./test_sim`. A time-stepped (1 ms) model of the pack and board:
- the four 2P groups (generic LFP OCV curve, SIM-TBD);
- BQ76952 protections as written in OTP (CUV, COV, OTC/OTD, UTC/UTD, SHUTDOWN), DDSG/DCHG and ALERT;
- the GV14 two-FET AND with its 20 ms operate and 12 ms release, and the charger relay;
- the precharge pair with the AC-coupled pump (a burst stops after 45 ms), the 4.7 mF bus, R911 energy;
- PACK scanned every 189 ms, the shunt, the K1101 relay.

It implements `st_hal_t`, so `selftest.c` runs unchanged. It models pcb's documents, not a measured board, and has the same author as the code: it is a tool, not safety evidence.

## Results, 2026-12-03 (64 checks, 0 failures)
- Healthy pack: every boot check passes, the boot never closes the GV14, pulses ≤ 50 µs, R911 0.41 J, boot about 2.6 s.
- 12 injected faults give the specified code with no close. The old-OTP trap fires with no pulse.
- Precharge 4.7 mF to B+ − 1 V: 127 ms (budget 500 ms).

## Findings
1. **HAL bug, fixed in `esp/main/hal_esp.c`:** G1 and C1 pulsed the ESP32 FET while DDSG and DCHG were still in protection mode (high on a healthy BQ). On a real board G1 and C1 would fail every time: fail-safe, but the self-test could never pass. Every coil pulse now switches DDSG and DCHG to GPO-low unless they are commanded. The contract is written in `selftest.h`. `test_host.c` couldn't see this because its model only used the command bit. ⚠️ Not built or run on hardware yet; independent review pending.
2. **Corrected after review (my first reading was wrong).** A shorted Q801 with a healthy BQ closes the GV14 at power-up, with no precharge. The boot test latches E_GV14. After that, the 1 Hz monitor in `main.c` sees X2 low with nothing commanded, returns E_X2 and calls RST_SHUT, so SHUTDOWN comes about 3.6 s after power-up. **The real gap:** E_X2 sat below E_BQ and E_SPI in `st_monitor`, so a stuck ALERT (never cleared, today's stub) or a bad SPI rate hid it for good. **Fixed:** E_X2 is now checked first. The simulator test runs the monitor with ALERT and SPI both bad. It fails on the old order and passes on the new one. Still to do (phase 3): shut down at G0 directly instead of waiting about 3 s.
3. **Open-fuse gate (bench-checks row 16):** with F202 open, LOAD+ reaches B+ within 10 ms, while a healthy bus needs about 127 ms. The 189 ms PACK scan can't see that difference. Question Q-7 is with pcb.
4. **The simulator can't catch HAL bugs** (sim review M2). It implements the `st_hal_t` contract directly, so `hal_esp.c` is never run. Fixed meanwhile: `drive_lower` ignored failed BQ commands, so I1r could pass without testing anything. It now returns false, and the pulse reports "no usable sample". ⚠️ The subcommands 0x2808/0x2818/0x2807/0x2817 still need a TRM page.
5. ⚠️ I1r (open, from before 3 Dec): REG2 is switched off in RAM (0x0098), and then the pulse enters and exits CONFIG_UPDATE. If exiting re-applies REG12 Config 0xFD, REG2 comes back on and a healthy board fails I1r. The TRM doesn't say. **No longer matters (2026-12-24):** the pins are taken before REG2 goes off, and no CONFIG_UPDATE follows until it is back on.
6. **ESP32 build 2026-12-03** with every fix above (HAL G1/C1, drive_lower, pin_low, E_X2 first): PlatformIO, ESP-IDF 5.5, -Werror: SUCCESS. Flash 846,681 B (80.7 %), RAM 48,408 B. Not run on hardware.
7. **G0b implemented (2026-12-03):** G0 low and G1 high at boot means the coil is energised through the ESP32 side, so E_X2 is latched and `main.c` calls BQ SHUTDOWN after the log. An open coil (low at G0 and G1 alike) stays E_GV14 with no shutdown. The simulator's open-coil model was corrected to read X2 low, as the spec says. 66 checks, 0 failures; 2 hand mutants of the new rule are both caught. `mutate.py` only drives `test_host`, whose model never sets DDSG high, so it can't see this rule. **Independent review pending.**

## Phase 3 core (2026-12-03)
`make test_core && ./test_core` drives `core/pack_core.c` (close sequence, open, X1/X1b/B1/E_SPI/E_SHUNT trips) against this sim: 97 checks (increment 2 adds C1, C3, U1, T1/T2, R1b; core review fixes add the rest). `python3 mutate_core.py`: 78 code mutants and 30 threshold mutants (header), 4 at a time, each on its own copy (a baseline build is checked first: a missing include once made every mutant "die").

8. ⚠️ **Boot check P3 fails on a small bus.** With the sim's 2 kΩ bleed (SIM-TBD) a 0.5 mF bus falls to 9.7 V in the 300 ms between the end of precharge and the next PACK read, under P3's B+ − 1 V. 1 mF and up pass. The real bleed and bus capacitance come from bench row 16a; if they're like this, P3 must read sooner or allow for the decay.
9. **Boot precharge charges LOAD+.** The boot test leaves the bus at about B+ − 0.6 V. Guard 6 would read that as a weld for the first close, so the core treats the end of the boot test as an open (`pc_bus_charged`), giving the same 60 s window.
10. **A hot cell on a BQ NTC trips the BQ first.** At 61 °C the BQ's own OTD (60 °C) drops DDSG before the firmware's 2 s T1; the firmware then logs E_BQ. T1 only acts first on the ESP32-side NTCs (NTC4/5) and the board NTC.
11. ⚠️ **Any load on LOAD+ during precharge.** Through 10 Ω, precharge can push only 0.1 A at the B+ − 1 V "done" level, and boot check P3 tolerates only about 6 mA on a 4.7 mF bus (0.4 V droop in its 300 ms wait). An inverter left on (rev C: K1101 not fitted, remote state unknown ⚠️) or a load switched on draws far more, so precharge would time out (E_PRE, safe) and P3 fails. Question to pcb and main-battery: what does LOAD+ draw with the contactor open on rev C?
   Answer (pcb, main-battery 2026-12-03): rev C without K1101 leaves the inverter ON (about 0.8 A idle): precharge can't finish, E_PRE with a "fit K1101 or disconnect the inverter" message (spec R1d). Remote off: no datasheet figure (the < 1 mA is with the input disconnected; MEAN WELL spec 2026-03-26 p.1, read by main-battery) ⚠️ bench 16b.

**Mutation run 11 (2026-12-16, `heavy-run python3 -u mutate_core.py`):** 78 mutants of `core/pack_core.c`, 77 killed by the suite. The survivor (no B1 timer restart at CLOSING entry, so a cell already at 3.65 V tripped as soon as CLOSED began) is now killed by a direct test: a cell at 3.66 V from CLOSING entry reaches CLOSED with no B1 trip before 2 s. `test_core` 199 checks, 0 failures.

**Last fault after a power cycle (2026-12-24):** `make test_last && ./test_last` runs `core/pc_last.c` with a pretend log and power cycles; `python3 mutate_last.py` plants faults in it and in the last-fault part of `core/pc_live.c`.

**Website control (2026-12-24, `../spec/web-control.md`):** `make test_webctl test_ctl && ./test_webctl && ./test_ctl` runs `core/pc_webctl.c` and `core/pc_ctl.c` alone and with the real core; `test_webctl` also runs the real button debounce (`../selftest/st_button.c`). `python3 mutate_webctl.py` and `python3 mutate_ctl.py` are the mutants; `python3 check_glue.py` checks the source of `main.c` and `web.c` (also in `make check`).
