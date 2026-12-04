# Reviewer briefs (paste into a fresh-context subagent with the listed artifact paths)

Every brief ends with: "Use the mech-review skill (~/.claude/skills/mech-review). Judge every checklist line in scope PASS / FAIL / NOT CHECKED with counts. Findings as BLOCKER / MAJOR / MINOR / NOTE with location, rule and source, measured value vs limit, exact fix, and the check that should have caught it. End with a 'Not verified' list. Recompute every number yourself. Don't run the full build or renders; light measurement scripts on existing outputs are fine. Do not edit any design file; write your report to <path>."

## Gate review (any phase)
> Scope: <assembly/parts>, tag <tag>, mech-design phase <N>. Artifacts: STLs <dir>, flats <dir>, STEP <file>, run log <file> + summary, README <file>, decision table <file>, BOM/cart <files>, renders <files>, taste file docs/chris-taste.md, LESSONS skills/mech-design/LESSONS.md, datasheets <dir or links>. Walk the checklist sections for this phase.

## Fab-only (before a quote or an option goes to the owner)
> For each DXF in <dir>: bends, reliefs (width and depth), every hole and slot to every bend, webs, minimum features, taps/PEMs, coat allowance on cut-outs and holes. Read the fab's live rule pages and date them. Upload is not yours to do; say which part should be uploaded first and why.

## Clearance and live parts
> Measure mesh-to-mesh between every pair across the sets (+, −, chassis, mains-live, LV). First list every conductive part in no set. Report the 10 smallest gaps per rule with coordinates.

## Assembly and service
> Walk the README order. For each step, check the insertion path against everything installed before it, wires and flex included; audit every ALLOW and DEFLECT entry; trace every terminated harness end through the holes on its path; check tool paths and service removals.

## Adversarial
> Assume the run log lies. Find three faults the checks cannot see, and for each say which check would have to change and how to prove it fails on that fault.

## Decision options
> For each option in <issue draft>: is it manufacturable today (flat, DFM, fasteners, assembly)? Are its numbers right? Is anything lost that the option text doesn't say?
