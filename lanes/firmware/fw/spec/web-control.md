# Website control: close, open, clear a fault (draft 3, 2026-12-24)

**Status: built and host-tested; reviews 1 and 2 fixed and re-checked; review 3's fixes re-checked; review 4's fixes re-checked; the one major of that re-check fixed and re-checked, with one minor and three notes (below), also changed; never run on hardware.** Chris decided on 2026-12-24 that the website may close the contactor (decisions.md D7) and clear a latched fault behind an "are you sure" button (D8).

## Rules
1. **Same path as the lid button.** A web command becomes the same request as a button event, in the same 10 ms tick, and meets the same guards (runtime-safety.md §4, §7). HTTP writes no output, skips no check and has no override. The untested-precharge override (B31) is out of scope, and a lid button held down during a web close does not switch it on.
2. **Close:** only from READY, and never while the lid button is pressed (raw or debounced reading). The core's guard decides; the page shows its reason when it refuses.
3. **Open:** whenever the contactor is closed or closing. Opening is the safe direction, so the state counter below does not apply to it and a lid-button event doesn't cancel it; the code, its 12 s, the 300 ms limit and the rules do. Same order as the button (charger relay, inverter, contactor).
4. **Clear:** clears both latches (the core's and the self-test's), so the rules apply to both. E_X2 never (power cycle only); E_BQ only with every cell ≥ 3.00 V; the contactor open, everything off and read back off. The self-test's job is claimed before anything is cleared: if an update holds it, the clear is refused and the fault stays. A full boot self-test follows. A clear never closes: closing is a new request.
4a. **Three more commands (2026-12-25), same two steps and the same rules.** None of them closes or opens anything.
   - `step`, `a=<A>`: the first-use current step (runtime-safety.md §8). Only from READY. One step up, or any lower one. `seen` = the present step, e.g. `40`. 175 A is checked (charge known, 20 %, 0 °C) when armed and again when it is done.
   - `again`: another 8 h of charging (§6). In READY or while closed, no fault, only while charging waits for it. `seen` = `WAIT`.
   - `unlock`, `mv=<mV>&a=<A>`: the bench measurement of the contactor (§5a): takes the lock away, or is stored without a lock from the 5th healthy opening by a fault or restart while charging. Only from READY. `seen` = `LOCKED`. Up to 3 decimals, with a point (the page turns a comma into one). Values out of range are refused and it stays locked. A refused measurement is told on the page, not logged.
   - A change of step, lock or charge wait also makes older codes invalid.
5. **Authentication:** header `X-BMS-Token`, the same token and the same lockout as `/api/ota` and `/selftest` (5 wrong: 60 s). A placeholder token, or one shorter than 16 characters, switches website control off. Open also needs the token. Opening without one would be safer in an emergency, but it would let anyone on the Wi-Fi cut the power, and one rule is simpler. The lid button always opens.
6. **What the lid button does** (`ctl_button`, `ctl_tick` in `core/pc_ctl.c`; ⚠️ the 1 s is a default):
   - **While the pack is closing or closed, a press opens it at once**, on going down (30 ms debounce, 40 ms in the 10 ms loop), whatever its length. Letting go adds nothing. Held for 10 to 30 s it also switches the pack off, on release, as before.
   - **One rule for closing and clearing: a press counts only if, for 1 s before it, the pack was not active, the debounced button was up, and no contact touched during that rest.** Active means precharging, closing, closed or opening. A self-test or a precharge retry counts as activity too: it stops the 10 ms loop, so nobody watches the button. One timer (`busy_t`), restarted by any of these, does all of it. Someone who reaches for the button to open, just as the pack opens by itself, or who keeps tapping it in alarm, or whose long hold loses contact for a moment, must not close it.
   - Contact bounce (up to about 60 ms) at the start of a press stays part of that press: once the 1 s is over, only a debounced press starts it again.
   - **What this means in use:** the first press after the wake press needs 1 s with the button up too (a press that nobody saw start is a press). A press within 1 s after a self-test or a precharge retry is ignored, and so is a second try within 1 s of any press, a refused one included: let go, wait 1 s, press again. A pack that has just started, with the button up, needs no wait.
   - **A short press closes. A long press (3 to 10 s) clears only the fault it started with**, so holding the button in alarm while a trip latches never clears that trip. If another fault has come since, nothing is cleared: press again.
   - A 10 s off hold whose contact is lost for 40 ms or more counts as two shorter holds: an active pack opens but doesn't switch off, and a pack at rest ends open. If the contact is lost within the first 1.5 s, that first part is a short press: a close starts, and the button, still held, opens it again at once (before CLOSED in every case tested). In a fault at rest, if the contact is lost after 3 to 10 s, the first part is a long press: it clears the fault and starts the self-test, but never closes. Hold again to switch off.
   - A press that is already down when the 10 ms loop starts, after a boot or after a self-test (which stops the loop for seconds), never closes or clears. That keeps decision D3 (press to wake, then press again) and D6 (only the button wakes). Side effect: a second press that starts while the pack is still booting may be ignored; press again.
   - No close, from the button or the website, starts in a tick in which a website open is waiting, or in which the busy lock hides whether one is.

## Two steps, enforced by the pack
| Step | Request | Answer |
|---|---|---|
| 1 arm | `POST /api/control/arm`, body `cmd=close&seen=READY` | `{"ok":true,"code":"<16 hex>","valid_s":12}` |
| 2 confirm | `POST /api/control/confirm`, body `cmd=close&code=<16 hex>` | `{"ok":true,"note":"..."}` or `{"ok":false,"refused":"..."}` |

- `seen` is what the page showed: `READY` for a close; for a clear both latches as `core-selftest`, for example `E_OC-E_BOOT` or `E_PRE-none`. A mismatch is refused. It isn't compared for an open.
- **The code** is 64 random bits, bound to the command and to the pack's state. It works once, for **12 s**. That is about 5 s to read the question, a tap, and some margin. The page closes its question after 10 s, which leaves 2 s for a last-moment tap to arrive; if it takes longer, the pack refuses it.
- **A state counter** goes up on every change of core state, fault, self-test latch, pending off, update or job, on the lid button going down or up, and on every lid-button event. A close or clear from an older count is dead, also when the state has changed back. Charging on or off doesn't count: the contactor state is the same.
- A new arm replaces the old code. A wrong code changes nothing. Only RAM holds codes, so a reboot kills them.
- So a repeated, late, reordered or replayed confirm does nothing. A replayed arm can only replace a code.

## Acted on now, or dropped
- The HTTP task leaves one request; the safety tick takes it within **300 ms** or it is dropped. The HTTP task withdraws it at the same limit, so "not acted on" is final.
- The tick checks the counter and the rules again before acting. A lid-button event in the same tick wins over a close or clear.
- A clear runs at the end of the main loop's pass, which ends early for it. It is checked again there, and dropped if over 1 s has passed, if anything changed, or if the button was pressed.
- Refused during an update, a pending off, or a queued or running self-test or precharge retry. A close is also refused while a new image is unverified (as for the button).
- The answer says what the core did in that tick ("closing: precharge started"), not that the contactor closed. The page shows the state from `/api/live` only.
- **Threads:** the exchange is one struct (`core/pc_webctl`) under `s_mx`. The safety tick only tries the lock and never waits for it. It reads the clock before that, so a code or request up to 500 ms "ahead" of it counts as age 0.
- **Close against update:** under that lock the tick marks "close starting" before it drives anything, and an update refuses to start while the mark stands. The mark goes when the core's new state is published. A button close that finds the lock busy is tried again for 300 ms, then dropped; a website request waits in the same way. Any newer button event drops the waiting close, and a second short press within 1 s does nothing itself (rule 6): neither closes. While the button is down again, the waiting close doesn't start.
- **One copy of the logic:** `core/pc_ctl.c` holds the tick order (view, web request, close gate, core), the clear and the HTTP request order. `main.c`, `web.c` and the tests call it.

## With the rest of the firmware
- **Auto-off:** an accepted command counts as use, like a button press. An open page still doesn't keep a closed pack on.
- **Losing Wi-Fi after a close doesn't open the contactor.** The button behaves the same way, and the pack protects itself without the website.
- **Log:** the console prints each close, open and clear with `web` or `button`. ⚠️ Open: they are not in the stored log. That log holds 32 faults, a short press shows its newest entry, and its flash write stalls both cores.
- **Button path changed so that both follow §7:** before, a long press on a fault latched only in the core (for example E_PRE) went back to READY with no self-test, no E_BQ cell check and no check that the outputs were off. Now every clear does all three.
- Builds with the core off (the default) refuse every command.

## Risks that remain
- **A button contact that chatters every 10 to 30 ms never passes the 30 ms debounce,** so it can't open the pack (nor close it). But if a contact only chatters during a hold and then touches solidly for under 1.5 s, that counts as a short press and closes on release (after 1 s of rest). It takes a damaged switch or lead. The website, auto-off and the protection still open it. Bench item below.
- **Time the main loop didn't see counts as rest, and it must not.** A contact that comes and goes while the loop is delayed is missed, so the 1 s of rule 6 can pass although the button was touched, and a tap or a long hold can then close the pack. Only simulated so far, with random delays of 50 to 990 ms between ticks (60 runs of 10 minutes): 10 closes by a hold and 22 too soon after another press; none of either without delays. How long the real loop's gaps are is not measured ⚠️. One long gap is known and handled: the history's flash erase (up to 500 ms, about every 14 h of records) runs only with the button up and at rest, and counts as activity (spec/history.md). The energy record's save, at most every 10 min in READY, runs only then too, and counts as activity when it took over 30 ms (a sector erase in NVS). Bench item and decision below.
- **Nobody may be looking at the terminals** when they go live. The page says so; the pack can't know.
- A clear's self-test briefly charges the output through the precharge resistor, so the terminals can carry voltage without a close.
- **The token travels over plain HTTP.** Someone who has the Wi-Fi password and records the traffic can read it, and can then do everything the website can, firmware upload attempts included (images must still be signed).
- **One HTTP task serves everyone.** A refused request is closed within about 0.4 s, but any client can still hold the task by sending its headers slowly, or a body after the right password. That stops the website, open included; not the button, and not protection. ⚠️ How long is not measured.
- A refusal with a large unread body can reach the browser as a broken connection instead of the reason.
- The page forgets the password after 5 minutes without use or 5 minutes hidden. Until then, whoever holds the phone can use it.
- Anyone on the Wi-Fi can hold the lockout with wrong tokens. That blocks web control, open included; not the button, and not protection.

## Tests
`sim/test_webctl.c` (rules, codes, replay, timing, wraparound, and web requests into the real core), `sim/test_ctl.c` (close gate, tick order, clear, HTTP order), their `mutate_*.py`, and `web/test/dash_test.py` (the page against a pretend pack; `dash_mutate.py` shows that its checks can fail). ⚠️ What is left in `main.c` and `web.c` (locks, hardware reads, sockets) is compiled but not run; `sim/check_glue.py` checks its source text for a dropped or bypassed call, which can't catch every mistake. Bench: close, open and clear from a phone; pull Wi-Fi after a close; confirm during a lid press; confirm at 13 s; look at the lid button's contact on a scope (bounce and chatter while pressed, wiggled and at the end of its cable, chatter in a hold that then turns solid for under 1.5 s included) against the 30 ms debounce.

**Before the first test with a live output, measure the time between two ticks of the main loop** ⚠️: the longest and the usual one, with logging, Wi-Fi, a page open and the once-a-second work. Decide after that: if the usual gap is short, any gap over a limit counts as activity, which would also replace the separate self-test check (`jobs`). Not before the measurement: a limit below the loop's normal gaps would block the button for good.

## Review 1 (2026-12-24, fresh reviewer: no blocker, 1 major, 6 minors; all changed)
| | Found | Changed |
|---|---|---|
| M1 | The glue had no host test: four harmful edits left every test green | Logic moved to `core/pc_ctl.c`, called by the firmware and the tests; the four edits are the first four mutants in `mutate_ctl.py` |
| m1 | A held lid button didn't block a web close | Refused at arm, confirm and action; the press edge also kills codes |
| m2 | An update could start between the clear and its self-test | The job is claimed first, for the button too; the website is answered after that |
| m3 | With two latched faults the question named one | `/api/live` has `faults`; the page shows both; `seen` must name both |
| m4 | A refused request with a declared body held the HTTP task (`httpd_req_delete` reads it all) | The handler returns `ESP_FAIL` after the answer: `httpd_sess_process` then closes the socket without that read. Also for `/api/ota`, `/selftest` and GETs with a body |
| m5 | The page kept the password until reload | Forgotten after 5 min without use or hidden |
| m6 | runtime-safety.md §8b still said "never HTTP alone" | Reworded to D8 |

**Main task stack: 6,144 bytes since 2026-12-25 (was the default 3,584); ⚠️ bench item.** Adding up the frames in the `on` build: at least 4,368 bytes in the OTA rollback, which checks the other image's RSA signature on this task, about 3,020 while Wi-Fi starts, about 1,580 in the control loop. The old stack was too small for a rollback: it would have run over. Most calls through pointers (drivers, flash, Wi-Fi) and interrupts are not in that sum, so it is a lower bound. The web server's task (6,144 bytes) does the same check on an upload: at least 3,824 bytes plus its own frames. Read `uxTaskGetStackHighWaterMark(NULL)` on the first board after a boot, a close, a clear and a ledger save; raise the stack if less than 512 bytes were ever free.

## Review 2 (2026-12-24, fresh reviewer: no blocker, 2 majors, 3 minors; all changed)
| | Found | Changed |
|---|---|---|
| M1 | Six harmful edits to `ctl_tick` and `ctl_clears` left the tests green (the code was right) | `test_ctl.c` runs every button event in every core state, with an off pending, an auto-off and a busy lock; the six are in `mutate_ctl.py` |
| M2 | A website open was refused after harmless changes (precharge became closed, a chattering button lead) | The counter no longer applies to an open; the page keeps an open question through PRECHARGE, CLOSING, CLOSED and CHARGING |
| m1 | A code armed just after the tick read its clock looked 49.7 days old and was erased | Up to 500 ms ahead is age 0; codes are still erased at 12 s, so none returns at the wrap |
| m2 | The 60 s precharge retry claimed the job, and so killed codes, even when there was nothing to retry | `ctl_retry`: need, claim, need again |
| m3 | An update could start on a core state one tick old, just as a button close began | The "close starting" mark above |

## Re-check of review 2 (2026-12-24: all five closed, 1 new major, 1 new minor; both changed)
| | Found | Changed |
|---|---|---|
| N1 | Someone held the lid button to open the pack; a website open came first; the release then counted as a close, and the terminals went live about 1 s later | A press that started with the pack closed never closes it (now rule 6, stricter since review 3). `test_webctl.c` runs the real debounce and core over presses of 60, 250 and 1,400 ms that start before, during and after the open (website, auto-off, low cell, over-current, a trip cleared during the press), with and without a bounce |
| N2 | A short press waited for the busy lock; a second one within 300 ms started the close instead of cancelling it | The second press drops both |

## Review 3 (2026-12-24, fresh reviewer: no blocker, 2 majors, 3 minors; all changed)
| | Found | Changed |
|---|---|---|
| M1 | A press meant to open closed the pack if the pack had opened by itself 10 to 500 ms before the finger landed | A press closes only if it starts at least 1 s after the pack was last active |
| M2 | A closed pack ignored holds of 1.6 to 10 s and over 30 s, and opened only on release for the others | A press opens on going down, whatever its length. So that a hold in alarm can't clear the trip it meets, a long press clears only the fault it started with |
| m1 | Lock busy: a second press 300 ms or more after the first closed instead of cancelling | Neither closes; the close itself still expires after 300 ms (now simply rule 6) |
| m2 | A website open confirmed in the tick in which a button close started was refused, and the pack closed | No close starts while a website open waits. The 1 s rule already keeps the two apart; this is the second line |
| m3 | `check_glue.py` missed seven harmful edits to `main.c` | A pattern and a planted edit for each |

The 1 s rule made the 30 ms bounce rule for a new press redundant, and opening on the way down did the same for opening on release: both are deleted. Tests: eight hold lengths (0.05 to 31 s) in every active state; 2 to 8 taps of 50 to 600 ms and holds with a contact gap of 10 to 500 ms, from every active state; presses before, during and after a self-test; presses that start up to 1.5 s after a website open, an auto-off, a low cell, an over-current and a latched trip, with and without a bounce; long presses that start from 60 ms before a trip to 1.2 s after it.

## Review 4 (2026-12-24, fresh reviewer: review 3's five fixes hold; no blocker, 1 major, 5 minors; all changed)
| | Found | Changed |
|---|---|---|
| M1 | The 1 s ran on while the button was down or being tapped: the fourth of four quick taps, or a hold of 1 s with a 40 ms contact gap, closed the pack again | The 1 s counts only with the button up |
| m1 | A press that landed during a self-test counted as new after it, and could close the pack | A press from before or during a self-test never closes or clears |
| m2 | A contact that chatters every 10 to 30 ms can't open the pack | No code change: listed under the risks and for the bench |
| m3 | Four harmful edits left the tests green: comparing half of the fault, an off hold that clears, a clear that ignores the state counter, an event from the wake press | A test and a mutant for each |
| m4 | `check_glue.py` missed more harmful edits to `main.c` | Patterns and planted edits for them: the core's inputs just before its step, the off's "busy", the lock, the clock, the outputs read back, every use of GV14 |
| m5 | Rule 6 called bounce "far inside the 1 s" and tied "already down" to the boot only | Reworded |

Also removed: the "no fault" check inside `clear()`. Both callers have already checked it.

## Re-check of review 4 (2026-12-24: 1 new major; changed)
| | Found | Changed |
|---|---|---|
| M1 | With the pack open and at rest for 5 s, an off hold of 9.5 s, a 40 ms contact gap and 0.3 s more closed it: the button restarted the 1 s only while the pack's own 1 s was still running | Rule 6 is now one rule with one timer, which a debounced press restarts on a pack at rest too |

The one rule made two things unreachable, both deleted: the separate 1 s in which a second press took a waiting close back, and the check for a waiting close when a new press comes (that press is always within 1 s of the first, so it never counts). Tests: holds of 2, 5, 9.5 and 10.3 s with gaps of 10 to 500 ms and 0.3 or 0.8 s more, and 2 to 8 taps, from READY and FAULT at rest and from every active state; and 200,000 ticks of random contacts, openings and trips, where each short press is judged a second time from the recorded trace alone.

## Second re-check (2026-12-24: no blocker or major, 1 minor, 3 notes)
| | Found | Changed |
|---|---|---|
| m1 | The 1 s wasn't enforced after a self-test, so taps that went on through it, or a hold with two contact slips, could close the pack | A self-test counts as activity in the same timer; the separate self-test condition is gone |
| n1 | Rule 6 said a pack at rest always stays open during an off hold that loses contact | Text corrected; holds of 0.3, 1.0 and 1.1 s with a gap are tested to end open, never reaching CLOSED |
| n2 | A contact that only chatters in a hold and then touches solidly for under 1.5 s closes on release | Listed under the risks and for the bench |
