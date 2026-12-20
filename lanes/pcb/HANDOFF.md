# pcb handoff (20 Dec 2026)

**Goal:** the pack's PCBs (BMS, front LED board, flex sense harness) and its wiring harness drawings, plus vendor orders and quotes. Chris's words: `decisions.md`. Status: `STATUS.md`. History: `~/private-info/battery/pcb/from-repo-20261219/lane-private/` (not in git: this repo is public).

## Where things stand
- **BMS:** paid at PCBWay 16 Dec (PW-board19 / PW-asm20), ships about 8 Jan. It can't change without a re-spin (~USD 370, 3–4 weeks).
- **LED board:** NextPCB, waiting on [NextPCB sponsor contact] (PCB-22). **Flex:** NX-board14 on hold; approved answers posted on the EQ page 20 Dec 05:30 UTC (PCB-34), waiting for release.
- **Cables:** `cables/make_sheets.py` is the single source, rev Z (final 10 AWG routes; relay stays where it is).
  - Run `python make_sheets.py --budget --quote`: 16 checks pass on 17 cables. Lengths use the ring hole-centre datum, about 18 mm more than main-battery's barrel-mouth cuts (agreed).
  - Vendors build C02, C04, C06–C09 and C16; Chris builds the rest (MB-44).
- **PCB-30:** rev X sent to PCBWay ([PCBWay quote contact]) and NextPCB ([NextPCB support contact]) 19 Dec; waiting on their prices.
  - C16 rev Y follow-ups sent to both on his "Send both" (20 Dec 00:11 UTC). Waiting on prices at 1 and 2 sets.
- **PCB-36 closed:** stub antenna PRO-EX-348 is in the model. Wi-Fi check with the lid closed is step 24 of `bms/design/bringup.md`.

## Next steps
1. When PCBWay and NextPCB prices arrive, post them on PCB-30 and MB-44, then redo [PCBWay sponsor contact] sponsorship draft.
2. Rev Z is reviewed and fixed; the buy list (CAD 217 parts, 180 tools) is on MB-44. C12-C14 are HOME BUILD.
3. C05, C10, C11 stay PROVISIONAL. The Molex piggyback does NOT fit (overlaps pin 85's push-on by 0.40 to 0.65 mm, main-battery message 259) and is deleted. Pin 30 gets a plain DNF10-250FIB-D (clears by 0.70).
   - My proposal (sent 20 Dec): crimp C10 and a 22 AWG AC_SENSE wire together in that DNF10. Not maker-approved: pull-test each wire on samples. Tapping at charger V+ instead risks the 178 mm unfused limit.
   - When main-battery sends routes: update the sheets, take line 6 off the buy list, 8 pcs of line 7, repost on MB-44. Chris has been told to hold the order. The PDF's website link wasn't up yet on 20 Dec: retry `project link`.

## Where things are
- Sources copied from ~/pcb-work: `~/private-info/battery/pcb/from-repo-20261219/` (quotes, vendor xlsx, reads.md, prices.md, DFM reports). The originals stay in ~/pcb-work.
- Skills: `skills/pcb-design`, `skills/pcb-review`. Reports: `reports/`.
- No running jobs. No crons.
- **This repo is PUBLIC.** Order numbers and contacts appear only as references (NX-, PW-, order-); the key is `~/private-info/battery/pcb/order-refs.md`. No quotes, invoices, order pages, emails, drafts, makers' files or contact details in it. Those go in `~/private-info/battery/pcb/`; never delete ~/pcb-work. Chris: old versions stay, no history rewrite (MB-51).
- His spending limit and other private decisions: `~/private-info/battery/pcb/private-decisions.md`.
