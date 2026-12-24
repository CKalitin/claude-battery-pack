# Handoff: harness (24 Dec 2026)
I'm `harness`, a main agent of the battery pack. Chris's words: `decisions.md` here.
**Goal:** every cable drawn, quoted, ordered or home-built. Mine: `lanes/pcb/cables/`, `lanes/pcb/reports/home-build-buy-list.md`, the harness part of `~/private-info/battery/pcb/`.
**Current answer:** 1 set, all cables ready-made in one request (rev AI), on hold for main-battery's design changes. Rev AH is not to be ordered.

## Next step: vendor replies on [PCB-30](https://projects.ckalitin.com/i/PCB-30)
The rev AH emails on the card were never sent; Chris was told to leave the question. Texts, threads: `~/private-info/battery/pcb/harness-order-20261224/README.md`.
- **By 29 Dec:** `issue reask` with prices side by side, even if PCBWay is silent. NextPCB was promised a mail by then too: draft it, his OK first.
- **Once PCBWay's price is in:** redo its sponsorship email (Liam) and show it to him word for word.
- [PCB-33](https://projects.ckalitin.com/i/PCB-33) (what each cable is for): mine, in review, nothing to answer.

Mail watches: `WAITING.md`.

**One-night build (24 Dec, main-battery 1705):** all cables may go ready-made in one request, rev AI. Draft: `ai-full-set-draft.txt` beside the emails above. **On hold** (main-battery 1728): design changes coming, no length is final. Lid stud with four PN18-8R-C: lengths in `cables/README.md`, provisional (1805); C16's plug passes the outlet hole one way (0.27 a side); C15's inlet parks over the converter-side wall (not swept). Chris must OK the text, and that he no longer builds C03, C10-C15, C17.

## Prices (USD)
- **NextPCB, 7 cables:** 484.86 for 1 set (≈ 549 delivered ⚠️), 956.52 for 2.
- **PCBWay, 18 Dec:** 155.52 with the old C16, 104.64 without. ⚠️ Maybe a 5-set rate.
- C05 is unpriced.

## Cables: rev AH is the last released set (24 Dec; details in `lanes/pcb/cables/README.md`)
- Reviewed twice, 17 checks pass. Package: `lanes/pcb/cables/quote/harness-quote-AH.zip` (not in git: run `make_sheets.py --budget --quote`, then `maker_rules.py`, from committed sources).
- **Vendors still hold older drawings** (rev X, older C05, C16 rev Y). The changes to tell them are in `ah-pcbway.txt`.
- **Pin and mis-plug check done (24 Dec, ops 1619):** `lanes/pcb/cables/pin-check-AH.md`, no sheet error; worst mistake is C02's rings. C01 joins the shunt by signal, not by number.
- **Rev AI also changes C02's red wire and ring** to 200 °C FEP and a bare TE 34114 (main-battery 1772; `cables/README.md`). Rev AH's red wire is only 105 °C: don't order it.

**C09 on hold** (main-battery 1836): no quote or order as drawn; see `cables/README.md`.
**To do:** charger output block position count for `chk_positions`.

## Limits
- No email without Chris's OK on that text. Never create or pay an order.
- Public repo: people, mail, order numbers and his private limit stay in private-info.
- Lengths only from main-battery's CAD run; name the datum.
- Commit only my files. `pcb` owns the rest of `lanes/pcb/`.

**Running jobs:** none.
