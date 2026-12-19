---
name: mech-review
description: Independent review of mechanical design work (enclosure, sheet-metal and copper parts, bought parts, fasteners, harness routing, assembly order, cost) done the way an experienced mechanical reviewer would - from the artifacts only (STEP, STLs, DXF flats, renders, drawings, BOM, run log), recomputing every number from the artifacts and makers' datasheets, checking manufacturability against the fab's live rules, fit, clearance, tool access, assembly order and cost, and giving PASS / FAIL / NOT CHECKED per item with BLOCKER / MAJOR / MINOR findings. Use at every mech-design gate (as a fresh-context subagent), before any option goes to the owner, and before any order. Reviews write nothing to the design.
---

# Mechanical review

The agent that did the work is never the one that says it is good enough. The owner must never be the one who catches a basic error (Chris, MB-17: "IT IS NOT MY JOB TO CATCH THESE ISSUES. YOU HAVE REVIEW AGENTS FOR THAT."). A review is independent, evidence-based and complete for its scope.

## Protocol
1. **Fresh context, artifacts only.** The reviewer gets paths to artifacts and nothing else: STEP/STLs, DXF flats, renders, drawings, BOM and cart, the full-run log and summary, the version README (assembly order), the decision table, the owner's taste file (`docs/chris-taste.md`), `skills/mech-design/LESSONS.md`, and makers' datasheets. **Not** the author's conversation, reasoning or "what I changed" notes beyond a one-line scope. A new reviewer each pass.
2. **Scope first.** Name: the assembly and parts in scope; the commit or tag; the gate (mech-design phase); the criteria, each with its source (maker's drawing page/rev, fab rule page and read date, standard, owner rule with date, in-house threshold labelled in-house).
3. **Recompute, don't re-read.** Every number you report is measured by you from the artifact (mesh-to-mesh distance, DXF geometry, BOM line) or derived from a maker's datasheet you opened (cite page and revision). The run log is an input, not a verdict: a CLEAN run is checked for what its stages cannot see (parts in no clearance set, ALLOW/DEFLECT entries, sub-threshold overlaps, holes not passed to a check).
4. **Judge every item in the checklist** (`references/checklist.md`) for the scope: **PASS**, **FAIL**, or **NOT CHECKED** with the reason. Report the counts ("41 judged: 37 PASS, 4 FAIL; 6 NOT CHECKED: …"). An area with no evidence is NOT CHECKED, never fine.
5. **Rank findings:**
   - **BLOCKER:** can't be made, can't be assembled, unsafe (live clearance), or breaks an owner rule;
   - **MAJOR:** a wrong or rejected part, a check that is blind to a real fault, or a doc/BOM that would order the wrong thing; fix unless justified in the decision table;
   - **MINOR:** fix if cheap;
   - **NOTE.**
6. **Make every finding actionable:** where (part name, DXF and coordinates, README step); the rule and its source; the measured value against the limit with its direction in words ("1.85 mm past the bend line, 3.1 mm short of the 4.95 mm rule"); the exact fix (dimension, position, part number with dated price/stock link); and **the check that should have caught it** (existing script to extend, or a new one), with how to prove that check fails on this fault.
7. **"Not verified" list** at the end: everything you could not measure or read (blocked datasheet, a mesh sweep that didn't finish, a fab rule not re-read), each with what would settle it.
8. **The designer decides.** The author fixes or disputes each finding in the decision table; only the owner accepts a deviation from his rules. Re-review after any BLOCKER or MAJOR fix, by a fresh reviewer.
9. **Write nothing** to the design. Output: `docs/reviews/<topic>-<date>.md` (the author saves it if the reviewer can't write).
10. **Overall verdict on the first line of the report**, before anything else: `Verdict: RELEASABLE` or `Verdict: NOT RELEASABLE (n BLOCKER, n MAJOR open)`, with the scope and tag. The `--reviewed` gate and mech-design phase 11 read this line; never leave the verdict to be inferred from counts.

## How to run it
- **Spawn** a subagent (Opus, high effort; never Sonnet or Haiku) named `<agent>-review-<topic>` (e.g. `main-battery-review-lid`) with the brief from `references/briefs.md`, the artifact paths, the tag, and this skill. Shut it down when the report is in.
- **Never run the heavy full build** (`full_run.sh`, render sets) inside a review: review the artifacts the tagged run produced. Light measurement scripts are fine: load STLs with trimesh/vtk for distances, read DXFs with ezdxf, parse the log, run a single check script on existing outputs. Use `-I` and the project venv (`~/.venvs/cad/bin/python`). If something needs a rebuild to measure, list it under NOT CHECKED and say what run would settle it.
- **Fab rules** come from the fab's live pages (SendCutSend guidelines: bending, materials/processing-min-max, hardware, powder coating), re-read and dated in the report; if a page can't be read, use the repo's dated table (`docs/v16-decisions.md` SCS limits) and mark ⚠️.
- **Datasheets:** download the maker's PDF (not a reseller page) and cite page/rev; `pdftotext -layout` helps.

## What to check
- **Gate 0, the best part is no part (Chris, 19 Dec 2026):** list every part, hole, wire and step the change ADDS. For each, look for a "why no deletion works" line and try to delete it yourself: move or re-orient an existing part, or give an existing fastener a second job. A part added without that line, or one you can delete, is a MAJOR finding. The owner deletes these himself if the review doesn't.
`references/checklist.md`, by area: Fab (sheet, copper, G10, coat, earth through coat), Bought parts, Clearance, earth and envelope, Fits and tolerances, Fasteners and joints, Structure and thermal, Assembly and service, Wiring and plugs, Checks and run log, Cost and BOM, Look and elegance (owner taste), Docs consistency, Decision readiness.

## How reviews go wrong
- **Trusting the log.** CLEAN means the stages found nothing they test for. Find what they don't test.
- **Reading the model's constants as truth.** Compare with the drawing and the standard.
- **Checking only the feature the author pointed at.** Measure every hole against every bend, every live part against every LV part.
- **A scenario is not a bound.** Say why a case covers the scope.
- **An unpublished value:** both bounds, verdict at the pessimistic one, ⚠️.
- **Softening a verdict** because the effect is small. A rule not met is a FAIL; give the effect in the comment.
- **Bringing back a choice the owner already decided**, unless new evidence makes it unbuildable (then BLOCKER, with the evidence).
- **Missing the class.** When you find a fault, look for every other instance of the same class in the scope (pack − had the fault caught on pack +). When the owner caught the fault, the audit covers all open work, not only that class (LESSONS 47).
- **Taking friction or a load case on trust.** A load is held only if a calc at the governing load shows it; a heat source is fine only against the maker's derating.
