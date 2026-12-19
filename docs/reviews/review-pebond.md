Verdict: NOT RELEASABLE (0 BLOCKER, 3 MAJOR open). Scope: protective-earth bonding of every powder-coated part (D58), commit 86a979a on master.

# Review: PE bonding through powder coat (D58), 2026-12-04

Reviewer: main-battery-review-pebond (fresh context, artifacts only). Nothing in the design was edited.

## Scope
- **Parts:** front plate FH-M4-12 stud; rear plate 2 × F-M4-2 flush nuts; body A/B S-M3-0 bond clinch nuts (B x 132 / −124, A x −120, z 304); lid FH-M3-10 (unchanged); rings, DIN 6797 J washers, DIN 985 M4 nyloc, ISO 7380 M3 × 4 / M4 × 5 / M4 × 4; jumpers w_pe_bf / w_pe_la / w_pe_lb; bench bond test.
- **Artifacts used:**
  - `versions/v17-option-d/scs_dxf/{plate_front,plate_rear,body_half_A,body_half_B,lid}.dxf`
  - `cad/out_tower17/stl/*.stl`
  - `/home/claude/renders/full_run.log` (02:41, same minute as the commit; VERDICT CLEAN)
  - `cad/tower17.py` BOND_* constants and `bond_nuts()` asserts
  - `cad/flats17.py` hw_check
  - README steps 10b and 16
  - D58
  - `docs/enclosure.md` § bonded design
  - `docs/hardware-bom.md` S1–S16
  - `docs/harnesses.md`
  - `docs/torque.md`
- **Gate:** fasteners, fab and earth before the SCS cart and order.
- **Criteria and sources (copies in `/home/claude/reviews/pebond-sources/`):**
  - **SCS hardware guidelines:** sendcutsend.com/guidelines/hardware/, read 2026-12-04 with curl. H/J/K/N/M definitions. "Press fit nuts install with the load direction pulling the nut **into** the part". "Set the install face in the app". "Hardware is installed before powder coating, hardware will be capped/plugged before coating".
  - **PEM F/F4 flush fasteners datasheet** (pemnet fdata.pdf, 2023-10 upload). p. F-2 metric table, F-M4-2: A (shank) max **2.3 mm**, min sheet 2.32 mm, hole 7.37 (+0.08), C max 7.35, H 7.9, C/L to edge 7.2 mm. p. F-5 metric performance, M4 in 5052-H34: axial strength **1 kN**, recommended tightening torque **0.58 N·m**, pushout **1068 N**. Footnote 3: "Threads may strip or head of the F nut may bend and/or fail if screw is over-torqued beyond these values".
  - **PEM S/CLS nuts datasheet** (damlite S-M3-0ZC_pdf_2). Metric table, S-M3-0: A max **0.77 mm**, min sheet 0.8, hole 4.22, C 4.2, E 6.35, **T 1.5**, C/L to edge 4.8. Performance in 5052-H34, M2–M3 shank 0: pushout **280 N**, torque-out **0.9 N·m** (shank 1: 400 N / 1.13 N·m; shank 2: 750 N / 1.47 N·m).
  - **PEM FH-M4-12 product page:** hole 4.0, L 12, C/L to edge 7.2. In 1.6 mm aluminium: pushout 975 N, recommended nut torque **2.1 N·m**, torque-out **2.9 N·m**.
  - **In-house rules:** checklist (engagement ≥ 1 d steel; bend R ≥ 3 × OD); LESSONS 50 / hard rule 15.

## Counts
36 items judged: 17 PASS, 13 FAIL, 6 NOT CHECKED. The checklist table at the end lists every item.

## Findings

### MAJOR 1: no torque for any bond joint, and the documented torques exceed PEM's limits
- **Where:**
  - README 10b and 16 give no torque.
  - `docs/torque.md` row 20 "PE lug (rear plate, safety) M4 … **1.2 N·m**" is stale (D44) but still the only PE row.
  - Row 27 "Lid, plates (M3 / M4 into tapped or clinch nuts) 0.5 / 1.2 N·m" covers M4 into a nut.
- **Rule:** PEM datasheet limits, cited above.
- **F-M4-2:**
  - PEM recommends 0.58 N·m, giving about 700 N preload, 70 % of its 1 kN axial strength.
  - At 1.2 N·m (k 0.2, d 4 mm) the preload is F = T/(k·d) = **1.5 kN, 1.5× the nut's axial strength**. The thread strips or the nut bends (PEM footnote 3), and a coated [SCS price] rear plate is scrap.
- **S-M3-0 (walls):**
  - The screw goes in from the **head** side, and the ring and washer bear on the nut's own head. All of the tightening torque (thread friction plus under-head friction) is therefore reacted by the knurl.
  - Torque-out in 5052 is **0.9 N·m**. 0.5 N·m from row 27 leaves a 1.8× margin, which is OK only with a torque driver.
  - A hand-tight hex key easily exceeds 0.9 N·m. The nut then spins in the coated wall and cannot be recovered.
- **FH-M4-12 (front):** PEM gives 2.1 N·m recommended and 2.9 N·m torque-out. A "generic M4" 2.5–3 N·m plus the nyloc's prevailing torque reaches torque-out.
- **Fix:** add rows to torque.md and to README 10b and 16. All torques with a torque driver, A2 screws, dry.

| Joint | Torque | Basis |
|---|---|---|
| F-M4-2 + ISO 7380 M4 | 0.5 N·m | PEM 0.58 rec |
| S-M3-0 + ISO 7380 M3 (head side) | 0.4 N·m | torque-out 0.9; preload ≈ 670 N at k 0.2, d 3 mm, under the nut's axial rating ⚠️ not published for code 0 at 180 ksi in this table |
| FH-M4-12 + DIN 985 nyloc | 1.5 N·m plus measured prevailing torque | rec 2.1, torque-out 2.9 |

  Delete row 20, or rewrite it per D58.
- **Check that should have caught it:** `fasteners17.py` has no table of PEM torque and torque-out limits. Add a per-SKU table (PEM datasheet values) and assert that each joint's torque in torque.md is ≤ min(rec, 0.6 × torque-out). Positive control: the current 1.2 N·m row must FAIL.

### MAJOR 2: the F-M4-2 flush nut is modelled and documented wrongly for a 3.175 mm plate, and its install face is unspecified
- **Where:**
  - `cad/tower17.py:353` "flush both faces".
  - `bond_clinch()` models the nut through the full plate thickness, and `bond_nuts()` asserts engagement against the full plate thickness.
  - enclosure.md table: "2.9 / 2.7 mm engagement".
  - hardware-bom S16.
- **Measured / maker:**
  - PEM F-M4-2 is ≈ **2.3 mm long** (A max 2.3; flush on both faces only in a 2.32 mm sheet). The rear plate is 3.175 mm, so the nut sits flush on its press face and **0.875 mm short of the other face**, leaving a Ø7.37 × 0.875 mm counterbore.
  - The model (`pem_bond_clinch.stl`) fills x −168.93…−165.75, the full 3.175 mm.
- **Consequences, by install face (SCS: "set the install face in the app"; none is specified in bom.md, the cart notes or README):**
  - **Pressed from outside** (SCS's stated orientation: the screw load pulls the nut into the part):
    - Thread engagement is 2.9 − 0.875 = **2.0 mm** (M4 × 5) and 2.7 − 0.875 = **1.8 mm** (M4 × 4), 2.6–2.9 pitches.
    - The ring (modelled 8.4 mm across, `pe_ring_RA1/RB` z 319.8–328.2) spans the Ø7.37 counterbore and bears on a ≈ 0.5 mm land of coated aluminium. It dishes into the counterbore under preload.
  - **Pressed from inside:**
    - The ring bears mostly on the nut face, so the clamp is largely internal (good).
    - Screw tension acts in the pushout direction (1068 N; SCS says never load a nut out of the part). The force balance only holds at controlled torque (MAJOR 1).
    - A Ø7.37 × 0.875 mm pit shows on the **rear exterior** at (±49, 324) ("rear as beautiful as the front").
  - Either way, the documented engagement (2.9 / 2.7) is wrong: the maximum is 2.3 mm.
- **Fix options:**
  - **(A, recommended)** Replace both with S-M3 clinch nuts, head inward, like the walls.
    - The head stands 1.5 mm proud. The G10 floor passes 3.85 mm from the plate (enclosure.md), so 2.35 mm is left. ⚠️ Re-run the assembly sweep; the rings and screws still go on at 10b.
    - One SKU family and one screw (M3 × 4 / × 5 per ring count); the clamp is internal to the nut; nothing changes on the rear exterior.
    - In a 3.175 plate, use S-M3-2 if SCS stocks it (A 1.38 mm: thread 2.88 mm, pushout 750 N, torque-out 1.47 N·m). SCS lists S-M3-0 for .040–.500 in aluminium.
    - The IMD ring becomes M3 (H2b already uses an M3 ring at its BMS end).
  - **(B)** Keep F-M4-2:
    - set install face = **inside** (flush on the inner face) in the cart;
    - model the nut at 2.3 mm;
    - correct the engagement to 2.3 mm in tower17, enclosure.md and S16;
    - 0.5 N·m;
    - accept, or show Chris, the exterior pits.
- **Checks that should have caught it:**
  - `bond_nuts()` asserts engagement against `b − tip`, using the plate thickness: the model's own constant (checklist "independent source", LESSONS 7). Give each SKU its PEM thread length (S-M3-0: T 1.5 + A 0.77 = 2.27; F-M4-2: 2.3) and assert engagement ≤ that and ≥ the joint's minimum. Positive control: today's F-M4-2 at 2.9 must FAIL.
  - Add an `install_face` field per PEM hole to the SCS cart manifest, and check that bom.md prints it.

### MAJOR 3: the harness, torque and docs still order and assemble the superseded D44 design; the jumpers have no build or buy line
- **Where:**
  - **`docs/harnesses.md:112` A3:** "chassis lug on the **front +y top screw** (y 77.8, z 310.35; D44…), star washer, M4 ring". D58 moved it to the FH-M4-12 stud at (y 75, z 324).
  - **`docs/harnesses.md:90` H2b:** "ring under the **rear-plate −y top screw** (star washer, ring, M4 nut)". It is now on the RA flush-nut button head.
  - **The jumpers have no row.** The three jumpers (w_pe_bf 46 mm, w_pe_la 67 mm, w_pe_lb 69 mm by `harness17` route; 18 AWG; ring sizes M3/M4) have no row in harnesses.md. hardware-bom.md line 39 says every ring and lug comes from the harness vendor (W1, "harnesses stay vendor-built"), so as documented nobody builds or buys them.
  - **`docs/torque.md` rows 20 and 40** describe the PE lug on a plate screw with a star washer.
  - **Step names don't match the log.** README calls the steps **10b** and **16**; the assembly log (`full_run.log` lines 349, 365) and enclosure.md call them **9b** and **15**.
  - **Wrong engagement numbers in the docs.** S14 says "2.8 mm engagement" (finding 4) and S16 says "2.9/2.7" (MAJOR 2).
- **Fix:**
  - Rewrite A3 and H2b per D58.
  - Add rows to harnesses.md for the three jumpers (green/yellow 18 AWG ⚠️ see note 12; cut lengths = route + service allowance; ring stud sizes: w_pe_bf M3 / M4; w_pe_la M3 / M4; w_pe_lb M3 / M4, or M3 / M3 under fix 2A).
  - Fix torque.md.
  - Make the step numbers match.
- **Check:** extend the docs-consistency stage (or `bom_v17.py`) so that every `w_*` lead in `harness17_paths.json` must appear in harnesses.md, and every `pe_ring_*` must have a ring size in a harness row. Positive control: today's w_pe_bf must FAIL.

### MINOR 4: thread engagement is below the in-house 1 d rule, and the docs overstate it
- **S-M3-0:** thread length = T 1.5 + A 0.77 = **2.27 mm**, 4.5 pitches (PEM). Documented as 2.8 (enclosure.md, S14). The M3 × 4 tip runs 0.5 mm past the shank into the clear Ø4.27 hole, which is harmless.
- **F-M4-2:** ≤ 2.3 mm, see MAJOR 2.
- **Against the rule:** the in-house rule is ≥ 1 d in steel (3 / 4 mm), so these FAIL. PEM rates the joint by its own strength figures, and the joint carries only its own clamp.
- **Fix:** record the exception in D58 with the PEM figures. Consider S-M3-2 in the walls if SCS offers it. Code 2 needs ≥ 1.4 mm sheet (A 1.38) and the walls are 1.6 mm, so it fits. It gives 2.7× the pushout and 1.6× the torque-out in the same 4.22 mm hole, and 2.88 mm of thread.

### MINOR 5: powder coat sits in the clamp path of every ring stack
- **Where:** the wall stacks (ring on the nut head face) and the front stud and rear nuts (lower ring on the plate face). SCS caps the threads only, so the head and plate faces are coated. enclosure.md calls this "irrelevant to the path".
- **The electrical path itself is fine.** It runs through the threads, which need preload to keep the flanks in contact.
- **Preload loss:** the screw stretch at 600 N over a ≈ 3 mm grip is ≈ 2 µm (M3, A_s 5.03 mm², E 193 GPa). A few µm of creep in a 60–100 µm coat therefore takes almost all the preload. The DIN 6797 J flattens at low load and adds little follow-up.
- **Fix:**
  - Re-torque all bond screws at 24 h, then do the bond test (README).
  - Front stud: clamp the rings between a bare M4 thin nut (DIN 439, 2.2 mm) snugged on the coat and the nyloc, so the clamp is metal-only. That needs ≥ 9.3 mm of projection, so use FH-M4-15 ⚠️ (check that SCS offers it).
  - Walls: accept, with the re-torque.

### MINOR 6: removing a plate for service breaks the bond to other parts
- **The chain is in series:** PE → front stud → body B → rear plate → body A.
  - Taking the front-stud nyloc off (front-plate service) disconnects body A, body B and the rear plate. Only the lid stays earthed.
  - Taking the rear plate off disconnects body A and the IMD chassis reference.
- **The brief asks** for a path that survives "removing the lid / a plate for service". Lid: yes. Plates: no.
- **Rule source:** a common rule, e.g. IEC 60204-1 §8.2 ("removal of a part … shall not interrupt the protective bonding of remaining parts") ⚠️ clause not re-read; no governing standard for the pack is named.
- **Fix:** land the incoming PE on a body PEM (the bodies are never removed) and make both plates spurs. Or add to README: "service is with mains unplugged and the Z-strap out; bond test after any plate removal". The bond test after removing a ring is already there, so state it explicitly for the plates.

### MINOR 7: the bench bond test doesn't prove the front-plate and lid joints, and it runs at milliamps
- **Test points:** enclosure.md tests "on a stud thread or a scraped test spot". On the front plate and the lid, the only bare metal is their own bond stud, so the stud-to-panel knurl joint is never measured. The rear plate is proven, because body A is reached through it.
- **Test current:** a 4-wire DMM at mA doesn't stress a loose thread joint.
- **Fix:**
  - Test points: body A and body B at a **lid-screw clinch-nut thread** (a different PEM part in the same panel, bare). The rear plate is proven by the body-A reading. Front plate and lid: either accept the knurl ⚠️ or add a second capped PEM as a test point.
  - Test current: ≥ 10 A DC for 60 s from a bench supply, V/I ≤ 0.1 Ω (IEC 62368-1 §5.6.6 uses about 200 % of the protective current rating ⚠️ clause not read).
  - Scraping a test spot breaks hard rule 15's own intent on a finished part. Remove that option.

### MINOR 8: the wall-screw tool path isn't a real tool
- **Where:** log lines 352, 353 and 367: "nut driver 6 mm × 45 mm along ∓y" from the wall inward at z 304, 20 mm below the rim, with deck 2 and the inverter already in.
- **What a real tool needs:**
  - A 2 mm hex for ISO 7380 M3 is an L-key (short arm ≈ 15–20 mm, long arm up) or a ball-end driver ≥ 75 mm plus a handle along −y, which would cross the pack interior.
  - Starting a 4 mm screw with a ring and a tooth washer on a vertical face needs the stack held on the screw.
- **Fix:** sweep a 2 mm L-key (20 mm horizontal, then 60 mm vertical up) at step 10b. README: "load the ring and washer on the screw, start it with a magnetised ball-end key".

### MINOR 9: short-screw stock, and fitting a longer screw by mistake
- **Stock:**
  - ISO 7380 M3 × 4 A2: available (Westfield Fasteners UK, ~900 in stock; Aspen A4).
  - M4 × 5: found in A4 hex (Aspen) and A2 6-lobe (Zoro, 9000-pack) only.
  - **M4 × 4 ISO 7380: no source found.** S14 and S16 are ⚠️ with no buy link.
- **Mis-fit risk:** the kit also holds M3 × 6 (S4) and M4 × 6 (S1).
  - **M3 × 6 in a wall bond:** the tip lands 1.7 mm past the outer face. The measured gap from the M3 × 4 tip to the lid skirt is 1.1 mm (`pe_nut_BF/AR/BR` → lid, VTK point-to-mesh), so it interferes by **0.9 mm**: the lid scrapes or won't seat.
  - **M4 × 6 in the rear:** the tip lands 0.7–1.5 mm proud of the rear face.
- **Fix:** with 2A, one M3 × 4 / × 5 pair for every bond. Buy links with a stocked A2 source that ships to Canada; bag and label the bond screws separately.

### MINOR 10: PE leads bent tighter than 3 × OD
- **Where:** `full_run.log` lines 39–41 and 81–87:

| Lead | Bend R | × OD |
|---|---|---|
| w_a3_pe_in | 1.8 mm | 0.6 × |
| w_a3_pe_lid | 1.6 mm | 0.5 × |
| w_a3_pe_out | 6.4 mm | 2.2 × |

- These PE conductors sit in this path (splice → front stud and lid). The jumpers pass at 3.9–7.6 × OD.
- **Fix:** re-route, or list them as a reviewed exception. The router stage should FAIL below 3 × OD for PE leads.

### NOTES
- **11. PE ring and jumper ring under one nut:** removing the jumper disturbs PE. Many standards want the PE conductor secured on its own ⚠️ not read. Fix 5 (a thin nut under the PE ring, jumper on top) would also solve this.
- **12. Conductor size:** 18 AWG jumpers and the PE lead have no sizing against the upstream protective device (15 A / 20 A NA branch circuit, the inverter's AC output) or against a standard. NOT CHECKED.
- **13. SCS cart:** the 7 PEM parts are not in the live cart (bom.md line 34 ⚠️). Price them, and set the install face per hole: walls inside; front stud head outside; rear per MAJOR 2. Cost is negligible against the ≈ [SCS price] headroom under the $2,000 cap ⚠️.
- **14. FH studs:** "may sit raised .015 in" on the front plate exterior: cosmetic.

## Measured by the reviewer

**DXF (ezdxf, own script). PEM hole centre to nearest cut edge / to the BA edge (bend line − BA90/2, 2.452 mm):**

| Part | Hole | Edge (mm) | BA edge (mm) | Same SKU (mm) |
|---|---|---|---|---|
| front plate | FH-M4 Ø4.04 at (75, 324) | 11.19 ≥ K 7.19 ✓ | no bends | — |
| rear plate | F-M4 Ø7.37 at (±49, 324) | 9.48 ≥ 7.19 ✓ | no bends | 98 ≥ 10.87 ✓ |
| body A | S-M3 Ø4.30 bond (−120, 413.5) | 13.39 ✓ | 12.28 ≥ N 6.35 ✓ | 15.13 to the lid nut ≥ 8.53 ✓ |
| body B | S-M3 Ø4.30 bond (132, 365.5) | 11.20 ✓ | 12.28 ✓ | 12.87 ✓ |
| body B | S-M3 Ø4.30 bond (−124, 365.5) | 9.53 ✓ | 12.28 ✓ | 11.13 ✓ |
| lid | FH-M3 Ø3.07 | 7.49 ✓ | 7.43 ✓ | — |

These match `DFM_report.txt`. PEM's own C/L-to-edge values (S-M3 4.8, FH-M4 7.2, F-M4 7.2) are all covered by SCS K.

**STL (VTK):**
- **Wall screw tips:** at |y| 86.7, 0.3 mm inside the 87.0 outer face. Gap to the lid skirt: 1.1 mm.
- **Wall stacks:** inner ends at |y| 81.05, outside the lowered-part envelope (|y| 79).
- **Rear screw tips:** at x −168.65 / −168.45, 0.28 / 0.48 mm inside the −168.93 outer face.
- **Front stud:** projection 12 − 3.175 = 8.83 mm. Stack 2 × 0.8 ring ⚠️ + 0.5 washer + 5.0 nyloc = 7.1, so 1.7 mm (2.4 pitches) passes the nyloc ✓.
- **Front nyloc to lid:** 4.2 mm.

## Checklist (scope only)

| # | Item | Verdict |
|---|---|---|
| 1 | DXF flats carry the bond holes, CUT/BEND layers, from the tagged run | PASS |
| 2 | Bend reliefs | NOT CHECKED (no bend changed in scope) |
| 3 | Holes vs bend lines (½ die) | PASS (13.5 mm) |
| 4 | Min flange / max flat | NOT CHECKED (unchanged) |
| 5 | Hole Ø, webs | PASS (SCS resizes to H) |
| 6 | PEM K / N / M | PASS (recomputed) |
| 7 | PEM install face specified | FAIL (MAJOR 2) |
| 8 | PEM part suits the sheet (F-M4-2 in 3.175 mm) | FAIL (MAJOR 2) |
| 9 | Earth on bare metal, no tooth washer through coat | PASS |
| 10 | Bent parts and hardware accepted by the live cart | NOT CHECKED |
| 11 | Bought parts modelled per maker (F-M4-2 length, S-M3 thread) | FAIL |
| 12 | No bought part modified | PASS |
| 13 | Interference / clearance of the bond hardware (mesh) | PASS |
| 14 | Bond parts in a clearance set | PASS (exempt list names them) |
| 15 | Every coated part bonded, path traced | PASS (5 / 5) |
| 16 | Bench bond test adequate | FAIL (MINOR 7) |
| 17 | Fits / tolerances (single holes) | PASS |
| 18 | Fastener rows and stock | FAIL (MINOR 9) |
| 19 | Engagement | FAIL (MINOR 4) |
| 20 | Torque and locking within the maker's limits | FAIL (MAJOR 1) |
| 21 | One stack across model, README, BOM and harness | FAIL (MAJOR 3) |
| 22 | Nothing compressible in the clamp path | FAIL (MINOR 5) |
| 23 | Insertion paths in README order | PASS (log 9b / 15 CLEAR) |
| 24 | Real tool paths | FAIL (MINOR 8) |
| 25 | Service keeps the bond | FAIL (MINOR 6) |
| 26 | Harnesses vendor-built for the jumpers | FAIL (MAJOR 3) |
| 27 | Lead lengths routed | PASS |
| 28 | Bend R | FAIL (MINOR 10) |
| 29 | Conductor sizing | NOT CHECKED |
| 30 | CLEAN log at the tag | PASS |
| 31 | Positive control (hw_check) | PASS |
| 32 | Checks use an independent source | FAIL (`bond_nuts` asserts) |
| 33 | Cost / cap | PASS ⚠️ (negligible) |
| 34 | Live cart priced | NOT CHECKED |
| 35 | One function per part, nothing extra | PASS |
| 36 | Exterior look (rear pits under option B) | NOT CHECKED (no render) |

Totals: 17 PASS, 13 FAIL, 6 NOT CHECKED.

## Not verified
- **ISO 7380 lengths:** the standard's table wasn't read (only supplier listings). Settle it with ISO 7380-1, or a stocked M4 × 4 A2 listing.
- **Ring tongue thickness and width:** the TE drawings weren't read (0.8 mm, 8.4 mm modelled).
- **SCS options:** whether SCS offers S-M3-1 / -2 and FH-M4-15, and its install-face UI. Settle in the live cart.
- **Coat under the cap:** whether SCS's cap leaves the nut head face uncoated. Ask SCS or check the first part.
- **Standards:** IEC 60204-1 §8.2, IEC 62368-1 §5.6.6 and conductor sizing weren't read, and no governing standard for the pack is named in the docs.
- **Sweeps:** the L-key and real-driver sweeps, and the assembly re-sweep for fix 2A, need a light `assembly_v17.py` run.
- **Rear exterior:** the look under option B was not rendered.
