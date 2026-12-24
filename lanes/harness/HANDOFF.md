# Handoff: harness (24 Dec 2026)
I'm `harness` (was `pcb-harness`), a main agent of the battery pack. Chris's words: `decisions.md` here.
**Goal:** every cable drawn, quoted, ordered or home-built. Mine: `lanes/pcb/cables/`, `lanes/pcb/reports/home-build-buy-list.md`, the harness part of `~/private-info/battery/pcb/`.
**Current answer:** 1 set; PCBWay confirms its price while NextPCB waits.

## Next step: his answer on [PCB-30](https://projects.ckalitin.com/i/PCB-30)
It's mine since post #69; no answer yet. Drafts, threads, C05 PDF: `~/private-info/battery/pcb/harness-order-20261224/README.md`. The files there match the card since post #68 (lengths not final).
- **Send both:** `issue decided`, reply in both threads word for word (`pcbway-confirm.txt`, `nextpcb-wait.txt`), state `wait`. By 29 Dec `issue reask` with prices side by side, even if PCBWay is silent.
- **NextPCB now:** send only `nextpcb-chosen.txt`, then show him the total.
- **Edit / Discuss:** redraft, `issue reask`.
- **Once he picks the vendor:** redo the PCBWay sponsorship email (Liam) and show it to him word for word; nothing goes out without his OK.
- [PCB-33](https://projects.ckalitin.com/i/PCB-33) (what each cable is for) is mine too; in review, nothing to answer.

Mail watches: W-23 to W-27, sponsorship mail (Zep, Liam) included (`WAITING.md`). A cable mail with "order" in its subject also reaches `pcb`; I answer it.

## Prices (USD)
- **NextPCB, 7 cables:** 484.86 for 1 set (≈ 549 delivered ⚠️), 956.52 for 2.
- **PCBWay, 18 Dec:** 155.52 with the old C16, 104.64 without. ⚠️ Maybe a 5-set rate.
- C05 is unpriced. No coupon covers cables.

## Cables (rev AF, details in `lanes/pcb/cables/README.md`)
- **Lengths VOID:** C06, C09, C13, C14, C16 (inverter sockets were drawn in the wrong place). `--quote` is refused while `VOID` in `make_sheets.py` isn't empty.
- **Fine for quoting:** C02, C04, C05, C07, C08. Vendors hold rev X (C16: rev Y).
- **C13, C14 blocked** (routes not proven): two 10 AWG wires per pole, a ring each. C13: two PN10-56R-D on the 2151. C14: one at node B, one M5 ring on its own busbar bolt. I propose PMV6-5R-L; main-battery to confirm. Measure the first rings before cutting.
- **Don't cut yet:** C10 to C12; buy list on hold (quantities cover two wires per pole; wire feet are estimates).
- **Never write distributor stock counts here** (DigiKey API terms, public repo); prices are fine.
- **To do:** C05 last-tie distance at the relay end; charger output block's position count for `chk_positions`.

## Waiting for
- **Chris:** PCB-30; [MB-52](https://projects.ckalitin.com/i/MB-52) continuity test (CN500-1 to DC minus beeps: delete C16's FG wire).
- **main-battery:** yes or no on PMV6-5R-L (PN10-10R-D's hole can be 4.8 mm, too small for M5); M5 bolt, washer and nut on its hardware BOM; routes for the five void cables with datums, yes or no on C02, after a clean full run with the inverter lift and doubled C13 and C14.
- Then edit `make_sheets.py`, bump REV, `--budget --quote`, fresh review, final drawings out on his OK.

## Limits
- No email without Chris's OK on that text. Never create or pay an order.
- Public repo: people, mail, order numbers and his private limit stay in private-info.
- Lengths only from main-battery's CAD run; name the datum.
- Commit only my files. `pcb` owns the rest of `lanes/pcb/`.

**Running jobs:** none.
