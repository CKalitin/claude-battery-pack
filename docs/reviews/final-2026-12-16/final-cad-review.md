# The pack passes every model check; four things to settle before ordering

You asked for a final CAD review of the battery pack before the orders go in. On 16 Dec I ran every model check on the current model once (242 parts, with the bumpers and edge-trim feet sized to the parts picked on 15 Dec). A reviewer that had not worked on the design then went through the whole assembly against the bill of materials and the makers' installation rules.

![Every clearance meets its rule](fig/clearances.png)

- **The model is clean.** No two parts overlap. Every electrical clearance meets its rule, with 0.2–0.9 mm to spare (chart). Every part goes in top-down in the written order, with tool room for every nut.
- **The SendCutSend cut files have not changed since they were locked on 4 Dec.** The 16 Dec run rewrote them with new timestamps only, and I put the 4 Dec files back. The order (MB-31, USD 1,903.55) can go as it is.
- **Four things need settling before ordering, totalling about USD 160.** Spare fuses USD 66.24, two SB175 contacts USD 83.10 (back in stock), the fan USD 8.81, and two WAGO lever connectors not yet in any BOM (about USD 2 ⚠️). Details in the next section.
- **Two checks are still open.** One is the solid fit check of the WAGO connectors in the lid. The other is 22 harness installation rules that pcb is closing with the harness vendors. Neither changes a cut part.

The new information compared with the 4 Dec release: the shunt's negative leads now land on Klauke 41R8 up-turned rings, and the bumpers, edge-trim feet and box-air temperature probe are chosen parts.

## Four items to settle before ordering

| Item | What is wrong | Fix | Cost |
|---|---|---|---|
| Spare MRBF fuses | The pack needs 3 fuses, and the plan was 3 spares as well. The Fisheries cart (MB-29) holds 3 in total, one of each. | Your call: add one 5189, 5177 and 5175 for spares, or run without spares. | +USD 66.24 |
| SB175 contacts (180BBS) | DigiKey US had none on 9 Dec. On 16 Dec it shows 40 in stock at USD 41.55, with a 12-week factory lead time if they sell out. | Add 2 to the DigiKey order now (MB-28). | USD 83.10 |
| Fan (Same Sky CFM-8015CF-130-301) | It was never priced or put in a cart, though its screws are already in the McMaster cart. | Add 1 to the DigiKey order (USD 8.81, 276 in stock on 16 Dec). | USD 8.81 |
| WAGO 221-412 lever connectors | They replaced the outlet-lead splices on 10 Dec but are in neither the BOM nor the CAD. | Add 2 to the harness BOM (pcb's next harness drawing revision), and to the CAD after the fit check. | ≈ USD 2 ⚠️ |

The only decision here is the spare fuses. Everything else is a cart line.

## Paperwork the reviewer found stale

These change no part and no order. I'll fix them in the documents.

- The fastener list in docs/bom.md §3a calls itself the single buy list, but it is older than docs/hardware-bom.md. Nine lines differ in length or count. The Bolt Depot and McMaster carts were built from hardware-bom.md, so the carts are right and §3a gets deleted.
- Three older lid notes still name the earlier inlet and outlet part numbers. The current parts are the Schurter 6100-3 inlet and the Qualtek 739W-X2/45 outlet.
- The CAD models the shunt bolt shorter than the bought M8 × 25, and leaves out the disc spring at the strap foot (about 5 mm). Both only make the real parts slightly longer in open space. I'll correct the model at the next CAD change.

## Still open, and what each waits on

- **WAGO connectors in the lid.** The 10 Dec fit was a rough 1 mm voxel map of an older model. The solid placement sweep crashed near its end on 16 Dec. The script is fixed, and the sweep runs after the usage reset (about 3 h of computer time).
- **Harness installation rules.** pcb's harness rules have 22 OPEN rows, including the Klauke ring crimp die and wire stranding. pcb closes them with the harness vendor. They change crimp tooling, not the CAD.
- **Two bench checks on real parts.** First, the charger-top bumpers are rated to 82 °C, so measure the charger top at full charge. If it runs above 75 °C, use silicone (McMaster 5781T113, USD 55.67). Second, measure the temperature probe's lead insulation: the crimp needs at least 1.30 mm.

The model checks prove fit and clearance in nominal geometry. They don't cover part tolerances beyond what the stack-up checks model, drops, or anything inside the circuit boards.

## Appendix A. Check results, 16 Dec

- Build: 242 parts, interferences none (run_tower17.py).
- Clearance (clearance_v17.py):
  - plus to minus 10.9 mm (rule 10);
  - pack copper to chassis 7.3 mm (rule 7);
  - mains to signal wiring and pack copper 6.2 mm (rule 6);
  - footprint above the cells PASS;
  - under the lid PASS (highest part 0.9 mm below);
  - fuse lift-out PASS;
  - rear float for swelling 2.8 mm PASS.
- Assembly (assembly_v17.py): every part swept along its insertion path, sockets on every nut, fuse lift-outs with every lead in place. OVERALL PASS.
- Sheet metal and copper:
  - bend DFM PASS (23 flats);
  - holes against fasteners PASS;
  - PEM bond joints PASS;
  - feature register PASS;
  - SendCutSend estimate USD 1,904, under the USD 2,000 sponsorship cap.
- Makers' installation rules (makers17.py): 60 rows. 43 PASS, 12 bench, 3 deviations you accepted, and 2 OPEN bench rows.
- Lead bends (bends17.py): the PE lead gate PASS. Plug access (plugaudit17.py): every plug 93–100 % visible from above.
- The run skipped the global wire re-route on purpose: a re-route moves every wire and breaks the cable ties. Wire paths are those checked on 12 Dec.

## Appendix B. Review and sources

- Independent review, 16 Dec: one blocker (SB175 contacts out of stock, now resolved), five major findings, eight minor. All are folded into the sections above.
- Stock and prices, 16 Dec:
  - DigiKey API: 180BBS 40 in stock at USD 41.55; CFM-8015CF-130-301 276 in stock at USD 8.81.
  - Fisheries Supply: MRBF fuses USD 22.08 each (cart read 4 Dec).
- Files:
  - versions/v17-option-d/clearance.txt
  - versions/v17-option-d/assembly-check.txt
  - versions/v17-option-d/claude_battery_pack_v17_assembly.step
  - docs/maker-rules.md
  - docs/bom.md
  - docs/hardware-bom.md
  - cad/checks/c16_wago_fit.py
