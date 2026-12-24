# pcb handoff (24 Dec 2026)

**Goal:** the pack's PCBs (BMS, front LED board, flex sense harness) and its wiring harness drawings, plus vendor orders and quotes. Chris's words: `decisions.md`. Status: `STATUS.md`. History: `~/private-info/battery/pcb/from-repo-20261219/lane-private/` (not in git: this repo is public).

## Where things stand
- **BMS:** paid at PCBWay 16 Dec (PW-board19 / PW-asm20), ships about 8 Jan. It can't change without a re-spin (~USD 370, 3–4 weeks).
- **LED board:** NX-asm12, first sample approved on the EQ page 24 Dec. **Flex:** NX-board14, released, in production since 23 Dec. Both est. 28 Dec; follow on PCB-22.
- **Cables:** agent `harness` owns them (`cables/`, rev AB). C05 released for quotation; C13/C14 blocked, buy list on hold, C06/C09/C16 may change (MB-52).
  - Run `python make_sheets.py --budget --quote`: 16 checks pass on 17 cables. Lengths use the ring hole-centre datum, about 18 mm more than main-battery's barrel-mouth cuts (agreed).
  - Vendors build C02, C04, C06–C09 and C16; Chris builds the rest (MB-44).
- **PCB-30:** asks Chris whether to send one email each to PCBWay and NextPCB. Nothing sent.
  - C16 rev Y follow-ups sent to both on his "Send both" (20 Dec 00:11 UTC). Waiting on prices at 1 and 2 sets.
- **PCB-36 closed:** stub antenna PRO-EX-348 is in the model. Wi-Fi check with the lid closed is step 24 of `bms/design/bringup.md`.

## Next steps
0. Agent `harness` (was my helper pcb-harness; decisions.md 104, `lanes/harness/`) is set up and waits for Chris to trust its folder (PCB-38). Until ops says it is up, forward cable mail and any PCB-30 answer to the helper. Then: `issue owner PCB-30 harness`, narrow W-7 and W-8 to the boards, shut the helper down, close PCB-38.
1. After the cable vendor is settled, redo the [PCBWay sponsor contact] sponsorship draft.
2. Flex against thinner cells: last section of flex/design.md. Recheck when main-battery sends the measured stack.

## Where things are
- Sources copied from ~/pcb-work: `~/private-info/battery/pcb/from-repo-20261219/` (quotes, vendor xlsx, reads.md, prices.md, DFM reports). The originals stay in ~/pcb-work.
- Skills: `skills/pcb-design`, `skills/pcb-review`. Reports: `reports/`.
- No running jobs. No crons.
- **This repo is PUBLIC.** Order numbers and contacts appear only as references (NX-, PW-, order-); the key is `~/private-info/battery/pcb/order-refs.md`. No quotes, invoices, order pages, emails, drafts, makers' files or contact details in it. Those go in `~/private-info/battery/pcb/`; never delete ~/pcb-work. Chris: old versions stay, no history rewrite (MB-51).
- His spending limit and other private decisions: `~/private-info/battery/pcb/private-decisions.md`.
