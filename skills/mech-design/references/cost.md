# Phase 10: Cost, BOM and live quotes

## Work
1. **Made-part cart priced live** in the fab's own tool from the DXF flats (bends, material, finish, hardware, qty), with the date. Scaled estimates are ⚠️ until quoted live.
2. **Caps:** the fab order stays under the project's cap (main-battery: SendCutSend under the $2,000 USD sponsorship cap, shipped to Canada); shipping and tax to the delivery country included. If over, find savings that **don't compromise the pack** (no uglier rear plate, no hand work by default); list each saving with its effect, and reject the ones that compromise. Tell the owner an overrun in an issue with the numbers; he may accept a stated overrun (main-battery, MB-22: "I'm fine with paying ~100-200 if we can't get more cost down"), so the cap is hard until he does.
3. **Hardware BOM:** every fuse, block, fastener, washer, nut, standoff, threadlocker, film, lug, consumable with spec, one supplier link that ships to the owner, unit price, qty + spares, total, ⚠️ flags.
4. **Lead times:** dated price, stock and lead time for every bought and made part (fab turnaround + shipping + import) against the need-by date from phase 0. No definitive date = a named risk.
5. Never pay or place an order; the owner orders.
6. **Decost loops back.** Any part changed for cost re-runs phases 4 and 8 (flats, DFM, full run) and gets a fresh `mech-review` before it goes to the owner or into the cart.

## Exit checks
- [ ] Live cart total with date; cap met or overrun in an issue.
- [ ] Hardware BOM complete and reviewed.
- [ ] BOM generator re-run after any made-part change.
- [ ] Lead-time table vs need-by date.
- [ ] Every decost change re-checked (phases 4, 8) and reviewed.
