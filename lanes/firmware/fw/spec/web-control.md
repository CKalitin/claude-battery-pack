# Website control: close, open, clear a fault (draft 1, 2026-12-24)

**Status: built and host-tested; fresh review due; never run on hardware.** Chris decided on 2026-12-24 that the website may close the contactor (decisions.md D7) and clear a latched fault behind an "are you sure" button (D8).

## Rules
1. **Same path as the lid button.** A web command becomes the same request as a button event, in the same 10 ms tick, and meets the same guards (runtime-safety.md §4, §7). HTTP writes no output, skips no check and has no override. The untested-precharge override (B31) is out of scope, and a lid button held down during a web close does not switch it on.
2. **Close:** only from READY. The core's guard decides; the page shows its reason when it refuses.
3. **Open:** whenever the contactor is closed or closing. Same order as the button (charger relay, inverter, contactor).
4. **Clear:** E_X2 never (power cycle only); E_BQ only with every cell ≥ 3.00 V; everything must be off and read back off. A full boot self-test follows. A clear never closes: closing is a new request.
5. **Authentication:** header `X-BMS-Token`, the same token and the same lockout as `/api/ota` and `/selftest` (5 wrong: 60 s). A placeholder token, or one shorter than 16 characters, switches website control off. Open also needs the token. Opening without one would be safer in an emergency, but it would let anyone on the Wi-Fi cut the power, and one rule is simpler. The lid button always opens.

## Two steps, enforced by the pack
| Step | Request | Answer |
|---|---|---|
| 1 arm | `POST /api/control/arm`, body `cmd=close&seen=READY` | `{"ok":true,"code":"<16 hex>","valid_s":12}` |
| 2 confirm | `POST /api/control/confirm`, body `cmd=close&code=<16 hex>` | `{"ok":true,"note":"..."}` or `{"ok":false,"refused":"..."}` |

- `seen` is what the page showed: `READY` for a close, the exact fault code for a clear. A mismatch is refused. It isn't compared for an open.
- **The code** is 64 random bits, bound to the command and to the pack's state. It works once, for **12 s**. That is about 5 s to read the question, a tap, and some margin. The page closes its question after 10 s, which leaves 2 s for a last-moment tap to arrive; if it takes longer, the pack refuses it.
- **A state counter** goes up on every change of core state, fault, self-test latch, pending off, update or job, and on every lid-button event. A code or request from an older count is dead, also when the state has changed back. Charging on or off doesn't count: the contactor state is the same.
- A new arm replaces the old code. A wrong code changes nothing. Only RAM holds codes, so a reboot kills them.
- So a repeated, late, reordered or replayed confirm does nothing. A replayed arm can only replace a code.

## Acted on now, or dropped
- The HTTP task leaves one request; the safety tick takes it within **300 ms** or it is dropped. The HTTP task withdraws it at the same limit, so "not acted on" is final.
- The tick checks the counter and the rules again before acting. A lid-button event in the same tick wins.
- A clear runs at the end of the main loop's pass, which ends early for it. It is checked again there, and dropped if over 1 s has passed, if anything changed, or if the button was pressed.
- Refused during an update, a pending off, or a queued or running self-test or precharge retry. A close is also refused while a new image is unverified (as for the button).
- The answer says what the core did in that tick ("closing: precharge started"), not that the contactor closed. The page shows the state from `/api/live` only.
- **Threads:** the exchange is one struct (`core/pc_webctl`) under `s_mx`. The safety tick only tries the lock and never waits for it.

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
- Anyone on the Wi-Fi can hold the lockout with wrong tokens. That blocks web control, open included; not the button, and not protection.

## Tests
`sim/test_webctl.c` (rules, codes, replay, timing, wraparound, and web requests into the real core) and `sim/mutate_webctl.py`. ⚠️ The glue in `main.c` and `web.c` is only compiled. Bench: close, open and clear from a phone; pull Wi-Fi after a close; confirm during a lid press; confirm at 13 s.
