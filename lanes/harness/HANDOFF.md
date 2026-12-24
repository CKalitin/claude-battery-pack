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

**One-night build (24 Dec, main-battery 1705):** all cables may go ready-made in one request, rev AI. Draft: `ai-full-set-draft.txt` beside the emails above. **On hold** (main-battery 1728): design changes coming, no length is final. Likely: lid stud moves, four PN18-8R-C on it, one wire each; C16's plug passes the outlet hole one way (0.27 a side); C15's inlet parks over the converter-side wall (not swept). Chris must OK the text, and that he no longer builds C03, C10-C15, C17.

## Prices (USD)
- **NextPCB, 7 cables:** 484.86 for 1 set (≈ 549 delivered ⚠️), 956.52 for 2.
- **PCBWay, 18 Dec:** 155.52 with the old C16, 104.64 without. ⚠️ Maybe a 5-set rate.
- C05 is unpriced. No coupon covers cables.

## Cables: rev AH is released (24 Dec; details in `lanes/pcb/cables/README.md`)
- main-battery's full pack check is clean, two independent reviews are done and their fixes are in. 17 checks pass. Package: `lanes/pcb/cables/quote/harness-quote-AH.zip` (not in git: run `make_sheets.py --budget --quote`, then `maker_rules.py`, from committed sources).
- **Vendors still hold older drawings** (rev X, older C05, C16 rev Y). Rev AH goes out only on Chris's OK. Changed for them: C02 LOAD+ 150, GND 380, one tie only; C05 AC_SENSE 160, strip 19 to 20, one tie only; C16 L and N 280, FG 300.
- **Pin and mis-plug check done (24 Dec, ops 1619):** `lanes/pcb/cables/pin-check-AH.md`, no sheet error; worst mistake is C02's rings. C01 joins the shunt by signal, not by number.
- **Rev AI also changes C02's red wire and ring** to 200 °C FEP and a bare TE 34114 (main-battery 1772; `cables/README.md`). Rev AH's red wire is only 105 °C: don't order it.
- **Home build:** cut only to rev AH. C10's two sample crimps must pass their pull tests first. C17 is built in three stages (before step 0, bench, step 17).

**To do:** charger output block position count for `chk_positions`.

## Limits
- No email without Chris's OK on that text. Never create or pay an order.
- Public repo: people, mail, order numbers and his private limit stay in private-info.
- Lengths only from main-battery's CAD run; name the datum.
- Commit only my files. `pcb` owns the rest of `lanes/pcb/`.

**Running jobs:** none.
