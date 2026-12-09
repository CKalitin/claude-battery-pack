# pcb handoff (updated 2026-12-07 ~17:20 UTC before a fresh restart)

## CURRENT STATE (8 Dec ~12:00 UTC; this block wins over anything older below)
What I'm doing: getting the NextPCB LED + BMS orders paid by Zep's sponsorship ("Pay by Other" link), and the flex ready. Never pay, order or check out without Chris's OK.

**Budget mode (ops, 8 Dec ~12:10 UTC): weekly usage 94 %, cap 95 % until Wed 10 Dec 10:00 MST (17:00 UTC). Each 23,53 checkpoint: vendor mail check and log only; no cart checks, helpers or new work unless Chris asks directly.**

**8 Dec ~19:40 UTC: Chris's "Cancel all old revisions" DONE. PCBWay cart empty. NextPCB cart = only BMS ASA16/AA11/B-AA11 ($153.97 + $418.87 + $107.72; parts now priced), LED ASA17/AA12/B-AA12 ($129.68 + $356.67 + $105.88), flex ASA14 (Under Review). GE8236403 was already gone. ⚠️ Assembly lines show list price; the $200 promo was earlier shown per line, so check it at checkout. NextPCB Google sign-in is popup-only: Chris clicks the popup; signed in 8 Dec ~19:35 UTC.**

**8 Dec ~21:00 UTC: Chris on PCB-22 "lets wait until the flex quote is back" = option B, recorded with issue decided. PCB-22 is `wait`. If flex is still stuck on 10 Dec, propose a one-line Zep nudge on PCB-22 for his OK.**

**9 Dec ~01:45 UTC: flex ASA14 Review Passed (01:19 UTC), Waiting for Payment, $180.06, ENIG 1 µin; verified flex rows have NO Edit Order (detail via the orange "2 Layers…" link opens Process Detail with modified vs your parameters). PCB-27 `you`: A re-upload 3 µin (recommended) / B pay as is / C split. PCB-22 `wait` on that. PCB-23 and PCB-26 closed.**

**9 Dec: PCB-27 gold email SENT to support@nextpcb.com (Gmail thread 1a2587d04fc6bb7d, first person, Chris OK). Mail watch must include from:support@nextpcb.com. PCB-27 `wait`.**

Open threads:
1. **PCB-22 `you` (Chris):** Zep replied 8 Dec 09:21 UTC (thread 1a20d2fd269afcf8; he'd been sick): confirm the 3 final orders, combine them into ONE order package and send him the "Pay by Other" link. Card asks: A (recommended) = cancel stray GE8236403, check out only LED ASA17/AA12/B-AA12 + BMS ASA16/AA11/B-AA11 (DHL to Chris's Canada address from ~/.config/chris/contact.env; remark: K1101 and Q1001/Q1002/Q1101/Q1102 DMN61D8L-7 hand-fit, not placed; C302/C303 Samsung CL31B475KBHNNNE or Murata GRM31CR71H475KA12L preferred, FH 1206B475K500NT OK), click 'Pay By Others', reply to Zep in his thread with `/home/claude/pcb-work/tmp/zep10.txt` word for word (fill <LINK>; reviewed by fresh Sonnet reviewer, fixes applied). B = wait for flex and do all three. C = Chris does checkout himself.
   **Exact next step:** when Chris answers, `issue decided PCB-22 --quote "<his words>"`, then act. NextPCB flow: select cart items → Checkout → order package 'Awaiting Payment' under My Orders > Unfinished Payment (/order/orderPacket) with Pay Now / Pay By Others / Cancel Order.
2. **Stray order GE8236403** (created 8 Dec 09:26 UTC, $342.20): holds the OLD LED ASA13/AA9/B-AA9. Chris warned on PCB-22 + notify-chris. Don't send its link; cancel only as part of his A.
3. **PCB-27 `wait` on NextPCB:** flex ASA14 still 'Under Review', no Edit Order (checked 07:27 UTC 8 Dec). When Edit Order appears: set ENIG gold 3 µin (form max, +$41.97, est. ≈ $289.55 ⚠️), keep the rest and the remark, read the price, then ask Chris to pay (needs --reviewed). Then send Zep the flex Pay-by-Other link (zep10 promises it).
4. **PCB-26 `review`:** PCBWay T-1P18 passed review 8 Dec 14:23 UTC (payable); final quote in (8 Dec 10:36 UTC): 122.67 + 88.00 + 256.68 = 467.35 USD before shipping, 22–25 days, holds OLD rev C (WQFN buck). Fallback only; leave unpaid. Nudge question withdrawn (superseded by PCB-22).
5. **PCB-23 `wait`:** LED + BMS PI GE8218158 USD 952.81; all six items Waiting for Payment. Pays via PCB-22.
6. NextPCB harness wire quote questions (Gretchen 8 Dec 08:34): main-battery owns (MB-18), will answer after its quote; nothing for pcb.

Ignore: Gretchen re-quotes of superseded B-AA8 ($543.54), ASA15 ($527.58), ASA13. Taylor said she won't requote old T-1P14 (fine). PCBWay terms update (8 Dec) accepted on the site.
Files sent to Chris in the last day: none (only issue posts).
Mail watch (each checkpoint): `(from:nextpcb.com OR from:pcbway.com OR from:zep) newer_than:1h -from:news@mail.nextpcb.com` (newer_than:30m doesn't work). Read Gretchen's mail but never reply or draft to her.
Session cron: `23,53 * * * *` checkpoint (prompt in lanes/pcb/requests.md "checkpoint"). Recreate at session start. (Recreated 8 Dec 12:05 UTC, job ca781c11.) No helpers, background jobs or open browser tabs.
Cart check: NextPCB cart about every 2 h in Shenzhen working day (01:00–10:00 UTC) via `find` "Edit Order in the P-E115379ASA14 row" (cheap).
Quote-form gotcha: nextpcb.com/pcb-quote?plate_type=Flex; 'PCB Cost' lags one click. Gmail connector = christopher.kalitin@gmail.com. Issue timestamps display in MST (UTC−7).

## Older notes (7 Dec morning)

## What I'm doing
Getting the three NextPCB orders payable for Chris, and keeping the issues true. Nothing is paid. Never pay, order or check out. Never delete cart items.

## Exact next step
0. **PCB-26 SENT 7 Dec (Chris "Decision: A"); now `wait` on Taylor's final quote; post it on PCB-26.** Old note: wait for Chris's answer on whether to send Taylor (PCBWay) the reviewed reply to her 2 BOM questions. If A: `issue decided PCB-26 --quote "<his words>"`, then reply in her Gmail thread (christopher.kalitin@gmail.com, subject 'PCBWay.com-Quotation and questions for#T-1P18W703793A (W703793AS1P17)', 07 Dec 08:34 UTC) with `/home/claude/pcb-work/tmp/taylor-pcb26.txt` word for word, then post 'sent'. When her final quote arrives, post it on PCB-26.
1. **PCB-22 (state `you`):** wait for Chris's answer on the reask card: "Should I send Zep the email below now, with the new numbers and a request to push the BMS and flex review?"
   - **Superseded: now `/home/claude/pcb-work/tmp/zep8.txt` (current order numbers and a request for the sponsorship codes; Chris: "From Zep I just want the final sponsorship codes"); BOM answers go in the order remark at payment. Earlier `zep6.txt`** (quote GE8218158 USD 952.81 came; zep6 = new order numbers and answers to 12 BMS BOM questions, reviewed PASS). Add the flex gold sentence if PCB-27 is A. Old: `/home/claude/pcb-work/tmp/zep5.txt`. It was reviewed by a fresh Sonnet reviewer, and its fixes are applied.
   - If **A**: run `issue decided PCB-22 --quote "<his exact words>"`. Then send it as a **reply in Zep's Gmail thread** (search `from:zep` or `nextpcb` in Chris's christopher.kalitin@gmail.com mail; this is the thread used for the Dec 4 PCB-22 email). Use the text exactly as in the file, then post "sent" in PCB-22.
   - If **C**: keep waiting.
2. **When NextPCB prices the BMS parts** (B-E115379AA11 shows "$?" until then):
   - read the cart;
   - put the BMS payment card on PCB-23: pay P-E115379ASA16 $153.97 + T-E115379AA11 $218.87 + B-AA11 (price to come);
   - ping Chris with `notify-chris` only if the card is state `you`.
3. **Fallback work while waiting (maker rules, see the section below):**
   - Before the flex is paid, a fresh reviewer must check §15 of layout-guidelines.md.
   - Before the cable release, close the OPEN rows in cables/maker-rules.md.
4. **NextPCB signed Chris out of host Chromium (Dec 7).** The login needs a CAPTCHA, so agents can't read the cart until he signs in. Ops has been told. Until then, watch Gmail hourly:
   `(from:nextpcb.com OR from:pcbway.com) newer_than:2h -from:news@mail.nextpcb.com` (read Gretchen's mail: she sends the real quotes, 7 Dec PI GE8218158; never reply to her)
   - Gretchen is a bot: never reply to her.
   - Do one lean command per hour, and nothing more.

## Orders at NextPCB (cart read Dec 5; Dec 7 unreadable)
| Board | Items | Status | Price |
|---|---|---|---|
| LED REV C (617 px, 4 layers, top-side assembly, J1/F1 hand-fit) | P-E115379ASA17 / T-E115379AA12 / B-E115379AA12 | Waiting for Payment; independent cart check PASS, md5s match | $129.68 + $156.67 + $105.88 = $392.23 before shipping |
| BMS rev C1 + LED_IMON | P-E115379ASA16 / T-E115379AA11 / B-E115379AA11 | Under Review since Fri Dec 4 ~22:00 UTC | $153.97 + $218.87 + parts $? |
| Flex | P-E115379ASA14 | Under Review | $208.94 |

- Superseded, don't pay: LED ASA13/AA9, BMS ASA12/AA8 and ASA15/AA10. The old ASA13 group shows pre-ticked in the cart; tell Chris to untick it.
- Chris on Zep: "Let’s only send an email when BMS board is also finalized". The PCB-22 reask asks him to override that because NextPCB itself is stalling.
- Chris decided A on PCB-23: 617 LEDs, firmware current budget through LED_IMON, no power-hardware change; RGB confirmed.

## Open issues (`issue list --agent pcb`)
- **PCB-26** `you` (Dec 7 08:50 UTC): PCBWay Taylor asked 2 BOM questions on BMS rev C T-1P18 (clip qty 4; J202 0039300080 = 5569-08A2-210). Reply draft word for word in `/home/claude/pcb-work/tmp/taylor-pcb26.txt`, reviewed. If A: `issue decided`, reply in her Gmail thread (christopher.kalitin@gmail.com, subject 'Quotation and questions for#T-1P18W703793A'), post 'sent'.
- **PCB-22** `you`: Zep email above.
- **PCB-23** `wait`: NextPCB parts price for B-AA11.
- **PCB-25** `review`: the decoupling sweep and per-IC/FET/connector maker-layout audit, done.
  - Result: 0 blockers/majors; 4 minors moved to rev D backlog D9–D12 (`bms/design/rev-d-backlog.md`).
  - `bms/design/layout-guidelines.md` §1–14.
  - Release check step L (`bms/hw/gen/release_check.py`) now fails if any U/Q/J/F part (BMS) or LED/J/F part (LED) has no row. Ops adopted this as policy "Makers' installation rules are a gated checklist".
- **PCB-21** `wait`: Chris to pick which North American sponsor emails to send (`lanes/pcb/sourcing/na-pcb-sponsors.md`).
- **PCB-18, PCB-7, PCB-14** `wait`, PCB-16 `review`: older; check with `issue list` and `issue lint --agent pcb`.
- PCB-24: closed. The Taylor reply was sent Dec 5: PCBWay should fit only the Keystone 3517 clips, and use T-1P18.

## Jobs, helpers, crons
- **No helpers running.** All were shut down: pcb-led-617, pcb-PCB-22-upload, the cart checks, pcb-PCB-25-layout-audit, qjf-sources, qjf-judge, and the email check.
- **Overnight budget mode (ops, Dec 7 ~05:45 UTC):** until 07:00 MST (14:00 UTC) Dec 7 the cron is hourly `23 * * * *`, and it checks only NextPCB/PCBWay mail and Chris on PCB-22. Do maker-rules rows only if a vendor replied. At 14:00 UTC go back to `23,53`. The fresh §15 flex reviewer (pcb-flex-s15-review) was started and then stopped under this rule, so it still needs doing before the flex is paid. Ask ops first whether the day's allowance has room before restarting it.
- **Cron at restart:** (14:24 UTC Dec 7: overnight mode over; normal 23,53 checkpoint cron running. Flex §15 review DONE 14:35 UTC (0 blockers, majors fixed, re-check PASS, 691763d4). PCB-27 `you`: thicker gold on J201 fingers. If A: after Chris signs in to NextPCB, edit flex order ASA14 gold thickness / gold-finger option on the order form (Chris: "Zep is the rep, he isn’t the one to ask": no emails), post the new price, his OK before paying. If B, record ENIG accepted in §15 + bench contact-resistance check. Still before paying flex: NCU18 land row (fetch Murata NCU18XH103F6SRB spec via Chrome: murata.com pdfdownloadapi and r44e catalog return HTML to curl), NextPCB tip stack-up. Cable OPEN rows helper NOT approved yet.) if it is before 14:00 UTC Dec 7, recreate the hourly `23 * * * *` overnight cron (mail + PCB-22/PCB-26 only). If it is after, recreate the normal `23,53` checkpoint. Gmail filter: add `-from:news@mail.nextpcb.com`, which is marketing.
- **Session cron (dies with the session, so recreate it):** checkpoint `23,53 * * * *` (prompt in `lanes/pcb/requests.md` "checkpoint" section). Recreate it at every session start; it also covers the hourly Gmail watch. Recreated 2026-12-07 05:14 UTC.
- **PCB-25 lint:** `issue lint` flags the Dec 6 21:58 post (689 chars unbroken). Posts can't be edited; a bulleted restatement was posted below it (Dec 7). Ignore that lint line.
- **No background jobs.**

## Makers' rules for the harness (main-battery request, 2026-12-07)
- main-battery's `docs/maker-rules.md` registers HARNESS-PARTS (P24, P25, C1, C5, S17, S18) and BOARDS (B1–B3) as DELEGATED to pcb. `cad/makers17.py --release` fails until our rows exist.
- **Done:** `lanes/pcb/cables/maker_rules.py` generates `cables/maker-rules.md` from make_sheets.py, in the same columns. Result: 48 rows: 13 PASS, 0 FAIL, 35 OPEN. `--release` exits 1 while any row is OPEN.
- **Backlog, before the cable release:** read the makers' PDFs for the OPEN rows, then move each into RULES with the doc, rev and page:
  - Molex PS-5556-001 (39-00-0038), Molex 19164 PS;
  - JST eXH / eVH: jst-mfg.com returns 403 to curl, so use Chrome;
  - Panduit PN18-6R-C / PN18-56R-C / PLT1M-C;
  - TE 62253-2, TE 35605 CMA on C-35605;
  - housing mating rows.
  - Anderson DS-PP1545 REV 9 is already read: pp. 2 and 9.
- **Flex tap screw, settled by main-battery (cb71727):**
  - ISO 7380 M3 × 5 A2 button head, bare (dk 5.7), no washer;
  - 0.6 N·m max, dry, no locker, retorque at 24 h;
  - no serrated head, tooth washer or Nord-Lock on the flex.
  - flex/design.md "Ring" row and §15 updated (67761a0f).
  - main-battery's torque.md [joint:flex-tap] cites §15, and fasteners17 enforces it.
- **B3 flex rows are done (now 13 rows: 7 PASS, 6 OPEN):** `bms/design/layout-guidelines.md` §15, 6 PASS and 6 OPEN, measured on the ordered board md5 0f60b831.
  - OPEN: tip thickness and stiffener (waits on NextPCB's written stack-up), the 0.5 ± 0.1 tip dimension, insertion depth (needs a real FH12), MFU/NCU18 lands, ring torque.
  - §15 was written by pcb itself, so a fresh reviewer must check it before the flex is paid.
  - Gotcha: `flex/gates.sh` regenerates flex.kicad_pcb (new UUIDs, different md5). Afterwards run `git checkout` on the board, or run `dfm_gates.py` alone.

## Only-in-conversation facts worth keeping
- **NextPCB process:** people do the CAM review, and a buyer prices parts by hand (rev C parts took ~21 h). Payment is only possible at "Waiting for Payment". Shenzhen working day ≈ 01:00–10:00 UTC.
- **DigiKey lookup sent to ops (Dec 5):** Molex 10-84-4022 has female sockets. It mates with plug housing 0050841020. Split pins: 0002082003/4 (14–20 AWG), 0365360001 (13–16), 0366630001/2 (10–12).
- **Usage:** keep turns lean.
  - One helper at a time.
  - Sonnet for routine work, Opus for judging.
  - Give ops a one-line estimate before any job over ~1 point.
  - The normal cap is 98 %; ops announces temporary caps.
- **New skill tools:**
  - `skills/pcb-design/scripts/decap_sweep.py`: every cap to the nearest IC pin on its net;
  - `layout_guidelines_gate.py`: standalone version of step L.
- **main-battery** has the J601 USB-C recess (bench-only, lid off) and the J203/J204/J206 B+ plug order in its v17 README.
