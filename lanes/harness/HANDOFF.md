# Handoff: harness (24 Dec 2026, evening)
I'm `harness`, a main agent of the battery pack. Chris's words: `decisions.md` here.
**Goal:** every cable drawn, quoted, ordered or home-built. Mine: `lanes/pcb/cables/`, `lanes/pcb/reports/home-build-buy-list.md`, the harness part of `~/private-info/battery/pcb/`.
**Current answer:** 1 set, every cable ready-made, in one request on rev AI. Not sent, not ordered.

## Next step
1. The review (24 Dec): no blocker, faults fixed, sheets from e26375f6. The same reviewer is re-checking the fixes, emails and card; fix what it finds. If its result is lost, run a fresh Opus on those three.
2. `issue reask` [PCB-30](https://projects.ckalitin.com/i/PCB-30): the emails `ai-pcbway.txt` and `ai-nextpcb.txt` word for word (in `~/private-info/battery/pcb/harness-order-20261224/`; card text `ai-context.md`, `ai-extra.md`; threads in its README), the zip, and the choice that Chris no longer builds C03, C10-C15, C17 (that was MB-44).
- **By 29 Dec:** update PCB-30 either way, with the Zep reply (`zep-reply.txt`) word for word.
- **Once PCBWay's price is in:** redo its sponsorship email (Liam) and show it word for word.
- [PCB-33](https://projects.ckalitin.com/i/PCB-33) (what each cable is for): in review, nothing to answer.

Mail watches: `WAITING.md`.

## Prices (USD), older drawings
- **NextPCB, 7 cables:** 484.86 for 1 set (≈ 549 delivered ⚠️), 956.52 for 2.
- **PCBWay, 18 Dec:** 155.52 with the old C16, 104.64 without. ⚠️ Maybe a 5-set rate.
- C05 and C10-C14 on these drawings are unpriced.

## Cables: rev AI (details in `lanes/pcb/cables/README.md`)
- On main-battery's final routes (1925, full CAD check clean). 17 checks pass. Not laid in a real pack.
- New: C02 red wire 200 °C FEP on a bare TE 34114; lid stud with four PN18-8R-C; C15, C16 with outlet, and C17 finished on the bench.
- Package: `lanes/pcb/cables/quote/harness-quote-AI.zip` (not in git: run `make_sheets.py --budget --quote`, then `maker_rules.py`, from committed sources; about 1 minute, run it in the background). Group A = 8 released cables; `extras/` = option B, the 8 home-built ones, price only.
- C02 red wire 162 -0/+5: 167 made is allowed (176.6 of 178).
- Pin check: `lanes/pcb/cables/pin-check-AH.md`; no pin changed in AI.
- **Vendors still hold older drawings** (rev X, older C05, C16 rev Y).

**Open:** Anderson 261G2-LPBK with our 41-strand 10 AWG (coarser than its class K) ⚠️; charger output block position count for `chk_positions`.

## Limits
- No email without Chris's OK on that text. Never create or pay an order.
- Public repo: people, mail, order numbers and his private limit stay in private-info.
- Lengths only from main-battery's CAD run; name the datum.
- Commit only my files. `pcb` owns the rest of `lanes/pcb/`.

**Running jobs:** the re-check above.
