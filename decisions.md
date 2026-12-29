# Decisions: Chris's requests and decisions that still matter
Newest first. Each entry gives the date, his words, and what was done. Ellipses mark words left out. Standing rules (goal, SendCutSend, sourcing, colours) are in [`docs/owner-requirements.md`](docs/owner-requirements.md). Design choices with their losing options are in [`docs/v16-decisions.md`](docs/v16-decisions.md) (D1–D61). Each MB issue holds the full thread. The old request ledger is retired: its rows that still matter are below.

## 2026-12-29
- **No oscilloscope and no scope tests** (MB-56): "I don't really care if how fast the pack switches off so long as it does switch off voltage spike is something we can solve for in the design itself. You just have a TVS diode. Did you add that? I don't want to do these tests"
  - Dropped: the contactor's coil spike and all switch-off timings on the bench. Kept, without a scope: after a forced crash or hang the output must go off by itself.
  - No external TVS across the contactor's coil: the GV14 has its own suppressor and its maker forbids a diode there; the two series FETs are 100 V against about 70 V expected, and the self-test checks each one at every start, on request and after a cleared fault, not before every close (`lanes/pcb/bms/design/parts/gv14-driver.md` 8a, with the paper check of a higher kick). Instead of the kick measurement: the real contactor switches five times on the bench, then the self-test must pass. firmware widens waits that relied on measured times.
- **No new bench supply: every test must work at 5 A** (MB-56): "I'm not buying new power supply five amps must be enough". The Korad 10 A supply (CAD 317.43) is dropped; tests written for 10 A are rewritten for 5 A.
- **No insulation tester** (MB-56): "Insulation tester. Holy shit, I don't think I need to do that. It's fine".
  - What is lost: the early warning of a mains wire that nearly touches the case (damp flux, burnt insulation). Instead: an ohm check on 20 MΩ or higher, a look at every joint, mains to pack copper added (the 500 V test never covered it), and the pack's inlet only in a GFCI outlet, every time (build plan 3.6, 12.18, 13.7). A GFCI in the wall doesn't watch the inverter's outlet: there the slot-to-earth reading of 13.6 is repeated after every lid opening. Fresh reviewer, 29 Dec: accepted with these changes.
- **Tools they own** (MB-56): hex keys, heat gun, wire stripper, multimeter, flux, Phillips bits, scissors, soldering iron, bench supply up to 5 A. No Powerpole crimper, no flush cutter (stripper's cutting edge or nail clippers instead). Paint marker dropped: any permanent marker.
- **No email to Blue Sea about the main fuse's temperature limit** (MB-59): "Decision: B", which read "Don't send: the tests keep my guess of 85 °C for the block's plastic".
  - Blue Sea publishes no temperature limit for the 5189 fuse or the 5191 block. The temperature run keeps its stops: 100 °C on the metal joints, 85 °C on the block's plastic, both ours ⚠️.

## 2026-12-24
- **Two cut parts changed for the one-evening build order** (agent's choice, 23:10): the pack − bar's M8 hole is now a slot 8.6 × 9.8 mm, and deck 1's window for the + flange is 1 mm larger. The wired unit needs about ±0.9 mm of sideways room to land on its bolts; it had 1.05 and 1.1, now 1.65 and 2.1.
  - Tried and dropped: a 10.0 mm slot (the shunt could come within 2.89 mm of the side wall in the worst case, floor 3.0; 9.8 leaves 3.02), a round 10.6 mm hole, a slot in the strap's foot, and trims on the riser window and + flange (already 1.5 mm).
  - Rule made: when a hole becomes a slot, the worst-gap script must read the slot's play from the model. It still had the round hole's and passed a part that failed.
- **What he takes off the build list, and his own estimate** (chat, 21:52, dictated): "Open and count parcels. I do that on my own anyway. Inspect and measure the cells. I already did that."; tests of charger, inverter, fuses and fan: "I can't do that without the goddamn equipment"; "copper shell power bay both decks that's like two hours of assembly", "cell module yeah that's like another two hours", decks and bay into the shell and wiring "two hours it's fine", mains and lid "like two hours", first power and cleaning up "like half an hour".
  - Parcels and the cell inspection don't count as build time. The eight cells are still metered once right before the bars go on, because a turned cell is a dead short.
  - His sum is about 8.5 h; the untimed independent estimate for the same groups is 23.9 h of work shared by two people. The first real timing decides.
- **The wired unit (deck 1, power bay, deck 2)** (chat, 21:52): "Yeah, redesign and having the decks and power bay as one unit is pretty interesting. Tell me more about that. Give me some diagrams". Interest, not yet a decision. Pictures: `docs/build-plan/one-night/evening/fig/`.
- **Charger and inverter stay inside the pack** (chat, 21:34): "What the fuck? They sit inside obviously? Why ask such a stupid question. Reevaluate your entire thought process."
  - Asked in error: it was already a requirement. Rule: a fixed requirement is never offered as a trade for build time. Outside version dropped.
  - His one-night requirement stands and isn't met yet. A fresh first-principles study runs since 21:37; the SendCutSend order waits for its first answer.
- **Decided by ops as safe defaults, not by Chris (21:37); he can overrule them:** 40 A in firmware until the temperature run has passed, then unlocked in steps (MB-60, option A); every charge stops after 8 h, EVE's limit (MB-61, option A); parts for an 8-way shunt plug and for home-made power leads go in the DigiKey cart instead of asking.
- **In-depth build plan, started** (via ops, 14:25): "Yeah, battery build plan. Have it go really deep into depth on the entire battery build plan for every single thing that I will need to do. This has to be extremely in-depth. You hopefully know a bit of my taste, so you need to be reviewing its work to make sure it's extremely in-depth."
  - Goes to `docs/build-plan/`. ops reviews it for depth before Chris sees it. Follows his earlier request for a one-evening plan (below); the 24 h retorque waits and the late boards decide whether one evening is possible.
- **Front panel: dots instead of the charge bar, and the gap at the top left cut too** (chat and MB-57): "I thought a while ago I decided to lead the bar on the top of the front panel and replace it just with dots Is that not true"; "Also, why are we missing off a hole for an LED in the top left"; "Option A, dots gap filled is what I go with."
  - Replaces "keep the charge indicator horizontal bar" (MB-34, 4 Dec). No earlier message removing the bar was found.
  - The slot became 21 round holes over the same 21 LEDs. The hole at node (32, 1) has no LED (LED-board plug pin 1.2 mm away, board already ordered) and stays dimmer.
- **Two torque drivers instead of the Wihas** (agent's choice): Multicomp MP014810 (0.1–1.2 N·m) and MP014811 (1–6 N·m), Newark, CAD 298.92. The Wiha 36850 has a 9-week lead and the pair costs CAD 662.52. Tried and dropped: only the small one with both M4 earth nuts at 1.2 N·m; the module rod nuts need up to about 5 N·m.
- **Not bought** (agent's choice): black film tape (Kapton in hand does it), Loctite 222 (243 does it), stainless 22 mm fallback standoffs (aluminium).
- **Check everything overnight, then beautiful renders** (chat): "Overnight also please make uh really beautiful set of blender renders for everything that look fairly final only after you finish everything else though Also, since you'll be running overnight, the extremely important thing is that all checks are good and that this battery is completely orderable and will have no issues nothing missed, nothing missed, nothing missed. Ensure that everything is checked over many times. We have the tokens. ... check everything spin up sub agents THE whole nine yards"
  - Order of work: last two wires, five independent reviews side by side (orders, cut parts, fit and fasteners, power and safety, connectors and boards), fixes, final check round, a second round of fresh reviews on the finished CAD, then the Blender set.
- **No more cell measurements** (chat): "I think you'll be fine without having it just con stay with the slots. You don't actually need a photo of the caliper caliper fully closed. ... I'm not gonna redo all the measurements. Okay and I'm not gonna clamp them. You have all the information you need"
  - The slots stay as they are. Design uses the eight caliper readings (sum 291.4 mm). The requests for a closed-caliper photo, clamped length, stud distance and terminal widths are withdrawn, and so are the inverter checks as something needed before ordering.
- **Inverter earth pin tested by Chris** (harness chat, posted on MB-52): "I got no continuity from the pin closest to the M5. for the JST connector and I got continuity to the shell so positive and negative are not connected to ground."
  - C16 keeps its earth wire. Resistance check passed the same day: "from pin 1 to both black or red terminals, I'm getting about 6 mcaohms", read as 6 MΩ (limit 1 MΩ).
- **Busbar taps** (pcb chat, relayed in `lanes/pcb/flex/design.md`): "it's like half a millimeter, right? It doesn't matter". Moved halfway to the flex holes anyway, since the busbar files are exported again for the slots.
- **Wi-Fi antenna on the top** (chat): "Can we put the Wi Fi nub on the top instead of out of the side put it in a convenient location on the top? I think this would look much nicer"
  - Planned: same stub, jack, 300 mm cable and nylon washers, on the lid at (x 56, y -47): in line with the wake button (x -120) and the SB175 (x -32), at the same 88 mm pitch. Stub top z 370.9, 20.4 mm below the handle tops. Rear-plate hole goes, its full grid returns.
  - Fit-tested: nothing within 16 mm of the axis down to 38 mm below the lid (jack and cable bend need about 27 mm). In the CAD since 24 Dec with the coax route; the full check run and the Wi-Fi signal are still to do.
- **Final review before ordering** (chat): "I need you to do a final design review to ensure that there are no mechanical issues ... Give me a list of the risks. Give me a list of the things that we've already addressed." Two independent Opus reviews, then a report.
- **One-evening build plan, later** (chat): "a Build plan that will last one night and ensure that you are under the one night. One evening builds time limit. This includes all work, including crimping and everything ... instructions for every single part, every single procedure ... We'll do that later".

## 2026-12-23
- **Deck 1 solid at its current height** (MB-49): "Decision: A". Studs measured from his photos (21 Dec, "I measured ~19 mm stud length"): about 15.2 mm above the terminal face.
  - 16 stud holes deleted; deck 1 is about 6 mm over the stud tips; run y CLEAN. Raising it 4.5 mm was tried and failed (run q).

## 2026-12-22
- **Docan busbars** (chat): "are you sure the bus bars are unsuitable?" Answered: about 15 × 1 mm, roughly 55–75 A, against 210 A continuous and 500 A for 30 s; SCS copper kept.

## 2026-12-19
- **Render labels** (MB-50): "I like columns and rows, those options. The text style should be like the columns where it's just like white text. It's not blown up with... I like outline, just simple text. The principle that needs to be followed is that path length from label to what it's going to is shortest. columns seems to do that slightly better than rows but rows has a better font style so combine the two and then make that a rule"
  - `cad/labels.py` is the only label style: plain white text, off the model, on the side that gives the shortest lines in total. Numbered circles removed.
- **Public history stays** (MB-51, chat): "Don't erase them. Keep those in the public repo."
  - No history rewrite or force-push. New sensitive files still go in the private repo.
- **Vendor prices may stay public** (relayed by ops): "Are vendor prices actually that sensitive? Can't they just stay in the main battery repo?"
  - SendCutSend prices are back in. Still private: invoices, bank details, order numbers, contact names and emails, personal and family details.
- **Wi-Fi antenna: the stub** (PCB-36, relayed by pcb): "Okay, let's do the stub".
  - Abracon PRO-EX-348 (Ø12 × 28 mm, RP-SMA plug) on today's CSI-RGFB-300-UFFR bulkhead jack. The cable, the Ø8.3 hole and the two Keystone 7687 nylon washers stay.
  - The P16 model and the rear render are to update after the restart. Signal check at first power-up, lid closed, against today's whip.
- **Design out the UK crimp** (chat): "Sorry, I meant design out the crimp."
  - The Klauke 41R8 (C12, C14), with no North American stockist, is replaced by two straight Panduit PN10-56R-D rings on shunt node B. No new part. The deck-2 notch for C14 was deleted on 20 Dec: at 3 × OD bends the wire goes round the shelf's rear end.
  - Status: done, MB-44.
- **Clean lid fit** (chat): "I want to have a very clean fit with the lid."
  - Measured: no part sits proud of the wall or the lid seat. The closest gaps are 1.6 mm (wall bond nuts, flush), 3.9 mm (wall rings) and 2.4 mm (the lid's own leads).
  - README step 15a: every earth lead points inward and down, and is tied, before the lid goes on.
- **Labels** (chat): "Yellow edge on black background for white text … the least data ink thing you could possibly come up with … I want like half a dozen different options."
  - Six options are on MB-50, waiting for his pick.
  - Earlier, relayed by pcb: no numbered circles placed on the part ("it covers up the fucking slot").
- **Wi-Fi antenna** (PCB-36, pcb's issue): "Give me a nicer CAD of this with the new labeling rules."
  - Renders of option A (28 mm stub on today's socket) are posted.
  - Option D is blocked: its antenna cable is 93.5 mm, and the BMS module's U.FL can't move on the board already in production.
- **The best part is no part** (chat, recorded by ops in every agent's rules): "every single decision you make that is a bad one, I delete … Earthwires shouldn't take 3 hours … it should take [no] more than 10 just to do the CAD."
  - Rule zero in `skills/mech-design` and `mech-review`: a deletion pass before any fix, and a "why no deletion" line for every added part.
  - Geometry is published first, marked "not checked yet".
- **Renders on small changes** (chat): "Why are renders gonna take an hour? … I asked for a tiny fucking change."
  - Renders now come straight from the current model. They no longer queue behind the full run.
- **Every build visible** (chat): hours of fixes were invisible because only clean builds were published.
  - `cad/full_run.sh` now publishes the 3D page on every run, with the verdict in the log.
- **Cell studs** (MB-49): "I'll have the cells in my hands in 2 days. Is this a suitable solution for you?"
  - Yes. Deck 1 is made solid once he gives the stud height, about 21 Dec. The SCS order (MB-31) waits for it.
- **Charger relay** (MB-48): "Why is the charger relay lifted up… Can't you just put it down on the bottom surface?"
  - The relay lies on its side on deck 2, its ear clamped by the deck-2 post screw (stainless M4 × 12). The wall bracket and tab are deleted (D61).
- **Parts** (chat): "delete the fucking part … Delete the part, delete the part."
  - The WAGOs are deleted: C16 L, N and FG are soldered onto the Qualtek 738W-X2/35 outlet lugs. No Kapton.
- **Lid earth** (MB-47): "I will never be able to take the lid off… so much wire… why 2 connections to the lid."
  - The PE splice moved onto a lid stud (TE 35605, four leads), with one chassis lead to the front stud. Earth wire went from 890 to 530 mm (D60).
- **3D viewer** (MB-46): "I'd like a 3D spinner on the project website for all of this … toggle on and off sub-assemblies … a section view … highlight wiring harnesses … toggle labels for everything."
  - Live at https://projects.ckalitin.com/p/battery/3d, from `cad/export_web17.py`.

## 2026-12-18
- **Who builds the harnesses** (MB-44): "crimping JSDs and minifits, I'm not going to do that. But crimping your splices, your rings, the high voltage stuff, C17 … C10 and C11, C12, C13, C14 … I'm completely fine with doing high voltage harnesses myself."
  - The vendor builds C02, C04–C09 and C16. Chris builds C03, C10–C15 and C17 (harnesses.md W1).
- **Harness pricing** (chat): "You didn't price the harnesses that we actually need … The power pole crimper, do I actually need to get the power pole crimper?"
  - Chris builds C12–C14. The tool list is on MB-44.
- **Reports** (chat): "make an issue with an explanation of all the wiring harnesses and pinouts for all of them with the report pdf". Done: MB-43.
  - Also: "I need a basic render / rundown of the crimps on both sides of each harness". Done: MB-44.

## 2026-12-03 to 2026-12-06
- **Maker installation rules** (via pcb and ops, 6 Dec): every bought part gets cited rows for the maker's installation rules (torque, bend radii, cutouts, keep-outs, crimp and mating), checked at every gate.
  - Lives in `docs/maker-rules.md`, checked by `cad/makers17.py`.
- **Inverter** (MB-6, 4 Dec): "Decision: Buy now."
  - NTS-400P-112 ordered by Chris at TRC; delivered about 12 Dec.
- **Mech skills** (4 Dec): main-battery writes a mech-design and mech-review skill pair. Done: `skills/mech-design`, `skills/mech-review`.
- **Fuse choice recorded** (MB-29, 4 Dec): "Why'd we choose those? … Is this answer recorded somewhere?" Done: `docs/fuses.md`.
- **Lid inlet** (MB-23, 3 Dec): "Decision: A. The part is 3 dollars? Yea option a." Schurter 6100-3 inlet, mounted from inside.
- **Burst rating** (MB-21, 3 Dec): "Decision: A." A burst of 300 A for 30 s, keeping the 250 A main fuse. The firmware caps at 300 A (D37).
- **Shipping and finish** (MB-22, 3 Dec): "I'll be shipping to Canada…decost without compromising the pack"; "Rear plate must be as beautiful as the front!"
- **Parts sourcing** (MB-18, 3 Dec): "You source all parts! Why are you waiting? Just choose!"
  - main-battery picks every part with a recorded reason, and Chris only pays.

## 2026-11-27 to 2026-12-02 (still in force)
- **Busbar step** (chat, 2 Dec): "Can we change this bus bar? We can eliminate some of the metal if the plane of the vertical step up is rotatated 90 degress". Then, on MB-17: "Decision: Build it."
  - Built in v17: the pack + bar rises straight off the cell strip.
- **Fan and air holes** (MB-13, 1 Dec): "Can we reopen the issue of airflow with the new fan? … I want to delete perforated PCB and potentially increase fan size". On size: "Only so this if I doesn't negatively impact control board design."
  - In chat: "You don't have to move the orange fan off to the side. Keep it in line with charger and inverter". A bigger case for a 120 mm fan: "Oh we have to make the case bigger? Bad".
  - Built: an 80 × 80 × 15 fan on the rear centre line, with no holes in the LED board or diffuser (D54).
- **LED board connector** (chat, 1 Dec): "Can we move the LED board connector to a better location? Right now it's quite far away".
  - On MB-14: "Lets lock cnonectors first, then do the rest of component placement (by PCB! Not you). Your job is to insist on proper component placement, PCB is to route it and push back when required". Connector positions are locked in `spec/interface.md`.
- **Module mounting, v16-lite** (MB-11, 1 Dec): "I hate that you're adding complexity. Can we relax the requirement… Would the v16 design have worked?" Then: "Decision: v16-lite".
  - The cell tray, top rails and corner brackets are deleted. The module stands on a flat G10 floor (D53).
- **Holding the module sideways** (chat, 1 Dec): "How do you know the battery module itself will be constrained well to the casing? We don't have screws on the sides and only two on the bottom … is it that tight a fit (bad)?"
  - MB-10: "Decision: Yes, corner stops". MB-11, where they press: "Decision: End plates". Four rubber bumpers inside the walls bear on the module end plates (D52).
  - Earlier (30 Nov): "if I laid the battery on its side, would it be fine or not?" Yes at 1 g, by calculation only. Drops are not analysed ⚠️.
- **Review of each iteration** (30 Nov): "Have a review agent that is optimized to think like me… go through each iteration".
  - Now the `mech-review` skill, with his taste in `docs/chris-taste.md`.
- **Shunt harness** (via ops, 3 Dec): "I already have shunt harness." C01 is never bought or quoted.
- The SendCutSend order stays under USD 2,000 (sponsorship). Every fabricated part comes from SendCutSend or a catalog. Bought parts are never modified. Busbars on top.
- "All PCBs black btw" (MB-12, 1 Dec).
- "I don't want anything on the wire, can we integrate into PCB? PCBs are easier to make than wire harnesses" (1 Dec): no inline fuse holders.
- The full list, with dates, is in [`docs/owner-requirements.md`](docs/owner-requirements.md).
