# Phase 11: Release

## Work
1. Tag the commit (e.g. `v17-xxx`); the full-run log and summary from that commit.
2. Version folder: STEP, STLs or renders, DXF flats, BOM (made + hardware), harness drawings, assembly order README, decision table rows, review files.
3. Renders: fast renders for checking; the beautiful render only for milestones or when the owner asks.
4. Owner decisions: one issue per decision, every option already through phases 4 and 9 (manufacturable, reviewed). Results for him to see: `review` state with a summary line.
5. Update every open issue whose premise the release changed (reask, post, or close as superseded).

## Exit checks
- [ ] Tag, log and summary CLEAN for that tag.
- [ ] Review file for this tag with no open BLOCKER/MAJOR.
- [ ] Issues true: `issue lint --agent <you>` clean.
