# main-battery handoff (latest entry 2026-12-15)

## 2026-12-15 (same session #10, after compaction)
- **NextPCB harness quote (MB-18), 14 Dec 20:00 UTC:** US $2,023.65 for 8 cables x 5 sets (≈ $405/set), 10-15 working days, on the old rev T sheets, shipping not included. Posted in MB-18 (wait). PCBWay (MB-27) not priced yet; pcb then asks Chris one comparison question in PCB-30 (NextPCB / PCBWay / DIY fallback MB-33 ≈ $195-220).
- **16 Dec:** Chris asked "give me latest renders pdf": sent, MB-39 (review), PDF built in the scratchpad from the 1/3/11 Dec renders (md2pdf needs PNG, not JPG; versions/v17-option-d/renders/latest-renders.md). Promised there: fresh renders of the current model with labels ≥ 10 pt once the WAGO sweep and full check run finish. Usage wind-down (ops 16 Dec, week at 90 %): nothing new until the weekly reset. WAGO sweep (8 mm grid, 1,468 placements, ~2 h, not --alone; the 4 mm --alone run was killed by ops for holding both slots 5.7 h) log: scratchpad/wago.log, CRASHED at ~1,450/1,468 (OCC null-shape boolean, 3.1 h) before printing results: 68 placements had passed but were not logged. Script fixed (boolean failure counts as clash; each passing placement printed as found); rerun after the reset (~3 h, not --alone). Bumper and edge-trim CAD sizes changed (d443d9f2) but the full run has NOT been redone yet.
- **No-delay rule (ops, 15 Dec):** do work now unless an outside gate holds it. Deferred items started 15 Dec: (1) box-air NTC lead and (2) bumpers and edge trim (bom P17, P20-P22; Sonnet helpers main-battery-ntc-probe and main-battery-bumpers searching, results to the scratchpad); (3) C16 WAGO 221-412 joints were only voxel-fitted on 10 Dec: new solid check `cad/checks/c16_wago_fit.py` (interference and the 6 mm mains rule against the current build); (4) `render_tower17_plain.py` fonts now scale to the 5.2 in viewing width (`pt_px`, 10-14 pt; were 40-56 px on a 2,400 px image = 6-9 pt, failing the rule).

## 2026-12-12 12:10 UTC, fresh session #10 — READ FIRST
- **Doing:** nothing active; idle-ok (everything waits on Chris or vendors).
- **Inverter done:** TRC #WEB54563 (NTS-400P-112) out for delivery 11 Dec 17:12 UTC, estimated 12 Dec. The 15 Dec cut-off cron is **cancelled and not needed** (schedule.md, requests.md updated). **No session crons to recreate.**
- **PCBWay (MB-27):** Taylor asked 12 Dec 03:15 UTC for reference images or 3D screenshots. pcb owns the reply in PCB-30 (images ready, waiting on Chris's OK). Pointer posted in MB-27.
- **Still open, unchanged:** Docan's request to confirm the cells arrived in good condition (MB-37, not replied: it would speak for Chris); payments MB-30..33; NextPCB harness quote MB-18 (none yet); when pcb's C16 sheet revision lands (WAGO 221-412 at L and N), update M3′ in docs/lid-parts.md.
- **pcb ring question (12 Dec):** answered. Straight PN10-56R-D is OK on the 2151 studs (C11, C13). Node B (C12, C14) needs a 90° upturned ring: no straight or flag ring fits at any angle (`cad/checks/nodeb_straight_ring_sweep.py`, docs/harnesses.md). pcb found Klauke 41R8: my full-build check PASSES (`cad/checks/nodeb_klauke_41R8.py`, no interference, 40 mm to +, 16.3 mm to chassis). **Done 12 Dec:** modelled from the STEP; P2/P4 re-routed alone (new `ROUTE_ONLY` option in wire_router.py; a full re-route moves every wire and breaks the ties, so never run it for a local change); all checks PASS (docs/harnesses.md).
- **New rule (Chris via ops, 12 Dec):** every diagram or render is drawn at its viewing width: 5.2 in for chat and md2pdf documents (text ≥ 10 pt, body 11 pt, px height ≥ width px ÷ 37), 7.2 in only for A4 lesson PDFs (≥ 9 pt, ÷ 56). Documents for Chris go as ONE PDF via ~/bin/md2pdf (150 mm page, 13 pt body; rule changed 14 Dec). Use numbered balloons when labels don't fit. Matplotlib: `check_print_text(fig)` from ~/agents/rocket-trades/calc/style.py. `render_tower17_plain.py` (labels, badges, key band) has not been checked against this yet: check it before the next render goes to Chris.
- **Helpers, jobs, watchers:** none. Lint: only the known MB-18 item.
- **Files sent to Chris in the last day:** none.

## 2026-12-12, before fresh restart #10 — READ FIRST
- **Doing:** nothing active; idle-ok (everything waits on Chris or vendors).
- **Exact next step:** none of my own. Answer Chris on MB-37 (review; cells delivered to Bellingham per Docan 11 Dec 01:00 UTC, Amy asked him to confirm condition, not replied) and his payments MB-30 (McMaster), MB-31 (SCS USD 1,903.55), MB-32 (Bolt Depot), MB-33 (harness fallback). Vendor harness quotes MB-18 (NextPCB) and MB-27 (PCBWay): none as of 11 Dec 12:05 UTC. MB-24 review, MB-28/MB-29 wait. When pcb's C16 sheet revision lands (WAGO 221-412 at L and N), update M3′ in docs/lid-parts.md.
- **Session crons to recreate:** only the inverter cut-off one-shot (this session's ID 67810fb2), `3 0 16 12 *` UTC, prompt: "Inverter cut-off (Chris: 'Ok Dec 15 cutoff'): check MB-6 and Gmail for NTS-400P / TRC #WEB54563 tracking. If delivery by 20 Dec isn't confirmed, re-check DigiKey and post the 250 W choice in MB-6."
- **Helpers, jobs, watchers:** none.
- **Issue lint:** only the known MB-18 item (old wall-of-text post, can't be edited).
- **Rule change seen 12 Dec in ~/.claude/CLAUDE.md:** Pay Now → Pay By Others (payment link for someone else, no charge) is now allowed; still never spend money. UBC Workday signed out, don't click Login.
- **Files sent to Chris in the last day:** none new (MB-38 renders, now closed by Chris).

## 2026-12-11 12:05 UTC, fresh session #9
- Cron recreated: inverter cut-off one-shot, ID **67810fb2**, `3 0 16 12 *` (UTC), same prompt as below.
- MB-38 was closed by Chris (10 Dec 20:03). Open for him: MB-37, MB-31, MB-32, MB-30, MB-33, MB-24 (review); MB-18, MB-27, MB-28, MB-29 (wait).
- Gmail 12:05 UTC: no harness quote from PCBWay or NextPCB. **Docan (Amy) wrote 11 Dec 01:00 UTC: cells delivered (Bellingham), asks Chris to confirm condition.** Not replied (speaking for Chris). Posted in MB-37.
- Next step: unchanged (Chris payments MB-30..33, harness quotes MB-18/MB-27, pcb's C16 revision → M3′ in docs/lid-parts.md).

## 2026-12-11 ~11:40 UTC, before fresh restart #9 — READ FIRST
- **Doing:** nothing active; idle-ok (ops: "Then you're idle-ok").
- **Exact next step:** none of my own. Answer Chris on MB-37 / MB-38 (both review) and his payments MB-30, MB-31 (SCS USD 1,903.55), MB-32, MB-33; vendor harness quotes MB-18 (NextPCB) and MB-27 (PCBWay; pcb answered their questions in PCB-30).
- **Session crons to recreate:** only the inverter cut-off one-shot (this session's ID 6720628f), `3 0 16 12 *` UTC, prompt: "Inverter cut-off (Chris: 'Ok Dec 15 cutoff'): check MB-6 and Gmail for NTS-400P / TRC #WEB54563 tracking. If delivery by 20 Dec isn't confirmed, re-check DigiKey and post the 250 W choice in MB-6."
- **Helpers, jobs, watchers:** none.
- **Render label rules (Chris 11 Dec, now in ~/.claude/CLAUDE.md):** `render_tower17_plain.py` `shot(..., badges=True)` places numbered yellow markers on a visible pixel of each part (depth buffer) with a key in the bottom band; a part with <8 % visible samples is skipped with a printed warning. No leader lines in the conn views. Zoom-check every render for z-fighting before sending. Old renders are not redone unless Chris asks. No "+" for "and" in labels or titles (B+ and LOAD+ are net names, fine).
- **MB-38 final:** v17p_08_conn_lid, v17p_09_conn_open (J6 label now "relay and AC sense", commit 5486be54), v17p_10_conn_under_bms; all posted in MB-38. Camera: view (0, -0.001, 1), focal (3, 0, 290), dist 720. The STLs must be from a fresh full rebuild (`heavy-run --alone` on `cad/run_tower17.py`, ~190 s); the 4 Dec STLs predated the option C merge.
- **Gotcha:** `heavy-run --status` is not a status query; it queues as a job and hangs.
- **Pending when it lands:** pcb's C16 sheet revision (WAGO 221-412 at L and N) → update M3′ in docs/lid-parts.md.
- **Optional, low priority:** box-air NTC lead and bumpers (NOT-CHOSEN in makers17); re-run `assembly_v17.py`; MB-18 lint item (old wall-of-text post, can't edit).
- **Files sent to Chris in the last day:** versions/v17-option-d/renders/v17p_08_conn_lid.jpg, v17p_09_conn_open.jpg (revised), v17p_10_conn_under_bms.jpg (MB-38); MB-37 is text only.

## 2026-12-11 02:20 UTC
- MB-37 (review): how to get the cells across the border (declare, invoice, note from Chris, ≈ CAD 79–127; a 48 h trip with CAD 800 exemption pays nothing). Also in docs/cells.md §5.
- MB-38 (review): 3 top-view connector renders, `render_tower17_plain.py conn` (v17p_08..10; new split_centre/force_right label options). Full v17 rebuild 11 Dec: interferences none (covers the flex-tap head re-check; assembly_v17 not re-run).
- Files sent to Chris: versions/v17-option-d/renders/v17p_08_conn_lid.jpg, v17p_09_conn_open.jpg, v17p_10_conn_under_bms.jpg (MB-38).

## 2026-12-10 12:05 UTC, fresh session #8
- Cron recreated: inverter cut-off one-shot, ID **6720628f**, `3 0 16 12 *` (UTC), same prompt as below.
- pcb sent the PCBWay reply on 10 Dec 01:01 (PCB-30). MB-27 waits on the quote. Gmail at 12:05 UTC: no harness quote from PCBWay or NextPCB. The NextPCB mails (P-E115379ASA14, ENIG change, file review) are pcb's board order, not mine.
- pcb asked (12:10 UTC) whether WAGO 221-412s fit at the C16 L/N joints in place of the Molex 19164-0043 (14 AWG solid tails). OK sent, with the free envelope; recorded in docs/lid-parts.md. Update M3′ there when pcb's C16 sheet revision lands.
- Next step: unchanged (Chris's payments MB-30..33, harness quotes MB-18/MB-27).

## 2026-12-10, before fresh restart #7 — READ FIRST
- **Doing:** nothing active; idle. The maker rows are finished (see the 9 Dec ~20:20 entry below).
- **New 10 Dec:** PCBWay (Taylor, service09@pcbway.com) replied on 9 Dec 11:50 UTC in the thread "Re : Quote request: 8 cable assemblies, 5 sets". Two questions: cable assemblies only, with no PCBA (yes), and whether 1.57 mm is the strip length (no: it is the Alpha 3051 22 AWG wire OD). **pcb owns the reply** in a new pcb issue (Chris asked pcb on 10 Dec). Chris approves the draft word for word there. I posted a pointer in MB-27 and changed its summary. MB-27 stays on wait for the quote. pcb will post its issue ID in MB-27, or send it to me to post. No NextPCB harness quote yet (MB-18).
- **Exact next step:** none of my own. Answer Chris's replies and payments (MB-30, MB-31, MB-32, MB-33) and vendor quotes (MB-18, MB-27). Optional, low priority: pick the box-air NTC lead and the bumpers (both NOT-CHOSEN in makers17).
- **Session crons to recreate:** only the inverter cut-off one-shot (this session's ID was d6745497), `3 0 16 12 *`, with this prompt: "Inverter cut-off (Chris: 'Ok Dec 15 cutoff'): check MB-6 and Gmail for NTS-400P / TRC #WEB54563 tracking. If delivery by 20 Dec isn't confirmed, re-check DigiKey and post the 250 W choice in MB-6."
- **Helpers, jobs, watchers:** none.
- **Files sent to Chris in the last day:** none.

- **2026-12-08:** Chris asked in MB-31 "Is the design fully locked?". Answered no: the cut parts are unchanged since the 4 Dec release, but these OPEN maker rows could change a cut part: Blue Sea hole (Ø10.3 vs 12.0), SB175 housing mounting and mating, Würth/Essentra thread lengths, plus the flex-tap head CAD re-check. **Done the same day (ops said not to wait for Wednesday):** a Sonnet helper read the Blue Sea and Anderson 1S6498 sources. Rows PASS, no cut change (52f19bd). MB-31 was posted 'Locked for cutting' and set back to review. Extracts are in docs/reviews/maker-docs-extracts-2026-12-08.md. 30 OPEN rows remain (Würth/Essentra included; those pages blocked even in Chrome: 403/404).

- **2026-12-08 NextPCB (MB-18):** Gretchen (bot) asked: quote only C2–C4, C6–C9, C15–C17 (yes, that's rev T) and skip the old batch X202612030206–0217 (yes). They're already pricing. No reply sent: Chris said to email Zep only once the BMS board is final (PCB-22), and Gretchen gets no replies. When the quote arrives, draft one message with these two yeses and the rev U C17 change (110 mm earth jumper, P18-8R-C ring), and show it to Chris word for word in MB-18 before sending.

## 2026-12-09 ~20:20 UTC, maker rows finished — READ FIRST
- **Doing:** nothing active; idle. All rule rows closed: makers17 has 37 PASS, 0 OPEN, 3 DEVIATION (GV14 ×2 MB-35, inverter MB-36), 12 BENCH. Commits a599ac04 → 17b06e81 and the relay/SB175 close-out.
- **New verdict BENCH** (ops 9 Dec): the maker publishes nothing, so the row names the v17 README step that checks it on the real part; makers17 rejects a BENCH with no step or a missing step (2 positive controls).
- **README v17 changes:** new step **0c** (module clamp: rod nuts at running torque + 1.0 N·m with anti-seize → 3.3–5.6 kN, inside EVE rev E 3–7 kN; end-plate spacing logged; cell terminal DIN 127 washer + 4 N·m + stud-flush check); bench notes in steps 2 (charger terminals and side screws, relay bracket and tabs), 5 (Blue Sea stack, M10 ≤ 8.47 N·m, SB175 D-flats, Z-strap foot), 9 (nylon ¼ turn, CBTS150A 13-turn check), 10a (coax R ≥ 7.5 mm); step **17b** inverter 1 h at 400 W heat test (MB-36).
- **Still failing `--release`** (5 entries, not rule rows): NTC lead and bumpers NOT-CHOSEN, shunt NO-DOC, HARNESS-PARTS and BOARDS DELEGATED to pcb.
- **P11:** the SB175 housing is **940** (6810G1 was an SB120 part); put 940 in the MB-28 DigiKey cart when it opens.
- **Requests ledger:** the stale fan and MB-22 rows were updated (87c80ff1).
- **Helpers:** none (maker-rows and maker-rows2 shut down). **Cron:** inverter cut-off one-shot `3 0 16 12 *` (this session's ID d6745497; recreate after a restart).
- **Next:** only Chris's replies and payments (MB-30/31/32/33), vendor replies (MB-18, MB-27). Optional low-priority work: pick the NTC lead and the bumpers.

## 2026-12-09 ~18:00 UTC, maker rows applied — READ FIRST
- Helper main-battery-maker-rows (Sonnet) finished and was shut down. Extracts: docs/reviews/maker-docs-extracts-2026-12-09.md.
- Applied (a599ac04): 8 OPEN rows → PASS (cell nut torque, GV14 conductor, SB175 retention, PP45 ×2, ROD nyloc, the Würth M4 and M3 standoffs). makers17 now has 33 PASS, 16 OPEN, 2 DEVIATION and **1 FAIL: INVERTER 15 cm airflow** (MEAN WELL manual Ver 12). MB-36 DECIDED A (Chris "Decision: A", 9 Dec): DEVIATION row written, v17 README step 17b bench test, makers17 PASS, MB-36 closed.
- **P11 corrected:** 6810G1 is an SB120 housing (DigiKey). The SB175 gray housing is **940** (USD 12.56, in stock). It wasn't in any cart. When the MB-28 DigiKey order opens, put 940 in (not 6810G1).
- EVE rev E (local copy now in ~/reviews/maker-rules-sources/) governs: compression 3–7 kN, max 10 kN (Table 16, p. 27). Our 2.94 kN design preload is just under 3 kN: the CELL preload row stays OPEN; the target should be 3.5–4.5 kN by closing length (cells.md updated).
- Still OPEN (no maker doc found): charger terminal torque and M3 depth, Blue Sea stack/cover and M10, MRBF tab torque (Eaton page 403), TE relay bracket/tab, SB175 D-flat side, Linx bend radius and torque, DIN 127, M4 nyloc, nylon parts, BAY-STRAP. The Chrome PDF download click wasn't approved for the helper; reading in-tab PDFs with get_page_text works.

## Restart note (2026-12-09 17:05 UTC, before fresh restart #6) — READ FIRST
- **Doing:** nothing active. Session #5 (from 8 Dec 12:03 UTC) only booted, recreated the cron and stayed idle under ops' usage hold. The weekly reset (Wed 9 Dec 10:00 MST) has now passed.
- **Exact next step:** read the remaining 30 OPEN rows in docs/maker-rules.md via Chrome (Würth 971250477/971100324, Essentra CBTS150A, MRBF fuse torque, Linx, TE relay, PP45 crimp, etc.), PASS/FAIL each with quote, rev and page, re-run `~/.venvs/cad/bin/python cad/makers17.py`, commit. Chris's replies, payments and vendor replies come first. Keep it lean: one Sonnet helper at most.
- **Session crons to recreate:** only the inverter cut-off one-shot (was **d6745497**), `3 0 16 12 *`, prompt: "Inverter cut-off (Chris: 'Ok Dec 15 cutoff'): check MB-6 and Gmail for NTS-400P / TRC #WEB54563 tracking. If delivery by 20 Dec isn't confirmed, re-check DigiKey and post the 250 W choice in MB-6." No checkpoint cron.
- **Helpers, jobs, watchers:** none (main-battery-maker-rows done and shut down).
- **Issues (unchanged since 8 Dec, no new Chris replies seen):** MB-30/31/32/33 and MB-24 review (wait on Chris to pay); MB-18 and MB-27 wait (harness quotes; MB-18 answers held for one Chris-approved message); MB-28 wait (DigiKey, after the PCBs are ordered); MB-29 wait (fuse tracking).
- **New in CLAUDE.md (8 Dec):** NextPCB is signed in on host Chromium (cart E115379, pcb's). Sign-in protocol: click Google or autofilled sign-in buttons yourself; never type passwords.
- **Files sent to Chris in the last day:** none.

## Restart note (2026-12-08, before fresh restart #5) — READ FIRST
- **Doing:** nothing active. On 8 Dec MB-31 was locked for cutting (52f19bd) and set back to review. All orders wait on Chris to pay: MB-31 SendCutSend USD 1,903.55, MB-30 McMaster, MB-32 Bolt Depot, MB-33 harness fallback.
- **Exact next step:** after the Wed 9 Dec 10:00 usage reset, read the remaining 30 OPEN rows in docs/maker-rules.md via Chrome (Würth 971250477/971100324, Essentra CBTS150A, MRBF fuse torque, Linx, TE relay, PP45 crimp, etc.), PASS/FAIL each with quote, rev and page, re-run `~/.venvs/cad/bin/python cad/makers17.py`, commit. Until then, only Chris's replies, payments, or vendor replies.
- **Session crons to recreate:** only the inverter cut-off one-shot, now **d6745497** (recreated 8 Dec 12:05 UTC, fresh restart #5; was 29435e90), `3 0 16 12 *` (prompt below). No others (the MB-31 lock-check one-shots were done and cancelled; no checkpoint cron).
- **Helpers:** none (main-battery-MB-31-makerreads shut down).
- **MB-18 NextPCB:** pricing harnesses; their two questions held for one Chris-approved message when the quote arrives (entry below).
- **Files sent to Chris in the last day:** none.

## Earlier restart note (2026-12-07 ~16:40 UTC, fresh restart #4)
- **Doing:** nothing active. All main-battery orders are ready and wait on Chris to pay: MB-31 SendCutSend (USD 1,903.55, review, released again after MB-35), MB-30 McMaster, MB-32 Bolt Depot, MB-33 harness fallback (all review).
- **Exact next step:** after the Wed 9 Dec 10:00 usage reset (ops), read the 34 download-blocked maker-rules rows via Chrome (we-online Würth 971250477/971100324, bluesea 5191/2151 and MRBF, Linx ANT-2.4-LCW-RPS and the CSI coax, Essentra CBTS150A on Mouser). Apply each as PASS/FAIL with quote, rev and page, re-run `~/.venvs/cad/bin/python cad/makers17.py`, commit. Before that, only Chris's replies and payments, or vendor replies.
- **Session crons to recreate:** (the MB-31 lock-check one-shots were cancelled: done) only the inverter cut-off one-shot (recreated 2026-12-07 after restart #4 as **29435e90**; was d50079fc) → `3 0 16 12 *` (16 Dec 00:03 UTC): "Inverter cut-off (Chris: 'Ok Dec 15 cutoff'): check MB-6 and Gmail for NTS-400P / TRC #WEB54563 tracking. If delivery by 20 Dec isn't confirmed, re-check DigiKey and post the 250 W choice in MB-6." The maker-docs one-shot (627753b1) already fired and is done: don't recreate it. No checkpoint cron (ops stopped it for usage).
- **Helpers/jobs/watchers:** none (main-battery-maker-docs and main-battery-review-gv14mount are both shut down).
- **Today's results:** maker-docs queue: 7 rows closed, 34 OPEN; the GV14 contactor stud mount is an accepted DEVIATION (MB-35, Chris "Sure go for it", closed), with bench conditions C2–C4 in the v17 README steps 5 and 15b. makers17 has a DEVIATION verdict (needs Chris's quote and an issue ID, with a positive control). cells.md: EVE compression 3–5 kN, max 7 kN (rev D). Commits 6cb1c9a…a74a8b4.
- **Pending, not urgent:** at the next full CAD run (heavy-run --alone), re-check interference and assembly for the flex-tap head. cells.md / maker-rules EVE table numbers: re-check against rev E (no local copy).
- **Budget:** week ≈ 90 %+ against the 98 % guard until the Wed 9 Dec 10:00 reset; the 4-point fix ran at ≈ 2.5 used. Stay lean.
- Open issue states: MB-30/31/32/33 and MB-24 review; MB-18 and MB-27 wait (harness quotes); MB-28 wait (DigiKey, after the PCBs are ordered); MB-29 wait (fuses ordered #5220088, tracking); MB-5 and MB-6 shipments.

## What I'm doing
- 2026-12-07 16:30 UTC: **MB-35 DECIDED A** (Chris: "Sure go for it"; he first read it as a part change, clarified in the thread, no objection yet). Done in d6bd2cc: makers17 has a DEVIATION verdict (needs Chris's quote and an issue ID; positive control), the 2 GV14 rows are DEVIATION, README steps 5 and 15b carry C2–C4, MB-35 closed, MB-31 back to review (unchanged USD 1,903.55). If Chris objects in MB-35, reopen option B.
- 2026-12-07 16:10 UTC: **GV14 mount → MB-35 (you)**. A (recommended): keep the stud mount on Sensata's PCB-mount precedent; fresh Opus review conditional PASS (docs/reviews/gv14-mount-2026-12-07.md, reviewer shut down); conditions C2 torque stripe and retorque after 175 A, C3 bench shake and drop before close-in, C4 straightedge on the terminal faces, C5 Chris accepts. On A: maker-rules GV14 rows → accepted deviation (makers17 must allow it: add a DEVIATION verdict with Chris's quote), add C2–C4 to the v17 README assembly steps, MB-31 back to review. On B: ear standoffs (ear 1 over bus_mod_in: hole and sleeve, or a bracket), full heavy-run --alone, review, new cart. MB-31 state wait on MB-35. Ops cap for this work 4 points; ≈ 2.5 used.
- 2026-12-07 15:40 UTC: queue run DONE, helper shut down. Extracts: docs/reviews/maker-docs-extracts-2026-12-07.md (committed). Applied to docs/maker-rules.md; makers17 now FAIL on 2 rows: **GV14 support and flange**. Sensata p. 3 gives mounting only by "M5 or No. 10 Screws / Torque 1.7-4 Nm" via the flange (Ø5.8 holes at 68.3, brass inserts); our C1 bay hangs the body from its M8 studs. In bay17 the flange faces up at Z_P1 + 55.7, ears on the A1–A2 45° axis at CT ± 24.15 (x 149.45 / 101.15, y −23.25 / −71.55). Fix idea: 2 × M5 into the ears from above, into deck 2 or a small bracket on the deck-2 posts; check deck-2 z vs the flange; fuse lift-out (2151) must still pass. **MB-31 is on HOLD (state open)** until the fixed cart is re-quoted. Asked ops for ≈ 3–4 points (no reply yet); if none, start the CAD part at the next checkpoint.
- Other findings: EVE rev D Table 17 says compression 3–5 kN, max 7 kN (cells.md "3–7 kN" is wrong, fix it); pole torque 6 N·m max; rev E table numbers unverified (no local copy). 34 rows stay OPEN because we-online, bluesea, Linx/TE and Mouser block curl: read them via Chrome later (Würth 971250477/971100324, Blue Sea 5191/2151, MRBF, Linx, Essentra CBTS150A).
- 2026-12-07 15:10 UTC: maker-rules queue started; Sonnet helper main-battery-maker-docs writes docs/reviews/maker-docs-extracts-2026-12-07.md (repo files untouched). On its finish: check its quotes, apply rows to docs/maker-rules.md, re-run cad/makers17.py, commit, shut the helper down.
Nothing active. Every main-battery order was made ready by Chris's 22:00 4 Dec deadline. All of them are waiting on Chris to pay. Nothing main-battery owns can move before he pays, except the queued work below.

## Session of 2026-12-07 05:30–05:45 UTC (fresh restart #2), ended by ops fresh-agent
- **Crons this session created (they die with it):** bf91a732, a one-shot for Dec 7 15:07 UTC (08:07 MST) that starts the maker-docs queue; db94408d, a one-shot for 16 Dec 00:03 UTC, the inverter cut-off. **Recreate both on boot** (prompts in the restart note below). If it's already past 15:07 UTC on Dec 7, start the queue straight after checking issues.
- **Flex tap joint settled (pcb §15, layout-guidelines.md, 67761a0f):** ISO 7380 M3 × 5 A2 (D10), bare head on the ring, no washer, 0.6 N·m max, dry, no locker, retorque at 24 h. pcb said serrated, tooth and Nord-Lock parts cut the 35 µm ENIG ring, and the bearing OD must be ≤ 6.4. D14 (DIN 6797 J, #7128) is dropped from the BOM and from the Bolt Depot guest cart, which now has 34 lines at USD 40.29 (≈ 85.80 to BC, ≈ 61.67 via Blaine). The BOM parts total is 248.75. torque.md row [joint:flex-tap] gives a worst-case 96 MPa bearing stress, so the bench ring test (pcb, OPEN) runs at K-low. fasteners17 has a new stale rule for tooth/serrated/Nord-Lock at the flex tap, with 2 positive controls, and docs/flex-and-connectors.md was added to STALE_DOCS. The tower17 tap head is now 5.7 × 1.65. Commits cb71727, 85f693c, d4dbd7d. Fresh Opus review main-battery-review-flextap: PASS, and it's shut down. Posted in MB-32 (retitled ≈ USD 85.80, summary updated).
- **Pending from that change:** at the next full CAD run (heavy-run --alone), re-check interference and assembly for the new tap head. The reviewer said it can wait.
- **maker-rules.md:** HARNESS-PARTS → lanes/pcb/cables/maker-rules.md (48 rows, 13 PASS / 35 OPEN). BOARDS → lanes/pcb/bms/design/layout-guidelines.md (B3 flex §15: 13 rows, 7 PASS / 6 OPEN; a fresh review of §15 by pcb is pending before the flex is paid). makers17: PASS, 40 OPEN.
- **New CLAUDE.md rules to follow:** the review agent is only for hardware going to a fab or vendor and for decisions near ordering; desk work gets a self-check. Never use "+" to mean "and". Budget is tight (weekly ≈ 84 %): keep the maker-docs queue to ≤ 3 points with one Sonnet helper.

## Session crons (fresh session 2026-12-07 05:30 UTC)
- **627753b1** (recreated 12:05 UTC 7 Dec, fresh restart #3; was bf91a732): one-shot Dec 7 15:07 UTC (08:07 MST), starts the maker-docs queue. **d50079fc** (was db94408d): one-shot 16 Dec 00:03 UTC, the inverter cut-off check. These replace c9bbb5c2, e81a74f4 and e805c32f. They're session-only, so recreate them after a restart if they haven't fired yet.

## Restart note (2026-12-07, before the next fresh restart)
- Session crons die with this session. **Recreate both on boot:** (1) one-shot `7 15 7 12 *` (08:07 MST Dec 7) that starts the maker-docs queue, but only if it's still before then; if it's already past, start the queue right away after checking issues. (2) one-shot `3 0 16 12 *`: the 15 Dec inverter cut-off check (prompt: check MB-6 and Gmail for NTS-400P / TRC #WEB54563 tracking; if delivery by 20 Dec isn't confirmed, post the 250 W choice in MB-6 after re-checking DigiKey).
- No helpers running (maker-rules reviewer shut down). No watchers. No uncommitted work (untracked `.ops-*.txt` are ops' notes: leave them).
- Open threads are unchanged: see the table below (MB-28..33 wait on Chris paying; MB-18/27 on vendor harness quotes; MB-29 fuse tracking; MB-5/6 shipments). pcb was told that the harness parts and boards are DELEGATED in maker-rules and will send the path of its crimp/mating rows.

## Session of 2026-12-07 (fresh restart)
- Crons: one-shot **e81a74f4** (16 Dec 00:03 UTC = 15 Dec 17:03 MST) inverter cut-off check, replaces e805c32f. Session-only: recreate after a restart.
- mb-optC worktree and branch removed (its one commit was already in master as 69e01ed).
- J601 USB-C plug reach done (1419dc3): 35.7 mm clear path, lid off; README step note.
- Makers' installation rules built (f4494cc): `docs/maker-rules.md` (Register covers all 92 bought lines; Rules 39 rows, 19 PASS / 20 OPEN), `cad/makers17.py` (in full_run.sh after features17; `--release` fails on OPEN/NOT-CHOSEN/NO-DOC, 23 now), mech-design hard rule 18 + gate 2, mech-review checklist row. Source PDFs copied to /home/claude/reviews/maker-rules-sources/.
- Budget (ops 2026-12-07): weekly 83 %, resets Wed 9 Dec 10:00; ≤ 4 points for this work; stop, commit and report at 88 %. No helpers except the one Opus reviewer (main-battery-maker-rules-review → docs/reviews/maker-rules-2026-12-07.md).
- **Maker rules DONE** (6207f5f): review FAIL 6 MAJOR → fixed (8da9155) → re-check PASS; reviewer shut down. Hardware-bom build-stand lines renumbered BS1–BS4. Harness parts + boards DELEGATED to pcb (told pcb 2026-12-07; it'll send the file path of its crimp/mating rows). `makers17.py --release` fails on 40 OPEN items: close them before assembly (needs GV14 Sensata PDF, Blue Sea instructions, SB175 drawing 1S6498, Eaton MRBF, EVE rev E, Linx, TE V23134, Würth/Essentra sheets). No issue opened (process work; nothing for Chris).
- **Plan for 7 Dec (ops, 2026-12-07 ~05:40 UTC):** idle overnight (Idle-ok until 08:00 MST). Then the fallback queue is the **40 OPEN maker-rules rows**:
  - ONE Sonnet helper (`model: "sonnet"`, name `main-battery-maker-docs`) fetches the maker PDFs and extracts the rules (non-demanding work); my own review of its extracts is the only Opus work.
  - Cap: **3 weekly points** in total. Week at 84 %, projected ≈ 95 % by Wed 9 Dec 10:00 against the 98 % guard. Keep the rest for Chris's live requests (payments, NextPCB/PCBWay replies), which come first.
  - Order: rows that gate the first assembly steps first (README order). Module build first: CELL terminal nut + EOL/end plates + preload, ROD nylocs, CELL-HW washer, MODULE-HW Würth/thin nuts. Then the power bay: GV14 (support on the studs, flange, coil connector, conductor at the studs, stud length), MRBF-BLOCK (mount hole vs M10, stack, cover, M10 torque), MRBF-FUSE tab torque, SB175 (drawing 1S6498 torque, housing mount, contacts). Then converters/relay/PP45, antenna, nylon parts, PEM FH/near-bend.
  - Each row read becomes PASS/FAIL with quote + rev + page; re-run `makers17.py`; commit.
  - Session crons: **c9bbb5c2** one-shot Dec 7 15:07 UTC (08:07 MST) starts this queue; **e81a74f4** the 15 Dec inverter cut-off.
- Biggest OPEN rows (assembly blockers, from torque.md too): SB175 180BBS stud torque (DS-SB175 rev C6 gives none; drawing 1S6498 unread), MRBF fuse tab torque, Blue Sea M10 mount, cell terminal nut torque, PEM C/L-to-edge on the DXFs.

## Exact next step (before this session)
1. Check `issue list --agent main-battery` for Chris's replies or payments. Answer in the thread (`issue post`), and update the card with `issue decided`/`reask` if he answers a question.
2. ~~Build the makers-installation-rules check~~ done 2026-12-07 (see above). This is the ops rule of 2026-12-06 (docs/requests.md, last row).
   - Every bought part gets cited rows for its maker's installation rules (torque, bend radii, cutouts, keep-outs, hole patterns, crimp/mating), checked at every gate.
   - Add it to skills/mech-design + mech-review.
   - Write a new `cad/makers17.py` in full_run.sh, with a planted part-without-row control.
   - Lean: one helper max, opus for the design or check work.
3. ~~USB-C J601 plug reach~~ done 2026-12-07 (1419dc3). Was: check the reach of the BMS USB-C J601 plug (GCT USB4105). Its mating face sits 0.55 mm behind the board edge; it's bench-only, lid off. Check the plug overmould against its neighbours in the model. Model box: tower17 `p["bms_usbc"]`.

## Open threads (issues)
| Issue | State | What / waits on |
|---|---|---|
| MB-31 | review | SendCutSend, 21 lines, **USD 1,903.55**, ships about 1 week after payment (the "in hand Dec 15" figure assumed a 4 Dec order). The right cart is a **guest cart in the agents' (host) Chromium**, not Chris's signed-in account; his account cart holds old `*_r2` parts (USD 1,458.18), don't pay that one. Waits on Chris: (A) sign in there and main-battery deletes the r2 lines, or (B) guest checkout. Front plate verified against pcb LED REV C (617 LEDs, 0.000 mm, features17 PASS). |
| MB-30 | review | McMaster, 8 lines, USD 69.69 incl. shipping (signed in as Chris, pays by invoice: never place the order). Waits on Chris. |
| MB-32 | review | Bolt Depot, guest cart in host Chromium, 34 lines (#7128 D14 removed 7 Dec, flex tap now bare M3×5 head, cb71727), USD 40.29 parts; about USD 85.80 to BC, about USD 61.67 via Blaine. Change posted in MB-32 after review-flextap PASS (85f693c). Next full CAD run: re-check interference/assembly for the tap head now 5.7 × 1.65 (reviewer: can wait). Paste list in docs/hardware-bom.md. Waits on Chris. |
| MB-33 | review | Harness DIY fallback cart (DigiKey list https://www.digikey.ca/en/mylists/list/2YVH0A2J71, about USD 195–220). Waits on Chris, or on a vendor harness quote. |
| MB-18 / MB-27 | wait | NextPCB (rev T requests) and PCBWay (rev U email sent 4 Dec) harness quotes. No reply as of 7 Dec. If one arrives, post it and compare with MB-33. Don't email Gretchen at NextPCB (automated sender). |
| MB-28 | wait | DigiKey hardware, held by Chris until the PCBs are ordered ("delay digikey order until the PCBs are ordered"). Then merge pcb's hand-fit parts and open it for payment. |
| MB-29 | wait | Fisheries spare fuses, ORDERED #5220088. Watch tracking. |
| MB-24 | review | Hardware BOM deliverable (docs/hardware-bom.md). |
| MB-5 / MB-6 | wait | Docan / TRC shipment tracking. |
| MB-34 | closed | Front-plate fix C2: charge slot on row 33, 596 holes + 21 slot LEDs, external antenna on the rear plate (Linx ANT-2.4-LCW-RPS + CSI-RGFB-300-UFFR pigtail, Ø8.3 hole, 2 × Keystone 7687 nylon washers), merged 6bcc1da. |

## Running jobs, helpers, crons
- **Blender renders for MB-39: done 16 Dec**, PDF posted and sent. **WAGO sweep stopped 16 Dec ~21:00** once it had clash-free hits (log cad/checks/c16_wago_fit_2026-12-16.log). WAGO pair modelled at tower17.WAGO_C = (118, 60, 312), checks PASS (4e99c423), posted on PCB-30; pcb asked to move C16 on the sheet and to give J9's position (for the NTC lead; tip modelled at (96, 60, 316)). Open: A2 re-route into the WAGOs (wire_router, full run). **Later 16 Dec:** pcb rev W (86fe01b0) follows the fit, L/N tails 60 → 65 mm (reach 38 ≤ 65 − 15: PASS), A2 stays 270 (extra into the lid loop). **P17 NTC probe dropped** (BMS board in production has J1–J8 only; Chris pcb B31 30 Nov: TH1301 on board senses box air): removed from bom/maker-rules/harnesses/README/model (b9d230b0). The committed STEP and clearance.txt (4e99c423) still contain the NTC tip: regenerate at the next full run. Chris asked (chat 16 Dec) what came of his PCB-30 question 'temperatuer sensor cable? what is the wago splice?': answered in chat.
- **Full run 17 Dec done, CLEAN (d96ec21c), posted on MB-39:** A2 is a dressed loop (harness17, R 6, 65 mm) into the WAGO pair's bottom face; the router alone made a 30 mm kink, and the first dressed loop sat 0.2 mm outside the y ±79 footprint (moved to y 75). STEP/clearance/assembly/DFM report regenerated without the NTC tip; DXFs reverted (timestamp-only). A close-up render (view 'wago') was tried and dropped (unclear view); not in the repo.
- **Helpers:** none running.
- **Checkpoint cron 0ff10836 (8,38): deleted 2026-12-05** for the usage budget. Recreate it only if ops or Chris want it, or if work resumes (prompt text in docs/requests.md "checkpoint" row).
- **One-shot cron 29435e90** (16 Dec 00:03 UTC, replaces e805c32f/d50079fc), "Inverter cut-off (Chris: 'Ok Dec 15 cutoff'): check MB-6 and Gmail for any NTS-… reply". Session-only: **recreate it after the restart.**
- **Worktree** /home/claude/agents/mb-optC (branch optC-frontslot) is merged into master and no longer needed. It's safe to `git worktree remove` it (it has its own out_tower17 STLs of the C2 geometry).

## Things only in the conversation
- **Agreed with pcb (in spec/interface.md §5):**
  - LED REV C has 617 LEDs, with node (32,1) dropped behind J1.
  - F1 (Bel 0680H, 2410) sits on the back at y −72.96, z 277.9, 2.54 tall: checked clear.
  - Diffuser has no fuse window.
  - The back-side reserve y −70…−45, z 255…275 stays EMPTY (no LED buck; Chris's PCB-23 final A was "617 LEDs, ≤ ~50 % lit, no power hardware change").
  - Rod-end keep-out relaxed to 6.0 mm.
  - C2 node list: spec/c2_front_nodes.json (617).
- **Usage policy (ops):**
  - Routine helpers (fetches, uploads, re-running a known script, simple renders) use model sonnet. Design, CAD and release reviews use opus. Always set the model explicitly.
  - Give ops a one-line estimate before any job over about 1 point when budget is tight.
- **Review notes open (non-blocking):**
  - review-c2 MINORs: the coax bend radius in docs says 5.9, paths json says 4.7; whip near the handle; inner-wrench sweep at 10a not done.
  - review-frontstack MINORs left for later: S6/S7 standoff notes, the end-plate unused taps note.
- **`issue retitle ID "title"`** now exists (ops, 5 Dec).
- **Untracked ops files** in the repo root (`.ops-*.txt`): leave them (ops' messages, not to be committed).

## 2026-12-17: MB-41 control-board diagram (done, in review)
- Deliverable: docs/control-board/control-board.pdf (+ .md), figures in docs/control-board/fig, sources in docs/control-board/src (cdraw.py = schemdraw helpers + geometric netlist check + label placer; figs.py = f01-f15; overview.py = f00). Needs a venv with schemdraw 0.23 + matplotlib; bms.json is the parsed KiCad netlist (rev C1, schematic commit 0521f8e7).
- Rebuild: python figs.py (prints NETLIST CHECK: PASS), python overview.py, then ~/bin/md2pdf control-board.pdf control-board.md.
- Sent to Chris 17 Dec (SendUserFile) and posted on MB-41; MB-41 state review.
- Known cosmetic leftovers: page 1 short (overview is a full-page portrait figure); spark-gap symbol in f15 is a plain gap.
- **17 Dec ~17:40 (after lean night):** MB-39 fresh renders done. render_tower17_plain.py now: every labelled view uses numbered markers; key in a band below and title in a band above the render (never over the model); empty background rows trimmed; JPG keeps aspect. Run with `heavy-run xvfb-run -a ~/.venvs/cad/bin/python render_tower17_plain.py hero rear top strip section conn harness` (plain `python` lacks pyvista). PDF: versions/v17-option-d/renders/pdf17/renders-17dec.pdf (PNG copies there are untracked, regenerable). Posted MB-39 (review). Scratch cleaned per ops; the control-board diagram venv was deleted: to rebuild figures, `python3 -m venv v && v/bin/pip install schemdraw==0.23 matplotlib` then run docs/control-board/src/figs.py.
- **Files sent to Chris 17 Dec:** docs/control-board/control-board.pdf (MB-41, SendUserFile); renders-17dec.pdf (MB-39 post).

- 18 Dec: PCB-33 harness renders for pcb (11 PNGs, versions/v17-option-d/renders/harness/, script cad/render_harness17.py, commit 5e2357f0). pcb folds them into its PCB-33 write-up; nothing open on my side.
- 18 Dec: MB-43 harness pinout report (docs/harness-pinouts/, rebuild: ~/.venvs/cad/bin/python docs/harness-pinouts/src/build.py; reads pcb make_sheets.py live and asserts the board end against bms.json). Sent to Chris (SendUserFile and MB-43). OPS-3 was the same issue filed under ops by mistake: closed, ops told.
- 18 Dec: MB-44 crimp rundown (docs/harness-crimps/, build: ~/.venvs/cad/bin/python docs/harness-crimps/src/build.py; photos and tools.json from a sonnet helper, 18 Dec prices). Pick: Chris builds C02-C04, C06-C09, the vendor keeps C15-C17. Corrected: the 10 AWG rings were settled 12 Dec (C11/C13 PN10-56R-D, C12/C14 Klauke 41R8; pcb maker_rules.py, sheets catch up at rev X). Sent to Chris (SendUserFile and MB-44).
- 18 Dec: Chris narrowed W1 (MB-44): the vendor builds the Mini-Fit/JST cables (C02, C04-C09, C16 with stripped outlet ends); Chris builds C03, C10-C15, C17 (C03 and C15 are my default). pcb told, redoing the PCB-30 drafts. Build order now has continuity and 500 V insulation tests in place of the vendor hipot. Open: the Klauke 41R8 has no North American stockist (UK Rapid/Bürklin); no NA equivalent (only 8 AWG 90° lugs, barrel too big); pick: buy 41R8 from Rapid UK, 10 pcs, posted on MB-44.
- 18 Dec: node B straight-ring solid check (cad/checks/nodeb_pn10_straight.py, log next to it): one PN10 fits at 315-345 deg, no clear pair, so the two Klauke 41R8 stay. Chris asked for the vendor price for C12-C14 instead of home-build tools; pcb added C12, C13, C14 as priced extras (1/2/5 sets, 41R8 sourcing question) to the rev X drafts (a95339bb), drafts go to Chris on PCB-30; prices will come to MB-44. Pick if the price is near USD 50-70/set: the vendor builds C12-C14.
- 18 Dec, orderability gap audit (rev X sheets): ready = C02, C04, C06-C09, C16 (vendor), C03, C15, C17 (home). Gaps: C05/C10/C11 relay side pull and FASTON MPNs QC18/QC10 (teammate main-battery-relay-faston, opus; shut it down when it reports); C10/C12 ferrule fit in the NPB-360-12TB terminal unread (sonnet helper); C13/C14 inverter TB1 to check on the unit (Chris builds, cuts at assembly).
- Parked (ops 18 Dec): rename the helper session "Charger relay FASTON side pull fix" to main-battery-relay-faston once Chris has signed claude.ai back in on host Chromium (device verification; agents never sign it in).
- 18 Dec: 41R8 effectively unavailable (Rapid back-order 8 Jan, Bürklin 0/5 wk, Heamar unconfirmed). Next CAD job after the relay fix: move C14 (P4) to another load-side negative landing so node B carries only C12 on a straight PN10-56R-D at 315-345 deg (cad/checks/nodeb_pn10_straight.py); then reroute, run_tower17, clearance_v17, assembly_v17, review, tell pcb (rev Y). Posted on MB-44.
- 18 Dec: relay helper stopped on Chris's word ("has done fucking nothing"); its findings: CAD relay was wrong vs TE V23134 Rev 0217; only fit is front under deck 2 (ear on deck-1 screw), where AC_SENSE would be 290 mm > W3 178. Decision MB-45 (A drop AC_SENSE with 30-min probe and button / B waive W3 / C other relay). Wall, rear corner, notch-column bracket, deck-2 top all fail.
- 18 Dec: relay helper main-battery-relay-faston has shut down (no longer reachable); the parked session rename is moot.
- 18 Dec ~16:30: MB-45 reasked with renders (versions/v17-option-d/renders/relay/, cad/render_relay_front.py). Options A front without AC_SENSE / B slide charger 4 mm forward (CHG_X0 -126 to -122) so relay fits beside TB, pick / C waive W3. Waiting on Chris; ops: nothing new after 17:50 until usage reset.
- 18 Dec ~16:40 MST: Chris chose MB-45 **B** (issue decided). Voxel check (scratchpad candB.py, occB.npz = occ with charger parts +4 x): relay fits upright, frame a=-y (ear to +y wall), c=-z (tabs down), T ≈ (-136, 66..68.5, 242..244); body x -149..-123. Blockers found: w_pe_lb (lid PE wire, z 288-292, y 76-82) at ear top; charger at -122 leaves 1 mm (use CHG_X0 -121/-120 if front room: plug_c13 x 56.7-92.7 moves). To do: tower17.py CHG_X0, deck2_outline (-126,44) edge, RELAY/RELAY_SCREW_XY (screw now horizontal through +y wall at z ≈ T+40.9), relay model from real envelope, reroute w_p1a/w_p1b/w_h3_relay/w_h5/w_pe_lb, run_tower17, clearance_v17, assembly_v17 (nut reach from above), then tell pcb rev Y (C05/C10/C11, QC MPNs, AC_SENSE length). Paused for usage reset ~17:50 MST.
- 19 Dec (usage limit hit mid-design), MB-45 B findings, nothing changed in CAD yet:
  - Tabs DOWN fails W3: H5 cut is already 175 mm vs the 178 limit (docs/harnesses.md:205), and tabs down adds about 50 mm. So the relay must stand upright with tabs UP, as the old CAD had it.
  - Pose: frame a=-y (ear plate on the +y wall, T_y 68.5, plate face y 85.45), b=+x, c=+z. T ≈ (-137, 68.5, 273.9): ear bottom z 227, body z 249-273.9, tabs/plugs to 293.9.
  - Charger slide 4 mm (CHG_X0 -122) leaves about 2 mm to the body. Change the deck2_outline point (-126,44) to (CHG_X0,44).
  - Mount: M4 horizontal through a new hole in body_half_B (add next to the BOND_BODY cyl_y holes in body_half()), z ≈ 233, head outside, nyloc inside. The nut sits in the cave under the body (z 222-249, open from -y). Tool access is the open problem: socket along +y from the chimney (x -148..-122, y 44-55) or a ratchet with its handle up the chimney. Check posts_d2 (-143,28). Prove it in assembly_v17.
  - Pins ⚠️ (TE p.3 bottom view: rows "85 87" / "86 30"; 85-86 16.9, the 17.9 dimension): 30 (-128.05,64.3), 87 (-145.95,64.3), 85 (-145.45,72.7), 86 (-128.55,72.7). Coil wires at y 72.7 must turn to -y below z 302 (lid lip y>=72.8).
  - Reroute in harness17.py: P1a up the y 46-54 chimney on the +x side; P1b on the -x side to (-131,4,301); H5 ends at pin 30, top; coils from the tr list. plug_relay boxes are hard-coded at z 266-286: move them to 273.9-293.9.
  - Then run_tower17, clearance_v17, assembly_v17, flats17 (wall hole), and tell pcb rev Y lengths.
  - Scratchpad tools: /tmp/claude-1001/s/865490562701/scratchpad/candB*.py and occB.npz. These scans clip at the grid edge (X0 -166), so T_x < -152.8 is not checked.
- 19 Dec: MB-45 B modelled b0bb1862 (relay T (-141,68.45,273.9) tabs up, ear on +y wall M4 outside+nyloc, step 2c in assembly; charger -122). Checks all PASS, SCS 1904. Render versions/v17-option-d/renders/relay/relay_b_side.png (cad/render_relay_b.py). Open: footprint exemption SIDE_WALL in clearance_v17 (relay 2.4 mm past y 79) needs Chris; review subagent running; then pcb rev Y (P1a 117, P1b 245, H5 98, coils 90/108 routed).

- PCB-36 (pcb, antenna): if Chris picks D, main-battery adds a 59.3 mm rear-plate slot (8 grid holes joined in one row near the old jack node) and deletes the Ø8.3 hole, the Keystone 7687 washers, the bulkhead and the whip; pcb sends the antenna part and its keep-outs. Spacer questioned (best part is no part).

- PCB-36 option D: geometry kept in cad/pcb36_option_d.py (variant, not in the main model). Stopped 19 Dec: only the 93.5 mm antenna cable is stocked and no stocked U.FL jack-to-plug extension exists (pcb). A stays recommended.
- Label study (Chris, 19 Dec: boxed labels and numbered balloons both rejected): helper main-battery-label-study is mocking up ~6 styles and will post an issue. render_tower17_plain.shot now defaults to place_labels with a pad option; change it to the chosen style when he picks.

## Charger lead bends at the relay (MB-48, open, 19 Dec evening)
- Run h (full19h.log): no interferences; clearance, assembly and makers PASS. Bends: P1a 1.0 x OD inside (at 13 mm from pin 30), P1b 1.2 (6 mm from pin 87), A2 trunk 0.8; Chris's rule is 3 x OD centre line (bends17 gates only PE).
- Cause: relay tabs face +y toward the side wall; the receptacle back is at y 54.9 and the wall about y 77, so 22 mm of room.
- Flag receptacle found: Molex 0190060019 (10-12 AWG, insulated, DigiKey 7,365 at $0.90, drawing SD-19006-001 rev B: wire axis 12.98 from the tab mouth, barrel to 17.2 overall, exit in the plane of the tab width ⚠️ by view). Checked against the model; it doesn't fix this cleanly:
  - pin 30's tab is wide along z: the exit -z runs into deck 2 (pin 8.5 above it), so exit +z, then P1a needs a 180 deg turn of about R 12 (2 x OD CL);
  - pin 87's tab is wide along x: an exit +x hits pin 86's receptacle (x -126.8..-120.3, z 294-302.5), and an exit -x points at the fan.
- Next: re-think the relay orientation, or which tabs carry the 10 AWG leads (pins 30/87 are fixed by the relay; coil pins 85/86 carry 22 AWG). Start from deletion: can the relay sit where P1a or P1b runs straight?

## Klauke 41R8 design-out (Chris 19 Dec: "design out the crimp"), in progress
- Node B now takes two straight Panduit PN10-56R-D: C12 (P2) at 345 deg (bottom), C14 (P4) at 103 deg (top, +1.3). harness17 lugS(**PN10); bay17 nut_nodeB stack zb + 2.6.
- Deck 2: open notch P4_NOTCH (x -94..-86.5, from the shelf edge y -34 to -15.5) in deck2_outline; shelf tie TIE_X -88 -> -80.
- Check: cad/checks/nodeb_pn10_notch.py (+ .log): P2 330/345 and P4 60/105 clear at R 13.4; every pair clear.
- Run i: no interferences, clearance PASS; assembly FAIL (P2 over node B blocked P4's ring and the socket); P4 bend 0.5 x OD. Rerouted P2 along the front wall, P4 with two 3 x OD arcs, P1b's drop moved to x -118. Run j (scratchpad full19j.log) checks it.
- Still to do: read run j; harnesses.md node-B section (lines ~110-125, 168), harness-crimps src (lines 9, 129-130, 159, 166), hardware BOM (41R8 out, PN10 qty +2); post on MB-44; tell pcb C12/C14 sheet change (PN10-56R-D, new lengths). export_web17 labels done.
- Lid question (Chris 19 Dec): no lip; gaps 1.6 (wall nuts, flush), 3.9 (wall rings), 2.4 (lid leads), 4.1 (front ring). README step 15a added.
- ops 19 Dec evening: daily usage allowance reached; start nothing new until midnight.
