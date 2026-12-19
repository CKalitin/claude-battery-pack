# pcb handoff (19 Dec 2026, 23:40 UTC)

**Goal:** the pack's PCBs (BMS, front LED board, flex sense harness) and its wiring harness drawings, plus vendor orders and quotes. Chris's words: `decisions.md`. Status: `STATUS.md`. History: `HANDOFF-history.md`.

## Where things stand
- **BMS:** paid at PCBWay 16 Dec (W703793AS1P19 / T-1P20), ships about 8 Jan. It can't change without a re-spin (~USD 370, 3–4 weeks).
- **LED board:** NextPCB, waiting on Zep (PCB-22). **Flex:** NextPCB hold ASA14 (PCB-34).
- **Cables:** `cables/make_sheets.py` is the single source, rev Y (MB-47 lid outlet with solder lugs).
  - Run `python make_sheets.py --budget --quote`: 16 checks pass on 17 cables. Lengths use the ring hole-centre datum, about 18 mm more than main-battery's barrel-mouth cuts (agreed).
  - Vendors build C02, C04, C06–C09 and C16; Chris builds the rest (MB-44).
- **PCB-30:** rev X sent to PCBWay (Taylor) and NextPCB (Gretchen) 19 Dec; waiting on their prices.
  - Follow-up drafts for C16 rev Y: `sources/pcb-work/tmp-drafts/taylor6.txt` (attach C16 rev Y and `sources/pcb-work/pcbway-quotes/harness-1218/W703793A-wire-assembly-quotation-revY.xlsx`), `gretchen25.txt` (attach C16 rev Y).
  - Opus review: FAIL then all fixes applied (Excel I10 remark, wording, sheet length note, quote README). Next: post on PCB-30 as a send question.
- **PCB-36 (decided: A):** Wi-Fi antenna. Recommended: A, Abracon PRO-EX-348 28 mm stub on today's RP-SMA bulkhead.
  - D (hidden slot) is blocked: its 93.5 mm built-in cable can't reach the U.FL, which is on the in-production BMS.
  - Drafts and figures: `sources/antenna/` (copy of /home/claude/issues-drafts/ant/).
  - Decided A ("Okay, let's do the stub"), 19 Dec; main-battery told to change P16 and the model.

## Next steps
1. When PCBWay and NextPCB prices arrive, post them on PCB-30 and MB-44, then redo the Liam sponsorship draft.
2. When main-battery sends the 41R8 design-out lengths for C12 and C14 (PN10-56R-D on node B), run make_sheets, then rewrite `reports/home-build-buy-list.md` once.
   - Remove WAGO, JN418, 14 AWG solid, 41R8 and K05.
   - Add Q2-F3X-1/4 and PN10-56R-D.
3. Relay fix on C05, C10 and C11 (rev Y open item).

## Where things are
- Sources copied from ~/pcb-work: `sources/pcb-work/` (quotes, vendor xlsx, reads.md, prices.md, DFM reports). The originals stay in ~/pcb-work.
- Skills: `skills/pcb-design`, `skills/pcb-review`. Reports: `reports/`.
- No running jobs. No crons.
