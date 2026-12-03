# What to do differently (lessons from the 2026-11-30 overnight run)

1. **Lock interfaces first**: envelope, mounting, connector spots (shortest wire runs). Then circuit/parts simplification, then detailed CAD, then routing wires or copper **once**, last.
2. **Model bought parts from the maker's drawing before anything depends on them** (file, page, revision). Cite each dimension; write asserts from a second source, not from the model's own constants. A check that reads its own input proves nothing.
3. **Say what a check covers.** "All pass" on model geometry is not "buildable". Add checks for: holes vs fasteners (clearance, square necks, tap drills, thread engagement), webs and break-outs on the DXF, datasheet dimensions, the supplier's live tool (upload one part early).
4. **Independent reviewer at the start, not the end**, with the drawings and owner's taste file; schematic as well as CAD. A fresh one each pass.
5. **Don't wait in the foreground.** Long rebuilds go to the background (heavy-run) and you work on the other open item. Batch geometry edits; re-route at the end of a batch, not after each edit.
6. **Keep the interface cheap to change:** one source file for positions; run the fast check before the full chain.
7. **Turns ≤ 45 min** so messages arrive. Status first.
8. **Every owner request goes in `docs/requests.md`** with its own words, a measurable done-test and a status, and is re-read at each checkpoint.
9. **Report doubt with the result:** what was verified on the real part, what is estimated, what no check looked at.

8. **Verdicts come from `cad/run_summary.py`, not a hand-written filter** (2026-12-01): a grep that skipped one stage hid a deck-2 web FAIL, and I reported a passing run. `cad/full_run.sh` keeps every line of every stage in `~/renders/full_run.log`; the summary lists every failing line, flags missing stages, and only then says CLEAN. Positive control: it flags the old web FAIL. `cad/night.sh` starts renders only on CLEAN.

9. **Options must be manufacturable before they are offered** (Chris, MB-17, 2026-12-03). Near ordering, every option in a decision gets its flat pattern drawn and checked (`cad/bendcheck17.py`, `flats17.py` DFM, fasteners) and an independent review before Chris sees it. Concept sketches are fine only early, and must be labelled as concepts.
