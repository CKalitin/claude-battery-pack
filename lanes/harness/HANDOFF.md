# Handoff: harness (29 Dec 2026)
I'm `harness`, a main agent of the battery pack. Chris's words: `decisions.md` here.
**Goal:** every cable drawn, quoted, ordered or home-built. Mine: `lanes/pcb/cables/`, `lanes/pcb/reports/home-build-buy-list.md`, the harness part of `~/private-info/battery/pcb/`.
**Current answer:** 1 set, every cable ready-made, in one request on rev AI. Sent to both 29 Dec, not ordered.

## Next step
1. [PCB-30](https://projects.ckalitin.com/i/PCB-30): Chris is checking every drawing (his words, 29 Dec) in `lanes/pcb/cables/check/harness-drawing-check.pdf` (rebuild: `check/build.py`). Changes: new rev, show only the changed sheets; PCBWay needs them too. On "All right, send": reply to NextPCB message `1a2c11811ba37f94` with `ai-nextpcb-3.txt` (`~/private-info/battery/pcb/harness-order-20261224/`). When prices come, post both there; send main-battery delivery time and which cables come finished, and tell it when Chris accepts a price (MB-28).
2. Rev AI is reviewed (two passes, 24 Dec), all faults fixed, sheets from 38893a2f.
- [HAR-1](https://projects.ckalitin.com/i/HAR-1) closed: Zep's email sent 29 Dec. The Gmail `reply` tool turns links into google.com/url addresses: send mails with links from Gmail in Chrome.
- All pack orders are on hold for the build time (MB-52; ops asks Chris): cables may change, so the emails say "latest drawings".
- **Once PCBWay's price is in:** redo its sponsorship email and show it word for word.
- [PCB-33](https://projects.ckalitin.com/i/PCB-33) (what each cable is for): in review, nothing to answer.

Mail watches: `WAITING.md`.

## Prices (USD), older drawings
- **NextPCB, 7 cables (29 Dec):** 451.87 for 1 set (≈ 514 delivered ⚠️), 948.78 for 5.
- **PCBWay, 18 Dec:** 155.52 with the old C16, 104.64 without. ⚠️ Maybe a 5-set rate.
- C05 and C10-C14 on these drawings are unpriced.

## Cables: rev AI (details in `lanes/pcb/cables/README.md`)
- On main-battery's final routes (1925, full CAD check clean). 17 checks pass. Not laid in a real pack.
- New: C02 red wire 200 °C FEP on a bare TE 34114; lid stud with four PN18-8R-C; C15, C16 with outlet, and C17 finished on the bench.
- Package: `lanes/pcb/cables/quote/harness-quote-AI.zip` (not in git: run `make_sheets.py --budget --quote`, then `maker_rules.py`, from committed sources; about 1 minute, run it in the background). Group A = 8 released cables; `extras/` = option B, the 8 home-built ones, price only.
- C02 red wire 162 -0/+5: 167 made is allowed (176.6 of 178).
- Pin check: `lanes/pcb/cables/pin-check-AH.md`; no pin changed in AI.

**Open:** Anderson 261G2-LPBK with our 41-strand 10 AWG (coarser than its class K) ⚠️; charger output block position count for `chk_positions`.

## Limits
- No email without Chris's OK on that text. Never create or pay an order.
- Public repo: people, mail, order numbers and his private limit stay in private-info.
- Lengths only from main-battery's CAD run; name the datum.
- Commit only my files. `pcb` owns the rest of `lanes/pcb/`.

**Running jobs:** none.
