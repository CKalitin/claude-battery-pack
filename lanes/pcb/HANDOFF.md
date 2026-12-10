# pcb handoff (updated 2026-12-07 ~17:20 UTC before a fresh restart)

## CURRENT STATE (9 Dec ~21:10 UTC; this block wins over anything older below)
What I'm doing: (1) getting the NextPCB LED + BMS + flex orders paid through Zep's sponsorship ("Pay by Other" link); (2) Eight Amps quote packet waiting for Chris's OK. Never pay, order or check out without Chris.

NextPCB cart (only current items; all old revisions deleted at NextPCB and PCBWay on 8 Dec at Chris's request):
| Board | Items | Status | Price |
|---|---|---|---|
| BMS rev C1 | P-E115379ASA16 / T-E115379AA11 / B-E115379AA11 | Waiting for Payment | 153.97 + 418.87 + 107.72 |
| LED REV C | P-E115379ASA17 / T-E115379AA12 / B-E115379AA12 | Waiting for Payment | 129.68 + 356.67 + 105.88 |
| Flex | P-E115379ASA14 | Under Review again since 9 Dec 14:18 UTC (support changed ENIG 1 → 3 µin) | 225.08 |
⚠️ The assembly lines show list price. The $200 promo was shown earlier ($218.87 / $156.67); confirm it at checkout. Gretchen PI (9 Dec 02:55 UTC, before the gold change): all 3 $1,355.27, 11–16 working days.

**10 Dec 07:55 UTC update (wins over items 1–2 below):** PCB-27 CLOSED: Gretchen 07:26 UTC confirmed ENIG 3 µin, PI GE8254429 saved /home/claude/pcb-work/nextpcb/PI-flex-GE8254429.pdf; gold note NOT sent (thread's last message is Gretchen's). Flex ASA14 Waiting for Payment $222.82. PCB-22 `you`: checkout tab open (order_id=387828,387837,387273): 7 items $1,495.61, DHL $37.88, total $1,533.49, ship to Chris's Burnaby address (added; account default is a placeholder "John Smith"), Pay By Others selected. My Pay Now click was refused by the auto-mode permission classifier, so Chris clicks it or says "click it". Then: draft Zep email from zep10.txt (all 3 orders, link, $200 assembly promos not applied (list $418.87/$356.67 vs $218.87/$156.67), hand-fit notes since checkout has no remark box), fresh review, put on PCB-22. Coupons on account: 50% SMT >$300, $500 Rev 0 SMT; no code shown at checkout. Gretchen 9 Dec PI (pcb-work/nextpcb/PI-all3-9Dec.pdf) had ONE "Other Charge -$200" for the package, so the right Pay-by-Others total is $1,333.49; ask Zep to apply it. BOM quotes saved: pcb-work/nextpcb/bms-bom-B-AA11.xlsx (61 lines, 48 at 1-3 d, 13 at 4-7 d, ~14 unanswered "confirm model/footprint" questions; subs C302/C303 FH, R902/906 and R1311 FH FRC) and led-bom-B-AA12.xlsx (4 lines). Answer those questions in the Zep email (prior answers: lanes/pcb/bms/hw/nextpcb-bom-answers-2026-12-04.md). Lead: 11-16 wd + DHL 3-5 d, paid 10 Dec arrives ~30 Dec-8 Jan; ask Zep about expedited SMT and pre-DFA price. Zep draft READY: /home/claude/pcb-work/tmp/zep11.txt (fresh-reviewed, fixes applied; preview posted on PCB-22). After the link exists: replace <LINK>, post final on PCB-22 as an ask (--reviewed pcb-PCB-22-zep-review), send on his OK as a reply to Zep msg 1a254f51fed0de89.

Open threads (issue list --agent pcb):
1. **PCB-27 `you` (10 Dec 04:05 UTC):** flex shows gold 1 µin at $251.51 (rest matches). 06:00: $272.34, gold row absent; NEW reviewed note /home/claude/pcb-work/tmp/nextpcb-flex-gold2.txt (whole file is the body) replaces gold.txt. On "Send": reply word for word in Gmail thread 1a2587d04fc6bb7d to support@nextpcb.com, post "sent", state wait. Before that (10 Dec 02:20 UTC): Chris signed back in (tab closed). Flex Process Detail: modified column mid-edit (Material None, 0 mm, green/yellow, no gold thickness line, FR4 and PI stiffeners Not Required), $173.23. When Waiting for Payment, check each row; if still wrong, draft a support note for Chris. Before that (10 Dec 02:05 UTC): NextPCB re-priced flex to $173.23 (2 layers, 7 d) and signed us out; login tab left open in Chromium for Chris (popup sign-in). Old support draft WITHDRAWN (it accepted $225.08). After sign-in: read Process Detail, post, close the login tab. Earlier: (10 Dec 01:05 UTC) flex still Under Review at 01:00 UTC; reviewed support follow-up /home/claude/pcb-work/tmp/nextpcb-flex-followup.txt is on PCB-27. On "Send": reply word for word in Gmail thread 1a2587d04fc6bb7d (to support@nextpcb.com), post "sent", set state wait. Older note: **PCB-27 `wait` on NextPCB:** flex re-review after the gold change. At 17:10 UTC Process Detail was mid-edit (gold thickness, FPC, stiffener and forming lines missing). **Next:** at their start of day (~23:30–01:00 UTC) check the cart. When ASA14 is Waiting for Payment, open Process Detail (click the orange "… 460x110.7mm" text in the row; it's an iframe, read contentDocument) and verify ENIG 3 µin, adhesiveless RA, 0.2 mm, coverlay 2 sides, FR4 0.2 + PI 0.175 stiffeners, laser forming. Post on PCB-27, then go to PCB-22. If it hasn't cleared by ~01:00 UTC 10 Dec, post a one-line support follow-up draft on PCB-27 for Chris's OK (Chris: "I am not waiting days").
2. **PCB-22 `wait`:** Chris: "lets wait until the flex quote is back". Then: check out all 3 (DHL to Chris's Canada address from ~/.config/chris/contact.env; remark: K1101 and Q1001/Q1002/Q1101/Q1102 DMN61D8L-7 hand-fit, not placed; C302/C303 Samsung CL31B475KBHNNNE or Murata GRM31CR71H475KA12L preferred, FH 1206B475K500NT OK). Click 'Pay By Others' and show Chris a Zep reply draft based on /home/claude/pcb-work/tmp/zep10.txt (add the flex, fill <LINK>), fresh-reviewed, before sending. Zep's thread: 1a20d2fd269afcf8.
3. **PCB-29 `you` (Chris):** Eight Amps (Luke Bayes, X reply 4 Dec: "Email the packet in a zip with the project name"). Packet /home/claude/pcb-work/eightamps/claude-battery-pack.zip (7.4 MB; BMS and LED: IPC-2581, X2 Gerbers, BOM/CPL with FID1–3 added, assembly PDFs, kicad_pcb, vendor-clean hand-fit lists, README) and /home/claude/pcb-work/eightamps/email.txt (to orders@eightamps.com). Fresh Sonnet review: FAIL then PASS after fixes. **On "Send":** send the email word for word, from christopher.kalitin@gmail.com, with the zip attached (Gmail send_message; attachment as file reference sha256:<hash>:<path>). Then post "sent". PCB-28 was a duplicate (closed). Request row 114.
4. Closed 9 Dec: PCB-23 and PCB-26. Older `wait`/`review` issues: PCB-25, PCB-18, PCB-21, PCB-16, PCB-7, PCB-14 (unchanged).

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
