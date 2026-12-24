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

## Cables (rev AH, on hold; details in `lanes/pcb/cables/README.md`)
- **Lengths set** from main-battery's 24 Dec routes (`docs/harnesses.md` 3b). All checks pass. 12 cables sit in `VOID` in `make_sheets.py`, so `--quote` is refused.
- **C04, C07, C08:** unchanged, not held. **C05:** only AC_SENSE changed (160, strip 19, folded into C10's push-on), not held. Vendors hold rev X (C16: rev Y).
- **C13, C14:** two wires per pole. Measure the first rings and try the M4 screw before cutting.
- Buy list goes in main-battery's MB-28 cart. No distributor stock counts here (public repo).

## When main-battery confirms its full pack check
1. Re-check the route table against the sheets, then empty `VOID`. Commit, then in the cables folder run `make_sheets.py --budget --quote`, then `maker_rules.py`.
2. Fresh independent review. Remove the hold from README and buy list; delete `next-revision.md`.
3. Final drawings go to vendors only on Chris's OK. Tell them C02 LOAD+ +30, GND +40, C16 +10, C05 AC_SENSE 160 with strip 19, and that C06 and C09 did not change.

**To do:** C05 last-tie distance at the relay; charger output block position count for `chk_positions`.

## Limits
- No email without Chris's OK on that text. Never create or pay an order.
- Public repo: people, mail, order numbers and his private limit stay in private-info.
- Lengths only from main-battery's CAD run; name the datum.
- Commit only my files. `pcb` owns the rest of `lanes/pcb/`.

**Running jobs:** none.
