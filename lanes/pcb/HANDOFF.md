# pcb handoff (24 Dec 2026)

**Goal:** the pack's PCBs (BMS, front LED board, flex sense harness), plus their vendor orders and quotes. Chris's words: `decisions.md`.

## Where things stand
- **BMS:** paid at PCBWay 16 Dec (PW-board19 / PW-asm20), ships about 8 Jan.
- **LED board:** NX-asm12, first sample approved on the EQ page 24 Dec. **Flex:** NX-board14, released, in production since 23 Dec. Both est. 28 Dec; follow on PCB-22.
- **Cables:** agent `harness` owns them since 24 Dec: `cables/`, `reports/home-build-buy-list.md`, PCB-30, cable and sponsorship mail. Don't edit those files.
- **Hand-solder parts:** `sourcing/hand-fit-digikey.md` (MB-28). DMN61D8L-7 is nearly sold out; SZNUD3124LT1G goes in Q1101/Q1102 only (reviewed 24 Dec, `bms/design/parts/inverter-remote.md`); never in Q1001/Q1002.
- **Flex is bare:** Chris also solders its 5 NTCs (NCU18XH103F6SRB).
- **LED board J1 and F1** aren't assembled by NextPCB: Chris solders them (PCB-37).
- **PCB-36 closed:** stub antenna PRO-EX-348. On the lid (MB-53). Wi-Fi check with the lid closed is step 24 of `bms/design/bringup.md`.

## Next steps
- **Bring-up order: final for the build plan** (main-battery told 24 Dec). Step numbers stay; tell main-battery about any later text change. Firmware still owes: ALERT fix (steps 11 to 18), plain, OTP and reset-test builds, LOAD+ printed per pulse, settings printed at boot, the time limit for bench 9, the `bq id` fix (until then and after: console never on real cells) and an RST_SHUT pulse command for bench 28.
- **When firmware confirms its `out gv14` change is in** (not before): add a named test lead to steps 11, 11b, 15 (`crash … gv14` too): 1 kΩ, ≥ 0.5 W, J203 pin 2 to 4, bank off; off again before 13, 14, 21b (forgotten = P1-P4 "not tested", close refused).  Same change: 9a and before 9: `bq id`, then `bq ram`; console supply max 13.3 V after OTP; `shut` for bench 28. I4 moves to step 13 (`test`, I1r), so the lead is always off for `test`. Then tell main-battery.
- **BQ host watchdog:** FW-9, waiting for Chris. No OTP change before a yes, firmware's handling and the RAM trial (bench check 23); then rows in `parts/bq76952.md` 7.3, fresh review, firmware regenerates `otp_table.h`.
0. LED and flex shipping, est. 28 Dec: post on PCB-22.
1. Cells C00 and C02 go at the two ends of the stack (flex, done).

## Where things are
- Sources copied from ~/pcb-work: `~/private-info/battery/pcb/from-repo-20261219/` (quotes, vendor xlsx, reads.md, prices.md, DFM reports). The originals stay in ~/pcb-work.
- Skills: `skills/pcb-design`, `skills/pcb-review`. Reports: `reports/`.
- **This repo is PUBLIC.** Order numbers and contacts appear only as references (NX-, PW-, order-); the key is `~/private-info/battery/pcb/order-refs.md`. No quotes, invoices, order pages, emails, drafts, makers' files or contact details in it. Those go in `~/private-info/battery/pcb/`; never delete ~/pcb-work. Chris: old versions stay, no history rewrite (MB-51).
- His spending limit and other private decisions: `~/private-info/battery/pcb/private-decisions.md`.
