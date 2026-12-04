# Phase 8: Automated checks

**Entry:** phases 3–7 implemented.

## Rules
1. **One full run, every stage, unfiltered log**, verdict by a summary script that lists every failing line and says NOT CLEAN if a stage is missing (a hand grep once hid a FAIL).
2. **Each check states what it covers and what it doesn't**, in its docstring.
3. **No check reads its own input.** Compare with typed tables from standards and drawings.
4. **Positive control for every check:** plant the fault (old bad version, moved hole, removed relief, unclassified live part) and show the FAIL. Record it in the docstring.
5. **ALLOW / DEFLECT lists are debts.** Each entry: which pair, why, the physical move, the reviewer who passed it. Prefix matches must hit only the parts meant.
6. **New part class → new set membership.** A conductive part in no clearance set fails the run.
7. **Order of runs:** fast checks off the source file first; then the full chain under the heavy queue (`heavy-run` in a normal slot for full CAD runs, ≈ 0.5 GB; `--alone` only for jobs over ≈ 6 GB such as big Blender render sets; ops 2026-12-04), in the background, while you work on the next item.
8. After any change, re-run all checks and explain every number that moved.
9. **Earth continuity:** a check (or a written trace in the review) that every accessible metal part has a path to the PE lug through bare-metal joints only; and a bench bond test on the built pack before mains is connected (lug to each panel, ≤ 0.1 Ω ⚠️ in-house).
10. **Loads and heat** (phase 5a) are re-run when their inputs change; their results are part of the run's evidence.

## Exit checks
- [ ] Summary verdict CLEAN on a log produced from the tagged commit.
- [ ] Positive controls on record for every check used.
- [ ] ALLOW/DEFLECT reviewed this pass.
- [ ] Earth path traced; bench bond test written into the assembly README.
- [ ] Phase 5a table current for this tag.
