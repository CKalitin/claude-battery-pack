# Pack simulator (plan phase 2)

`make && ./test_sim`. A time-stepped (1 ms) model of the pack and board:
- the four 2P groups (generic LFP OCV curve, SIM-TBD);
- BQ76952 protections as written in OTP (CUV, COV, OTC/OTD, UTC/UTD, SHUTDOWN), DDSG/DCHG and ALERT;
- the GV14 two-FET AND with its 20 ms operate and 12 ms release, and the charger relay;
- the precharge pair with the AC-coupled pump (a burst stops after 45 ms), the 4.7 mF bus, R911 energy;
- PACK scanned every 189 ms, the shunt, the K1101 relay.

It implements `st_hal_t`, so `selftest.c` runs unchanged. It models pcb's documents, not a measured board, and has the same author as the code: it is a tool, not safety evidence.

## Results, 2026-12-03 (63 checks, 0 failures)
- Healthy pack: every boot check passes, the boot never closes the GV14, pulses ≤ 50 µs, R911 0.41 J, boot about 2.6 s.
- 12 injected faults give the specified code with no close. The old-OTP trap fires with no pulse.
- Precharge 4.7 mF to B+ − 1 V: 127 ms (budget 500 ms).

## Findings
1. **HAL bug, fixed in `esp/main/hal_esp.c`:** G1 and C1 pulsed the ESP32 FET while DDSG and DCHG were still in protection mode (high on a healthy BQ). On a real board G1 and C1 would fail every time: fail-safe, but the self-test could never pass. Every coil pulse now switches DDSG and DCHG to GPO-low unless they are commanded. The contract is written in `selftest.h`. `test_host.c` couldn't see this because its model only used the command bit. ⚠️ Not built or run on hardware yet; independent review pending.
2. **Gap, for phase 3:** a shorted Q801 with a healthy BQ closes the GV14 at power-up, with no precharge. The boot test latches E_GV14, but `st_needs_bq_shutdown()` is true only for E_X2, so nothing opens the contactor. Proposal: treat "X2 low with nothing commanded" at G0 like E_X2, i.e. log it, then RST_SHUT ≥ 1 s. Needs spec text, a test and a review.
3. **Open-fuse gate (bench-checks row 16):** with F202 open, LOAD+ reaches B+ within 10 ms, while a healthy bus needs about 127 ms. The 189 ms PACK scan can't see that difference. Question Q-7 is with pcb.
