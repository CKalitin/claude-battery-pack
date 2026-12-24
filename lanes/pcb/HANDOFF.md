# pcb handoff (24 Dec 2026)

**Goal:** the pack's PCBs (BMS, front LED board, flex sense harness), plus their vendor orders and quotes. Chris's words: `decisions.md`. Status: `STATUS.md`. History: `~/private-info/battery/pcb/from-repo-20261219/lane-private/` (not in git: this repo is public).

## Where things stand
- **BMS:** paid at PCBWay 16 Dec (PW-board19 / PW-asm20), ships about 8 Jan. It can't change without a re-spin (~USD 370, 3–4 weeks).
- **LED board:** NX-asm12, first sample approved on the EQ page 24 Dec. **Flex:** NX-board14, released, in production since 23 Dec. Both est. 28 Dec; follow on PCB-22.
- **Cables:** agent `harness` owns them since 24 Dec: `cables/`, `reports/home-build-buy-list.md`, PCB-30, cable and sponsorship mail. Don't edit those files.
- **Hand-solder parts:** `sourcing/hand-fit-digikey.md`, for main-battery's DigiKey order (MB-28). DMN61D8L-7 is nearly sold out; SZNUD3124LT1G goes in Q1101/Q1102 only (reviewed 24 Dec, `bms/design/parts/inverter-remote.md`); never in Q1001/Q1002.
- **Flex is bare:** Chris also solders its 5 NTCs (NCU18XH103F6SRB). Missed in the first MB-28 cart; sent to main-battery 24 Dec (last section of the same file).
- **LED board J1 and F1** aren't assembled by NextPCB: Chris solders them (PCB-37).
- **PCB-36 closed:** stub antenna PRO-EX-348. It is on the lid at (56, −47) (MB-53, spec/interface.md section 3; same antenna and cable). Wi-Fi check with the lid closed is step 24 of `bms/design/bringup.md`.

## Next steps
- **Bring-up order, open:** `pcb-bringup-review` is re-checking ddef4c1a. Don't edit `bringup.md` or `bench-checks.md` until it reports; then make one batch and send main-battery "clean" with every step whose text changed after ddef4c1a (step numbers stay). The batch is in `bms/design/bringup-pending.md`.
- **BQ host watchdog** proposed to `firmware` 24 Dec (`bms/design/parts/gv14-driver.md` section 7a). When firmware confirms the 2 s delay: add the rows to `parts/bq76952.md` section 7.3, get a fresh review (OTP is permanent), firmware regenerates `otp_table.h`.
0. LED and flex shipping, est. 28 Dec: post on PCB-22.
1. Flex against thinner cells: done. Taps are halfway in the CAD and in the five busbar DXFs (c0e66986, read off the files 24 Dec: 0.52 mm and 0.35 mm from the flex holes, as planned). C00 and C02 go at the two ends of the stack.

## Where things are
- Sources copied from ~/pcb-work: `~/private-info/battery/pcb/from-repo-20261219/` (quotes, vendor xlsx, reads.md, prices.md, DFM reports). The originals stay in ~/pcb-work.
- Skills: `skills/pcb-design`, `skills/pcb-review`. Reports: `reports/`.
- No running jobs. No crons.
- **This repo is PUBLIC.** Order numbers and contacts appear only as references (NX-, PW-, order-); the key is `~/private-info/battery/pcb/order-refs.md`. No quotes, invoices, order pages, emails, drafts, makers' files or contact details in it. Those go in `~/private-info/battery/pcb/`; never delete ~/pcb-work. Chris: old versions stay, no history rewrite (MB-51).
- His spending limit and other private decisions: `~/private-info/battery/pcb/private-decisions.md`.
