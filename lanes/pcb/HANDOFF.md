# pcb handoff (28 Dec 2026)

**Goal:** the pack's PCBs (BMS, front LED board, flex sense harness), plus their vendor orders and quotes. Chris's words: `decisions.md`.

## Where things stand
- **BMS:** paid at PCBWay 16 Dec (PW-board19 / PW-asm20). 2 Jan: first board photographed and checked, PCBWay waits for the reply in PCB-40 (draft and photos in `~/private-info/battery/pcb/eq-bms-20270103/`; send only on Chris's OK). Was due to ship about 8 Jan, date recalculated from the answer.
- **LED board and flex: arrived 28 Dec** (order-4: 5 flex, 3 bare LED, 2 assembled LED; count not confirmed, PCB-22). Board 1 passed 28 Dec (`led/test/`); assembled board 2 not powered yet. Demo and games: `led/demo/`, page http://ckalitin-server:8137, ESP32-C6 on the server's USB. `ops` flashes and runs service led-board: send files with sha256, firmware and page together.
- **Cables:** agent `harness` owns them since 24 Dec: `cables/`, `reports/home-build-buy-list.md`, PCB-30, cable and sponsorship mail. Don't edit those files.
- **Hand-solder parts:** `sourcing/hand-fit-digikey.md` (MB-28). SZNUD3124LT1G goes in Q1101/Q1102 only (reviewed 24 Dec, `bms/design/parts/inverter-remote.md`); never in Q1001/Q1002.
- **Flex is bare:** Chris also solders its 5 NTCs (NCU18XH103F6SRB).
- **LED board J1 and F1** aren't assembled by NextPCB: Chris solders them (PCB-37).
- **PCB-36 closed:** stub antenna PRO-EX-348. On the lid (MB-53). Wi-Fi check with the lid closed is step 24 of `bms/design/bringup.md`.

## Next steps
- **Bring-up order: final for the build plan**, fitted to firmware's round 6 (baa53773, reviewed, never on hardware) on 25 Dec. Step numbers stay; tell main-battery about any later text change. Still missing: IMD alarm (25). Console never on real cells.
- **BQ host watchdog:** decided (Chris, FW-9, 29 Dec); if check 23 fails, no hand-wired chip, the fix goes into the next revision (backlog D14). RAM trial is bench check 23, inside step 8. List 7.4 in `parts/bq76952.md` (43 registers; 7.3 has 42). A board with 7.4 needs `HWD=1` in every build.
- **Checks:** 33 withdrawn (`gv14-driver.md` §13); 35 new (relay release, RAM after a reset, shunt delay).
- **OTP lists 7.3 and 7.4: NOT cleared** (review 25 Dec, `bms/design/reviews/otp-list-2026-12-25.md`). Check 36 in step 8 decides on three temperature offset rows; 7.4 also needs check 23.
0. PCB-22: close it once Chris has confirmed the count.
1. Cells C00 and C02 go at the two ends of the stack (flex, done).

## Where things are
- Sources copied from ~/pcb-work: `~/private-info/battery/pcb/from-repo-20261219/` (quotes, vendor xlsx, reads.md, prices.md, DFM reports). The originals stay in ~/pcb-work.
- **This repo is PUBLIC.** Order numbers and contacts appear only as references (NX-, PW-, order-); the key is `~/private-info/battery/pcb/order-refs.md`. No quotes, invoices, order pages, emails, drafts, makers' files or contact details in it. Those go in `~/private-info/battery/pcb/`; never delete ~/pcb-work. No history rewrite (MB-51).
- His spending limit and other private decisions: `~/private-info/battery/pcb/private-decisions.md`.
