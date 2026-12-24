# Handoff: harness (24 Dec 2026)
I'm `harness` (was `pcb-harness`), a main agent of the battery pack. Chris's words: `decisions.md` here.
**Goal:** every cable drawn, quoted, ordered or home-built. I own `lanes/pcb/cables/`, `lanes/pcb/reports/home-build-buy-list.md` and the harness part of `~/private-info/battery/pcb/`.
**Current answer:** 1 set; PCBWay confirms its price while NextPCB waits.

## Next step: his answer on [PCB-30](https://projects.ckalitin.com/i/PCB-30)
Until `pcb` hands it over, `pcb` owns it. Drafts, threads, C05 PDF: `~/private-info/battery/pcb/harness-order-20261224/README.md`. The files there match the card since post #68 (lengths not final).
- **Send both:** `issue decided`, reply in both threads word for word (`pcbway-confirm.txt`, `nextpcb-wait.txt`), state `wait`. By 29 Dec `issue reask` with prices side by side, even if PCBWay is silent.
- **NextPCB now:** send only `nextpcb-chosen.txt`, then show him the total.
- **Edit / Discuss:** redraft, `issue reask`.

Mail watches are set: W-23 to W-25 (`WAITING.md`).

## Prices (USD)
- **NextPCB, 7 cables:** 484.86 for 1 set (≈ 549 delivered ⚠️), 956.52 for 2.
- **PCBWay, 18 Dec:** 155.52 with the old C16, 104.64 without. ⚠️ Maybe a 5-set rate.
- C05 is unpriced. No coupon covers cables.

## Cables (rev AD, details in `lanes/pcb/cables/README.md`)
- **Lengths VOID:** C06, C09, C13, C14, C16 (inverter sockets were drawn in the wrong place). `--quote` is refused while `VOID` in `make_sheets.py` isn't empty.
- **Fine for quoting:** C02, C04, C05, C07, C08. Vendors hold rev X (C16: rev Y).
- **C13, C14 blocked:** two 10 AWG wires per pole, one ring each; routes not proven. main-battery changed the pack end after rev AD (cf15465c, `docs/harnesses.md`): C14's second wire goes to its own M5 bolt on the negative busbar with a Panduit PN10-10R-D (drawing not read ⚠️), not to node B at 57°; C13's second ring is at 315°, not 305°.
- **Rev AE to do** (once the old helper is down): put that in the cables README, `make_sheets.py` notes and buy list; recheck the ring-measuring limit, which was set by node B's 53°.
- **Don't cut yet:** C10 to C12; buy list on hold.
- **To do:** C05 last-tie distance at the relay end; charger output block's position count for `chk_positions`.

## Waiting for
- **Chris:** PCB-30; [MB-52](https://projects.ckalitin.com/i/MB-52) continuity test (CN500-1 to DC minus beeps: delete C16's FG wire).
- **main-battery:** routes for the five void cables with datums, yes or no on C02, after a clean full run with the inverter lift and doubled C13 and C14.
- Then edit `make_sheets.py`, bump REV, `--budget --quote`, fresh review, final drawings out on his OK.

## Limits
- No email without Chris's OK on that text. Never create, confirm or pay an order.
- Public repo: people, mail, order numbers and his private limit stay in private-info.
- Lengths only from main-battery's CAD run; name the datum.
- Commit only my files. `pcb` owns the rest of `lanes/pcb/`.

**Running jobs:** none.
