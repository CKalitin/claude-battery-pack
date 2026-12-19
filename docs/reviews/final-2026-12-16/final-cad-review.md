# The pack passes every model check, and the cut order is ready

You asked for a final CAD review of the battery pack before the orders go in. On 16 Dec every model check ran on the current 243-part model. Two independent reviewers then checked it, one against the BOM and the makers' installation rules, the other against the SendCutSend order.

![Every clearance meets its rule, with 0.2–0.9 mm to spare](fig/clearances.png)

- **The model is clean.** No two parts overlap. Every electrical clearance meets its rule, with 0.2–0.9 mm to spare (chart). Every part goes in top-down in the written order, with tool room for every nut.
- **The SendCutSend order is ready to pay after three checks.** The 23 cut files have not changed since they were locked on 4 Dec. Before paying: open the guest cart and confirm 21 lines at [SCS price] and the bend previews. Know that parts arrive about 29 Dec to 8 Jan. With shipping and tax it comes to about [SCS price], inside your USD 100–200 over the cap.
- **Three cart lines to add, about USD 94.** Two SB175 contacts USD 83.10 (back in stock), the fan USD 8.81, and two WAGO lever connectors (about USD 2, price not confirmed). You chose no spare fuses (MB-40).
- **Two checks are still open.** One is the solid fit check of the WAGO connectors in the lid. The other is 22 harness installation rules that pcb is closing with the harness vendors. Neither changes a cut part.

The new information compared with the 4 Dec release: the shunt's negative leads now land on Klauke 41R8 up-turned rings; the bumpers, edge-trim feet and box-air temperature probe are chosen parts; and the model now carries the bought bolt lengths.

## Three cart lines to add before ordering

| Item | What is wrong | Fix | Cost |
|---|---|---|---|
| SB175 contacts (180BBS) | DigiKey US had none on 9 Dec. On 16 Dec it shows 40 in stock at USD 41.55, with a 12-week factory lead time if they sell out. | Add 2 to the DigiKey order now (MB-28). | USD 83.10 |
| Fan (Same Sky CFM-8015CF-130-301) | It was never priced or put in a cart, though its screws are already in the McMaster cart. | Add 1 to the DigiKey order (USD 8.81, 276 in stock on 16 Dec). | USD 8.81 |
| WAGO 221-412 lever connectors | They replaced the outlet-lead splices on 10 Dec but are in neither the BOM nor the CAD. | Add 2 to the harness BOM (pcb's next harness drawing revision), and to the CAD after the fit check. | ≈ USD 2 (price not confirmed) |

The spare fuses were the one decision. You chose none (MB-40: "shipping is like 2 days? I tihnk it's fine"), so the Fisheries order (MB-29) is the pack's own three fuses.

## The cut order is sound, and three checks remain at payment

A second reviewer went through the SendCutSend order on 16 Dec.

- **What passes:** the 23 cut files match the model and are unchanged since the 4 Dec cart. Quantities, finishes (Gloss Red body and lid, Matte Black plates), bend rules, bend directions, the 13 pressed-in fasteners and the powder-coat masking all pass. No change since 4 Dec touches a cut part.
- **Check the live cart.** The right cart is the guest cart in the server's Chromium, and nobody has opened it since 7 Dec. It should hold 21 lines totalling [SCS price]. Your signed-in account still holds 17 old lines ([SCS price]), and those must not be paid. I'll open the cart and check every line and bend preview when you say.
- **Delivery.** SendCutSend takes 8–16 business days, so parts arrive about 29 Dec to 8 Jan, after the 22 Dec target.
- **Cost.** [SCS price] plus about USD 19 shipping plus 12 % tax comes to about [SCS price]. A re-quote more than about USD 45 higher, or brokerage at the border, would take it past your USD 200.
- **Small extras.** Add deburring on the five flat copper bars, or deburr them by hand. Drill bus_A's M3 holes at 2.5 mm before tapping by hand.

## Stale paperwork changes no part or order

These change no part and no order. I'll fix them in the documents.

- The old fastener list in the BOM calls itself the single buy list, but it is older than the hardware list the carts were built from. Nine lines differ in length or count. The Bolt Depot and McMaster carts follow the hardware list, so the carts are right and the old list gets deleted.
- Three older lid notes still name the earlier inlet and outlet part numbers. The current parts are the Schurter 6100-3 inlet and the Qualtek 739W-X2/45 outlet.
- The CAD modelled the shunt bolt shorter than the bought M8 × 25, and left out the disc spring at the strap foot. Both are now modelled at their bought lengths, and every check still passes (16 Dec).

## Two checks remain, and neither changes a cut part

- **WAGO connectors in the lid.** The 10 Dec fit was a rough 1 mm voxel map of an older model. The solid placement sweep crashed near its end on 16 Dec. The script is fixed, and the sweep runs after the usage reset (about 3 h of computer time).
- **Harness installation rules.** pcb's harness rules have 22 OPEN rows, including the Klauke ring crimp die and wire stranding. pcb closes them with the harness vendor. They change crimp tooling, not the CAD.
- **Two bench checks on real parts.** First, the charger-top bumpers are rated to 82 °C, so measure the charger top at full charge. If it runs above 75 °C, use silicone (McMaster 5781T113, USD 55.67). Second, measure the temperature probe's lead insulation: the crimp needs at least 1.30 mm.

The model checks prove fit and clearance in nominal geometry. They don't cover part tolerances beyond what the stack-up checks model, drops, or anything inside the circuit boards.

## Appendix A. Check results, 16 Dec

- Build: 243 parts (the strap-foot disc spring added), interferences none (run_tower17.py), with the bought bolt lengths.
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
  - SendCutSend estimate [SCS price], under the USD 2,000 sponsorship cap.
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
