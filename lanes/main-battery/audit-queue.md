# Audit fix queue (model frozen at v17-audit-base while reviewers read it)
- pass-11 addendum: body tab relief width 0.80 = t/2 exactly -> REL_W 1.0.
- bendcheck17: add relief width, tab edges vs crossing bends, min flange / min flat size; prove each fails first.
## Partial findings from the 4 audit helpers (all stopped on usage guard ~06:36)
bought: NTS-400P-112 and NPB-360-12TB not in stock DigiKey (NTS-250P-112 in stock @ $121.92); GV141BAX $168.40 (BOM $111.07 stale); GV14 direction A1(+)->A2(-) to verify as installed; J7->CN301 20 AWG vs SXH-001T 22-28 AWG + full suffix (pcb); SB175 housing PN missing; V23134 rating unread; 5191 stud 5/16-18 (distributor); Schurter 6162.0156 for 1.5 mm panel vs lid 1.6+powder; ACPWRC-C13LR $35.82; MRBF 500 A/30 s open.
assembly: end-plate M4 nut pockets 2.9 mm vs ISO 10511 ~5 mm (only DIN 439 2.2 fits); deck-1 standoffs BOM F-F vs model M-F, 25.5 non-stock, stale docstring; fastener takeoff has no lengths; hold-down screws ~18.3 non-stock, no tool-access check from below, torqued screw clamps the floating rear slot.
sheet: chg_bracket 14x39 flat below SCS powder min 1x3 in; SCS doesn't mask taps before powder; M4 tap in 1.6 mm 5052 engagement; no countersinks under .125; G10 only .063/.125 black; fasteners17 +-0.06 tolerance may pass a PEM hole as M4 clearance.
copper: nothing yet.
- flex outline: copy lanes/pcb/flex/fan-study/flex_outline_dfm.json -> cad/flex_outline17.json (pcb DFM fillets, flex.kicad_pcb 8d907a96)
## assembly audit (/home/claude/reviews/audit-assembly.md) - to fix in batch
- B1 end-plate nut pockets: DIN 439 M4 thin nut 2.2 mm + threadlocker (no re-cut): rename NUT_H 2.2, BOM, torque.
- M12 DONE in checker (one-directional wildcard) -> next run shows rigid-onto-wire hits: fix each.
- M2 plate screws into 1.6 mm taps: switch to PEM/clinch nuts or rivnuts (check SCS hardware) - PE path.
- M3 head gap 0.5 mm above charger: add washer to model+BOM or lower heads; allow deck-2 sag 0.61 mm.
- M4 re-torque in built pack impossible: torque.md bench re-torque procedure + disc springs where G10 in clamp.
- M5 Docan stud nut torque: re-derive for M6 (not M4), locking (flange nut/Nord-Lock).
- M6 tolerance stack Z-strap/bay drop: enlarge holes / slot one end.
- M7 relay screw no nut; M8 LED standoff to end plate no fastener.
- M9 panel screws M3x4 -> >= M3x8; M10 rods 2 x 1 m (1303 mm) and tails +2 pitches; M11 charger foot M3 longer; M13 GV14 stud engagement (drawing).
- M1 fastener lengths table with stock buy lengths (report has them) into bom.md.
- minors: tool checks for ~70 fasteners; hold-down procedure in README; standoff M-F in BOM; README 4 deck-1 screws; torque.md PE lug front.
## Open after the lid-parts batch (2026-12-03)
- Button: gold-contact PV1 code (J208 is a dry circuit ≲ 0.15 mA, pcb). Candidates PV1F240BBG (gold per TME), PV1F240SG-M01; read E-Switch PV1 ordering table; tell pcb.
- NTS-400P: read the 12 V no-load / remote-off row in MEAN WELL's datasheet; send firmware the page.
- Lid bond jumper route (70 mm est.) + model; outlet tab thickness (Qualtek drawing silent).
## Lid batch, from review-lid3 (on b1139c6), still open after v17-lid2
- clearance_v17 LV set: add ledboard, antenna, button, contactor, relay (ledboard 6.2 mm from outlet).
- Lid bond lead gets the 150 mm loop like the other lid leads (pcb rev I: 230) - say so in lid-parts/README step 16.
- Stale /04 outlet text in CONNS comment / lid-parts M2 (now /45, 0.8-2.0 panel, no coat scraping).
- Inlet-to-coax minimum exactly 6.0 mm: add margin when re-routing.
- harness17: add C15 PE as its own lead (w_a1_pe: bundle breakout (151,53,285) -> splice barrel) and record the L breakout point (150,30,294.5) in the json for pcb.
- harness17: extend A1 (to L/N eyelets: N +11.2, L +25.2), C15 PE breakout (+6.8), A2/outlet PE to the -y splices (+22.2/+25.5), inlet PE to its eyelet (+11.3); tell pcb (rev N flags)
- GV14 stud joints (hwbom review J14): relieve the G10 bay plate around the 2 GV14 studs (~Ø19) so nut + DIN 6796 disc bear on copper, not G10; check stud engagement (stud ends 2.5 mm past the nut) and contactor-mounting.md stack; full run
- Fan: SameSky CFM-80CF datasheet rev 1.04 p.5: holes Ø4.5±0.3 (model Ø4.3), flange 3.0 mm, M5 self-tapping pan head 0.74 N·m: update fan model + torque.md

## Status 2026-12-04: done since: LV set widened, bond loop documented, /04 text fixed, w_a1_pe modelled, GV14 relief, fan Ø4.5 + torque. Still open: A2/outlet-PE paths to the -y splices (pcb flags 22.2/25.5, 6.8), gold button (no stock; rev D wetting cap), tool checks for ~70 fasteners.
- PE bond on the Matte Black plates (mech-design rule 15 / LESSONS 50: no star washer through coat): plates bond today only via star washers + chased tab threads. Fix: one SCS capped PEM flush stud (FH-M4) per plate + green/yellow jumper to the PE splice, bench bond test; re-quote SCS; full run; review
