# LED board review 3: fault protection (Fable reviewer via ops, 2026-12-01, read-only)
Verdict: no single fault drives damaging current; the GND fuse is sound. Confidence: medium.

| Item | Action |
|---|---|
| (a) Stale numbers: R1 820 Ω, ≈ 15.1 mA vs ±20 mA; the 0.4 V drop was for a Schottky; 5 V with F1 | led-link.md and intent.md corrected: ≈ 4.70 V at the board, ≈ 4.66 V at the far pixel at 2 A (F1 ≈ 40 mV, board copper 36 mV). With a Schottky ≈ 4.3 V, under the 4.5 V minimum: **not added**. The review's ≈ 4.67 V agrees |
| (b) review-1.md relied on nylon and Kapton | corrected: metal hardware, no tape (Chris, B32) |
| (c) Bring-up: IMD must latch on LED GND to chassis | bringup.md steps 10-11 |
| (d) Can the J205 2×2 plug enter J203/J206 (2×3)? | **Not determined.** The 5569 drawing in hand has no 2×2-in-2×3 statement, and the keying needs the parts: bringup.md step 12, unpowered. What it would do if it seated, from the pin maps: |
| Two-fault: second 0001.2511.PT in +5 V | **Not added** (main-battery: no; Chris's call; a 5 A fuse does not open on the reverse current through pixels, if any). Not computed beyond that: pixel reverse conduction is unmeasured |
| Not verified by the reviewer | pixel reverse behaviour at 9.6 V, TPS259530 reverse conduction, Mini-Fit cross-keying, layout copper |

**If the LED 2×2 plug entered a 2×3 header (from the board's pin maps; the LED cable carries 1 = +5 V, 2 = DATA, 3 and 4 = GND):**
- J203, plug on 1-4: DATA ← B+ (pin 2, ≈ 14.6 V through R1 820 Ω, ≈ 11 mA into the first pixel), GND ← pin 4 LOAD_P. On 3-6: DATA ← LOAD_P, GND ← pin 6 GND.
- ⚠️ **Corrected 2026-12-24** (`../../bms/design/connector-pinout-check.md` section 4): only column 1 is possible, and there the return is J206.4 (unused) and J206.5 (AC_SENSE, 215 kΩ), so the pixels should not see 14.6 V. The lines below are the old reading.
- **J206, plug on 1-4: +5 V ← B+ (pin 1): the 309 pixels would see 14.6 V (5.5 V max), GND ← CHG_RLY_X/open.** On 3-6: +5 V ← CHG_RLY_X, GND ← AC_SENSE/open.
- J204, J207, J208 are 2×1: the 2×2 plug is wider than the cavity.
J205 is on the −y edge at X 225, J206 on the +y edge at X 138: about 94 mm apart, inside the 196 mm cable ⚠️ so reach does not prevent it. Colour or key one of them if step 12 shows it seats.
