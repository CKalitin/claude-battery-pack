**DECIDED 2026-12-03: Chris, FW-2, "Decision: B".**

# Draft issue (not yet posted): lid button meanings
Review 1 (firmware-ask-button-review) and review 2 (firmware-gate-button-review), 2026-12-03: all points applied. Draft 4 (2026-12-03): B31 override removed from the button per Chris; "show last fault" and "hold 10 s" explained.

## --issue
The pack has one lid button, and three design documents give it different meanings: one says a long press turns the pack off, one says a long press clears a fault, and the board notes say one press turns the whole pack on, contactor included. The firmware needs one fixed set before the first bench close (bring-up step 23), because the button closes the contactor and clears most latched faults.

## --question
How should the lid button work?

## --option
A: One press = on. The press that wakes the pack also closes the contactor once the boot self-test passes.
B: Wake, then press again. The waking press only wakes the pack and runs the self-test; a second short press closes the contactor.
C: Minimal. A short press toggles the contactor; hold 10 s = whole pack off; latched faults clear only by switching off and on.

## --recommend
B

## --why
B makes you press deliberately once you can see the self-test result and know whether a load is plugged in, and it matches the existing rule that nothing closes without a fresh press (R1a). The cost is one extra press, including when you plug in the charger (2 presses).

## --context
What the button is
- The lid button (J8 on pcb's board notes; the firmware header still says J208 ⚠️, to be renamed J8) wakes the BMS chip from its off state and is read by the ESP32.
- Proposed: only the button closes the contactor, never Wi-Fi. That is a separate question (Q-2), ⚠️ not decided.
- Wake is button-only: plugging in the charger does nothing until the button is pressed (your decision D33, 2026-11-27).
- Off draw: ≈ 6 µA (BMS chip 1 µA + insulation-monitor divider 4.6 µA, v14 notes §9a) ⚠️ not measured.
- Boot self-test: budget under 5 s (self-test spec §4) ⚠️ not yet measured.
- Why charging needs the contactor: the charger feeds the pack through the same output path as the loads, so the charger relay only switches on while the contactor is closed.

What each press does, per option
| Press | A | B (recommended) | C |
|---|---|---|---|
| Waking press | wake, self-test, then close if it passes | wake and self-test only | wake and self-test only |
| Short, ready | close the contactor | close the contactor | close the contactor |
| Short, ready, precharge untested | refused; shows why | refused; shows why | refused; shows why |
| Short, closed | open the contactor (pack stays awake, Wi-Fi up) | open the contactor | open the contactor |
| Short, fault | show the last fault for 5 s | show the last fault for 5 s (never closes) | nothing |
| Hold 3 s, fault | clear the latched fault | clear the latched fault | nothing |
| Hold 3 s, no fault | nothing | nothing | nothing |
| Hold 10 s (whole pack off: contactor opens first, then the BMS sleeps at ≈ 6 µA ⚠️; one press wakes it) | open first, then off, in one hold | open first, then off, in one hold | open first, then off |
| Charger plugged in | 1 press | 2 presses | 2 presses |

- Every hold acts when you let go, so the contactor stays closed for the whole 10 s of an off hold.
- "Show the last fault for 5 s" means the front LED display shows the last fault's code for 5 s (format ⚠️ proposed: red E + number; the LED code set is still open). Until the display is driven (it waits on pcb's LED-board protocol) it shows on the USB console and the /status web page.
- No press does anything risky (your direction, FW-2, 2026-12-03: "Don't make clicking the button do anything potentially dangerous, like hold 3 seconds if precharge hasn't completed. That can be implemented on the site."). The B31 override (close although the precharge circuit wasn't tested) is off the button; if needed it goes on the website, tied to Q-2.
- C's cost: with no 3 s fault clear, clearing a fault means hold 10 s, then press again to wake, then press to close. An under-voltage latch still needs every cell ≥ 3.00 V.

Where the documents disagree
- v14 design notes §9a: "One press = pack on" (wake → self-check → precharge → contactor closed), and "A long press tells the BQ76952 to enter SHUTDOWN, which is pack off."
- pcb's board notes (intent.md J8 row): "long press = off".
- The self-test spec (§1 rule 5): "A latched fault needs a button long-press or a command".
- The firmware today (bench build only) is close to B, except that a 10 s hold while closed only opens the contactor; a second 10 s hold switches off.

Timing (all ⚠️ defaults, easy to change)
| Press | Length |
|---|---|
| short | 30 ms – 1.5 s |
| (nothing) | 1.5 – 3 s, a gap so a press is never misread |
| clear | 3 – 10 s, acts on release (only does something in a fault) |
| off | 10 – 30 s, acts on release |
| ignored | > 30 s (stuck button or shorted lead) |

What every option keeps
- A short press never clears a latched fault.
- A latched fault is held in memory, so switching off (10 s hold) and on again also clears it in every option. The 3 s clear is a shortcut, not a barrier; the conditions below still apply after a restart.
- Today only the button clears a latched fault (clearing from the web page is a separate question, Q-3 ⚠️ not decided). E_X2 (the contactor coil powered with nothing commanding it) clears only by a power cycle.
- An under-voltage latch clears only with every cell ≥ 3.00 V.
- "Off" always opens in order: charger relay, then inverter, then contactor; then the BMS switches off.

What happens after your answer
- A or B: firmware set to match (B: the 10 s hold becomes open-then-off in one hold; A also: close after a passing self-test on the waking press); the three documents updated; pcb told.
- C: the 3 s clear is removed; the docs say faults clear by a power cycle.
- Deadline: before the first bench close (bring-up step 23).

# Front lights: what they show (FW-7, 2026-12-25)
**Decided by ops on 24 December 2026; Chris can overrule. It is only software.** Code `core/pc_led.c`, test `sim/test_led.c`, picture `sim/led_preview.py`.
![Charge 23, 87, 9 and 100 %, and a fault, at true relative brightness](fig_fw7_digits.png)

- Top row (21 lights): the charge bar, unchanged.
- The 596 round holes: the charge in percent as digits in the lowest full rows, 7 rows high, below the panel's lettering. White, amber under 15 %.
- Charge unknown: no number, everything dark. Fault: the red code and "E" as before, with the bar.
- 5 W cap unchanged. Digits are at level 60 of 255, only "100" is dimmed to 54 by the cap (calculated ⚠️: 1 mA idle per light, 5 mA per colour). The levels are a guess ⚠️ until the lights are seen behind the diffuser.
