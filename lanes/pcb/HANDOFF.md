# pcb handoff (24 Dec 2026)

**Goal:** the pack's PCBs (BMS, front LED board, flex sense harness), plus their vendor orders and quotes. Chris's words: `decisions.md`.

## Where things stand
- **BMS:** paid at PCBWay 16 Dec (PW-board19 / PW-asm20), ships about 8 Jan.
- **LED board:** NX-asm12, first sample approved on the EQ page 24 Dec. **Flex:** NX-board14, released, in production since 23 Dec. Both left NextPCB by DHL on 25 Dec in one parcel (5 flex, 3 bare LED, 2 assembled LED); tracking in `~/private-info/battery/pcb/shipping.md`, PCB-22.
- **Cables:** agent `harness` owns them since 24 Dec: `cables/`, `reports/home-build-buy-list.md`, PCB-30, cable and sponsorship mail. Don't edit those files.
- **Hand-solder parts:** `sourcing/hand-fit-digikey.md` (MB-28). DMN61D8L-7 is nearly sold out; SZNUD3124LT1G goes in Q1101/Q1102 only (reviewed 24 Dec, `bms/design/parts/inverter-remote.md`); never in Q1001/Q1002.
- **Flex is bare:** Chris also solders its 5 NTCs (NCU18XH103F6SRB).
- **LED board J1 and F1** aren't assembled by NextPCB: Chris solders them (PCB-37).
- **PCB-36 closed:** stub antenna PRO-EX-348. On the lid (MB-53). Wi-Fi check with the lid closed is step 24 of `bms/design/bringup.md`.

## Next steps
- **Bring-up order: final for the build plan**, fitted to firmware's console (commit 1f5dc382) on 24 Dec. Step numbers stay; tell main-battery about any later text change. Firmware still owes: a plain and a K1101 console build, the pack build with its settings printed at boot (21a), LOAD+ printed per pulse, IMD alarm (25). Console never on real cells.
- **BQ host watchdog:** ops decided for it on 24 Dec (FW-9, Chris can overrule). RAM trial is bench check 23, inside step 8. Its two rows stand apart in `parts/bq76952.md` 7.4; firmware builds a second OTP image and a matching pack image from them, to be reviewed before the bench day. 7.3 stays unchanged.
- **Open:** check 28 (b) waits for firmware's `shut time` and `shut reg2off`. Check 34 (b) waits for "largest gap since closing" on the page. Check 33 is withdrawn (`gv14-driver.md` §13).
0. LED and flex parcel: when it arrives, post on PCB-22; check the count.
1. Cells C00 and C02 go at the two ends of the stack (flex, done).

## Where things are
- Sources copied from ~/pcb-work: `~/private-info/battery/pcb/from-repo-20261219/` (quotes, vendor xlsx, reads.md, prices.md, DFM reports). The originals stay in ~/pcb-work.
- **This repo is PUBLIC.** Order numbers and contacts appear only as references (NX-, PW-, order-); the key is `~/private-info/battery/pcb/order-refs.md`. No quotes, invoices, order pages, emails, drafts, makers' files or contact details in it. Those go in `~/private-info/battery/pcb/`; never delete ~/pcb-work. No history rewrite (MB-51).
- His spending limit and other private decisions: `~/private-info/battery/pcb/private-decisions.md`.
