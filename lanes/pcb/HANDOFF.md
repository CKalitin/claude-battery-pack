# pcb handoff (24 Dec 2026)

**Goal:** the pack's PCBs (BMS, front LED board, flex sense harness) and its wiring harness drawings, plus vendor orders and quotes. Chris's words: `decisions.md`. Status: `STATUS.md`. History: `~/private-info/battery/pcb/from-repo-20261219/lane-private/` (not in git: this repo is public).

## Where things stand
- **BMS:** paid at PCBWay 16 Dec (PW-board19 / PW-asm20), ships about 8 Jan. It can't change without a re-spin (~USD 370, 3–4 weeks).
- **LED board:** NX-asm12, first sample approved on the EQ page 24 Dec. **Flex:** NX-board14, released, in production since 23 Dec. Both est. 28 Dec; follow on PCB-22.
- **Cables:** `cables/make_sheets.py` is the single source, rev AA (run y routes).
  - Run `python make_sheets.py --budget --quote`: 16 checks pass on 17 cables. Lengths use the ring hole-centre datum, about 18 mm more than main-battery's barrel-mouth cuts (agreed).
  - Vendors build C02, C04, C06–C09 and C16; Chris builds the rest (MB-44).
- **PCB-30:** rev X sent to PCBWay ([PCBWay quote contact]) and NextPCB ([NextPCB support contact]) 19 Dec; waiting on their prices.
  - C16 rev Y follow-ups sent to both on his "Send both" (20 Dec 00:11 UTC). Waiting on prices at 1 and 2 sets.
- **PCB-36 closed:** stub antenna PRO-EX-348 is in the model. Wi-Fi check with the lid closed is step 24 of `bms/design/bringup.md`.

## Next steps
0. Harness work belongs to teammate `pcb-harness` (Chris asked for it, 24 Dec UTC): forward it cable mail (W-7, W-8). If it is gone after a restart, respawn it from PCB-30 and this file.
1. When PCBWay and NextPCB prices arrive, post them on PCB-30 and MB-44, then redo [PCBWay sponsor contact] sponsorship draft.
2. Cables rev AA (22 Dec) reviewed and pushed: C10-C14 HOME BUILD, buy list (CAD 212 parts, 180 tools) on MB-44, cleared to order.
   - C10 and C05's 22 AWG AC_SENSE share one DNF10 on relay pin 30: sample crimps, 356 N / 36 N pull, Q5-3X-3/8 strain relief.
3. C05 (vendor) is PROVISIONAL only for a push-on current rating: Panduit gives none for DNF18-250FIB-M; TE 108-2043 download gave 403. Then quote C05 (email needs Chris's OK).
4. NextPCB cables, all 7: USD 484.86 for 1 set, 956.52 for 2 (PCB-30). PCBWay quoted older drawings 18 Dec; revised price pending. C06, C09, C16 and home-build C13/C14 on hold for main-battery's run (MB-52). Flex vs thinner cells: last section of flex/design.md.

## Where things are
- Sources copied from ~/pcb-work: `~/private-info/battery/pcb/from-repo-20261219/` (quotes, vendor xlsx, reads.md, prices.md, DFM reports). The originals stay in ~/pcb-work.
- Skills: `skills/pcb-design`, `skills/pcb-review`. Reports: `reports/`.
- No running jobs. No crons.
- **This repo is PUBLIC.** Order numbers and contacts appear only as references (NX-, PW-, order-); the key is `~/private-info/battery/pcb/order-refs.md`. No quotes, invoices, order pages, emails, drafts, makers' files or contact details in it. Those go in `~/private-info/battery/pcb/`; never delete ~/pcb-work. Chris: old versions stay, no history rewrite (MB-51).
- His spending limit and other private decisions: `~/private-info/battery/pcb/private-decisions.md`.
