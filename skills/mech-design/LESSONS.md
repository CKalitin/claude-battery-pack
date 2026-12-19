# Lessons (mechanical)

Every correction the owner (Chris) has made on mechanical work, and the review findings that showed the same class of mistake. Read at the start of every session; the mech-review checklist is built from it. **Add a row in the same turn as any correction**, and fix the check that missed it, not only the part.

Format: **date, where** — his words (verbatim) — what went wrong — the rule — where the check lives now.
Sources: `decisions.md`, `docs/owner-requirements.md`, `docs/chris-taste.md`, `docs/v16-decisions.md`, `docs/v14-design-review.md`, `~/.claude/CLAUDE.md`, issues MB-1…MB-25, `docs/reviews/`. "No verbatim kept" means the rule is on record but his exact words were not saved.

## A. Manufacturability and review (the owner must never be the one who catches it)

1. **2026-12-02, MB-17** — "I don't see the bend at the bottom, is this actually manufacturable?" then "GOOD CATCH?!!?!! IT IS NOT MY JOB TO CATCH THESE ISSUES. YOU HAVE REVIEW AGENTS FOR THAT." (with Casey Handmer: "if they don't solve the problem and it escalates to you, it's going to be messy").
   - Wrong: the pack + busbar's bottom bend ran across part of the strip with no relief beside it (would tear/bulge). It was shown to him as clean because the checks only tested fit, and the reply said "Good catch".
   - Rule: every bend line ends at an edge or in a relief; nothing reaches the owner as clean, ready or for a decision without a fresh independent review; never write "good catch" — own it and fix the check.
   - Check: `cad/bendcheck17.py` rule 1 (positive control: the unrelieved bar fails); `issue ask/reask/state review --reviewed`; mech-design hard rules 3, 11; mech-review checklist §Fab.
2. **2026-12-02 22:22, MB-17** (recorded in ~/.claude/CLAUDE.md as 2026-12-03) — "No parts that can't be manufactured can be part of design trades like this. High level design where you haven't fully defined everything is fine, but at this stage when we're so close to ordering, ensuring parts are manufacturable before making decisions is critical. Record this."
   - Wrong: an option was offered before its flat pattern was drawn and checked.
   - Rule: near ordering, every option shown has its flat, passes the fab DFM (bends, reliefs, hole-to-bend/edge, minimum features) and an independent review. Early concepts only when labelled concepts.
   - Check: mech-design hard rule 5, phase 11; `references/decisions.md`; mech-review verdict "option manufacturable".
3. **2026-12-03, review pass 11 M1 (found by reviewer, same class as 1)** — relief drawn but only 1.85 mm past the bend line; SCS needs t + R + .02 in = 4.95 mm on 1/8 in copper. The pack − bar had the same partial-bend fault the owner caught on +.
   - Rule: relief depth ≥ t + R + 0.02 in past the bend line, width ≥ t (both SCS's rule); check every part of the class when one is caught.
   - Check: `bendcheck17.py` probes across the full relief depth on both sides of the line.
4. **2026-12-03, review pass 11 M2, M3** — the cell-7 stud hole (7.05 mm) and a tapped sense hole (6.6 mm) sat inside the bend's deformation zone (rule 8.0 mm for 1/8 in copper); body-half locating slots 3.1/2.65 mm from a bend (rule 6.0). `flats17` measured only the hole its author was thinking about, and was never passed the slots.
   - Rule: distance from the bend centre-line to the nearest edge of every hole **and slot** ≥ ½ die width, for **every** bend line on the part (including beside a line's extension past a relief).
   - Check: `bendcheck17.py` rule 2 (all holes and inner cut-outs); mech-review §Fab.
5. **2026-12-03, lid review M1 / rear-inlet review M1** — snap-in cut-outs cut at nominal + 0.2 close below the maker's +0.2/−0 window once powder-coated. Coat is .002–.005 in (0.05–0.13 mm) **per side**, so an opening closes 0.10–0.26 mm on its width or diameter. Ø3.5 lid holes for M3 finish Ø3.24–3.40 coated: below ISO 273 medium (3.4) and tight against the inlet flange's 40 ± 0.2 mm pitch, so Ø4.0 (finishes Ø3.74–3.90) was still the right call. (Correction 2026-12-04: the rear-inlet review and an earlier version of this row said 0.10–0.25 mm *per side* and Ø3.0–3.3; that doubled the coat.)
   - Rule: size every coated cut-out and clearance hole for the coated opening (nominal + 0.3 for a +0.2/−0 window; clearance hole drawn at the needed fit + 0.26 mm, with the pitch tolerance stacked).
   - Check: `references/fab-rules.md` coat rule; `fasteners17.py` table rows for coated parts; mech-review §Fab.
6. **2026-12-03, lid review M2** — coated lid 1.70–1.85 mm against an outlet latch range of 0.8–1.8 and a fixed-thickness inlet latch.
   - Rule: check every snap-in's panel range against sheet tolerance + 2 × coat; prefer ranged latches.
   - Check: `references/bought-parts.md` item 2; mech-review §Bought parts.

## B. Checks that lie

7. **2026-11-30, review passes 2–3 (D49)** — the contactor in the model was the wrong shape through two iterations, and every check passed: the checks compared the model with its own constants. Taste-file rubric (agent-written, `docs/chris-taste.md` line 72; not Chris's words): "a check that tests the model, not the part, is worth nothing".
   - Rule: model bought parts from the maker's drawing (page, rev); asserts from a second source.
   - Check: mech-design hard rules 1–2, phase 2; `fasteners17.py` tables typed from standards.
8. **2026-12-01, own run** — a hand-written grep skipped a stage and hid a deck-2 web FAIL; a passing run was reported.
   - Rule: verdicts only from the summary script; missing stage = NOT CLEAN.
   - Check: `cad/run_summary.py` (positive control: flags the old web FAIL); `cad/night.sh` renders only on CLEAN.
9. **2026-12-03, lid review B1 and lid review 3 B1** — the outlet body (with live FASTONs) was 1.76 mm from the bare pack + stud, and the inlet's L flag 0.06 mm from the contactor, yet the run said CLEAN: those parts were in neither the MAINS nor the LV set, and the interference threshold ignored the touch.
   - Rule: every conductive part belongs to a clearance set; connector bodies with live terminals are live; LED board, antenna, button, relays and contactor housings are LV. A part in no set fails the run.
   - Check: `clearance_v17.py` `MAINS`/`LV` sets (extended 2026-12-03); mech-review §Clearance (reviewer measures mesh-to-mesh itself).
10. **2026-12-03, assembly audit M12 and adversarial A2/m4** — the assembly check hid wires, ties and the flex from every rigid-part sweep (ALLOW), and two DEFLECT "proofs" described moves the flex can't physically make ("tail bent up and back over the rear plate top edge"); a `flex_ccs` prefix exempted the whole flex, not just the tail.
   - Rule: wires and flex are obstacles for rigid parts; every DEFLECT entry names a physically possible move for only the part meant.
   - Check: `assembly_v17.py` `DEFLECT`; `references/assembly.md`; mech-review §Assembly.

## C. Assembly and wiring

11. **2026-12-03, lid review 4 B1** — the inlet harness was to arrive vendor-soldered to the inlet with a moulded C13 on the other end; a snap-in C14 goes in from the front, so the moulded plug would have to pass the cut-out. Unbuildable.
    - Rule: trace every terminated end (moulded plug, lug) through every hole on its install path, in fitting order.
    - Check: `references/assembly.md` item 4; mech-review §Assembly.
12. **2026-12-03, lid review M3** — L and N 90° flag receptacles both set to exit +y; a flag exits in its blade plane, so N ran into L.
    - Rule: check each flag receptacle's exit against neighbouring tabs; use LH/RH flags.
    - Check: `references/wiring.md` item 4; mech-review §Wiring.
13. **2026-12-03, rear-inlet review M2** — the screw length disagreed between docs, and a nyloc's prevailing torque could use up the inlet flange's 0.5 N·m limit.
    - Rule: one fastener stack per joint, stock length, locking method that fits the maker's torque limit.
    - Check: `references/fasteners.md`; mech-review §Fasteners.
14. **2026-11-24 (v14)** — busbars through a tray with 1 mm clearance, + next to −: "could not physically install it"; the fix is distance: "plastic can tear".
    - Rule: separate + and − by distance (≥ 10 mm), pack copper to chassis ≥ 7 mm; check assembly, not just overlap.
    - Check: `clearance_v17.py` rules 1–2; `assembly_v17.py`.
15. **Undated (taste file; overnight brief not traced)** — "the wires look very ugly in CAD right now".
    - Rule: wires are splines with bend R ≥ 3 × OD, ties every 50 mm heads up (his "It Must Be Beautiful" post).
    - Check: `wire_router.py`, `bends17.py`, `ties17.py`.
16. **2026-11-30** — "Iterate on the flex PCB and my experience plugging in connectors. All runs should be minimal stress on corners and easy to plug in."
    - Rule: every plug seen from above, pull room, finger room, latch side; no closed slots to thread a flex through.
    - Check: `plugaudit17.py`; mech-review §Wiring.
17. **2026-12-01** — "I don't want anything on the wire, can we integrate into PCB? PCBs are easier to make than wire harnesses".
    - Rule: no inline fuses or holders; fuses on boards at the source; unfused runs ≤ 178 mm (W3).
    - Check: `references/wiring.md` item 3; harness lengths from `harness17.py`.
18. **2026-11-27** — "who makes these for me?" (harnesses); **2026-12-03** — "I can hand solder, I am compienent and hand soldered the HVC."
    - Rule: harnesses are vendor-built and tested (W1); hand-fitting board parts is a real option (no WQFN). Don't plan harness work for him.
    - Check: `references/wiring.md` item 7; mech-review §Assembly ("who does this step").
19. **2026-11-30** — "Yes the module must be constrained (obviously.)"
    - Rule: every sub-assembly constrained in six DOF by a named part; friction counts only with a calc at the governing load (see 46), and a test where the rule requires one.
    - Check: `references/interfaces.md` item 2.

## D. Layout, look and the envelope

20. **2026-11-27** — "We're setting the area as the top of the cells as the constraint, and you're not allowed to go above that."; "the cells are your limiting constraint … your control board has to fit around them"; "Be sure that you're not overfitting to what the previous Claude did".
    - Rule: everything above the cells inside their footprint (module incl. end plates, ≈ 312 × 158 mm); listed exceptions only by owner decision. Re-derive from the goal.
    - Check: `clearance_v17.py` rule 4 (x ±156, y ±79).
21. **v05→v06 (Nov 2026)** — "bus bars belong on top".
    - Rule: busbars on top; prefer busbars over cables. Check: mech-review §Look.
22. **v07–v08, 2026-11-27** — dead length in front of the cells removed as soon as he saw it; the empty rear end (fan + AC column, 91 mm; recorded as "Chris dislikes the empty rear end", no verbatim kept); "take two steps back… I want to solve this problem".
    - Rule: no dead space; when a fix is a trim, step back and re-derive. Check: mech-review §Look (dead volume).
23. **v14** — full rear hole grid (looks better); **2026-12-01, MB-13** — "the top bit of the fan doesn't have any holes behind it, right? I don't love this." and "Oh we have to make the case bigger? Bad, how about 80 mm fan?"
    - Rule: keep the full grid; a fan faces holes; never grow the envelope for a part.
    - Check: mech-review §Look and §Envelope.
24. **2026-12-01, MB-15** — "can we center the fan wrt to the back plate?"
    - Rule: what reads as centred must be centred; symmetry and alignment are checked in the fast render.
    - Check: D54 (fan at y 0); mech-review §Look.
25. **2026-12-03, MB-22** — "Rear plate must be as beautiful as the front! show me the renders for what your idea would look like"; "I'll be shipping to Canada btw, so this is your only option, decost without compromising the pack"; chat: "Black on both plates, go ahead".
    - Wrong: "leave the rear plate bare" was offered as a free saving; the cart had the front bare and the rear red while the renders showed both dark.
    - Rule: decost never compromises the look or the function; the quoted finish must match the renders; both plates identical.
    - Check: `references/cost.md` item 2; `decost-MB-22-2026-12-03.md` (private repo) ("Compromises → rejected" column); mech-review §Cost.
26. **2026-12-01, MB-12** — "All PCBs black btw"; "Ah also it looks like in the KiCAD renders they're green"; "These are still green?"
    - Rule: rigid boards black solder mask, flex orange, in every render set and every order.
    - Check: `render_blender.py` materials; mech-review §Look.
27. **2026-11-28** — "V16 look matters to me"; **2026-11-30** "Option D" (facets F = 15).
    - Rule: looks are requirements; keep the chosen facet look. Check: D45; mech-review §Look.
28. **2026-11-30, MB-1** — "can you put an accurate ESP32 model in the renders? right now it's a box".
    - Rule: visible bought parts are modelled from real geometry before renders go to him.
    - Check: `references/bought-parts.md`; mech-review §Look.
29. **2026-12-01, MB-14** — "Look, we can move compoennts on the PCB. Lets lock cnonectors first, then do the rest of component placement (by PCB! Not you). Your job is to insist on proper component placement, PCB is to route it and push back when required".
    - Rule: connectors locked first in the interface file; pcb places and routes; main-battery insists on placement that serves the pack.
    - Check: `references/interfaces.md` item 4; `spec/interface.md`.

## E. Parts and complexity

30. **v13** — 6 rods instead of 4, not worth 22 %; **2026-11-30** — "The most elegant design is the one that uses the most efficient method to achieve a goal. So min metal and fasteners etc for a given function."
    - Rule: the best part is no part; count metal, fasteners and unique parts per function. Check: mech-review §Elegance (taste rubric).
31. **2026-11-28** — "I'd like it screwed onto the rear plate" (fan spacer frame deleted).
    - Rule: every bracket is suspect. Check: mech-review §Elegance.
32. **v09** — "We're being a little silly here, let's just increase capacity, 8 cells!"
    - Rule: don't contort the layout to fit a part; step back. Check: mech-review §Elegance.
33. **2026-12-01, MB-11** — "This looks like a horrible safety thing they're made of aluminum why not G1 or G1 minor insulating layer mylar"; "I hate that you're adding complexity. Can we relax the requirement that made us come to the aluminum floor and corners? Would the v16 design have worked?"; "Is the cost of the corner brackets included in the send cut send budget? Why are they required?"
    - Wrong: bare aluminium tray and rails beside the cells were added for a load case without tracing the requirement or the cost; complexity crept in.
    - Rule: every added part states its requirement, its cost and what fails without it; bare chassis metal near cells needs a stated insulation path; when complexity grows, test whether relaxing the requirement works (→ D53 v16-lite).
    - Check: mech-review §Elegance and §Clearance.
34. **v14** — "NEVER FUCK UP YOUR REQUIREMENTS"; "holed into one idea and didn't step back".
    - Rule: re-derive from requirements each version; a requirement's ghost stays in the geometry. Check: `references/requirements.md` exit check 4.
35. **Early (CLAUDE.md working rules; no verbatim kept)** — purchased parts are never modified: no new holes, cuts or bends; fasten only through their own holes.
    - Check: mech-design hard rule 6; mech-review §Bought parts.
36. **Early** — "if SendCutSend can't do it, you're likely incorrect"; SCS order < $2,000 (sponsorship, 2026-11-27).
    - Rule: every made part from SCS or a catalog; bent parts quoted from DXF flats with bend lines. Check: `flats17.py`, `bom_v17.py`, SCS live cart.
37. **2026-11-30** — LED board near chassis: "We can solve this with a fuse on the GND, right? And follow good design principles on copper keep out around holes?"
    - Rule: fix by design (fuse, keep-outs, metal hardware), not tape or nylon. Check: mech-review §Clearance.
38. **2026-12-02, MB-16** — "How much is it? why not just electrical tape? Why is this a big concern? In case the 25 um wears away?"
    - Rule: size a fix to the risk; state the failure mode, its likelihood and the cost of each fix. Check: `references/decisions.md`.

## F. How to work

39. **2026-12-03, MB-18** — "You choose the push bottom … You source all parts! Why are you waiting? Just choose! Contactor coil, you own that". Also (taste file, undated; not in the MB-18 thread): "Why do you need my okay? Just do it."; "Don't ask me to make checks, just make the checks."
    - Rule: choose parts yourself with the reason written; ask only for money, passwords, speaking for him, physical actions, irreversible acts.
    - Check: `references/decisions.md`.
40. **2026-11-30, MB-7** — "what is your questions????"
    - Rule: every issue has a summary line saying what it is and what he must do; a question card stands alone. Check: `issue lint`.
41. **2026-12-01, MB-5** — "You can estimate stud height from the image and some geometry." / "I must see pixel counting to. Believe your estimates".
    - Rule: when a dimension is unpublished, estimate it from evidence and show the working. Check: `references/bought-parts.md` item 4.
42. **2026-12-03, MB-22** — "We can certainly find methods to decost. Look through the entire pack and find 5 or 11 or 200 ways to decrease the SCS cost."
    - Rule: search the whole assembly broadly before declaring a cap can't be met. Check: `references/cost.md`.
43. **2026-12-01, MB-15** — "When will i have a new set of battery design prelim renders? Not belnder obv, just the simple renders".
    - Rule: fast renders every iteration; the beautiful render only for milestones. Check: `references/release.md`.
44. **2026-12-01, MB-13** — "Only so this if I doesn't negatively impact control board design."
    - Rule: check each change's effect on the partner subsystem (pcb) before proposing it. Check: `references/interfaces.md` item 6.
45. **2026-11-30 (process lessons, mech-process.md)** — lock interfaces first; long rebuilds in the background; batch edits, re-route once; turns ≤ 45 min; every request in the ledger; report what was verified, estimated and unchecked.
    - Check: mech-design hard rules 12–13; `~/.claude/CLAUDE.md`.

## G. Added 2026-12-04 (skills review)

46. **2026-12-01 00:20–09:09, MB-11** — "The corner angles, and doesn’t friction cover it?"; "Ok for impact reasons I’m fine with it, but UBC Solar regs make us only withstand 5g, so would it actually be ok without them? Delete the part?"; "What’s the applicable formula reg?"
    - Wrong: the rails and angles were sized for a load case that wasn't traced to the governing regulation; the 5 g rule (Formula Student 2026 v1.1 8.4.B, which UBC Solar follows) was only found after he asked. The root of 33.
    - Rule: size load cases from the governing regulation, cited by clause, before adding structure. Friction counts only with a calc at the governing load (there: 0.133 needed for 5 g vs an unmeasured 0.2), and a physical test where the rule requires one (FS EV 5.5.12).
    - Check: mech-design phase 0 item 5, phase 5a (`references/loads.md`), hard rule 14; mech-review §Structure and thermal.
47. **2026-12-02 22:15, MB-17** — "Now, do a review of all your other work to see if you’ve done any other careless mistakes. Spin up a subagent, not you, obv we can’t judge our own work, to do this."
    - Rule: when the owner catches one error, a fresh reviewer audits **all** open work, not only the same class (that is 3's rule, and it isn't enough).
    - Check: mech-design hard rule 17; mech-review briefs "Audit of all open work", checklist §Docs consistency.
48. **2026-12-01, chat (request ledger, retired)** — "How do you know the battery module itself will be constrained well to the casing? … is it that tight a fit (bad)?"
    - Rule: every mating pair has a stated fit and a worst-case clearance from the tolerance stack; a hold that relies on a tight fit at nominal is a defect.
    - Check: mech-design hard rule 16, `references/layout.md` item 4, `references/fasteners.md` item 4; mech-review §Fits and tolerances.
49. **2026-12-01 (relayed by pcb)** — "2 weeks is super expensive, I want the battery complete in 3. Reevaluate."; **MB-6** — "If not definitive date, we don't buy from there".
    - Rule: phase 0 records the need-by date; every bought and made part's lead time is checked against it; a part with no definitive date is a named risk.
    - Check: `references/requirements.md` item 6, `references/cost.md` item 4; mech-review §Cost.
50. **2026-12-03, lid review 1 (found by reviewer) / D44** — the lid's earth path relied on SCS capping hardware before coat, and D44 still carries "⚠️ star washer through powder coat". Coat is an insulator; a mains-safety bond can't depend on a washer biting through it.
    - Rule: every PE bond on bare metal (masked area or capped PEM), path traced lug → every metal panel, bench bond test before mains.
    - Check: mech-design hard rule 15, `references/fab-rules.md` "Earth through coat", `references/checks.md` item 9; mech-review §Fab and §Clearance, earth.

## 19 Dec 2026: three hours of CAD work, nothing visible (Chris: "It looks like you've been spinning")
- The 3D page was gated on a CLEAN full build, and each 25 min full run surfaced one small failure (a syntax slip, a register row, a 0.8 mm fan-lead graze), so four serial runs published nothing. Rule: publish every build; checks report, they never gate visibility.
- Run the 1 min smoke check (parse + `run_tower17.py --fast`) before every full run; a syntax slip cost a whole run.
- Fixes reached for a new part each time (nylon spacer and wing nut, butt splices, Kapton tape); Chris deleted each. Rule: before proposing any fix, first ask which part can be deleted.
- Helper briefs bundled geometry, docs, checks and review into one delivery in a worktree, so nothing landed for hours. Rule: helpers land the geometry change first (merged, built, published), docs and review after.
- Too many threads at once (viewer, five review points, two helpers, issue writing). Rule: take one change end to end to the published model before starting the next.
