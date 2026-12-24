# Website control: close, open, clear a fault (draft 2, 2026-12-24)

**Status: built and host-tested; review 1 fixed (below), fixes not yet re-reviewed ⚠️; never run on hardware.** Chris decided on 2026-12-24 that the website may close the contactor (decisions.md D7) and clear a latched fault behind an "are you sure" button (D8).

## Rules
1. **Same path as the lid button.** A web command becomes the same request as a button event, in the same 10 ms tick, and meets the same guards (runtime-safety.md §4, §7). HTTP writes no output, skips no check and has no override. The untested-precharge override (B31) is out of scope, and a lid button held down during a web close does not switch it on.
2. **Close:** only from READY, and never while the lid button is pressed (raw or debounced reading). The core's guard decides; the page shows its reason when it refuses.
3. **Open:** whenever the contactor is closed or closing. Same order as the button (charger relay, inverter, contactor).
4. **Clear:** clears both latches (the core's and the self-test's), so the rules apply to both. E_X2 never (power cycle only); E_BQ only with every cell ≥ 3.00 V; the contactor open, everything off and read back off. The self-test's job is claimed before anything is cleared: if an update holds it, the clear is refused and the fault stays. A full boot self-test follows. A clear never closes: closing is a new request.
5. **Authentication:** header `X-BMS-Token`, the same token and the same lockout as `/api/ota` and `/selftest` (5 wrong: 60 s). A placeholder token, or one shorter than 16 characters, switches website control off. Open also needs the token. Opening without one would be safer in an emergency, but it would let anyone on the Wi-Fi cut the power, and one rule is simpler. The lid button always opens.

## Two steps, enforced by the pack
| Step | Request | Answer |
|---|---|---|
| 1 arm | `POST /api/control/arm`, body `cmd=close&seen=READY` | `{"ok":true,"code":"<16 hex>","valid_s":12}` |
| 2 confirm | `POST /api/control/confirm`, body `cmd=close&code=<16 hex>` | `{"ok":true,"note":"..."}` or `{"ok":false,"refused":"..."}` |

- `seen` is what the page showed: `READY` for a close; for a clear both latches as `core-selftest`, for example `E_OC-E_BOOT` or `E_PRE-none`. A mismatch is refused. It isn't compared for an open.
- **The code** is 64 random bits, bound to the command and to the pack's state. It works once, for **12 s**. That is about 5 s to read the question, a tap, and some margin. The page closes its question after 10 s, which leaves 2 s for a last-moment tap to arrive; if it takes longer, the pack refuses it.
- **A state counter** goes up on every change of core state, fault, self-test latch, pending off, update or job, on the lid button going down or up, and on every lid-button event. A code or request from an older count is dead, also when the state has changed back. Charging on or off doesn't count: the contactor state is the same.
- A new arm replaces the old code. A wrong code changes nothing. Only RAM holds codes, so a reboot kills them.
- So a repeated, late, reordered or replayed confirm does nothing. A replayed arm can only replace a code.

## Acted on now, or dropped
- The HTTP task leaves one request; the safety tick takes it within **300 ms** or it is dropped. The HTTP task withdraws it at the same limit, so "not acted on" is final.
- The tick checks the counter and the rules again before acting. A lid-button event in the same tick wins.
- A clear runs at the end of the main loop's pass, which ends early for it. It is checked again there, and dropped if over 1 s has passed, if anything changed, or if the button was pressed.
- Refused during an update, a pending off, or a queued or running self-test or precharge retry. A close is also refused while a new image is unverified (as for the button).
- The answer says what the core did in that tick ("closing: precharge started"), not that the contactor closed. The page shows the state from `/api/live` only.
- **Threads:** the exchange is one struct (`core/pc_webctl`) under `s_mx`. The safety tick only tries the lock and never waits for it.
- **One copy of the logic:** `core/pc_ctl.c` holds the tick order (view, web request, close gate, core), the clear and the HTTP request order. `main.c`, `web.c` and the tests call it.

## With the rest of the firmware
- **Auto-off:** an accepted command counts as use, like a button press. An open page still doesn't keep a closed pack on.
- **Losing Wi-Fi after a close doesn't open the contactor.** The button behaves the same way, and the pack protects itself without the website.
- **Log:** the console prints each close, open and clear with `web` or `button`. ⚠️ Open: they are not in the stored log. That log holds 32 faults, a short press shows its newest entry, and its flash write stalls both cores.
- **Button path changed so that both follow §7:** before, a long press on a fault latched only in the core (for example E_PRE) went back to READY with no self-test, no E_BQ cell check and no check that the outputs were off. Now every clear does all three.
- Builds with the core off (the default) refuse all three commands.

## Risks that remain
- **Nobody may be looking at the terminals** when they go live. The page says so; the pack can't know.
- A clear's self-test briefly charges the output through the precharge resistor, so the terminals can carry voltage without a close.
- **The token travels over plain HTTP.** Someone who has the Wi-Fi password and records the traffic can read it, and can then do everything the website can, firmware upload attempts included (images must still be signed).
- **One HTTP task serves everyone.** A refused request is closed within about 0.4 s, but any client can still hold the task by sending its headers slowly, or a body after the right password. That stops the website, open included; not the button, and not protection. ⚠️ How long is not measured.
- A refusal with a large unread body can reach the browser as a broken connection instead of the reason.
- The page forgets the password after 5 minutes without use or 5 minutes hidden. Until then, whoever holds the phone can use it.
- Anyone on the Wi-Fi can hold the lockout with wrong tokens. That blocks web control, open included; not the button, and not protection.

## Tests
`sim/test_webctl.c` (rules, codes, replay, timing, wraparound, and web requests into the real core), `sim/test_ctl.c` (close gate, tick order, clear, HTTP order), their `mutate_*.py`, and `web/test/web_test.py` (the page against a fake pack). ⚠️ What is left in `main.c` and `web.c` (locks, hardware reads, sockets) is compiled but not run; `sim/check_glue.py` checks its source text for a dropped or bypassed call, which can't catch every mistake. Bench: close, open and clear from a phone; pull Wi-Fi after a close; confirm during a lid press; confirm at 13 s.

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

**Main task stack (3,584 bytes): ⚠️ bench item.** Adding up the frames in the `on` build gives about 2,540 bytes at worst, while Wi-Fi starts, and about 1,580 in the control loop. Most calls through pointers (drivers, flash, Wi-Fi) are not in that sum, so it is a lower bound. Read `uxTaskGetStackHighWaterMark(NULL)` on the first board after a boot, a close, a clear and a ledger save; raise the stack if less than 512 bytes were ever free.
