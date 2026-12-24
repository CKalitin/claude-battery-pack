# pcb handoff (24 Dec 2026)

**Goal:** the pack's PCBs (BMS, front LED board, flex sense harness), plus their vendor orders and quotes. Chris's words: `decisions.md`. Status: `STATUS.md`. History: `~/private-info/battery/pcb/from-repo-20261219/lane-private/` (not in git: this repo is public).

## Where things stand
- **BMS:** paid at PCBWay 16 Dec (PW-board19 / PW-asm20), ships about 8 Jan. It can't change without a re-spin (~USD 370, 3–4 weeks).
- **LED board:** NX-asm12, first sample approved on the EQ page 24 Dec. **Flex:** NX-board14, released, in production since 23 Dec. Both est. 28 Dec; follow on PCB-22.
- **Cables:** agent `harness` owns them since 24 Dec: `cables/`, `reports/home-build-buy-list.md`, PCB-30, cable and sponsorship mail. Don't edit those files.
- **Hand-solder parts:** `sourcing/hand-fit-digikey.md`, for main-battery's DigiKey order (MB-28). DMN61D8L-7 is nearly sold out; SZNUD3124LT1G goes in Q1101/Q1102 only (reviewed 24 Dec, `bms/design/parts/inverter-remote.md`); never in Q1001/Q1002.
- **Flex is bare:** Chris also solders its 5 NTCs (NCU18XH103F6SRB).
- **LED board J1 and F1** aren't assembled by NextPCB: Chris solders them (PCB-37).
- **PCB-36 closed:** stub antenna PRO-EX-348. It is on the lid at (56, −47) (MB-53, spec/interface.md section 3; same antenna and cable). Wi-Fi check with the lid closed is step 24 of `bms/design/bringup.md`.

## Next steps
- **Bring-up order, open:** re-check findings fixed in aac8e900; `pcb-bringup-review` is checking that text. When it passes, send main-battery "clean": steps changed after ddef4c1a are 8, 9a, 9, 10, 11, 14, 15, 19, 21a, 21b, 22, the header, and bench rows 9, 16, 16a, 23-27. Also tell it: docs/build-plan/12-closing.md still says "17a" (now 22a) and "one pulse leaves 2.5 V" (now 1.3 V after the first, over 3.0 V within 8, at 4.7 mF); README lines 80 and 108, OUTLINE and digikey.md have old step numbers. Step numbers stay.
- **BQ host watchdog:** firmware asks Chris. No OTP change before a yes, firmware's handling and the RAM trial (bench check 23); then rows in `parts/bq76952.md` 7.3, fresh review, firmware regenerates `otp_table.h`.
0. LED and flex shipping, est. 28 Dec: post on PCB-22.
1. Cells C00 and C02 go at the two ends of the stack (flex, done).

## Where things are
- Sources copied from ~/pcb-work: `~/private-info/battery/pcb/from-repo-20261219/` (quotes, vendor xlsx, reads.md, prices.md, DFM reports). The originals stay in ~/pcb-work.
- Skills: `skills/pcb-design`, `skills/pcb-review`. Reports: `reports/`.
- No running jobs. No crons.
- **This repo is PUBLIC.** Order numbers and contacts appear only as references (NX-, PW-, order-); the key is `~/private-info/battery/pcb/order-refs.md`. No quotes, invoices, order pages, emails, drafts, makers' files or contact details in it. Those go in `~/private-info/battery/pcb/`; never delete ~/pcb-work. Chris: old versions stay, no history rewrite (MB-51).
- His spending limit and other private decisions: `~/private-info/battery/pcb/private-decisions.md`.
