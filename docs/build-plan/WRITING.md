# Rules for the section writers (working file, removed at the end)

Reader: Chris, an engineering student who solders and crimps well, alone at a bench, tired, holding only this plan. He has not read the README, and never needs to open another file. Bar: he could defend every line in a Tesla interview. He hates vague steps, padding, and small mistakes.

**Facts only.** Every number comes from the current design files. Put its source in an HTML comment on the same line: `<!-- src: docs/torque.md row 9 -->`. A number no source gives: leave it out, or write it with ⚠️ and what is not known. Your own engineering advice (how to hold a crimp, etc.) is fine, but never as a design number. Sources disagree, a step can't be done as written, or a part or tool is in no order: put it in your `ISSUES` list (reply), don't paper over it. Newest wins: README v17 (24 Dec) over older docs.

**Step format** (Markdown, exactly):

### 9.3 Power bay: contactor onto the plate
*README 5 · 15 min · live: nothing*

**Have ready**
- [P5] ×1 Contactor, Sensata GV141BAX (DigiKey)
- [J14] ×2 Disc spring M8, 18 mm outside (McMaster 91477A181)

**Tools:** torque wrench, 13 mm deep socket …

1. One action per numbered line. Short sentences. Say which way round, which face, which hole, how to recognise it.
2. **8 N·m** in bold where the nut is tightened, then paint a stripe.

**Check:** what to measure, where the two probes go, expected value, limit.
**If it's wrong:** symptom → no arrows; write "Reads open: …".
**Stop if:** only where a real stop condition exists.

- Part codes in square brackets come from `parts.csv` with ×count, only for parts that stay fitted or are consumed. Mark parts brought from an earlier step "(from 9.2)" without a code count. Never list one part's count twice across steps.
- Time is a human estimate for one person who hasn't done it before. Give one figure in minutes per step.
- "live:" says exactly which metal is at pack voltage and against what, in this step.
- Every step ends in something checkable. Say what "good" looks like, with a number or a visible fact.
- Recovery must be possible at that point in the build: say what has to come off.
- A picture that would really help: `![caption](fig/NAME.png)` plus a line in your reply describing the view and which parts to show and label. The figure helper makes it.
- Plain English. "+" only for addition, no "→", no text-character diagrams, no numbered balloons. Write "and" not "&". Say "the pack". Part numbers exact. No file paths, issue numbers, commit ids or agent names in visible text (sources go in comments). Units on every value.
- Public repo: no addresses, order numbers, vendor people. No distributor stock counts.
- Section starts with 2 to 4 sentences: what you have at the end, what must be finished before, total time, where you can safely stop.
- Don't write what other sections cover; refer by section number ("section 6, C15").

## Added 24 Dec 14:40 (from the review of the outline)
- **Why line.** Every step whose reason isn't obvious gets one line after the title line: `**Why:** …` (why it's done, or what fails if it's skipped). Same for a surprising number or order. He wants to be able to defend every line.
- **Gates.** At a point of no easy return write a gate step, titled `Gate: …`, with a table: check, how, limit, `reading ____`, and one line "Any box outside its limit: stop, and …". Gates: before the cells are joined (10), before the module goes into the shell (11, first step), before the main fuse goes in (12), before the first contactor close (12), before mains (12).
- **Second person.** Mark a step that needs one: `**Second person:** in the room, because …` or `holds …`.
- **One-shot parts.** Where a failed try uses something up (crimp, Kapton, tapped thread, adhesive, fuse, nylon screw, threadlocker cure), say so in "If it's wrong": how many spares the orders give, and what running out costs in days, if a source supports it.
- **Orientation.** Anything that can be fitted the wrong way round (cell, pin 1, flex, bar, strap, disc spring, relay, fan, diode, connector) gets a sentence "right way round: …", a check that catches the wrong way, and a picture request.
- **Dry run.** Section 10 starts with a rehearsal of the live steps with every stud covered or with stand-ins, tools taped, before any bar touches a cell.
- **Waits.** For each 24 h wait give what requires it (maker's text, our own rule, or an estimate) in the text, so that he can see which are firm. Never shorten one.
- **Spec limits for mains tests, bench supply, insulation tester, hot air, Powerpole crimper:** the tools aren't in an order yet. Name the tool, what it must be able to do, and mark it "not ordered yet".
