# Reviewer briefs (paste into a fresh-context subagent with the listed artifact paths)

Every brief ends with: "Use the mech-review skill (~/.claude/skills/mech-review). Judge every checklist line in scope PASS / FAIL / NOT CHECKED with counts. Findings as BLOCKER / MAJOR / MINOR / NOTE with location, rule and source, measured value vs limit, exact fix, and the check that should have caught it. Put the overall verdict on the report's first line: 'Verdict: RELEASABLE' or 'Verdict: NOT RELEASABLE (n BLOCKER, n MAJOR open)'. End with a 'Not verified' list. Recompute every number yourself. Don't run the full build or renders; light measurement scripts on existing outputs are fine. Do not edit any design file; write your report to <path>."

## Gate review (any phase)
> Scope: <assembly/parts>, tag <tag>, mech-design phase <N>. Artifacts: STLs <dir>, flats <dir>, STEP <file>, run log <file> + summary, README <file>, decision table <file>, BOM/cart <files>, renders <files>, taste file docs/chris-taste.md, LESSONS skills/mech-design/LESSONS.md, datasheets <dir or links>. Walk the checklist sections for this phase.

## Fab-only (before a quote or an option goes to the owner)
> For each DXF in <dir>: bends, reliefs (width and depth), every hole and slot to every bend, webs, minimum features, taps/PEMs, coat allowance on cut-outs and holes. Read the fab's live rule pages and date them. Upload is not yours to do; say which part should be uploaded first and why.

## Clearance and live parts
> Measure mesh-to-mesh between every pair across the sets (+, −, chassis, mains-live, LV). First list every conductive part in no set. Report the 10 smallest gaps per rule with coordinates.

## Assembly and service
> Walk the README order. For each step, check the insertion path against everything installed before it, wires and flex included; audit every ALLOW and DEFLECT entry; trace every terminated harness end through the holes on its path; check tool paths and service removals.

## Structure and thermal
> For each load case in the requirements (governing rule and clause cited): find the load path part by part, recompute the calc or check the FE inputs (material, thickness, friction coefficient, boundary conditions) against their sources, and state the margin. For each heat source: dissipation vs the maker's derating at the cooling the pack actually gives. Anything resting on friction needs a calc at the governing load. List every case with no calc as NOT CHECKED and say what calc or bench test would close it.

## Fits and tolerances
> For every mating pair in scope (cut-out/part, hole pattern/flange, module/shell, tab/slot): state the intended fit, recompute the worst-case clearance from the stack (cut ±, sheet ±, coat 0.05–0.13 mm per side, bought-part tolerance, hole position), and FAIL any fit that only works at nominal.

## Earth continuity
> Trace protective earth from the PE lug to every metal panel and accessible metal part. At each joint: is it bare metal to bare metal (masked area, capped PEM installed before coat)? Is the masking or capping on the cart? Is a bench bond test in the assembly README? A star washer through coat is not a bond.

## Audit of all open work (after the owner catches an error)
> The owner found <fault> in <part>. Review **all** open mechanical work since <date>, not only that fault class: walk the full checklist across every assembly in <list>. Report every finding with the check that should have caught it.

## Adversarial
> Assume the run log lies. Find three faults the checks cannot see, and for each say which check would have to change and how to prove it fails on that fault.

## Decision options
> For each option in <issue draft>: is it manufacturable today (flat, DFM, fasteners, assembly)? Are its numbers right? Is anything lost that the option text doesn't say?
