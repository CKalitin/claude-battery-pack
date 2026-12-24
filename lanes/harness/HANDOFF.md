# Handoff: harness (24 Dec 2026)
I'm `harness`, a main agent of the battery pack. Chris's words: `decisions.md` here.
**Goal:** every cable drawn, quoted, ordered or home-built. Mine: `lanes/pcb/cables/`, `lanes/pcb/reports/home-build-buy-list.md`, the harness part of `~/private-info/battery/pcb/`.
**Current answer:** 1 set; PCBWay confirms its price while NextPCB waits.

## Next step: vendor replies on [PCB-30](https://projects.ckalitin.com/i/PCB-30)
Chris chose "Send both" on 24 Dec; both emails went out then, with the C05 PDF. Texts, threads: `~/private-info/battery/pcb/harness-order-20261224/README.md`.
- **By 29 Dec:** `issue reask` with prices side by side, even if PCBWay is silent. NextPCB was promised a mail by then too: draft it, his OK first.
- **Once PCBWay's price is in:** redo its sponsorship email (Liam) and show it to him word for word.
- [PCB-33](https://projects.ckalitin.com/i/PCB-33) (what each cable is for): mine, in review, nothing to answer.

Mail watches: `WAITING.md`, sponsorship mail included.

## Prices (USD)
- **NextPCB, 7 cables:** 484.86 for 1 set (≈ 549 delivered ⚠️), 956.52 for 2.
- **PCBWay, 18 Dec:** 155.52 with the old C16, 104.64 without. ⚠️ Maybe a 5-set rate.
- C05 is unpriced. No coupon covers cables.

## Cables (rev AG, details in `lanes/pcb/cables/README.md`)
- **Lengths VOID:** C06, C09, C13, C14, C16 (inverter sockets were drawn in the wrong place). `--quote` is refused until `VOID` in `make_sheets.py` is empty.
- **C02 LOAD+ also changes:** the 2151 fuses were swapped, stud 26 mm away. Add C02 to `VOID`.
- **Fine for quoting:** C04, C05, C07, C08. Vendors hold rev X (C16: rev Y).
- **C13, C14 blocked** (routes not proven): two 10 AWG wires per pole, a ring each. C13: two PN10-56R-D on the 2151. C14: one at node B, one PN10-8R-L on its own M4 screw in the negative busbar. Measure the first rings and try the screw before cutting.
- **Don't cut yet:** C10 to C12. Buy list goes in main-battery's MB-28 cart.
- **Next rev:** every waiting change is in `next-revision.md`. Vendor keeps C09's fan.
- **Never write distributor stock counts here** (DigiKey API terms, public repo); prices are fine.
- **To do:** C05 last-tie distance at the relay end; charger output block's position count for `chk_positions`.

## Waiting for
- **PCBWay, NextPCB:** replies.
- C16 keeps its FG wire: CN500-1 beeps to the shell and reads about 6 MΩ to DC. Fix the C16 sheet's "may be deleted" note.
- **main-battery:** routes for the five void cables with datums, yes or no on C02, after a clean full run with the inverter lift and doubled C13 and C14.
- Then edit `make_sheets.py`, bump REV, `--budget --quote`, fresh review, final drawings out on his OK.

## Limits
- No email without Chris's OK on that text. Never create or pay an order.
- Public repo: people, mail, order numbers and his private limit stay in private-info.
- Lengths only from main-battery's CAD run; name the datum.
- Commit only my files. `pcb` owns the rest of `lanes/pcb/`.

**Running jobs:** none.
