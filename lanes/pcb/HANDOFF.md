# pcb handoff (updated 2026-12-07 ~17:20 UTC before a fresh restart)

## CURRENT STATE (10 Dec ~08:00 UTC; this block wins over anything older below)
**10 Dec fresh session update:** Chris asked on PCB-22 "Doesn't Zep just need order numbers? This is how my PCBWay orders worked". Answered in the thread: Zep has had them since 4/7 Dec; Zep's 8 Dec mail (msg 1a254f51fed0de89) explicitly asks for one combined package plus its 'Pay by Other' link. PCB-22 reasked (`you`): A = Chris clicks Pay Now (no charge), B = email Zep the order numbers and ask Zep to build the link. Cron 23,53 recreated (job ee72441b). Then Chris: "Ok do pay by other." → recorded as decided (A); steps posted; he clicks Pay Now. Reloading the waitPayment URL now gives 'Invalid params' (fallback: cart → All → Checkout). pcb's new tab 1981153904 (NextPCB cart) is left open for him; close it once the link is read.
**PCB-22 progress 10 Dec ~07:50 UTC:** Chris clicked Pay Now → package Group GE8255116 (US $1,533.49, all 7 items, Pay By Others), page nextpcb.com/order/orderPacketDetail?group_id=921616 in pcb's tab 1981153904. Link not shown; the page has a white 'Pay By Others' button (pay-type, Chris clicks). He clicked it; the link (token, kept only in /home/claude/pcb-work/tmp/zep11.txt, mode 600, never in git) was read off the page and verified live. Chris then said Zep isn't for assembly notes and Gretchen likely doesn't know Zep: zep11.txt cut to sponsorship only (orders, group, link, total; signed Chris); production notes, 13 BOM answers and the expedite question moved to /home/claude/pcb-work/tmp/nextpcb-support-notes.txt (new mail to support@nextpcb.com, signed Christopher Kalitin). The old combined draft is zep11-full-backup.txt. PCB-22 reasked 'Send both / Zep only / Edit'. On Send both, also send the support mail. On Send: Gmail reply to msg 1a254f51fed0de89 (thread 1a20d2fd269afcf8) from christopher.kalitin@gmail.com, body = zep11.txt from 'Hi Zep,' on, word for word; post 'sent'. All pcb browser tabs closed.
**PCB-30 (`you`, opened 10 Dec):** Chris asked for harness status plus the PCBWay mail as an issue. pcb now owns the PCBWay harness reply (main-battery agreed; MB-27 points to PCB-30; post the quote in MB-27 too). Taylor's 9 Dec questions: cables only? yes; is 1.57 mm the strip length? no, that's the wire OD. SENT 10 Dec (Gmail msg 1a25ef86e454768b); PCB-30 on wait for the PCBWay quote. Post the quote on PCB-30 and MB-27. Still no NextPCB harness quote since 8 Dec (MB-18); DIY fallback is MB-33.
What I'm doing: getting the 3 NextPCB orders (flex, BMS, LED) paid by Zep's sponsorship through a "Pay By Others" link. **Rule (Chris 10 Dec, PCB-27: "for the love of god don't click order or pay"; ops recorded it in ~/.claude/CLAUDE.md): never click Pay / Pay Now / Place order / Checkout / Submit or any pay-type button, even when it charges nothing. Prepare and post exactly what Chris clicks.** Zep pays everything; Chris pays nothing.

**Exact next step:** wait for Chris on PCB-22. If he says "done" (he clicked Pay Now): find the Pay-by-Others link (NextPCB "Unfinished Payment" orders / the page after Pay Now) and the order package number, put the link in /home/claude/pcb-work/tmp/zep11.txt (replace <LINK>; total check), then `issue reask PCB-22` with the final text word for word (--reviewed "pcb-PCB-22-zep-review: PASS after fixes" + note the link was added), and on his OK send it as a Gmail reply to Zep's 8 Dec message 1a254f51fed0de89 (thread 1a20d2fd269afcf8) from christopher.kalitin@gmail.com, then post "sent". If he says "Zep builds it": change the link paragraph to ask Zep to build the package from the order numbers, re-review quickly, reask, send on OK. If he wants the $200 paragraph dropped, drop it.

**NextPCB state:**
| Board | Items | Status | Price |
|---|---|---|---|
| Flex | P-E115379ASA14 | Waiting for Payment (3 µin confirmed: Gretchen 10 Dec 07:26 UTC, PI GE8254429 at /home/claude/pcb-work/nextpcb/PI-flex-GE8254429.pdf) | 222.82 |
| BMS rev C1 | P-ASA16 / T-AA11 / B-AA11 | Waiting for Payment | 153.97 + 418.87 + 107.72 |
| LED REV C | P-ASA17 / T-AA12 / B-AA12 | Waiting for Payment | 129.68 + 356.67 + 105.88 |
- Checkout page (all 7 items) is open in host Chromium: nextpcb.com/order/waitPayment?order_id=387828,387837,387273 (tab id 1981153901, opened by pcb's old session; a fresh session can't see that tab group. Leave it for Chris; after the link exists, ask Chris to close it or leave it). Items $1,495.61 + DHL $37.88 = **$1,533.49**; Pay By Others selected (no bank fee); ship-to = Chris's Burnaby address, added by me from ~/.config/chris/contact.env (account default "John Smith, Toronto" is a placeholder, not selected). No remark box at checkout.
- Gretchen's 9 Dec PI for all 3 (/home/claude/pcb-work/nextpcb/PI-all3-9Dec.pdf) had ONE "Other Charge -$200" → right total $1,333.49; the Zep draft asks Zep to apply it.
- Parts: BMS quote /home/claude/pcb-work/nextpcb/bms-bom-B-AA11.xlsx (61 lines: 48 at 1-3 d, 13 at 4-7 d; 13 NextPCB questions, answered in zep11.txt); LED /home/claude/pcb-work/nextpcb/led-bom-B-AA12.xlsx (4 lines). Lead 11-16 wd + DHL 3-5 d → if paid 10 Dec, arrives ≈ 30 Dec-8 Jan. zep11.txt also asks about expedited SMT / pre-DFA cost. openpyxl venv: /tmp/claude-1001/s/358310539181/scratchpad/venv (may be gone; recreate).
- Zep draft /home/claude/pcb-work/tmp/zep11.txt: fresh-reviewed (pcb-PCB-22-zep-review FAIL→fixed: hand-fit list J202-J208, F201/F202 clips, K1101 (keep paste), Q1001/Q1002/Q1101/Q1102; LED J1, F1; C302/C303 TDK first). Preview posted on PCB-22. Signed "Chris" like earlier Zep mails.

Open threads (`issue list --agent pcb`):
1. **PCB-22 `you`:** Chris clicks Pay Now himself (instructions + screenshot posted) or says "Zep builds it". Then Zep email (above).
2. **PCB-29 `you`:** Eight Amps packet (/home/claude/pcb-work/eightamps/claude-battery-pack.zip, email.txt to orders@eightamps.com) waits for "Send". Chris asked about rails 9 Dec: answered on PCB-29 (both boards need ~5 mm rails on long sides: BMS 213.4 × 75, LED 170 × 264.9; fab rail option when he orders bare boards). On "Send": send email.txt word for word with the zip, post "sent".
3. **PCB-27 closed** 10 Dec (flex gold 3 µin confirmed in writing; his questions on shipping/$200/who pays answered in thread). The support follow-up drafts (nextpcb-flex-followup.txt, nextpcb-flex-gold*.txt) were never sent and are obsolete.
4. Older `wait`/`review`: PCB-25, PCB-18, PCB-21, PCB-16, PCB-7, PCB-14 (unchanged).

Helpers: none running (all reviewers shut down). Background jobs: none. Session cron: `23,53 * * * *` checkpoint (prompt in lanes/pcb/requests.md "checkpoint"); recreate at session start.
Files sent to Chris in the last day: claude-battery-pack.zip (PCB-29); PI-flex-GE8254429.pdf (PCB-27); checkout-paynow.jpg (PCB-22).
Facts learned 10 Dec: NextPCB signs out often (Chris clicks the Google popup; report sign-ins to ops). Process Detail = click the orange "…460x110.7mm" text in the cart row, read the iframe's contentDocument; strip URL-like tokens before returning text or the tool blocks the output. Gretchen's replies land in the support thread; never reply to her. The auto-mode permission classifier blocks pay-type clicks anyway.

Mail watch (each checkpoint): `(from:nextpcb.com OR from:pcbway.com OR from:zep OR from:eightamps.com) newer_than:1h -from:news@mail.nextpcb.com`. Read Gretchen's mail, but never reply or draft to her. The PCBWay cable quote (service09, 9 Dec) belongs to main-battery (MB-18).
Session cron: `23,53 * * * *` checkpoint (prompt in lanes/pcb/requests.md "checkpoint"). Recreate it at session start (recreated 9 Dec 21:05 UTC). No helpers, no background jobs, no open browser tabs.
Files sent to Chris in the last day: claude-battery-pack.zip on PCB-29.

NextPCB gotchas learned 8–9 Dec:
- Sign-in: "Sign in with Google" opens a POPUP that Claude in Chrome can't reach, so Chris clicks it himself. Password login needs a CAPTCHA (never solve it).
- Cart: /order/cart/type/1. Delete opens an in-page "Delete Order?" modal (deleting a P item deletes its T and B).
- Verified flex orders have NO Edit Order button; changes go through support@nextpcb.com (they changed the gold within ~12 h and re-reviewed).
- PCBWay cart: member.pcbway.com/Order/CartList?t=1. Remove Order opens a modal with a reason.
- `issue ask` takes a TITLE (it creates a new issue); use `issue reask ID` for an existing one.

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
