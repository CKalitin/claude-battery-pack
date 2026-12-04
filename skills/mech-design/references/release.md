# Phase 11: Release

## Work
1. Tag the commit (e.g. `v17-xxx`); the full-run log and summary from that commit.
2. Version folder: STEP, STLs or renders, DXF flats, BOM (made + hardware), harness drawings, assembly order README, decision table rows, review files.
3. Renders: fast renders for checking; the beautiful render only for milestones or when the owner asks.
4. Owner decisions: one issue per decision, every option already through phases 4 and 9 (manufacturable, reviewed). The release itself goes to him as a `review` issue with a summary line (what's done, what's open, what he needs to do), not as a permission question.
5. Update every open issue whose premise the release changed (reask, post, or close as superseded).
6. **Open risks block release:** every ⚠️ from phase 5a (loads, heat) and the earth path is closed, or the owner has accepted it in an issue with the bench test that will close it.

## Exit checks
- [ ] Tag, log and summary CLEAN for that tag.
- [ ] Review file for this tag with no open BLOCKER/MAJOR.
- [ ] No open load/heat/earth item without the owner's acceptance.
- [ ] Issues true: `issue lint --agent <you>` clean.
