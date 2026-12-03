# Draft issue (not yet posted): lid button meanings

## --issue
The pack has one lid button, and three design documents give it different meanings (one says a long press turns the pack off, another says a long press clears a fault, a third says one press turns the whole pack on including the contactor). The firmware needs one fixed set of meanings before the first bench close, because the button is the only way to close the contactor and the only way to clear a latched fault.

## --question
How should the lid button work?

## --option
A: One press = on. The press that wakes the pack also closes the contactor once the boot self-test passes (a few seconds ⚠️ not timed). While on: a short press opens the contactor (pack stays awake, Wi-Fi up); hold 3 s = clear a latched fault; hold 10 s = whole pack off (contactor opens first, then the BMS shuts down to < 1 mA).
B: Wake, then press again. The waking press only wakes the BMS and runs the self-test; a second short press closes the contactor. Short press while closed opens it; hold 3 s clears a fault; hold 10 s = off. One extra press, nothing closes without a press made after the self-test result is known.
C: Minimal. Short press toggles the contactor (close/open); hold 10 s = off. Latched faults clear only by switching the pack off and on again (no 3 s hold).

## --recommend
B

## --why
B never closes the contactor on a press made before the self-test has finished, so a fault found at boot can't race a close, and the 3 s / 10 s holds keep clearing a fault and switching off as separate, deliberate actions. It costs one extra press compared with A.

## --context
What it is
- The lid button (J8, momentary, gold contacts) wakes the BQ76952 from SHUTDOWN through TS2 and is also read by the ESP32 (GPIO12).
- It is the only way to close the contactor: nothing over Wi-Fi can close it (spec rule; separate question).
- Wake is button-only: plugging in the charger does nothing until the button is pressed (your decision D33, 2026-11-27).

Where the documents disagree
- v14 design notes §9a: "One press = pack on" (wake → self-check → precharge → contactor closed), and "A long press tells the BQ76952 to enter SHUTDOWN, which is pack off."
- pcb's board intent (intent.md J8 row): "long press = off".
- The self-test spec (selftest-spec.md §5): "A latched fault needs a button long-press".
- The firmware today (bench build only): option B, with 1.5 s / 3 s / 10 s press classes.

Timing (all ⚠️ defaults, easy to change)
| Press | Length |
|---|---|
| short | 30 ms – 1.5 s |
| (nothing) | 1.5 – 3 s, a gap so a press is never misread |
| clear | 3 – 10 s |
| off | 10 – 30 s, acts on release |
| ignored | > 30 s (stuck button or shorted lead) |

What every option keeps
- A fault that latched is never cleared by a short press.
- E_X2 (the coil energised with nothing commanding it) never clears by button, only by a power cycle.
- An under-voltage latch clears only with every cell ≥ 3.00 V.
- "Off" always opens the contactor first (relay, then inverter, then contactor), then shuts the BMS down.

What happens after your answer
- A or B: firmware set to match (A needs one change: close after a passing self-test on the waking press); the three documents updated; pcb told.
- C: the 3 s clear is removed; the docs say faults clear by power cycle.
- Deadline: before the first bench close (bring-up step 23).
