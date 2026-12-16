# Draft issue (not yet posted): auto-off after idle (plan question 4)
Draft 1, 2026-12-16. Calcs below; numbers flagged ⚠️ are datasheet or estimate, none measured.

## --issue
A pack left switched on with nothing plugged in keeps the contactor coil, the inverter and the board powered: 4.7–18.2 W, which empties a full pack in 6–24 days. The firmware needs a rule for when an idle pack switches itself fully off (BQ SHUTDOWN, about 6 µA), and that rule also decides when a small load that the pack can't see gets cut off.

## --question
How long should the pack sit idle before it switches itself off?

## --option
A: 1 hour. Forgetting it costs at most 18 Wh (0.7 % of the pack). A load the pack can't detect (under about 6 W, e.g. a Wi-Fi router) is cut after 1 h.
B: 4 hours. Costs at most 73 Wh (2.7 %). Small undetectable loads are cut after 4 h.
C: 24 hours. Costs at most 437 Wh (16 %). Small loads run a day before being cut.
D: Never. Nothing is ever cut; a forgotten pack runs flat in 6–24 days, then the cell monitor's under-voltage shutdown (2.60 V per cell) turns it off and it must be charged before use.

## --recommend
B

## --why
4 hours keeps a forgotten pack's loss under 3 %, while an evening of light use (lights, a router) is not cut mid-use. Whichever you pick becomes the default; I'd make it a setting on the dashboard (1 h, 4 h, 24 h, never), so the choice can be changed later without new firmware.

## --context
What "idle" means
- Contactor closed, no charger plugged in (AC present counts as use), no button press or dashboard action, and pack current within 0.5 A ⚠️ of the pack's own idle draw for the whole period.
- The pack's own idle draw (coil, board, inverter at no load) is measured in the first minute after a close, so only an added load counts. A load under about 0.5 A × 12.8 V ≈ 6 W ⚠️ cannot be told apart from no load: that is the router case in options A–C.
- Before switching off, the dashboard and LED display warn for 5 minutes ⚠️; any button press or load resets the timer.
- Switching off uses the same safe order as the 10 s button hold you chose in FW-2: charger relay, inverter, contactor, then BQ SHUTDOWN. One button press wakes it.

Idle draw while switched on (pack 4S2P EVE LF105: 210 Ah × 12.8 V = 2,688 Wh)
| Part | Draw | Source |
|---|---|---|
| Contactor coil hold (GV141BAX, economizer) | 2.8 W | docs/contactor-mounting.md ✓ |
| Inverter NTS-400P at no load | 10 W normal; ≤ 1.5 W in saving mode | MEAN WELL spec, docs/converters.md ✓ |
| Board (ESP32-S3 with Wi-Fi AP, BQ76952) | ≈ 0.4 W | estimate ⚠️ |
| LED display | up to 5 W typical | firmware plan phase 7 ⚠️ |
| **Total** | **4.7 W** (saving mode, LEDs off) to **18.2 W** (normal mode, LEDs on) | |

What a forgotten pack loses, per option
| Option | Idle time before off | Lost at 18.2 W | Lost at 4.7 W |
|---|---|---|---|
| A | 1 h | 18 Wh (0.7 %) | 5 Wh (0.2 %) |
| B | 4 h | 73 Wh (2.7 %) | 19 Wh (0.7 %) |
| C | 24 h | 437 Wh (16 %) | 113 Wh (4.2 %) |
| D | never | full pack in 6.2 days | full pack in 24 days |

Once off, the pack draws about 6 µA ⚠️ (BQ SHUTDOWN plus the insulation-monitor divider): about 0.5 Ah a year, negligible.

What happens after your answer
- I build the idle timer into the safety core with host tests and an independent review, as the default for the dashboard setting.
- Bench: pcb's bring-up measures the real board and coil draw; the 0.5 A band is set from the shunt's measured offset.

## --extra
- Why not detect small loads better: the pack shunt sees inverter idle current (0.8 A in normal mode) on top of any load, and its offset is not yet measured (⚠️ bench). The inverter's saving mode only wakes above its own load threshold (MEAN WELL spec), so in saving mode a very small load may not even run.
- D's end state: the firmware opens the contactor at 2.90 V per cell for 5 s (U1), and the BQ shuts down at 2.60 V; both are latched and need the button (UV latch, runtime-safety.md).
- Not considered: switching off only the inverter while keeping the BMS awake (saves 1.5–10 W, still loses 3.2 W); it could be a second step later.
