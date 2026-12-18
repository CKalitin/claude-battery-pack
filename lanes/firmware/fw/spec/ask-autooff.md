# Auto-off after idle (plan question 4): posted as FW-4, 2026-12-16
Draft 3, 2026-12-16 (review 1 fixes: shutdown draw per year, option D end state, READY timeout, default inverter mode, why vs router). Numbers flagged ⚠️ are datasheet or estimate, none measured.

## --issue
A pack left switched on with nothing plugged in keeps the contactor coil, the inverter and the board powered: about 9.7 W in the default setup, which empties a full pack in about 11.5 days. The firmware needs a rule for when an idle pack switches itself fully off, and the same rule decides when a small load the pack can't see (under about 6 W, such as a Wi-Fi router) gets cut off.

## --question
How long should the pack sit switched on and idle before it switches itself off?

## --option
A: 1 hour. A forgotten pack loses at most 10 Wh (0.4 %). A router or other load under about 6 W is cut after 1 h.
B: 4 hours. A forgotten pack loses at most 39 Wh (1.4 %). A router is cut after 4 h, so one left on overnight goes off mid-night.
C: 24 hours. A forgotten pack loses at most 233 Wh (8.7 %). A router runs a full day before being cut.
D: Never. Nothing is cut by time. A forgotten pack runs down in about 11.5 days until the minimum-cell limit (2.90 V for 5 s) opens the contactor; then it switches itself off and must be charged before the next use.

## --recommend
B

## --why
4 hours keeps a forgotten pack's loss under 2 % and covers an evening of use. It does cut a small load such as a router left on overnight: if overnight small loads matter, C is the better pick. Whichever you choose becomes the default for a dashboard setting (1 h, 4 h, 24 h, never), so it can be changed later without new firmware.

## --context
### What "idle" means
- Contactor closed, no charger plugged in (AC present counts as use), no button press or dashboard action, and pack current within 0.5 A ⚠️ of the pack's own idle draw for the whole period.
- The pack's own idle draw (coil, board, inverter at no load) is measured in the first minute after a close, so only an added load counts. A load under about 0.5 A × 12.8 V = 6.4 W ⚠️ can't be told apart from no load: that is the router case.
- For 5 minutes ⚠️ before switching off, the dashboard and the LED display warn; any button press or load restarts the timer.
- Switching off uses the order of the 10 s button hold you chose in FW-2: charger relay, inverter, contactor, then the cell monitor's SHUTDOWN. One button press wakes it.
- With the contactor open (pack on but not closed, about 0.4 W) the firmware switches off after 10 minutes (a proposed value ⚠️) whatever you pick here; that case costs almost nothing and isn't part of this question.

### Idle draw while switched on (pack 4S2P EVE LF105: 210 Ah × 12.8 V = 2,688 Wh)
| Part | Draw | Source |
|---|---|---|
| Contactor coil hold (GV141BAX, economizer) | 2.8 W | docs/contactor-mounting.md ✓ |
| Inverter NTS-400P at no load | ≤ 1.5 W in power-saving mode (the setting chosen in the v14 review, DIP SW4); 10 W in normal mode | MEAN WELL spec, docs/converters.md ✓ |
| Board (ESP32-S3 with Wi-Fi, cell monitor) | ≈ 0.4 W | estimate ⚠️ |
| LED display | up to 5 W typical | firmware plan phase 7 ⚠️ |
| **Total** | **9.7 W** default (saving mode, LEDs on); 4.7 W with LEDs off; 18.2 W worst (normal mode, LEDs on) | |

- The older 7.7 W / 13.8 days figure in docs/handoff-converters.md was an earlier estimate with a 6 W coil, 1.3 W for the inverter and no LED display; the GV141BAX coil (2.8 W), the datasheet inverter figure (≤ 1.5 W) and the planned 5 W LED display give this table, which replaces it.

### What a forgotten pack loses, per option
| Option | Idle time before off | Lost at 9.7 W (default) | Lost at 18.2 W (worst) |
|---|---|---|---|
| A | 1 h | 10 Wh (0.4 %) | 18 Wh (0.7 %) |
| B | 4 h | 39 Wh (1.4 %) | 73 Wh (2.7 %) |
| C | 24 h | 233 Wh (8.7 %) | 437 Wh (16 %) |
| D | never | empty in 11.5 days | empty in 6.2 days |

- Once off, the pack draws 5.6 µA (cell monitor 1 µA plus insulation-monitor divider 4.6 µA, v14-design-notes §9a): 0.05 Ah a year, negligible.

### What happens after your answer
- I build the idle timer into the safety core with host tests and an independent review, as the default of the dashboard setting.
- Bench: the bring-up measures the real board and coil draw; the 0.5 A band is set from the shunt's measured offset.

## --extra
- Why small loads can't be detected better: the shunt sees the inverter's own idle current (0.8 A in normal mode, about 0.1 A in saving mode ⚠️) on top of any load, and its offset isn't measured yet (⚠️ bench). In saving mode the inverter only wakes above its own load threshold (MEAN WELL spec), so a very small load may not run at all.
- D's end state: the firmware opens the contactor at 2.90 V per cell for 5 s (U1, not latched; a re-close needs every cell at 3.00 V or more), the pack drops to the contactor-open state and switches off after 10 minutes ⚠️. The cell monitor's own 2.60 V shutdown stays as a backstop.
- Not considered: switching off only the inverter and keeping the contactor closed (saves 1.5–10 W, still loses 3.2 W plus LEDs); it could be a second step later.

## Built ahead (2026-12-17), switched off until FW-4 is answered
- `core/pc_idle.c` (sim/test_idle.c, 14 checks) does the timing. It learns the pack's own draw in the first minute after a close, treats anything within 0.5 A of it as idle, and AC, a button press or an unknown current as use. It warns for the last 5 minutes and asks once for the FW-2 B off sequence.
- Kconfig `BMS_IDLE_OFF_MIN` (closed) and `BMS_IDLE_OPEN_MIN` (open) both default to 0 = never. Chris's answer sets the first (60, 240, 1440 or 0). The second is proposed at 10.
- `/api/live` `auto_off_s` / `auto_off_warn`; the dashboard warns "a load or the charger keeps it on".
- **Correction to the context above:** "any button press restarts the timer" does not fit FW-2 B. With the contactor closed, a short press **opens** it, so the press can't be the keep-alive. A load or the charger keeps the pack on. The press still restarts the timer (open case).
- Still to do after the answer: set the value, then a fresh review.

## Decided (2026-12-18)
- Chris, FW-4: "1 hour" (option A). `BMS_IDLE_OFF_MIN` = 60, `BMS_IDLE_OPEN_MIN` = 10.
- He asked whether a 100 mA load counts as use. With the 0.5 A band it doesn't. The band is now Kconfig `BMS_IDLE_BAND_MA` (500). Bench: log no-load current for 1 h after a close; if it stays within ±50 mA, lower it to 100–200 and post the log on FW-4.

## Review 1 folded (2026-12-18)
- B1/M1: the own-draw baseline is learned only from 1 min of samples with no AC and |I| ≤ 1.5 A (own draw is at most ~1.4 A). A load or charging at the close keeps the pack "in use" until it stops; a current that drops more than the band below the baseline (a small load learned at the close and then removed) restarts the learning.
- M2/M3: while the timer is due, the off request is repeated every 60 s, so an off that an OTA blocked or that was dropped is retried. A stale request is cleared if the pack is used again first.
- Minor: reading the dashboard counts as use with the contactor open only (an open tab doesn't keep a closed pack on).
- Not done: the LED warning in the last 5 min waits for the LED display (plan phase 7). The core-off bench build has no auto-off (it never closes the contactor).
- Known limit: a small load (under ~1 A) already running at the close is learned as own draw and gets cut after 1 h. Narrowing the band at the bench (FW-4) doesn't change that.

## Review 2 folded (2026-12-18)
- B1: never off while a fault is latched or a self-test or precharge job runs (`hold`), and with the contactor open a current beyond the band (a weld) counts as use. Before, a welded contactor could reach BQ SHUTDOWN with a load still drawing.
- M1: single bad shunt frames are skipped; only 5 s with no valid current counts as use.
- M2: the current is judged as 1 s averages (inverter saving-mode bursts average out), and the relearn needs 10 s below the baseline.
- M3: the 60 s re-ask moved into pc_idle (`ask` output) so it is host-tested; main.c only acts on it.
- Minor: the dashboard flag uses atomics. Tests renamed and extended; `sim/mutate_idle.py`: 17 mutants, all killed.
- Left as is: an off can begin while an OTA upload starts (the old image survives a cut upload); an open dashboard tab keeps an open pack (0.4 W) on.

## Review 3 folded (2026-12-18): no blocker
- M1: `hold` now only for a weld (weld_on, E_WELD) or E_X2, and jobs. Any other latched fault lets a forgotten pack sleep instead of running down to the BQ's 2.60 V cutoff.
- Own-draw cap 1.5 A → 2 A (18.2 W at 12.0 V is 1.52 A). A press in the same 10 ms tick as an auto-off cancels it.
- Bench checks added: inverter saving-mode burst period (bursts slower than 1 s could keep the timer restarting); LED display wake during the learning minute (may lift the baseline ~0.2 A); a weld drawing < 0.5 A with the contactor open is below the shunt's reach (same gap as the 10 s button off).
