# pcb handoff (24 Dec 2026)

**Goal:** the pack's PCBs (BMS, front LED board, flex sense harness), plus their vendor orders and quotes. Chris's words: `decisions.md`. Status: `STATUS.md`. History: `~/private-info/battery/pcb/from-repo-20261219/lane-private/` (not in git: this repo is public).

## Where things stand
- **BMS:** paid at PCBWay 16 Dec (PW-board19 / PW-asm20), ships about 8 Jan. It can't change without a re-spin (~USD 370, 3–4 weeks).
- **LED board:** NX-asm12, first sample approved on the EQ page 24 Dec. **Flex:** NX-board14, released, in production since 23 Dec. Both est. 28 Dec; follow on PCB-22.
- **Cables:** agent `harness` owns them since 24 Dec: `cables/`, `reports/home-build-buy-list.md`, PCB-30, cable and sponsorship mail. Don't edit those files.
- **Hand-solder parts:** `sourcing/hand-fit-digikey.md`, for main-battery's DigiKey order (MB-28). DMN61D8L-7 is nearly sold out; SZNUD3124LT1G is proposed for Q1101/Q1102 only, under review 24 Dec.
- **LED board J1 and F1** aren't assembled by NextPCB: Chris solders them (PCB-37).
- **PCB-36 closed:** stub antenna PRO-EX-348 is in the model. Wi-Fi check with the lid closed is step 24 of `bms/design/bringup.md`.

## Next steps
0. Finish the SZNUD3124LT1G review: result to main-battery, then into the two parts files and `sourcing/hand-fit-digikey.md`.
1. After the cable vendor is settled, redo the [PCBWay sponsor contact] sponsorship draft.
2. Flex against thinner cells: last section of flex/design.md. Recheck when main-battery sends the measured stack.

## Where things are
- Sources copied from ~/pcb-work: `~/private-info/battery/pcb/from-repo-20261219/` (quotes, vendor xlsx, reads.md, prices.md, DFM reports). The originals stay in ~/pcb-work.
- Skills: `skills/pcb-design`, `skills/pcb-review`. Reports: `reports/`.
- No running jobs. No crons.
- **This repo is PUBLIC.** Order numbers and contacts appear only as references (NX-, PW-, order-); the key is `~/private-info/battery/pcb/order-refs.md`. No quotes, invoices, order pages, emails, drafts, makers' files or contact details in it. Those go in `~/private-info/battery/pcb/`; never delete ~/pcb-work. Chris: old versions stay, no history rewrite (MB-51).
- His spending limit and other private decisions: `~/private-info/battery/pcb/private-decisions.md`.
