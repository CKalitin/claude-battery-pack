# Phase 2: Bought parts, modelled from the maker's drawing

**Entry:** interfaces locked to the extent the part's position is known.

## Work
1. Download the maker's drawing (not a reseller summary). Record file, page, revision and date.
2. Model every dimension that something depends on: body, mounting holes and their thread/clearance, terminal positions and sizes, mating envelope (plug body + pull + finger room), cable/lead exits and their direction, latch range (panel thickness range of a snap-in), cut-out size and tolerance (+x/−0), keep-outs the maker states, and any live conductive parts (FASTONs, studs) as their own zones.
3. Asserts in the build compare the model with the drawing table typed separately (second source), never with the model's own constants. A contactor once passed every check while being the wrong shape (D49): the check read the model.
4. Where the drawing is silent, give both bounds, flag ⚠️ and judge at the pessimistic one.
5. Model fasteners in every current-carrying factory hole.
6. Never plan a modification: no new holes, cuts or bends in a purchased part. If it doesn't fit, move it, choose another part, or change your part.
7. Flying leads and harness ends: who terminates them (vendor-built harnesses only for this owner) and whether the terminated end (a moulded plug, a crimped lug) passes every hole and cut-out on its install path.

## Exit checks
- [ ] Table per part: dimension → drawing page/rev → model value → ✓/⚠️.
- [ ] Asserts exist and are proven to fail on a planted wrong dimension.
- [ ] Live parts have their own named zones in the clearance sets.
- [ ] No modification of a bought part anywhere in the design.
