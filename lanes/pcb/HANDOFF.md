# pcb handoff (20 Dec 2026, stopped for the night)

**Goal:** the pack's PCBs (BMS, front LED board, flex sense harness) and its wiring harness drawings, plus vendor orders and quotes. Chris's words: `decisions.md`. Status: `STATUS.md`. History: `~/private-info/battery/pcb/from-repo-20261219/lane-private/` (not in git: this repo is public).

## Where things stand
- **BMS:** paid at PCBWay 16 Dec (W703793AS1P19 / T-1P20), ships about 8 Jan. It can't change without a re-spin (~USD 370, 3–4 weeks).
- **LED board:** NextPCB, waiting on Zep (PCB-22). **Flex:** NextPCB hold ASA14 (PCB-34).
- **Cables:** `cables/make_sheets.py` is the single source, rev Y (MB-47 lid outlet with solder lugs).
  - Run `python make_sheets.py --budget --quote`: 16 checks pass on 17 cables. Lengths use the ring hole-centre datum, about 18 mm more than main-battery's barrel-mouth cuts (agreed).
  - Vendors build C02, C04, C06–C09 and C16; Chris builds the rest (MB-44).
- **PCB-30:** rev X sent to PCBWay (Taylor) and NextPCB (Gretchen) 19 Dec; waiting on their prices.
  - Follow-up drafts for C16 rev Y: `~/private-info/battery/pcb/from-repo-20261219/tmp-drafts/taylor6.txt` (attach C16 rev Y and `~/private-info/battery/pcb/from-repo-20261219/pcbway-quotes/harness-1218/W703793A-wire-assembly-quotation-revY.xlsx`), `gretchen25.txt` (attach C16 rev Y).
  - Opus review: FAIL then all fixes applied (Excel I10 remark, wording, sheet length note, quote README). Asked on PCB-30 (19 Dec); send word for word only on his OK.
- **PCB-36 (decided: A):** Wi-Fi antenna. Abracon PRO-EX-348 28 mm stub on today's RP-SMA bulkhead.
  - D (hidden slot) is blocked: its 93.5 mm built-in cable can't reach the U.FL, which is on the in-production BMS.
  - "Okay, let's do the stub", 19 Dec; main-battery changes P16 and the model.

## Next steps
0. First on 20 Dec (ops): recover the cut ledger rows 100-162 (`git show 06928071:lanes/pcb/requests.md`). One pass is done: 8 kept, rest judged finished. Recheck that judgement.
0b. Then (ops, private-info policy): move order numbers and sales contacts' names out of the current files into `~/private-info/battery/pcb/`, leaving a pointer. Prices stay; history untouched. Files: HANDOFF, STATUS, decisions.md, both `hw/fab-notes.md`, flex/design.md, flex/fab/README, flex/fan-study/README, bms layout-guidelines, cables/README, publicity-nextpcb.md, reports/harness-route + harness_route.py, blog/pcb-value-adding-time.md. Grep again first.
1. When PCBWay and NextPCB prices arrive, post them on PCB-30 and MB-44, then redo the Liam sponsorship draft.
2. C12 (330) and C14 (200) are on the sheets but on HOLD: when main-battery sends the final routes after its bend pass, update make_sheets (C11 has 0.1 mm margin), then rewrite `reports/home-build-buy-list.md` once.
   - Remove WAGO, JN418, 14 AWG solid, 41R8 and K05.
   - Add Q2-F3X-1/4 and PN10-56R-D.
3. Relay fix on C05, C10 and C11 (rev Y open item).

## Where things are
- Sources copied from ~/pcb-work: `~/private-info/battery/pcb/from-repo-20261219/` (quotes, vendor xlsx, reads.md, prices.md, DFM reports). The originals stay in ~/pcb-work.
- Skills: `skills/pcb-design`, `skills/pcb-review`. Reports: `reports/`.
- No running jobs. No crons.
- **This repo is PUBLIC.** No quotes, invoices, order pages, emails, drafts, makers' files or contact details in it. Those go in `~/private-info/battery/pcb/`; never delete ~/pcb-work. Chris: old versions stay, no history rewrite (MB-51).
- His spending limit and other private decisions: `~/private-info/battery/pcb/private-decisions.md`.
