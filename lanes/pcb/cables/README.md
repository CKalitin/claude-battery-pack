# Cable assemblies for NextPCB (rev AI, 2026-12-25)

> **Rev AI is drawn (25 Dec) on main-battery's final routes (full CAD check clean, commit fc44f45f).** The vendors still hold older drawings: they get rev AI only when Chris approves. Nothing is ordered. ⚠️ Every route is from the model; nothing has been laid in the pack.

**Current quote package: `quote/harness-quote-AI.zip`** (built by `--quote`; the zip isn't in git): group A, the 8 released cables, and option B in `extras/`, the 8 home-built cables for a price only (Chris's one-night build, 24 Dec; whether they are bought is Chris's choice on PCB-30). Rev X: the vendor builds only the cables with Mini-Fit Jr or JST crimps: C02, C04, C06, C07, C08, C09 and C16 RELEASED for quotation (`quote/harness-quote-X.zip`, 1 and 2 sets). Christopher builds C03, C15 and C17 himself (HOME BUILD), and C10–C14, on final routes since rev AA (Chris, MB-44, 18 Dec: "crimping JSDs and minifits, I'm not going to do that. But crimping your splices, your rings, the high voltage stuff ... I'm completely fine with doing high voltage harnesses myself"). C16 now ships with stripped ends; the WAGO and G joints and the mains insulation test happen at lid assembly. C05 joined the vendor set in rev AB. Status: 8 ready for the vendor, 8 home build, 0 provisional, 0 blocked (C13, C14), C01 not ordered.

- `make_sheets.py` is the single source. It writes `sheets/Cxx.pdf` (all 17), and the upload bundle `all_cables.pdf` + `bom.csv` (16, C01 never included). Don't edit the PDFs.
  - `python make_sheets.py --budget`: quote-only bundle, every page stamped BUDGET QUOTE ONLY.
  - `python make_sheets.py --budget --quote`: also writes `quote/harness-quote-<REV>.zip` (RELEASED cables only: sheets, their BOM, `quote/README-quote.md`); refused unless every RELEASED cable passes chk_release.
  - `python make_sheets.py`: release bundle; refused (exit 2) while any cable is PROV, OPEN, BLOCKED or unverified.
  - Every run first plants one fault per check and proves it fires (selftest), then runs the checks; any failure stops the run (exit 1). Checks: terminal fit (AWG, insulation OD, solid vs stranded, mixed-gauge splices; both ends), current vs wire and terminal, one tolerance per wire (a note that disagrees with the Length column fails), W3 on the unfused taps, minimum length vs route, ring hole vs stud, FASTON receptacle size vs the part's tab (cited per tab), receptacle orientation (straight / 90° flag) vs what the model route demands (ROUTE_SRC, cited), flag receptacles on one part clear each other (TE C-520128 body + funnel + 25 mm of lead, both handednesses, ≥ 1 mm), summary text vs wire data (every length, flag direction and ring wire count stated in a cable's ends, notes or its row in the table below must match the wire data; superseded phrases and a README rev/status line that disagree with the code fail), mains wire >= 300 V + HIPOT note + LV separation, customer-solder ends (stripped+tinned: cited strip length, CHRIS AT … ASSEMBLY note, loose-parts lines, no vendor joint or pull test claimed), released cables (rev S, chk_release: a RELEASED cable must be release-ready, every wire an exact maker MPN, and no PROV / PROVISIONAL / BLOCKED / OPEN word on its sheet text, terminals, wire classes or BOM rows; planted faults: stray PROV note, PROV length, MPN-OPEN ring, class-spec wire), upload gate.
- Every sheet carries REV, date, git short hash (+mod if uncommitted) and a hash of make_sheets.py. Bump `REV` on every change.
- **Length datum** (on every sheet): housing mating face; ring hole centre; bare strip: stripped tip; FASTON receptacle tip; flag FASTON tab centreline; part leads as supplied (fan: where the lead leaves the body, vendor trims).
- **Tolerance:** the Length column governs; default +10/-0. B+ 162 -0/+5, LOAD+ 150 -0/+5, AC_SENSE 160 -0/+5, C17 w_pe_bf 125 -0/+5.
- **W3** (longest unfused wire, crimp to crimp, + board copper, limit 178): B+ 141.6 + 35 = 176.6; LOAD+ 125.7 + 31 = 156.7.
- **Wire classes:** UL1569 22/20 AWG 300 V 105 C (signal); UL1015 18 AWG 600 V 105 C (power taps, AC sense, mains); 10 AWG: CNC Tech 1332 FEP 300 V 200 C, OD 3.68 ⚠️ (distributor listing, to be measured) on C10-C14 (PP45 261G2-LPBK limit OD <= 4.45 mm; UL1015 10 AWG is 4.5-4.9 mm); fan's own UL1007 26 AWG.
- Lengths: main-battery's route between the sleeve mouths (harnesses.md 3b) + both terminals at their longest + at least 10 mm, rounded up; + 150 mm loop on lid leads. C04 is an adapter to a solder-sleeve splice; Chris cuts the GV14's own leads (rev M). "MPN OPEN" means the class is specified and the vendor proposes the part.
- The old `docs/harness-drawings/*_preCAD.pdf` must not be used.


## 2026-12-24 rev AH: lengths from the corrected model (released: main-battery's pack check is clean)

Routes: `docs/harnesses.md` section 3b, "Current routes, 24 Dec 2026". A length is the route, plus both terminals at their longest, plus at least 10 mm.

| Cable | Was, mm | Now, mm | Why |
|---|---|---|---|
| C02 LOAD+ | 120 | 150 | stud moved; unfused wire and board copper 156.7, limit 178 |
| C02 GND | 340 | 380 | new lane along the -y side |
| C03 | 140 | same | rear ring stays at -y: at +y its sleeve blocks the fan |
| C05 AC_SENSE | 150 | 160 | bare end 19 instead of 9.5, folded double so C10's push-on grips it |
| C06, C09 | 170, 110 | same | the corrected sockets still fit these lengths |
| C10, C11, C12 | 140, 320, 260 | 130, 390, 280 | new routes; bare strands in the charger's clamp, no ferrule |
| C13 | 310, one wire | 340 lower, 280 upper | one wire per inverter contact |
| C14 | 160, one wire | 170 lower, 290 upper | one wire per contact; the upper one ends on its own M4 screw |
| C15 L and N, earth | 320, 430 | 350, 460 | the cord leaves the plug sideways |
| C16 | 270 | L and N 280, FG 300 | corrected socket; the earth wire is longer, so it goes taut last |
| C17 chassis lead | 310 | 370 | must keep 20 mm more loop than C15 |
| C17 front bond | 110 | 125 -0/+5 | must stay slack while the front plate stands 32.55 mm out during the build |

- **C15's route is 147 mm, not the 106 mm in the table there:** the table leaves out 41 mm where the wires run side by side past the post (`cad/harness17.py`).
- **Ring sleeves are longer than modelled before:** 18.5 mm (M3), 19.3 mm (M4) and 23.3 mm (M8) from the hole at most (Panduit A41543 rev 15A). The wire can't bend before that.
- **C17's two front rings are the insulated PN18-8R-C,** so the red crimper does them and no bare-ring tool is bought.
- **C15's insulation test** runs three times: the cable alone (100 Mohm), with the charger on it (20 Mohm), and the outlet side with CN500 unplugged (100 Mohm). MEAN WELL rates the charger's input to earth at 500 V DC.

## 2026-12-24 rev AC: five lengths void (inverter sockets drawn in the wrong place)

- **Why:** main-battery found that its model had the NTS-400P's sockets in the wrong places, with the red and black pairs swapped in position. The inverter also rises 3.0 mm on spacers. Every route that ends on the inverter was measured to the wrong point.
- **Void:** C06 (170), C09 (110), C13 (310), C14 (160), C16 (270), and their route numbers everywhere on this page, older sections included. The old numbers stay only so that the vendors' quotes can be traced.
- **Not affected:** polarity, pinouts and parts at the inverter. The other cables don't end on it.
- **Next:** new lengths come only from main-battery's next clean CAD run, with the inverter lift and the doubled C13 and C14 in it. Then take the cable out of `VOID` in `make_sheets.py`.
- **In the script:** the five sheets are stamped LENGTH VOID, `bom.csv` flags their wire, and quote or release packages are refused while a length is void.

Socket centres, seen from above with the DC end at the rear (-x), in mm from the inverter's -y long edge. Checked independently on [MEAN WELL NTS-400P SPEC](https://www.meanwell.com/Upload/PDF/NTS-400P/NTS-400P-SPEC.PDF) (2026-03-26), p. 6, by scaling the page to the printed 100.5 mm width; the drawing's own tolerance is ±1 mm:

| Socket | main-battery | My reading |
|---|---|---|
| DC input, black pair | 15.1 | 15.1 |
| DC input, red pair | 22.7 | 22.7 |
| CN100 (fan) | 54.5 | 54.4 |
| CN301 (remote) | 63.5 | 63.3 |
| CN500 (AC out) | 78 | 77.6 |

**C09 (inverter fan) stays as drawn (24 Dec, main-battery 1864).** Feeding the fan from the contactor's coil line was proposed and dropped after firmware's review; the hold is off. The sleeve findings from it (80 °C fan leads, conductor totals by gauge) are in `docs/cooling.md`, last section.

**Rev AI (24 Dec, main-battery 1805): the lid earth stud moves to (123, 39) and takes four single rings.** Panduit PN18-8R-C, one per lead, 18 AWG; the shared TE 35605 splice is gone, so no crimp is made over the live pack. Final: main-battery's full CAD check is clean (1925, 24 Dec); drawn in rev AI.
| On the stud, from the lid down | Ring angle, from +x toward +y | Other end | Route | Cut (rev AH) | Slack |
|---|---|---|---|---|---|
| 1. C17 outlet earth | 238° | outlet G lug, soldered | 90 mm | 130 mm (120) | 21 mm |
| 2. C17 inlet earth | 69° | inlet PE lug, soldered | 86 mm | 130 mm (80) | 24 mm |
| 3. C15 earth | 291° | charger C13 PE screw, bare | 190 mm | 460 mm (460) | about 250 mm |
| 4. C17 chassis lead | 121° | front stud F1, PN18-8R-C, tongue −y | 145 mm | 400 mm (370) | 216 mm |

- Slack = cut − route − 19.3 per ring (recalculated ✓). C15's L and N have 189, C16's 198 (calc from the rev AH sheet), so if the lid falls the chassis lead goes taut after both.
- PN18-8R-C: 6 used instead of 2.

**Rev AI (24 Dec): C02's red B+ wire and ring rated for heat.** Its ring sits on the main fuse's top nut; main-battery's heat model gives 87 °C there at 175 A, 128 to 132 °C after a 300 A burst in a 40 °C room (`docs/power-train.md`).
| | Rev AH | Rev AI |
|---|---|---|
| Wire | Alpha 3075, PVC, 105 °C, OD 2.82 | [CNC Tech 1332-18-1-0500-004-1-S](https://www.digikey.ca/en/products/detail/cnc-tech/1332-18-1-0500-004-1-S/26737548): 18 AWG 19 strands, red FEP, UL1332, 300 V, 200 °C, OD 1.85, nickel-coated copper; CAD 2.35 a foot, in stock, 24 Dec |
| Ring | Panduit PN18-56R-C, nylon, 105 °C ✓ drawing A41543 note 5B | [TE 34114](https://www.digikey.ca/en/products/detail/te-connectivity-amp-connectors/34114/172614): bare tinned copper, M8, 22-16 AWG, 170 °C max ✓ TE drawing C-34114 rev D3; CAD 0.68, in stock, 24 Dec |

- Fits: Mini-Fit 39-00-0038 takes 1.30 to 3.10 OD; the 34114 takes 509 to 3260 CMA and the wire is 1679 (calc). ⚠️ Nickel-coated strands in a tin contact: sample pull test and millivolt-drop check.
- Alternates: ring Panduit P18-56R-C (150 °C ✓ drawing A41263, DigiKey out of stock, 10 weeks); wire CNC Tech 3135-18 red silicone (150 °C, OD 2.72).
- **The other M8 rings stay nylon, 105 °C** (main-battery's model, 40 °C room, not measured): 50 A stud 84 / 90 °C, 30 A stud 75, node A 74, node B 78. If Chris picks 175 A with the fan stopped (MB-60), three of them pass 90 °C: look at C11 to C14 again.
- Insulation: the Kapton already wrapped over the ring at README step 15. No sleeve added.
- Ring from TE's drawing ✓: hole centre to barrel end 15.70 max (was 21.8 to the sleeve end), width 11.91, hole 8.33, barrel OD 3.58 max and bore 1.55 min, tongue 0.79. The insulation (1.85) stops at the barrel mouth. 
- **Length stays 162 -0/+5** (final, main-battery 1925). Its new route is 116.0 from the barrel mouth (modelled 16.8 from the hole) to the back of the J3 plug.
  - Minimum: 116.0 + 16.8 ring + 17.6 plug + 10 slack = 160.4, so 162 leaves 11.6 of slack at the worst offsets.
  - Unfused limit (W3): with the new ring's barrel start (11.1 from the hole, worst case) the wire is at most 167 - 14.3 - 11.1 = 141.6; with 35 of board copper 176.6, under 178. A made length of 167 (162 + 5) is allowed. The highest *nominal* length would be 163, because the + 5 is already counted in it.

**Independent review of rev AI (24 Dec, fresh reviewer, zip only): no blocker.** Every length, pin and part recomputed and right; tightest is C13 lower, 0.1 mm over a minimum that already holds 10 mm of slack and our worst-case 33 mm Powerpole offset. main-battery's model gives 25 mm there, so about 19 mm of slack in all (1937, 24 Dec); how deep the housing sits on the real inverter is unmeasured ⚠️. Lengths stay 340 +10/-0; 350 is the longest. Rev AI was not sent before these fixes, so the letter stays. No length, pin or wire changed:
- C15 and C17: no ties from the vendor. A tied bundle would not lie flat past the deck 2 post (build step 2).
- Option B sheets: stamped OPTION B, and steps only Chris can do are marked CUSTOMER. Mains tests split into maker's and customer's; earth 0.1 Ω at 10 A for 60 s.
- Outlet and its heat shrink are now in `extras/bom-extras.csv`. C02's B+ label stays 40 mm from the hot ring. C16's FG is at least 15 mm longer than L and N as made.
- C13 and C14: a vendor may use 105/30 wire (limits on the sheets), with a millivolt reading on its sample (limit is main-battery's own ⚠️).
- **Before C13 or C14 is made:** try empty 1327 and 1327G6 housings on the inverter, and the M4 screw in the PN10-8R-L (build plan step 6.5). MEAN WELL's spec names the 1327, so this doesn't hold up a quote.

**10 AWG wire for C13 and C14: finer strands looked for, none sold by the foot (24 Dec).** Anderson lists class K strands (30 AWG) for the 261G2-LPBK; our CNC Tech 1332-10 has 41 strands of 26 AWG ⚠️. Limits: 105/30, at most 4.45 mm outside, at least 105 °C.
| Wire | Outside, mm | Sold as | Fits |
|---|---|---|---|
| [CNC Tech 1569-10, red](https://www.digikey.ca/en/products/detail/cnc-tech/1569-10-1-0100-004-1-TS/27685609) | 4.19 | from 100 ft, CAD 2.58 a foot | yes, too much wire |
| [Alpha 891000](https://www.digikey.ca/en/products/detail/alpha-wire/891000-BK005/3717353) | 3.81 | 100 ft spool, CAD 746 | yes, too much wire |
| [Alpha 6719](https://www.digikey.ca/en/products/detail/alpha-wire/6719-BK005/2195437) | 3.66 | 100 ft spool, CAD 867 | yes, too much wire |
| [Nassau UL 1007/1569](https://nassaunationalcable.com/en-ca/products/10-awg-mtw-ul-1007-1569-300v-hook-up-wire) | 3.99 | 500 ft, 220 (currency not checked ⚠️) | yes, too much wire |
| [Nassau UL 3173](https://nassaunationalcable.com/products/10-xlpe-tc) | 4.72 | by the foot | no |
| [Maney UL 1015](https://nassaunationalcable.com/products/maney-1401016-10-awg-105-30-strand-tinned-copper-unshielded-pvc-ul1015-600v-105c-hook-up-wire) | 4.45 nominal | no price shown | no margin |
| [Ancor marine](https://bluewatermarinesupply.com/marinco-ancor-marine-100-black-10-primary-wire-108010/) | 5.6 | 100 ft | no |

- **1332-10 stays** (main-battery agrees). Home build: sample crimp, millivolt reading, then 356 N pull (borrowed from the 10 AWG push-on ⚠️). If it fails, the fallback is a vendor-made C13 and C14, or a whole spool.
- C10 must stay on 1332-10: 105/30 is 5.32 mm², 6.04 with C05's folded wire, over the push-on's 6.0.

**Rev AG (24 Dec):** C14's note names the PN10-8R-L ring and the M4 screw; no length changed.

**Rev AF (24 Dec):** distributor stock counts taken out of this page, the script, `bom.csv` and the buy list (DigiKey's API terms; this repo is public). No part, length or drawing content changed. Check stock on the linked pages.

## 2026-12-24 rev AE: pack-end rings for C13 and C14

**Choice (main-battery, 24 Dec): every 10 AWG wire gets its own ring.** C13: two Panduit PN10-56R-D on the 2151 stud, both barrel-up, at different angles. C14: one PN10-56R-D at shunt node B, and a PN10-8R-L on its own M4 screw in the negative busbar. **Open, waits on main-battery's routes;** C13 and C14 stay blocked. Nothing is ordered.

**Need:** the inverter's DC input has two contacts per pole, so each pole gets two 10 AWG wires (41 A together). C13 lands on the 2151 inverter stud. C14 lands on the load side of the shunt.

| Way | Numbers | Result |
|---|---|---|
| **Two PN10-56R-D, both barrel-up, at different angles** | 2151: 237° and 315°. Node B: C12 at 345°, C14 at 110° and 57° | **Chosen for C13.** Each ring keeps its listed use, one 10 AWG wire. **Lost for C14:** no bend fits at 57° |
| **C14: one PN10-56R-D at node B, second wire on its own M4 screw** | Thread in an ear of the negative busbar | **Chosen for C14.** Adds one #8 ring, one screw, one washer. An M5 bolt and nut came first and lost: more parts |
| Two PN10-56R-D back to back, lower one turned over | Same rings, same direction | Lost: main-battery's model fails at both studs |
| One TE 31808 (8 AWG, M8) for both wires | 20,730 CMA in a 13,100 to 20,800 barrel; bundle about 4.2 to 4.4 mm ⚠️ in a 4.37 mm minimum ID; tool USD 1,553.70 | Lost: 0.3 % area margin, the bundle may not go in, and the tool costs too much for two crimps |
| One TE 33462 (8 AWG, M8) | Same barrel as 31808; 15.09 wide, 29.67 long | Lost: same barrel problem, and larger |
| One TE 33466 (6 AWG, M8) | Barrel starts at 20,800 CMA; ID 5.89 minimum | Lost: our 20,730 CMA is below its range |
| One Thomas & Betts Sta-Kon ring | UL two-wire list excludes bare rings ([catalogue](https://www.onlinecomponents.com/productfiles/mf-tb/5cat3_stakon_bookmarked.pdf), PDF p. 8) | Lost: no approval for two wires |
| One Panduit or Burndy ring for both wires | Keyword search of Panduit's termination catalogue and Burndy's compression section only ⚠️ | No permission found |

**What the makers say about two rings on one stud**
- **Blue Sea 2151 ✓:** "Isolated stud design uses standard M8 hardware and permits stacking of terminals" ([product page](https://www.bluesea.com/products/2151)). It gives no count or thickness limit. Maximum torque is 8.47 N·m.
- **Number of terminals ⚠️:** Blue Sea's FAQ for its [PowerPost 2003](https://www.bluesea.com/products/2003/PowerPost_-_3_8in-16_Stud/FAQ) says "The ABYC recommends no more than 4 terminals per stud." That is another product, and ABYC itself was not read. The 2151 inverter stud has 3 (C13's two and C02's LOAD+), node B has 2 (C12 and C14's first), the M4 screw has 1.
- **Panduit: nothing found, for or against.** Checked: drawing A41186 rev 14; keyword searches of the [termination catalogue](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/2435/Catalog%20Termination.pdf) (124 pages) and the [Pan-Term selection guide](https://www.panduit.com/content/dam/panduit/en/products/media/3/73/673/9673/111089673.pdf); two web searches.

**Dimensions (mm)**

| Item | Value | Source |
|---|---|---|
| PN10-56R tongue thickness | 1.02, no tolerance | ✓ Panduit A41186 rev 14, note 2A |
| PN10-56R width; hole centre to sleeve end | 13.2 ±0.3; 24.1 ±1.0 | ✓ same |
| PN10-56R C radius (in the figure: hole centre to about where the housing starts) | 9.7 ±0.5 | ✓ value; meaning read from the figure |
| PN10-56R barrel or sleeve OD, and its height against the tongue | not given; the figure isn't to scale. The model's 8.4 is ⚠️ | measure a ring (open item below) |
| 2151 stud tip above the tab's underside; body top | 44.5; 11.0 | ✓ [Blue Sea drawing](https://d2pyqm2yd3fw2i.cloudfront.net/files/resources/dimensioned_drawing/5191.jpg). Usable thread length isn't given |
| Stud above the fuse | 17.2 | with a 16.3 fuse ⚠️ (reseller drawings) |
| Thread left past the nut, 2151 | about 6.3 | 17.2 less two tongues (2.04), C02's ring (0.8, Panduit A41543), washer (1.6), nut (6.5). main-battery agrees, subject to the fuse height ⚠️ |
| Thread left past the nut, node B | about 7.6 | main-battery's 6.6 with three rings (M8 × 25 bolt; not rechecked here), plus the 1.02 tongue that left |

**Angles and positions (main-battery, 24 Dec; routes not final)**
- **2151 inverter stud:** C13's two rings at 237° and 315° (was 305°). 320° hits the contactor.
- **Node B:** C12 at 345° and C14's first ring at 110°. From about 115° the sleeve hits the Tesla shunt's PCB. **57° is withdrawn:** two routing runs failed there, 4.7 and 5.7 mm short of the bend.
- **C14's second wire:** an M4 thread at (−45.5, −66.5) in an ear of the negative busbar, in front of the SB175, on the load side of the shunt like node B. The ring points to −10°, away from the positive busbar. ⚠️ Not checked in CAD: main-battery's 193 mm route and its clearances were for the earlier M5 bolt with the ring at 0°, so they must be repeated. No cut length yet.

**Ring for that screw: Panduit PN10-8R-L (main-battery, 24 Dec; its numbers checked here on the drawing ✓).** The screw goes into an M4 thread in the busbar ear, so the M5 bolt, nut and hex pocket are deleted. The M4 × 6 button head (S1) and DIN 6796 washer (S19) are on `docs/hardware-bom.md`.

| (mm) | **PN10-8R-L, chosen** | PN10-10R-D | PMV6-5R-L |
|---|---|---|---|
| Stud size on the drawing | #8, used on M4 | #10 | M5 |
| Hole | 4.3 ±0.3, so 4.0 at the smallest | 5.1 ±0.3, so 4.8 at the smallest | 5.3 ±0.3, so 5.0 at the smallest |
| Largest thread OD (ISO 6g ⚠️ standard not opened) | M4, 3.98: fits, 0.02 to spare | M5, 4.98: may not fit | M5, 4.98: fits, 0.02 to spare |
| Tongue width; thickness | 9.4 ±0.3; 1.02 | 9.7 ±0.3; 1.02 | 9.5 ±0.3; 1.0 |
| Hole centre to sleeve end; overall length | 22.3 ±1.0; 26.9 ±1.0 | 22.3 ±1.0; 26.9 ±1.0 | 22.6 ±0.8; 27.1 ±0.8 |
| C radius (drawn as an arc reaching the front of the housing ⚠️) | 7.9 ±0.5 | 7.9 ±0.5 | 7.8 ±0.5 |
| Sleeve OD; where the bare metal ends | not given | not given | not given |
| Wire; insulation OD | 12 to 10 AWG; 3.05 to 5.72 | same | 12 to 10 AWG; 5.8 maximum |
| Strip length | 7.1 +0.8/−0 | 7.1 +0.8/−0 | 7.9 +0.8/−0 |
| Tools on the drawing | CT-1550, CT-1551, CT-2500, as for PN10-56R-D | same | same |
| Insulation | nylon, brass sleeve grips the insulation | same | vinyl, no metal grip |
| DigiKey Canada, 24 Dec | CAD 2.89 (read by main-battery) | CAD 1.19 | CAD 2.39 |
| Result | **Chosen:** no bolt, nut or pocket | Lost: M5 may not go in | Lost: no grip, and needs the bolt, nut and pocket |

Sources: Panduit [A41186 rev 14](https://www.panduit.com/PanProductResource/en/PN10-8R-L/PartDrawings.pdf) and [A41187 rev 10A](https://www.panduit.com/PanProductResource/en/PMV6-5R-L/PartDrawings.pdf), one sheet each.

**Open**
- **Measure the first PN10-56R-D in hand before cutting any C13 or C14 wire:** sleeve OD, distance from the hole centre to the sleeve start, and barrel height against the tongue. Do the same with the first PN10-8R-L, and try the M4 screw in its hole (0.02 mm to spare at worst). By main-battery's hand calculation its bare metal may reach about 13 mm from the hole centre before the gap to the positive busbar drops under 10 mm; the drawing doesn't say where it ends.
  - **The 9.2 mm sleeve limit no longer applies.** It came only from C14's two rings sitting 53° apart at node B. The closest rings are now 125° apart there and 78° apart on the 2151, where sleeves starting 9.2 mm from the hole would touch at 35.3 and 14.9 mm OD.
  - **What to check instead:** main-battery's model allows for sleeves up to 9.5 mm OD, starting 9.5 mm from the hole centre. If a ring is fatter or its sleeve starts closer in, tell main-battery before cutting.
- **main-battery still has to prove:** routes at 13.4 mm bend radius, lifting the fuses out, the assembly order.

**Buy list:** quantities checked against rev AH's lengths on 24 Dec.

| Line | Part | Needed | On the list (was) |
|---|---|---|---|
| 4 | PN10-56R-D ring | 5 | 9 (8) |
| 20 | PN10-8R-L ring | 1 | 3 (0) |
| 7 | 1327 red housing | 2 | 3 (2) |
| 8 | 1327G6 black housing | 2 | 3 (2) |
| 9 | 261G2-LPBK contact | 4 | 7 (5) |
| 18 | Red 10 AWG | about 3.5 ft ⚠️ | 5 ft (4) |
| 19 | Black 10 AWG | about 2.3 ft ⚠️ | 3 ft (2) |

That adds about CAD 29 at the list's prices.

### Data behind the single-ring options

- **TE's permission ✓:** the [SOLISTRAND page](https://www.te.com/usa-en/products/brands/solistrand.html) says wires can be combined "as long total CMA (Circular Mil Area) falls within specification". Catalog 65505 (rev. 9-00) p. 4 says the same with a worked example. UL lists 31808 for one 8 AWG stranded wire only.
- **Our wire:** 41 strands of 0.0159 in is 10,365 CMA in TE's table, so 20,730 for two. ⚠️ The strand count is from the distributor.

| TE part (mm) | [31808](https://www.te.com/en/product-31808.html) | [33462](https://www.te.com/en/product-33462.html) | [33466](https://www.te.com/en/product-33466.html) |
|---|---|---|---|
| Barrel | 8 AWG | 8 AWG | 6 AWG |
| Hole | 8.33 ±0.13 | 8.33 | 8.33 ±0.13 |
| Tongue width | 14.28 | 15.09 ±0.20 | 15.88 ±0.20 |
| Tongue thickness | 1.22 ±0.05 | 1.19 ±0.05 | 1.45 ±0.08 |
| Barrel OD max / ID min | 7.52 / 4.37 | 7.52 / 4.37 | 9.37 / 5.89 |
| Hole centre to barrel end, max | 20.07 | 22.05 | 23.65 |
| Overall length, max | 27.28 | 29.67 | 31.65 |
| Drawing revision | F3 | H3 | N3 |

- **Tool for 8 AWG:** TE 69339, dies fixed in the tool (instruction sheet 408-1254).
- **Prices, 24 Dec 2026, from TE's distributor list:** 31808 USD 0.67 at Online Components, at most USD 1.27 at Mouser. Tool 69339 USD 1,553.70 at Online Components, USD 1,668.70 at DigiKey.

## 2026-12-24 rev AB: C05 released for quotation

- **C05's push-on current is settled.** The coil draws 0.2 A. Panduit prints no current for the DNF18-250FIB-M, but the part is UL Listed (drawing A41196 rev 20, file E78522), and the UL 310 heating test runs 22 AWG at 3 A. That table is printed in [TE 108-2043 rev D, Figure 1](https://www.farnell.com/datasheets/2672036.pdf) (.250 size, 20 °C maximum rise). ⚠️ UL 310 itself was not read; TE's table is for TE's own part.
- **Nothing else changed:** same parts and lengths as rev AA on every cable. The drawings the vendors hold (rev X, and rev Y for C16) still match for C02, C04, C06 to C09 and C16.

## 2026-12-24: holds, from main-battery's final build review

- **C13 and C14 are BLOCKED: don't build or buy for them.** The inverter's DC input has 2 red and 2 black PP45 contacts with two internal 40 A fuses. Rev AA mates only one of each. Plan ⚠️ (not modelled yet): two 10 AWG wires per pole, so 2 more housings and 2 more contacts, and a pack-end ring still to choose.
- **C05 and C10 to C12: don't cut or build until main-battery's next CAD run is clean.** No change is known.
- **C02: quotation only, LOAD+ length not valid (24 Dec, later).** main-battery swapped the two 2151 fuses: the inverter stud, where LOAD+ lands, moves 26.2 mm toward the SB175 (x 71.4 to 45.2). The sheet's 120 mm was set for the old stud. The unfused-wire limit W3 has about 51 mm to spare (126.7 of 178), but the new route isn't modelled yet. The sheet still says RELEASED; it changes with the new lengths.
- **C16, C06 and C09: quotation only, lengths void since rev AC.** The inverter goes up 3.0 mm and its sockets were drawn in the wrong place. C16 keeps its FG wire (CN500-1): Chris's continuity test on 24 Dec found pin 1 joined to the inverter's shell, with no beep to DC plus or minus. Pin 1 reads about 6 MΩ to both DC plus and minus (Chris, 24 Dec), over the review's 1 MΩ. The C16 sheet still says the wire may be deleted; that changes with its new length. No vendor may start these three before new drawings are released.
- **C02:** no change expected, to be confirmed after the run. C04, C07 and C08: none known.
- **New check, chk_positions:** counts the positions on the device's own connector against our mated contacts. It covers the inverter's DC input, CN500, CN301 and CN100. ⚠️ The charger's output block isn't covered: its position count hasn't been read.

## 2026-12-22 rev AA: relay push-ons at real size (main-battery run y)

- **Piggyback deleted.** The Molex 19013-0033 overlapped the pin 85 push-on by 0.40 to 0.65 mm (main-battery, from the makers' drawings). Pin 30 now takes a plain Panduit DNF10-250FIB-D, which clears by 0.70 mm; 87 / 86 clear by 0.80 mm. The relay stays at the post.
- **AC_SENSE** is now 22 AWG (Alpha 3051), stripped 9.5 at the relay end, and Christopher crimps it with C10 into the pin 30 DNF10. ⚠️ Panduit approves only pairs of 14, 16 or 18 AWG in it, so 2 sample crimps are pull-tested on each wire first (10 AWG 356 N, 22 AWG 36 N, IPC/WHMA-A-620 Table 19-1), with 20 mm of Q5-3X-3/8 over both wires behind the push-on as strain relief. Unfused length: 131.7 + 5.2 = 136.9 of 178.
- **Lengths from the real routes** (cad/harness17_paths.json b0cdac09), shortest round length that passes the minimum check:

| Cable | Route (mm) | Sheet length (mm) | Was, rev Z (mm) |
|---|---|---|---|
| C10 | 81.0 | 140 | 160 |
| C11 | 253.0 | 320 | 350 |
| C12 | 195.8 | 260 | 300 |
| C13 | 240.5 | 310 | 340 |
| C14 | 86.1 | 160 | 180 |
| C05 AC_SENSE | 107.0 | 150 | 175 |
| C05 pin 86 | 85.1 | 140 | 160 |

- C10 and C11 are HOME BUILD. C05 (vendor) stays PROVISIONAL only for a current rating on its DNF18 push-ons.
- Vendor cables: routes moved by 3 mm or less (C02 GND 286.9, C06 109.9, C09 70.7); every length kept, margins at least 6.5 mm.

## 2026-12-20 rev Z: final 10 AWG routes, relay not moved

- main-battery's full CAD run is clean with all five 10 AWG leads on true 3 × OD bends, and the relay stays where it is. The hold on C12 and C14 is off.
- Lengths on these sheets run terminal datum to terminal datum; main-battery's order lengths are conductor cuts (barrel mouth to barrel mouth), so ours read longer.

| Cable | Route (mm) | main-battery's cut (mm) | Sheet length (mm) | Was, rev Y (mm) |
|---|---|---|---|---|
| C10 | 87.4 | 140 | 160 | 210 |
| C11 | 273.1 | 330 | 350 | 340 |
| C12 | 222.1 | 280 | 300 | 330 |
| C13 | 261.0 | 320 | 340 | 340 |
| C14 | 103.8 | 160 | 180 | 200 |

- **C05:** the coil − lead goes 160 → 170, because its route grew to 108.8 mm; 160 passed the length check by only 1.5 mm. Coil + stays 160, AC sense 175.
- **C10 and C11 wire:** now the same CNC Tech 1332 FEP 10 AWG as C12 to C14. The UL3321 class they named has no buyable wire that fits.
- **Relay push-ons, now exact parts:** C10 on pin 30 is the Molex 19013-0033 piggyback: insulated body, ⚠️ bare second tab. It replaces the TE 62253-2, which is all bare and grips insulation from 3.81 mm (the wire is 3.68). C11 on pin 87 is the Panduit DNF10-250FIB-D, and C05 uses three DNF18-250FIB-M. ⚠️ No maker gives a current rating: feel-check at 20 A on the first charge.
- **Outlet L / N sleeves:** Qualtek Q2-F3X-1/4 is thin wall with no adhesive (maker's datasheet); C17's note said adhesive-lined. The size is right, and the 1/4 in adhesive type (Q5-3X, 6.0 supplied) is too small for that joint.
- **C17 front bond (PE BF):** stays 110. main-battery's 84 mm route draws its slack as a loop inside that length (93 usable), so the sheet keeps the taut route, 50.8.
- **Vendor cables:** no change to any cable being quoted (C02, C04, C06 to C09, C16). C16 is the same as rev Y.

## 2026-12-19 rev Y: lid outlet with solder lugs (MB-47)

- main-battery MB-47 (19 Dec), from Chris: "Why do you need Wagos or butt splices in the first place? Delete the fucking part". The lid outlet is now the Qualtek 738W-X2/35 with solder lugs. The WAGO 221-412 pair, the Panduit JN418-212-DN G joint, the 14 AWG solid tails and the IDC outlet 739W-X2/45 are gone.
- **C16 (vendor):** still 270, three equal leads (FG's longer reach past the tie comes from where the tie sits). The ends are now **stripped 6 and tinned**: Christopher solders them onto the outlet's L, N and G lugs. Tinning is right for a solder joint; it is banned only under screws and clamps. ⚠️ [PCBWay quote contact] (PCBWay) and [NextPCB support contact] (NextPCB) are quoting rev X (strip 11 / 11 / 12.7, not tinned): a follow-up email goes to Chris for his OK.
- **PE splice moves to the lid:** the TE 35605 ring now sits on the lid's PEM FH-M4-12 stud (167.5, 60). Four leads in its barrel: inlet PE, outlet G, C15's own PE conductor and the one chassis lead to the front-plate stud.
- **C15:** A1 now carries its own PE conductor from the C13 PE screw into the lid (main-battery's cut 410; 430 on the sheet, ring hole centre datum). C17's separate charger PE lead is gone.
- **C17:** lid bond lead (220) and charger PE lead (110) gone. Inlet PE 80, outlet PE 120 (G lug, soldered with C16's FG, no boot: earth lug), chassis lead 310 to the front stud on a Panduit P18-8R-C. Body bonds BF / AR / BR unchanged. ⚠️ main-battery's cuts are 60 / 90 measured from the barrel mouth; this sheet measures from the ring hole (about 18 more); main-battery accepted the outlet lead 12 longer (wider arc, 19 Dec, not yet re-modelled ⚠️). Outlet L / N: 15 mm Qualtek Q2-F3X-1/4 heat-shrink over lug and joint (main-battery step 17c); G bare.
- **41R8 designed out** (main-battery run j, 19 Dec): C12 and C14 end on straight Panduit PN10-56R-D rings at node B (C12 bottom, 330 along the front wall; C14 on top, 200 through a deck-2 notch). The Klauke 41R8 and the K05 crimper are no longer needed. ⚠️ HOLD C12 / C14 until main-battery's ring-end bend pass. C11 (P1b) route 275, length 340.
- Relay fix on C05, C10 and C11: closed in rev Z.

## 2026-12-18 rev X: the vendor builds only the crimped-connector cables (MB-44)

- Chris on MB-44 (18 Dec, relayed by main-battery): he will not crimp JST or Mini-Fit, and is fine building the rings, splices and high-voltage leads himself. Vendor set: C02, C04, C06, C07, C08, C09 and C16. Home build: C03, C15, C17, and C10–C14 later. C05 joins the vendor set when the relay layout is settled.
- C16: ships as the VHR-6N lead only, 270 to three stripped ends: black and white strip 11 (WAGO 221-412), green/yellow strip 12.7 (Panduit JN418-212-DN). No WAGOs, G joint or 14 AWG tails from the vendor, and no vendor hipot; the mains insulation test moves to the lid build (main-battery build steps). Route 69.9 → 65 (main-battery d96ec21c); the cut stays 270.
- New status HOME BUILD: drawn as build sheets for Christopher, left out of the quote zip and bom.csv's vendor scope.
- Rings agreed on 12 Dec, now on the sheets: Panduit PN10-56R-D (drawing A41186 rev 14) on C11 and C13 at the 2151 studs; Klauke 41R8 on C12 and C14 at node B (main-battery fit check). C12 route 176.1, C14 171.4 (main-battery cc97b7c1). C13 340 (was 335): the PN10 ring's 24.1 hole-to-sleeve length fails the minimum-length check at 335. F8_10 is no longer used. C14 235 (was 230; 0.1 mm margin at 230 is too tight for a hand-cut 10 AWG lead). Home-build sheets carry the strip length and tool (PN10: strip 7.1, CT-1550; 41R8: strip 9, Klauke K05) and the mains test from main-battery's harnesses.md (unplug C13 and CN500 first; L and N to PE at 500 V DC, >= 100 Mohm). C16 vendor sheet no longer names the WAGO, JN418 or tails (independent review 18 Dec). C12, C13 and C14 were briefly priced extras in the quote; Chris then decided to build them (18 Dec, via main-battery: "Okay, I think I'll have to order it and do it myself"). C12 ferrule is now Panduit FSD82-12-C (strip 15.9, CT-1002). C10 and C12 charger-block note: Dinkle DT-66-C11W sibling data (18-8 AWG, strip 12-13, M4 1.2-1.7 N m; main-battery harnesses.md, 18 Dec), ferrule test-fit, fallback bare 10 AWG. C12-C14 wire: CNC Tech 1332-10 FEP (UL1332 300 V 200 C, OD 3.68, sold per foot, black -001 / red -004) replaces the UL3321 class: pricing on 18 Dec found no buyable UL3321 10 AWG at OD <= 4.45 (4.6-4.75 mm) and 600 V is not needed on a 12.8 V pack. C10 and C11 keep the UL3321 class until rev Y (C10's TE 62253-2 piggyback needs insulation 3.81-5.08, which 3.68 misses).
- chk_mains accepts an INSULATION TEST note as well as HIPOT. The rev W C16 is kept in make_sheets.py only as the selftest fixture for the IDC, step-down and mixed-splice plants.

## 2026-12-16 rev W: WAGO spot from the solid fit; C18 removed

- C16: main-battery's solid fit (c16_wago_fit.py) failed the 10 Dec WAGO spot (the +x WAGO inside the outlet body). The pair now stands side by side, 0.8 apart, clear of the outlet body: no interference, mains to low voltage ≥ 8.5 mm, assembly and fuse lift-out PASS. Tail route 30 → 38, so the L/N tails go 60 → 65 (min-length check). Leads stay 270: the new spot is nearer the bundle and the extra goes into the 150 lid loop. Confirmed 17 Dec: main-battery routed A2 into the WAGO pair's bottom face (d96ec21c), route 65 + 50 = 115, so 120 + 150 loop = 270, the same cut. The sheet text still cites the 10 Dec route (69.9); this gets updated at the next sheet revision.
- C18 removed. The BMS board in production (PCBWay, paid 16 Dec) has no J9: Chris decided on 30 Nov (B31, "Sensor on board taking over is good") that J209 stays out and the on-board TH1301 senses box air. Rev V added C18 for main-battery's P17 probe without checking the board. New check `chk_board`: every BMS end must name a header on `bms/hw/bms.kicad_pcb` with that pin count (selftest plants a J9 end and a wrong pin count).

## 2026-12-16 rev V: two-set re-quote (Chris PCB-30 "B")
- C16 L/N joints: WAGO 221-412 lever connectors replace the Molex 19164-0043 step-down splices. Molex doesn't state that the splice takes solid wire; WAGO rates each clamp for 24-12 AWG solid, stranded and fine-stranded (UL 486C, 600 V 20 A). Kept out of y < 42 (5191 fuse lift-out), levers closed, tied to the A2 bundle; main-battery voxel fit 10 Dec; its solid fit check (c16_wago_fit.py) is pending and must pass before the order. Lengths unchanged.
- C18 added: box-air NTC TEWA TT02-10KC8-T105-1500 (main-battery P17), cut to 200, crimped into J9; the vendor measures the single-core OD and builds it up with heat shrink if under 1.30.
- The Mini-Fit, PN18 and PV1 sheets now carry the makers' crimp and strip values: Mini-Fit 39-00-0038 (strip 3.0-3.3, crimp height 1.00-1.10 / 0.80-0.90 / 0.78-0.88 for 18 / 22 / 24 AWG, production applicator), Panduit PN18 (strip 5.6), PV1 lugs (≤ 345 °C, 2-3 s).

## 2026-12-04 rev U: w_pe_bf front ring and length (main-battery PE bond fix 2336165, clean)
- C17 w_pe_bf: cut **110** (was 100; route 50.8, the parked tether over the body-B top tab left 0.8 mm).
- Its front M4 ring: **Panduit P18-8R-C, uninsulated** (drawing A41263 rev 07: barrel end 14.0 ± 0.76 from the stud, barrel Ø3.56; DigiKey USD 0.68), replacing the insulated PN18-8R-C whose rigid sleeve ran 17.6 mm out over the light pipe. Bare barrel is fine: PE potential inside the earthed shell.
- Install note (pack assembly, main-battery's harnesses.md, not a vendor step): tongue down, 40° (35–45°) toward −y; the lead turns back above the light pipe on an R 3 arc: form the first 10 mm by hand with slack.
- The front stud nut is now a zinc-steel DIN 980V: pack hardware (main-battery), not on the harness BOM.
- NextPCB was asked at rev T; main-battery posts this difference with their reply.

## 2026-12-03 rev R: lengths confirmed post-merge

main-battery tag v17-lid5 (986fb83, clean): A1 117.8 unchanged (C15 L/N 320); C17 inlet PE ends at the 6100-3 PE lug behind the body, route 47.9 → **250** (was 270 with an 11.3 straight-line gap ⚠️, now modelled). Other lid leads unchanged. Lug hole Ø ≈ 1.8 ⚠️: first-article measurement before release.

## 2026-12-04 rev T: the whole vendor-built set in one quote
- Team lead: "Another harness quote" means every cable the vendor builds. Released in addition to rev S: **C02** (Alpha 3075 18 AWG red RD005 / orange OR005 / black BK005, Molex 39-01-2060, Panduit PN18-56R-C 5/16 rings; B+ 162 and LOAD+ 120 kept short for W3), **C06** (Alpha 3051 white/brown, Molex 39-01-2020, JST XHP-2 + SXH-001T-P0.6, 170), **C08** (Alpha 3051 red/orange/black, Molex 39-01-2040 both ends 1:1, 160), **C15** (Alpha 3075 black/white 320 on the inlet lugs; L-com ACPWRC-C13LR, drawing ACPWRC-C13LR_2D rev C: 14-18 AWG, 15 A 250 V, UL/CSA; a 40 mm Qualtek Q5-3X-3/8 jacket where the C13 cord clamp closes, first-article pull on it).
- C15 + C16 + C17 are one lid harness: the vendor now also lands C17's charger PE lead in the C13 PE screw. Inlet lug hole not dimensioned by Schurter: stated method (hook through, or wrap ≥ 180° if the hole clears < 1.5) plus a first-article check.
- **Not in this quote:** C05, C10, C11 (relay pins 30/85/86/87: review pass 10 refused the FASTON pull on P1a/P1b and main-battery may move the relay; C05's AC_SENSE lands on C10's piggyback tab); C12, C13, C14 (10 AWG: the Anderson PP45 insulation limit 4.45 mm ⚠️ is from a search summary, no stocked 10 AWG wire at ≤ 4.45 mm found (Alpha 7048 4.67, Remington UL3173 4.75), M8 flag/ring and 6 mm² ferrule MPNs open, NPB-360 V± and NTS-400P TB1 terminals not checked on the units). C01 not ordered (Chris has the shunt harness).

## 2026-12-04 rev S: five cables released (NextPCB "Action Required", 4 Dec)

NextPCB would not quote: "Supplied Parts: The specifications for the supplied parts (C04, C09) are currently incomplete" and "Drawings C07, C16, and C17 contain components that have not yet been selected". Decisions from main-battery (system owner), applied:
- **C04**: no supplied part. J4 = Molex 39-01-2020 + 39-00-0038, Alpha Wire 3051 22 AWG red / black 130, free ends stripped 9.5 and pre-tinned. The CWT-9002 solder sleeves are Chris's step at pack assembly, not on the vendor BOM.
- **C07**: vendor buys E-Switch PV1F240SS, hooks + solders Alpha 3051 blue / black (300) to its 2.80 × 0.50 lugs (hole 1.15, PV1 datasheet 8.27.2025 p.2), Qualtek Q5-3X-3/16-01-QB48IN-25 boot (4.75 → 1.52) 12 mm per lug.
- **C09 kept**: the CFM-8015CF-130-301 leads end bare (CFM-80CF 09/12/2024 p.5: 300 ± 10, no connector), so it can't plug into CN100. Vendor buys the fan, trims to 110, crimps JST SXH-001T-P0.6 into XHP-3 (CN100 = JST B3B-XH-A, mating XHP + SXH-001T, NTS-400P-SPEC 2026-03-26).
- **C16**: Alpha 3075 18 AWG (UL1015) black / white / green-yellow 270; Alpha 541401 14 AWG solid (THHN, 600 V) black / white / green tails 60; Molex 19164-0043 (L/N); G = Panduit JN418-212-DN wire joint (chart N41343BA/08: 1 × #14 + 2–6 × #18; 7,358 CM inside 1–4 mm²). Outlet stays Chris's (IDC press at lid assembly).
- **C17 to D58 (amended, main-battery 7a3ba00)**: PE splice = **TE 35605** PIDG 12-10 M4 ring (5,180–13,100 CMA, sleeve ≤ 7.62) on the front FH-M4-12 stud, 4 × 18 AWG (inlet 250, outlet 310, lid 220, C15's w_a1_pe 110) = 6,496 CM. TE 35787 rejected: its 5.84 sleeve can't take four 2.82 insulations (6.8 bundle). Bond leads w_pe_bf 100 (M3 → M4), w_pe_la 120, w_pe_lb 120 (M3 → M3) with **Panduit PN18-6R-C** (#6, 3.5 hole, on M3) and **PN18-8R-C** (#8, M4). Rear plate rings are M3: review-pebond M2 replaced the F-M4-2 flush nuts with S-M3-0 clinch nuts. Old 5 × 18 closed-end PE splice and the jumper dropped (D58: the splice is the ring).
- **C03 (H2b) released too** (team lead, after main-battery f960fca): 140 (route 87.6), Alpha 3051 GY005, Panduit PN18-6R-C both ends (M3: rear plate is S-M3-0 since review-pebond M2), U-turn at the rear ring dressed ≥ 5.1 mm (3 × OD).
- Splice ring: main-battery's model names Molex 19073-0132; **kept TE 35605**: Molex's drawing could not be read (molex.com timed out 2026-12-04) and the AviKrimp 12-10 family sleeve is about 6.4 max, under the 6.8 bundle of four 2.82 insulations; TE 35605 is verified (7.62 sleeve, 5,180–13,100 CMA, tongue 1.02 like the modelled Molex).
- **C17 is self-contained** (release review BLOCKER 1): C17 now buys the Schurter 3-144-633 inlet and solders + boots only its PE lead; it also carries the charger PE lead w_a1_pe 110 (route 55.7), crimped in the splice ring, far end stripped 8 untinned and left loose for the C13. C15 keeps L/N only, on the inlet that comes with C17; C15 stays provisional (L-com C13 wire range unread). C16 and C17 ship joined (C17's outlet PE is in C16's G joint) and are hipot-tested together.
- Released sheets carry no PROPOSED / PROV wording (chk_release now also bans PROPOSED); pull tests 20 N (13 N on the 26 AWG fan crimps), 40 N per lead on the splice ring.
- The Schurter 6100-3 lug is released for the hooked 18 AWG joint: the joint doesn't depend on the undimensioned hole (hook through ≥ 1.5, else wrap round the 3.5 × 0.8 lug).

## Decision per cable
| ID | Cable | Decision | Status | What is missing |
|---|---|---|---|---|
| C01 | Shunt, J2 | **Not ordered: Chris already has the shunt harness (3 Dec, via ops)** | Dropped | - |
| C02 | Power taps, J3 | Custom: B+ 162 in CNC Tech 1332-18 red FEP with a bare TE 34114 M8 ring; LOAD+ 150 and GND 380 in Alpha 3075 18 AWG with Panduit PN18-56R-C M8 rings | **Released** | - |
| C03 | Chassis, H201 (H2b) | Alpha 3051 22 AWG green/yellow, Panduit PN18-6R-C M3 ring both ends, D58: H201 → rear plate −y S-M3-0 nut, 140 (route 90) | **Home build** | - |
| C04 | GV14 coil, J4 | Adapter: Molex 39-01-2020 + 2 × 39-00-0038, Alpha 3051 22 AWG red / black 130, ends stripped 9.5 + tinned; CWT-9002 sleeves are Chris's step (not supplied) | **Released** | - |
| C05 | Relay + AC sense, J6 | Custom: 2 × Panduit DNF18-250FIB-M (86, 85); AC_SENSE 22 AWG free end, crimped with C10 on pin 30 | **Released** | - |
| C06 | Inverter remote, J7 | Custom. MEAN WELL supplies a 50 mm CN301 lead with the inverter, too short for the 170 mm run and open-ended | **Released** | - |
| C07 | Lid button, J8 | Vendor buys E-Switch PV1F240SS; Alpha 3051 blue / black 300 soldered to the lugs, Qualtek Q5-3X-3/16 boots | **Released** | - |
| C08 | LED board, J5 | Custom (nearest to a standard cable: 2×2 Mini-Fit Jr both ends, 1:1), 160 | **Released** | - |
| C09 | Inverter fan (80 mm, D54) | Vendor buys SameSky CFM-8015CF-130-301, trims its bare leads to 110, JST SXH-001T-P0.6 + XHP-3 | **Released** | - |
| C10, C11 | P1a, P1b charger + | Home build, 10 AWG 1332 FEP. C10 is 130 long: bare strands in the charger clamp, push-on on relay 30 shared with C05's AC_SENSE. C11 is 390 long, ending on a Panduit PN10-56R-D M8 ring at the 2151 stud | **Home build** | Push-on has no maker rating at 20 A, check it for heat |
| C12 | P2 charger − | Home build, 10 AWG 1332 FEP, 280. Bare strands in the charger clamp; Panduit PN10-56R-D M8 ring at node B, bottom of the stack | **Home build** | - |
| C13 | P3 inverter + | Home build, two 10 AWG 1332 FEP wires, one per red contact: 340 lower, 280 upper. A Panduit PN10-56R-D M8 ring on each | **Home build** | - |
| C14 | P4 inverter − | Home build, two 10 AWG 1332 FEP wires, one per black contact: 170 lower to node B (PN10-56R-D), 290 upper to its own M4 screw in the negative busbar (PN10-8R-L) | **Home build** | - |
| C15 | A1 mains in | L/N soldered and booted on the Schurter 3-144-633 inlet lugs (Qualtek Q5-3X-1/4), L-com C13 at the other end: L 350, N 350 (route 147), each incl. 150 lid loop; PE 460 from the C13 PE screw to its own Panduit PN18-8R-C ring on the lid stud. Finished on the bench | **Home build**, priced as option B | - |
| C16 | A2 mains out | Vendor: JST VHR-6N + SVH-21T-P1.1, Alpha 3075 18 AWG, L and N 280, FG 300, to three ends stripped 6 and tinned, no terminal (rev Y). At lid assembly Christopher solders them onto the Qualtek 738W-X2/35 lugs, then runs the mains insulation test | **Released** | - |
| C17 | A3 PE bonds + lid earth leads (D58) | Six single leads, Alpha 3075 green/yellow: inlet PE 130 and outlet PE 130 (ring to soldered lug), chassis lead 400 (ring to ring, to the front stud), each on its own Panduit PN18-8R-C on the lid stud; w_pe_bf 125, w_pe_la 120, w_pe_lb 120 on Panduit PN18-6R-C (M3) / PN18-8R-C (w_pe_bf front M4) | **Home build**, priced as option B | - |
| C18 | Box-air NTC (was J9) | **Removed in rev W:** the ordered BMS board has no J9 (Chris B31, 30 Nov: J209 cut, on-board TH1301 senses box air) | Dropped | - |
| — | Wall cord to the lid C14 inlet | **Buy standard** (NEMA 5-15P to C13). Probably what [NextPCB sponsor contact] means by "charger cables" | Not a design | — |
| — | Antenna coax | **Buy** a U.FL pigtail ≥ 250 mm | Not a harness | — |
| — | SB175, sense flex | Not cables | — | — |

## Checked in this pass
- J203–J208 and LED J1 pad nets read from `bms.kicad_pcb` and `led.kicad_pcb`: they agree with the sheets. H201 is CHASSIS.
- Relay tabs are **6.3 × 0.8 mm** on the datasheet drawing (TE F4 Rev 0217, p. 3). This answers the coil-tab-size question in harnesses.md; the piggyback fit is still open.
- (superseded 2026-12-03 by the SameSky fan, C09) Old fan: **3 leads, UL1007 26 AWG, 305 ± 10 mm** (Sunon D04111330G-01 p. 6). Yellow is an FG (tach) output (p. 8). CN100-3 is PWM, so yellow must stay unconnected. harnesses.md H6 says 2-wire.
- Mates: NTS-400P-SPEC 2026-03-26 for TB1, CN500, CN301, CN100. Molex 39-01-2020/2040/2060/2080, 39-00-0038, JST and Anderson numbers are Active on DigiKey (2026-12-01). SXH-001T-P0.6 takes 22–28 AWG, 261G2-LPBK 10–14, SVH-21T-P1.1 18–22.
- **Not checked:** the Molex 39-00-0038 insulation-OD limit (drawing not obtained), the L-com C13, anything on a real part.

## NextPCB estimate (read 2026-12-01, nothing submitted or uploaded)
| Entered | Estimate |
|---|---|
| 39-01-2040 both ends, 39-00-0038, UL1007 22 AWG, 2 colours, 280 mm, qty 1 | **$99** |
| Same, 170 mm | **$99** |

- No lead time is shown before the request. "Final price subject to review", reply within 1 working day.
- Only two colours, and the terminal only at side A, were entered, so it is not an exact C08 quote. It matches the $99 per-design floor of 2026-11-27.
- At that floor 17 designs would be about $1,683. Grouping them as harnesses.md section 2 does (BMS low-voltage, charger DC, inverter DC, mains, fan = 5) is about $495 before review.
- The form takes at most 5 files of 15 MB each.

## Open decisions
main-battery:
1. Final lengths (these are provisional). The sheets now measure to the ring HOLE CENTRE; the model counts from the ring barrel outer end, so B+ 135 holds about 113 routed + the ring (barrel end to hole centre, est. 15-20 mm) and leaves only a few mm slack: confirm on the real ring. Maxima: B+ 140, LOAD+ 110, AC sense 150.
2. LED cable: 140 mm (main-battery 2026-12-01, layout A; was 240).
3. Studs: M8 (5/16 in) on 5191/2151 outputs (bluesea.com, Philippi 5194-96 sheet, DFM review 2026-12-03). harnesses.md P1b/P3 still say 3/8 in ring: that is the mounting hole; main-battery to fix.
4. Wire gauge for CN301: 22 AWG (H3 says 20; the XH crimp stops at 22).
5. Fan: SameSky 80 mm, 2 leads, UL1007 26 AWG 300 +/- 10 mm; the vendor trims to 110 (W1 bars only Chris). harnesses.md H6 should say so.
6. Relay position and 90° receptacles for P1a/P1b; piggyback fit.
7. ~~Lid inlet, outlet and button part numbers; earth joints~~ (rev D). Button final PV1F240SS silver (rev M). Still open: mains sleeve, the lid-bond route in the model.
8. Charger screw-terminal wire range and V+/V− order.

Chris:
1. ~~C01~~: dropped, Chris already has the shunt harness (3 Dec, via ops). Harnesses stay vendor-built (W1); hand soldering applies to board parts only.
2. Consign the fan to NextPCB, or leave it out of the order. The GV14 is no longer consigned (rev M): Chris cuts its leads and fits two solder sleeves at pack assembly.

**2026-12-01 14:30 UTC:** model values final in main-battery's clean model (574152d): P1a 200, P1b 320, P3 320, LOAD+ 110 max, LED 240, A2 250 ordered. Still provisional until connectors are confirmed on parts; tall-stud cells would move the GND ring end and flex tail.

**2026-12-01, layout A (B+ superseded: now 135 -0/+5):** B+ 142 max (was 150, then 147), GND 340, LED 140, GV14 275 of 380 used. LOAD+ board copper ≈ 30.3 mm along the routed track (not the filled copper). BMS layout A is not live yet, so these stay provisional.

**W3 convention (interface.md, main-battery 2026-12-01):** ordered max (housing face to ring hole centre) + board copper along a path at least 1.4 mm wide ≤ 178: now 140 + 35.0 = 175.0.

**2026-12-03 (rev I): lid leads re-cut in one pass** from main-battery tag v17-lid-reviewed (b1139c6) cad/harness17_paths.json, lid closed; rule unchanged: route + 50, rounded up to 10, + 150 loop on lid leads. C07 310 → 300 (H4 93.8). C15 L/N 330 → 340 (A1 128.6 + 10 flag tail); PE 350 → 170 (in-pack, no loop: A1 bundle 78.0 + breakout 35.1 = 113.1 ⚠️ est., main-battery). C16 leads 210 → 250 (A2 48.9); tails 60 unchanged (route 30 ⚠️ est.). C17: PE splice moved to the chassis PE lug (5 × 18 AWG = 8,120 CM, 14-10 class); jumper splice → M4 ring 60 (≈10 ⚠️, no loop, 22-18 M4 ring replaces the 2-wire 16-14 ring); inlet PE 70 → 270 (63.8); outlet PE 240 → 290 (87.4); lid bond 70 → 230 (28.7, stud now at (160.5, 60)). A1 flag conflict closed (leads along ±x, in the tab plane); A3 inlet PE exit still open. H2 B+ unchanged (model 112.6 ≤ sheet route 116).

**2026-12-03 (rev E):** C15 L/N and the C17 inlet-PE pigtail end on TE 2-520128-2, a 90° flag FASTON .250 × .032, fully insulated nylon 6/6 (no separate sleeve needed), 22-18 AWG stranded, insulation OD ≤ 4.19, strip 7.94 (TE drawing C-520128 rev Y notes 1-3), 600 V AC / 105 °C (TE 108-2043 Rev F3 §3.3). DigiKey A27840CT-ND $0.48 (1), $0.405 (10) (API 2026-12-03): https://www.digikey.com/en/products/detail/te-connectivity-amp-connectors/2-520128-2/289228. Second source Molex 0190070001 (WM18247-ND, $0.48, 60,923; drawing not read). Flag datum: tab centreline, wire exit 9.8 mm along the wire axis (14.73 overall from C-520128; tab centreline at mid-body ⚠️ scaled). Lengths from main-battery cad/harness17_paths.json: A1 126.5, A3 inlet 62.1 (ring 42.1 + pigtail 20 ⚠️ splice not modelled), A3 outlet 81.9: C17 250 / 290 / pigtail 70; lid bond stays 70 ⚠️. C16 straight receptacles unchanged (its route 195 vs modelled A2 42.7: not re-cut here).

**2026-12-03:** C09 now the 80 mm SameSky CFM-8015CF-130-301 (D54, main-battery), 2-wire on CN100 pins 1/2, pin 3 empty; modelled lead 59 mm, 110 ordered. The Sunon 40 mm notes above are superseded.

**2026-12-03 (Chris via ops):** "I can hand solder, I am compienent and hand soldered the HVC." Hand soldering is for board parts only (not WQFN); harnesses stay vendor-built (W1). C01 dropped (he has the shunt harness). C09 is the 80 mm SameSky fan.

**2026-12-03 (main-battery review pass 11):** B+ (C02, J3-2) ordered 135 mm -0/+5 incl. ring (worst 140 + 35.0 board copper = 175 <= 178; 142 left only 1 mm on a toleranced length). Rings on Blue Sea 5191/2151 studs (C02 B+ and LOAD+, C11, C13) are 5/16" (M8) hole rings; Blue Sea "M8 (5/16\")", pitch unconfirmed (likely 5/16-18 UNC), nuts are Blue Sea's own. A3 earth (290 / 300) and H2b chassis (150) lengths unchanged: the top screw row moved only 2.0 mm (z 310.35), well inside their slack (main-battery 3 Dec).

**2026-12-03, rev B (cable DFM review):** one tolerance per wire, length datums, UL style per wire, Mini-Fit OD 1.30-3.10 (was the stale 1.85), PP45 10 AWG OD <= 4.45, piggyback moved to P1a, ring spec (insulated nylon, tinned Cu, closed barrel; 90 deg = flag ring), C16 outlet must have QC tabs (else 14 AWG), earth rings on bare metal or a serrated washer, C17 16-14 AWG M4 ring for 2 x 18, HIPOT note on C15-C17, C09 unblocked, BOM lid terminals split per cable, C01 out of the bundle, scripted checks. The B+ "142" and "<= 140" figures above are superseded by 135 -0/+5.

**2026-12-03, rev D (lid parts, main-battery docs/lid-parts.md):** C07, C15, C16, C17 unblocked (now provisional).
- Inlet **Schurter 6162.0010** (type 1061, rev F; was 6162.0025 type 6010): L/N/PE quick-connect 6.3 × 0.8 mm (Schurter typ 1061 datasheet dated 21.09.2026, p. 4 Variants, 1061-X-9990-A-300 ✓), snap-in panel 1.6–2.0 mm, cutout 29.6 × 19.4 (p. 2). Tabs in one row along the 34.6 mm flange axis, faces normal to the 23 mm axis; L–N pitch 14.0 ⚠️ scaled from p. 2.
- Outlet **Qualtek 739W-X2/04**: "4.8 TAB FASTON" (Qualtek drawing rev C, 09-14-07; 10 A 125 VAC). Terminal detail dimensions the tab **0.4 mm** thick, single strip (parts list: bronze strip t = 0.4). Receptacles moved to TE .187 × .020: 2-520182-2 (22-18, C-520182 rev P, DigiKey A27804-ND $0.35) and 3-520151-2 (16-14, C-520151 rev N, A27815-ND $0.41), API 2026-12-03. ⚠️ TE mates them with .020 ± .001 (0.48–0.53) tabs: 0.4 is under, pull-test on a sample; fallback is 18 AWG solid pushed into the outlet (drawing shows it).
- Button **E-Switch PV1F240SS** (main-battery's brief called it APEM; the part and datasheet are E-Switch PV1, 8.27.2025): terminal code 2 = solder. Leads soldered, heat-shrunk, no receptacles. ⚠️ MPN may become the gold-contact PV1F240SSG.
- New **lid PE bond** (audit F4): third tail on the PE splice, 18 AWG green/yellow, M3 ring on the PEM FH-M3-10 flush stud at (118, 0) inside the lid. ⚠️ Length 70 estimated (route not modelled).
- New check **FASTON size vs part tab**: every receptacle names its tab (TAB_SRC, cited), sizes must match; planted faults: 6.3 receptacle on the 4.8 outlet tab, 4.8 on the 6.3 inlet tab, unnamed tab, uncited tab; plus a 7-wire PE splice for the fit check. An unverified tab thickness blocks release.


**2026-12-03 (rev F):** inlet Schurter 6162.0010; outlet tab 4.8 × 0.4 → .187 × .020 receptacles; chk_tab checks width AND thickness (planted faults for both); chk_orient refuses a flag whose route exit is along the tab-face normal (TE C-520128: the flag's wire lies in the tab plane, across its width). C15 L/N and C17 inlet PE are listed in FLAG_CONFLICT (blocks release, reported to main-battery): with the 1061 L/N row along x the flag leads can go ±x only. Both +x: L's funnel reaches 9.8 past its tab centreline, N's body starts 4.9 before N's, pitch 14.0 → −0.7 mm clash. Outward (L −x, N +x): 4.2 mm between bodies ⚠️ scaled.

**2026-12-03 (rev G): outlet search, none qualifies; 739W-X2/04 kept + bench pull-test.** Wanted: snap-in NEMA 5-15R, ~24.5 sq cutout, panel range incl. 1.8-2.0 mm, 0.8 mm tabs (6.3 or 4.8 x 0.8) or screw terminals, UL, 15 A 125 V. DigiKey API search 2026-12-03 ("NEMA 5-15R snap-in" and variants, ~70 parts) + maker drawings:

| Part | Maker doc | Cutout | Panel | Terminals | Stock / price (DigiKey API 2026-12-03) | Fails on |
|---|---|---|---|---|---|---|
| Qualtek 739W-X2/04 (kept) | drawing rev C 09-14-07 | 24.5 +0.2/0 sq | 0.8-1.8 | 4.8 tab, bronze t = 0.4 | 43,545 / $2.27 | tab 0.4; panel max 1.8 ⚠️ vs coated 1.6; 10 A |
| Schurter 3-119-049 (NR010) | typ_NR010 datasheet 21.08.2025 p.2-3 | 24.6 x 24.8 (s 1.3-2.0) | 0.8-2.0 | 6.3 x 0.8 QC on LINE only; N/PE IDC 12-14 AWG solid | 0 / $1.53 (3-119-048 all-IDC: 11,151 / $1.39) | N/PE not tabs; UR only |
| Qualtek 739W-X2/45 | 739wx245 drawing | 24.5 sq | 0.8-2.0 | IDC 14 AWG solid, t = 0.4 | 8,140 / $1.79 | no tabs |
| Qualtek 738W-X2/03 | drawing rev D 11-13-08 | cross 26 x 22 | 0.8-2.0 | 4.8 tab, t = 0.6 | 21,328 / $1.33 | tab 0.6, cutout |
| Power Dynamics PD-15-1 | PD-15-1X rev F | cross 18/22, L 24.5-25 | 0.8-2.5 | 4.8 tab, 0.6 typ | 2,300 / $1.20 | tab 0.6, cutout |
| Power Dynamics PD-515R-6 | drawing 4/14/09 | 31.5 sq | 1.0-1.8 | 6.4 QC (t not dimensioned) | 0 | cutout, panel |
| Adam Tech NEMA-5-1-B | drawing rev D 8/24/18 | cross 18 x 22 | 0.8-1.6 | 4.7 tab, t = 0.60 | 410 / $1.98 | tab, panel |
| Interpower 88212100 | drawing rev C 2/13/26 | 27.2 x 19.6 | 0.81-2.00 | QC, size/thickness not dimensioned | 10 / $13.76 | tab unproven, cutout |

Not tried: Kycon, Bulgin, Feller, CUI (no snap-in 5-15R in DigiKey's results); Mouser (blocks automated search); Eaton 49/4067 (QC, but no cutout/panel data in DigiKey). Result: C16 keeps 739W-X2/04 with a BENCH note (pull-test on 0.4 tabs, latch check in the coated lid, 10 A label). Fallback if the pull-test fails: 739W-X2/45 with 14 AWG solid IDC tails (0.8-2.0 panel, 15 A), spliced to C16's 18 AWG.

**2026-12-03 (rev H): outlet is Qualtek 739W-X2/45 (main-battery pick), C16 reworked for IDC.**
- **Outlet IDC spec** (Qualtek drawing `739wx245`, drawn R. Nuti 01-06-15, revision block empty, 1 page): "USE 14AWG SOLID COPPER WIRE ONLY"; "PRODUCT SHIPPED UNASSEMBLED"; 15 A 125 VAC, UL/cUL, panel 0.8-2.0 mm, cutout 24.5 +0.2/0 sq, terminals brass t = 0.4 (WHT Ni-plated). Slots, rear view left to right: **WHT = N, GN = G, BK = L** ("125V AC BK"). The wires pass through the slots and the back cover presses them in. ⚠️ Not stated: insulation OD range, strip or no-strip (IDC implies insulation on), insertion tool.
- **Who presses:** the vendor cuts the 14 AWG solid tails (UL1015 solid, 600 V 105 C, OD 3.1-3.45 ⚠️ calc), 60 +0/-3 from the IDC slot to the splice centre, and does not fit the outlet (not consigned). Chris lays the tails in the slots, presses the back cover home and snaps the outlet in at lid assembly.
- **L/N splices: Molex 19164-0043** Perma-Seal step-down butt splice, 14/16 ↔ 18/22 AWG, heat-shrink, 600 V, -10 to +105 °C, wire insulation ≤ 4.95 mm (Molex part page 191640043, eng. no. SBA-631, read 2026-12-03). DigiKey WM2964-ND **$2.09 (1), $1.773 (10)** (API 2026-12-03): https://www.digikey.com/en/products/detail/molex/0191640043/2405408. ⚠️ Sales drawing and PS-19902-011-001 not read (molex.com blocks scripted download): solid-wire acceptance and adhesive lining unconfirmed. Alternatives not chosen: Mueller BU-191640043 ($1.07, 1,185; datasheet not read), Panduit ESV14-ESV18-Q (StrongHold vinyl, not heat-shrink).
- **Ground:** the outlet has one G slot for one 14 AWG solid wire, so the G tail, C16's FG and C17's outlet PE meet in ONE closed-end splice (1 × 14 + 2 × 18 = 7,360 CM, 14-10 class, adhesive-lined heat shrink over it, MPN OPEN like the inlet PE splice). A Molex 19164-0044 16-14 butt splice was rejected for this: 2 × 18 AWG UL1015 side by side is about 5.9 mm, over its 4.95 mm insulation entry. C17 outlet PE now 240 (was 290 to the tab) ⚠️, route 52 est.
- **Tie-down:** splices staggered ≥ 15 mm and tied to the lid-lead bundle each side, so the IDC slots carry no pull (C16 note).
- **Lengths ⚠️:** stranded 210 incl. the 150 lid loop, tails 60; routes 150 / 30 are estimates until main-battery sends A2 for the IDC outlet.
- **Checks:** chk_fit now knows solid vs stranded (terminal `cond`; IDC solid-only, TE 2-520128-2 flag stranded-only per C-520128 note) and mixed-gauge splices (`mix`). New planted faults: stranded 14 AWG into the IDC, 18 AWG into the IDC, 18 AWG in the 14-16 side, 14 AWG in the 18-22 side, 6 wires in the G splice, solid wire in the TE flag. The FASTON tab/orientation plants that used the old outlet tab now use the relay tab and a planted straight route. Dense sheets (7+ rows) get a smaller note font. The 739W-X2/04 BENCH pull-test is gone with the /04.

## 2026-12-03 rev Q: Schurter 6100-3 inside-mount inlet, vendor lid harness (Chris MB-23 A)

Chris, MB-23: "Decision: A. The part is 3 dollars? Yea option a". main-battery merged lid-rear-inlet (93d893c, tag v17-rear-inlet).
- **Inlet:** Schurter **3-144-633** = 6100-3, screw flange mounted from inside the lid, solder terminals **3.5 × 0.8** (typ_6100-3.pdf, 01.10.2025, p.4 order table). E = 20.5 behind the flange (p.3), IEC 10 A / UL-CSA 15 A 250 VAC, > 2 kVAC L/N–PE (p.1). DigiKey 486-3-144-633-ND $2.73 (main-battery API 2026-12-03). Now a **vendor-bought part** in bom.csv, not a loose line.
- **Lug (new TERMS SLD6100):** lug 3.5 × 0.8 ✓ (p.4). Hole **not dimensioned** ⚠️: p.3 draws one generic tab (6.0 wide, i.e. the 6.3 QC tab) with a round hole 1.82 line-centre (scaled at 25.25 px/mm from the 48 flange, 800 dpi), read as 1.6–2.0. Wire range, strip length and pull rating not stated ⚠️. Pitch L–N 14.0 and PE ≈ 4 off the L/N row, scaled from the p.3 front view ⚠️. The hole blocks release (unready), not a budget quote.
- **chk_eyelet on the 6100-3:** 18 AWG conductor 1.30 max + 0.2 ≤ 1.6 ✓ (if the first article shows < 1.5 clear, the vendor wraps round the lug instead). Boot Q5-3X-1/4: joint 3.5 × (0.8 + 2 × 1.30) = diagonal 4.88 + 0.3 ≤ 6.0 supplied ✓; recovers to 2.0 ≤ 2.60 insulation ✓; 600 V / 125 °C ≥ wire ✓.
- **One lid harness:** C15 + C17 (and C16 at the outlet G splice) ship as one assembly. Vendor buys the inlet, solders and boots L/N/PE, fits the C13, then hipot 1500 V AC (L+N to PE), 20 N / 10 s pull on each inlet lead ⚠️ proposed, continuity. Two sheet numbers kept for the checks.
- **Dropped:** TIN1061 customer-solder ends, the loose boot and loose 6162.0005 lines. chk_custsolder still runs and finds no such ends; its 4 planted faults now run on a fixture (custify) that recreates the rev P layout, and the selftest asserts no live cable has a customer-solder end.
- **Chris at lid assembly** (main-battery `versions/v17-option-d/README.md` "Lid mains wiring order, superseded (Chris, MB-23)", 93d893c): inlet in from inside into the 28.5 × 21 cut-out; 2 × ISO 7380 M3 × 10 from outside, spring washer + nut, 0.4 N·m; press the C16 outlet's IDC tails; PE continuity lid stud → PE lug < 0.1 Ω. No mains soldering by Chris.
- **Lengths unchanged from rev P** (harness17_paths.json at 30a6031 identical to v17-lid4: A1 117.8 → L/N 320; inlet PE 48.8 + 11.3 → 270). Pending main-battery post-merge confirmation. ⚠️ main-battery reused the 1061 joint envelope; the 6100-3 lugs sit ≈ 2.3 deeper and the PE lug ≈ 4 (not 10.8) off the L/N row. Both are inside the 150 loop; not re-cut.

## 2026-12-03 rev P: C15 L/N from v17-lid4

main-battery tag v17-lid4 (3f69143, clean run): A1 now ends in the L/N joints, route 117.8 (was 120.6 to the inlet face + 11.2 / 25.2 straight-line gaps). L 350 → 320, N 340 → 320 (117.8 + 50 → 170 + 150 lid loop). The last few mm to each eyelet are inside the joint block, covered by the 6 mm strip. Other lid lengths unchanged.

## 2026-12-03 rev O: inlet end free, Chris solders (lid review 4, B1)
main-battery `versions/v17-option-d/README.md` "Lid mains wiring order" (987e8e8) and `docs/lid-parts.md` B1: the 6162.0005 snaps in from the front and A1's molded C13 (36 × 26 × 22) can't pass the 19.7 × 29.9 cut-out, so the vendor can't ship the inlet soldered on.
- **C15 L/N and C17 inlet PE** end **stripped 6 (up to 7) and tinned** (new terminal TIN1061, "stripped+tinned (customer solder)", datum = tinned tip). ⚠️ Schurter states no strip length or wire range (typ 1061 datasheet 21.09.2026, PCN 21996); 6 is derived: 1–2 insulation gap (IPC/WHMA-A-620 hook) + 1.7 through the eyelet + ≥ 180° wrap round the 0.8 lug; Chris trims any excess.
- **Loose parts:** 5 × 12 mm Qualtek Q5-3X-1/4 boots (3 + 2 spare) cut and bagged with C15; **Schurter 6162.0005 inlet: Chris buys** (bom.csv row "loose, Chris buys (not supplied)").
- **Tests:** vendor hipot 1500 V AC + continuity on the cable as built, before shipping. The 20 N pull test is dropped (the vendor never makes that joint).
- **Chris at lid assembly** (both sheets): snap the inlet in, boot + hook + solder L/N/PE, shrink, tie within 30, then bench check 500 V DC L/N→PE ≥ 10 MΩ ⚠️ and PE continuity lid stud → PE lug < 0.1 Ω.
- **New check `chk_custsolder`:** every customer-solder end needs a cited strip length, a "CHRIS AT … ASSEMBLY" note (500 V DC test, PE continuity, source), loose-parts lines for its part and boot, and no note claiming a vendor joint or pull test. Planted faults: assembly note removed, boots not bagged, pull test re-added, strip uncited.
- Lengths unchanged from rev N (main-battery will send new routes).

## 2026-12-03 rev N: lid re-cut from main-battery tag v17-lid3 (90a8502, full run CLEAN, lid closed)
Solder-terminal inlet 6162.0005 at (146.7, 9), outlet (147.5, 50), lid stud (167.5, 60). Rule unchanged: route + 50, rounded up to 10, + 150 loop on lid leads. Where a model path stops short of the joint, the rest is a straight line from the path end to the joint ⚠️ (not modelled).

| Lead | Route (mm) | Rev M → N |
|---|---|---|
| C07 button (H4) | 93.8 | 300 → 300 |
| C15 N (A1 120.6 to the inlet +y face + 11.2 under the body ⚠️) | 131.8 | 330 → 340 |
| C15 L (A1 120.6 + 25.2 under the body ⚠️; no breakout, no flag) | 145.8 | 380 → 350 |
| C15 PE (bundle 76.7 + jump 6.8 ⚠️ + w_a1_pe 42.4, in-pack, no loop) | 125.9 | 170 → 180 |
| C16 L/N/FG (A2 47.7 to the outlet underside + 22.2 to the −y-face splices ⚠️) | 69.9 | 250 → 270; solid tails 60 +0/−3 (route 30 ⚠️) |
| C17 inlet PE (48.8 + 11.3 to the eyelet ⚠️) | 60.1 | 260 → 270 |
| C17 outlet PE (84.1 + 25.5 to the G splice ⚠️) | 109.6 | 290 → 310 |
| C17 lid bond, stud (167.5, 60) | 27.7 | 230 → 230 |
| C17 splice → chassis ring | ≈ 10 ⚠️ | 60 → 60 |
| C04 adapter (splice 80 from J4; GV14 → splice ≈ 141, cut 175 = 34 over) | 80 | 130 → 130 |

- The C15 flag and breakout data are gone from the live cables; the 6162.0010 flag fixtures stay for the selftest only.

## 2026-12-03 rev J: final lid re-cut (main-battery tag v17-lid2, 835412b, full run CLEAN)
Lengths from cad/harness17_paths.json, lid closed; route + 50, rounded up to 10, + 150 loop on lid leads.

| Lead | Route (mm) | Rev I → J |
|---|---|---|
| C07 button (H4) | 93.7 | 300 → 300 |
| C15 N (A1 bundle, C13 → N flag +y) | 128.2 | 340 → 330 |
| C15 L (bundle to breakout (150, 30, 294.5) 102.5 + w_a1_ac_L 76.7, flag −y) | 179.2 | 340 → 380 |
| C15 PE (charger → splice, not modelled) | 113.1 ⚠️ | 170 → 170 |
| C16 L/N/FG (A2 → outlet underside) | 49.0 | 250 → 250; solid tails 60 +0/−3 on the outlet's +y face |
| C17 inlet PE (flag +y) | 59.8 | 270 → 260 |
| C17 outlet PE | 87.1 | 290 → 290 |
| C17 lid bond, stud (166, 60) | 26.9 | 230 → 230 |
| C17 splice → chassis ring | ≈ 10 ⚠️ | 60 → 60 |

- Breakout arc length: computed from the w_a1_ac_in polyline (nearest bundle point 4.8 mm from the breakout, at s = 102.5 from the C13 end).
- Inlet tabs: row along y, faces normal to x (TAB_SRC normal = x). Flags N +y, L −y, PE +y all lie in the tab plane, so chk_orient now passes the A3 inlet PE on data; FLAG_CONFLICT is empty. Planted fault p_flag (exit along x) still fires.
- Chassis ring: TE 165297 rejected. TE CD 165297 rev D2: 1.5–2.5 mm² (16–14 AWG), hole 4.30 for M4, t 0.80; one 18 AWG (0.82 mm²) is under range. New planted fault p_ring165 proves chk_fit catches it. Selected TE 2-34108-2 SOLISTRAND, 22–16 AWG, #8/M4, non-insulated, $0.19 at DigiKey (API, 2026-12-03) ⚠️ TE drawing not read; heat shrink over the barrel.


**2026-12-03 (rev K): lid review 3.**
- Stale summary rows fixed: C15 row said L/N 340, L −x / N +x; C17 row said "splice by the inlet", "M4 chassis ring (2 wires)", outlet PE 240, pigtail 80, lid bond 70. The data says L 380 / N 330 / PE 170, flags L −y / N +y; C17 jumper 60, inlet PE 260, outlet PE 290, lid bond 230, splice at the chassis PE lug, one wire on the M4 ring. README title was rev H.
- New check `chk_text`: every "NAME 340", "A/B 340", "NAME (240" length and "NAME [flag] exits −y" direction in a cable's ends, notes or README row must match that wire's ordered length or model route, and its flag exit; "M4 ring (n wires)" must match the wire count; superseded phrases fail; README rev and status line must match the code. Seven planted faults.
- Schurter 1061 tab positions measured from the p.2 PDF vectors (pdftocairo -svg, 1.860 pt/mm, four dims agree to 0.2 %): L −7.0 / PE 0.0 / N +7.0 along the row (pitch 14.0, PE midway), all faces normal to the 23 mm axis; side view tab lines at ±5.40 → **PE row 10.8 mm off the L/N row** ⚠️ scaled, generic drawing. The front-face PE pin is 4.0 off, which is not the tab offset.
- New check `chk_flag`: TE C-520128 rev Y body (4.9 behind / 9.8 ahead of the tab centreline along the wire, 4.75 thick as 1.2 + 3.6 about the tab plane, 5.97 funnel over the last 5.9, wire axis 1.2 to the 3.6 side, ⚠️ scaled) + 25 mm of lead, both handednesses, ≥ 1 mm. L −y / N +y / PE −y: L–PE +5.4, N–PE +3.6, L–N +4.2 mm. Planted: PE at 4.5 (main-battery's reading) → −0.9 mm; PE +y at 5.0; two flags on one pin; exit off the row; flag with no exit.
- Lengths unchanged (v17-lid2 835412b); re-cut after main-battery's 1a1f4d4 inlet move to (143, 6).
- **Update (main-battery, after lid review 3):** inlet centre (143, 6), tab row along y, pitch 14: L −y, N +y; PE tab at pack (153.8, 6), 10.8 mm off the row, flag **+y**, lead in from +x/+y at y ≈ 18. Flag zones in the model: L/N x 138-148, y −12.3…24.3; PE x 150.8-156.8, y −0.4…17.3. Clearances (TE C-520128 rev Y): L-N 4.2, N-PE 5.4, L-PE 3.6 mm. Set C17 inlet PE flag to +y in the re-cut.
- **Superseded (main-battery, 2026-12-03 evening):** flags dropped. Inlet becomes **Schurter 6162.0005** (1061 solder-terminal version, same body/latch/cut-out, ≈ 20.7 mm deep, DigiKey 486-4413-ND $3.07), at (146.7, 9); L, N, PE soldered and all leaving **+y** into the A1 bundle (no L breakout). Outlet (147.5, 50), IDC tails on its −y face. Lid stud (167.5, 60). w_a1_pe stays its own lead. **pcb decision:** the harness vendor solders the inlet (W1), so C15 ships as an inlet assembly (boots, hipot, pull test). Report: main-battery docs/reviews/inlet-leads-2026-12-03.md. Re-cut once from the next clean run.


## Rev L (2026-12-03): inlet assembly, Schurter 6162.0005
- Inlet **6162.0005** = 1061-X-2220-A-300: L/N/PE short solder terminals (Schurter typ 1061 datasheet 21.09.2026 p.4), E 23.7 → 20.7 mm behind the panel (p.2). DigiKey 486-4413-ND $3.07 (API 2026-12-03). Schurter's product page has no terminal drawing; the STEP link is blocked to scripts.
- **Eyelet** from Schurter PCN 21996 (15.05.2012, on DigiKey's media list): the 6162.0003/.0005 lug became the standard short solder terminal **0701.0112, 3.6 mm wide × 5.5 mm long** above the terminal base (dimensioned). The slot is not dimensioned: scaled from the PCN raster (150 ppi) at 8.89 px/mm (3.6 → 8.89, 5.5 → 8.91, flange 34.6 → 8.76: three dims within 1.7 %): **2.0 × 2.7 mm line-centre, ≥ 1.7 mm clear, centre 2.2 mm from the tip** ⚠️. Lug thickness ⚠️ not dimensioned (0.8 assumed). Pitch 7.0 (L / PE / N) and the PE eyelet 10.8 mm off the L/N row from the p.2 vectors (rev K) ⚠️.
- **Wire fit:** UL1015 18 AWG stranded conductor ≤ 1.30 mm ⚠️ calc (16 × 30 AWG) through ≥ 1.7 mm: 0.4 mm spare. The insulation (2.6–2.95) stops at the lug; it doesn't go through.
- **Boot:** Qualtek **Q5-3X-1/4-01-QB48IN-25**, 3:1 dual-wall adhesive-lined, 6.0 supplied / 2.0 recovered, wall 1.00, −55…125 °C, UL E236137 125 °C VW-1 **600 V**, 2.5 kV AC 1 min (Qualtek Q5-3X datasheet); $3.81 per 4 ft (DigiKey API 2026-12-03). 12 mm cut per joint. The hooked joint is 3.6 × 3.4 (diagonal 4.95), so the boot passes with 1.05 mm spare and shrinks to 2.0 onto 2.6 insulation. 3/16 (4.8) won't pass the joint; 3/8 (3.0 recovered) won't grip.
- **Booted envelope vs main-battery's model block (17.6 × 3.5 × 8 on the inlet's +y face, 24 deep):** each joint 5.6 along the row × 5.4 thick, along the lead from 2.7 behind the eyelet plane to ≈ 9.3 in front (≈ 12 mm), bottom ≈ 21.7 behind the panel. Three joints: **19.6 along the row** (> 17.6), **≈ 12 along the exit** for the L/N row (> 3.5), plus the PE row 10.8 off it, so ≈ 22.8 across both rows. Depth 21.7 fits 24 ⚠️. Block needed ≈ 19.6 × 22.8 × 8 (or 19.6 × 12 × 8 per row).
- New check **chk_eyelet** (7 planted faults): conductor max OD + 0.2 ≤ eyelet clear width; solid wire refused; boot supplied ID ≥ joint diagonal + 0.3; boot recovered ID ≤ wire min OD; boot V/°C ≥ wire's; boot cited. The flag/orient/tab plants now run on a fixture (the rev K flag layout planted onto a copy), and the fixture itself must be clean.
- Tests on C15 (proposed): hipot per the mains rule (1500 V AC 1 s, L+N to PE; Schurter rates the 1061 > 1.5 kVAC L/N–PE for 1 min), 20 N for 10 s pull on each soldered lead ⚠️ proposed, visual inspection.

## Rev M (2026-12-03): C04 adapter + solder sleeves; C07 button final
- **Decision** (main-battery; Chris on MB-18: "Just choose! Contactor coil, you own that"): no GV14 consignment. C04 = J4 Mini-Fit Jr 2-pin + 2 × 22 AWG UL1569, free ends stripped 9.5 and tinned. At pack assembly Chris cuts the GV14's own coil leads and joins them with solder sleeves (heat gun, no iron).
- **GV14 lead:** Sensata GV14 datasheet rev 28-Apr-2022 gives only "flying leads 38 cm (15 in)", red X1+ / black X2−; gauge, OD and insulation are not stated ⚠️. Assumed 22-16 AWG (signal-wiring.md: 20 AWG silicone, from the GX14/MX14 sisters, unconfirmed).
- **Sleeve: TE Raychem CWT-9002** (SolderSleeve one-step wire splice, low temperature, red rings). TE customer drawing CWT-900X rev 11 (July 2020): bore 2.7 min, L 42 max, **total conductor 1250-3500 CMA** (0.8-2.0 mm²), stranded Cu wire rated ≥ 85 °C, −55…125 °C. 22 AWG (643) + GV14 lead 22-16 AWG = 1,285-3,226 CMA, inside; 20 AWG = 1,665. A 24 AWG lead would need CWT-9001 (450-1500). DigiKey CWT-9002-ND **$0.81 (1), $0.687 (10)** (API 2026-12-03). Not in the vendor BOM: Chris buys 4.
- **Install** (TE RPIP-824-00 rev G, 26-Jun-18): strip 9.5, overlap ≥ 6.0 (twisted, ≤ 1 mm²), heat gun Steinel HL1802E + PR-25 reflector at 650 °F (343 °C; TE gives a 100 °F window), until the solder ring is gone and a fillet ≥ 4.5 shows; end rings sealed.
- **Lengths:** w_h3_coil 221 (main-battery cad/harness17_paths.json). Splice centre 80 from J4. C04 ordered 130 +10/-0 (route 80 + Mini-Fit 17.6 + strip 10 + 10 slack = 117.6 needed; margin 12.4). GV14 lead cut to **175 mm from the cap to the stripped tip** (route 141 + 25 slack + strip 9.5), cut long rather than short. Total slack ≈ 50 mm over 221.
- **Checks:** W3 doesn't apply (the coil is driven from the BMS's J4 output, not pack copper; 0.23 A hold, 3.9 A for 75 ms pick-up, within 22 AWG 7 A and Mini-Fit 9 A). New `chk_sleeve`: wire + mate lead (known, or its cited assumed range at both extremes) inside the sleeve's CMA range; both insulations enter the 2.7 bore; wire ≥ 85 °C; stranded only. Four planted faults: 10 AWG in the CWT-9002, a 24 AWG GV14 lead, an uncited assumed gauge, an 80 °C wire. An unread mate gauge blocks release.
- **C07:** E-Switch PV1F240SS (silver) is the final button (main-battery); the gold-variant search is closed. Dry-circuit tarnish fallback is the rev D wetting capacitor.

## Pending install notes for the next sheet rev (main-battery b8131f8, 2026-12-04; no length change)
- Inlet PE lead leaves the Schurter 6100-3 PE lug toward +x, 36° up (was +y, 6 mm from the outlet body).
- H201 chassis ring tongue points −x (was −y).
