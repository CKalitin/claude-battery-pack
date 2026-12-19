# Module mounting: how the cells are held, and why (D47, 2026-11-30)

Brief (Chris, 2026-11-30): "extreme iteration on module mounting … the best part is no part … it must be beautiful … properly constrained … professional guidelines where they fit a hobby pack."
Blog post: [It Must Be Beautiful](https://ckalitin.com/posts/must-be-beautiful/) (an elegant design gets the function with the least complexity; a loose wire ended UBC Solar's FSGP 2025).

**Result: the cassette.** One bent aluminium **cell tray** + two identical **top rails** + the two end plates and four rods we already had. It deletes the G10 floor ([SCS price]–105), the G10 frame ([SCS price]), 4 standoffs and 4 studs; it adds 3 mid standoffs with set screws and screws. Live SCS prices (guest quote 2026-11-30): tray [SCS price], rails 2 × [SCS price], end plates 2 × [SCS price]. **[SCS price] of bent aluminium + a [SCS price] liner replaces [SCS price] of G10 (≈ −[SCS price]).** Every cell is held in all six directions by metal, not by friction (cells 2 and 7 have only 6 mm of rail flange on one side), and the module is fixed at the front and free to grow at the rear.

| ![module](../versions/v17-option-d/renders/v17b_06_module.jpg) | ![exploded](../versions/v17-option-d/renders/v17b_07_exploded.jpg) |
|---|---|
| ![corner](../versions/v17-option-d/renders/v17b_10_corner.jpg) | ![feet](../versions/v17-option-d/renders/v17b_08_feet.jpg) |

## 1. Requirements
| # | Requirement | Source |
|---|---|---|
| M1 | Each cell positively held in ±x, ±y, ±z | Chris 2026-11-30; Formula Student 2026 EV 5.5.9 |
| M2 | Clamp friction is not retention unless physically tested | Formula Student 2026 **EV 5.5.12** ("Friction-based cell mounting requires physical testing") ✓ read in the rulebook |
| M3 | 300 ± 20 kgf clamp, splints ≥ 8 mm thick, side-to-side gap difference ≤ 0.1 mm, insulating film on every splint face | EVE PBRI-LF105-D06-01 rev D §4.3–4.4 ✓ |
| M4 | 3–5 kN clamp, 7 kN max (rev D Table 17; rev E says 3–7 / 10 kN) | EVE ✓ |
| M5 | ≤ 700 N axial on a pole, ≤ 6 N·m: the busbars must not be the hold-down | EVE rev D ✓ |
| M6 | Structural fasteners: steel ≥ M4 8.8 with a positive lock (nyloc); adhesive / preload are not locks | Formula Student T 10.1.2, T 10.2.2 ✓ |
| M7 | Cells may grow lengthways (≤ 2.5 mm at end of life ⚠️) without fighting the shell | structure.md §4 |
| M8 | No added parts; SCS or catalog only; SCS < $2,000 | Chris |

Load cases: 1 g and 5 g handling (v14 rule); 10 g, 11 ms; 0.10 m drop (≈ 37 g, 6 ms); 33 g, 11 ms (UN 38.3 T4 for a 27 kg large battery, √(30000/m) ⚠️ formula from memory). Formula Student's 40 / 40 / 20 g is a racing-car crash case: used as a yardstick only.

## 2. What was wrong before (calculated; nothing here is a physical test)
| Part (D46) | Finding | Where |
|---|---|---|
| G10 frame ([SCS price]) | As a sideways beam it sags **36 mm at 5 g**. All sideways support was friction | `screening.py` |
| M6 rods as side stops | 5.3 mm at 5 g, 339 MPa | `screening.py` |
| Nothing on the cell tops | Up = friction only (7.6 g of clamp friction at μ 0.2 ⚠️). 0.10 m drop: cells move **10.5 mm** | `shock.py` |
| Deck 1 on 4 corners | 0.69 mm sag, first mode **24 Hz** (my beam estimate of 2.6 mm was wrong; the plate FE is right) | `fe_parts.py` |
| Both ends bolted to floor and deck | End-of-life growth fights 8 screws | geometry |
| M4 square T-nuts | no positive lock | T 10.2.2 |

## 3. Concepts
| # | Concept | Parts vs D46 | Verdict |
|---|---|---|---|
| C0 | D46: floor + frame + end-plate feet in the floor | 0 | Frame does nothing (§2) |
| C1 | Longer frame ends against the shell plates | 0 | Plate tabs yield at ≈ 160 N |
| C2 | Rods moved in as side stops, frame deleted | −1 | Rod bends 5 mm / 5 g |
| C3 | Two rods over the cell shoulders | 0 | Clamp no longer centred on the cell: rods would need z ≈ 0 to balance |
| C4 | Thick G10 cap with 16 pole holes | 0 | 19 mm sag at 5 g; loads the poles (M5) |
| C5 | Deck 1 lowered onto the terminal screws | −4 | Loads the poles, and the charger's PE screws come within 7 mm of copper |
| C6 | VHB tape under the cells | −1 | Strong, but not serviceable; the G10 floor then bends 12 mm at 5 g |
| C7 | PET or steel strapping | 0 | Crosses busbars and vents |
| C8 | Full-height C side plates (VDA style), no rods | −9 | Preload not adjustable; one bend tolerance sets cell height; tension through a bent tab |
| C9 | Four identical corner rails, no floor | −6 | Good, but the shell seam at y +24 loses the sheet that covers and ties it |
| **C10** | **Bent tray + two top rails (the cassette)** | **−6** (+9 pieces for the deck mids) | **Chosen**: tray = floor + frame + seam cover in one part |

## 4. The design
- **Tray** (5052 .090, 2 bends): 30 mm webs hold the cell bottoms sideways; covers the shell seam; ties both body halves.
- **Top rails** (5052 .090, 1 bend, the same part turned 180°): flange 0.5 mm over the cell shoulders (up), web beside the cells (sideways). The web drops into a slot in each end plate, so it can't twist. The four deck-1 standoffs clamp it: **no new fastener at the ends**.
- **Deck standoffs:** 4 M4 male-female (8 mm male goes through the rail into the end-plate nyloc, so one part clamps rail, plate and deck) and 3 F-F mid supports on set screws in the rails' M4 taps. The mids tie the rails to deck 1 and triple its first mode.
- **End-plate feet:** two 10 × 3.8 mm feet per plate drop through the tray *and* the shell floor. Lengthways load goes end plate → shell floor directly.
- **Exact constraint:** the front end plate is the datum. −y feet locate y (0.15 mm), +y feet float (0.6 mm). Rear slots (feet, screws, rails, deck 1) give 3 mm; the rod ends stop it at **2.85 mm** (checked by moving the rear end plate, rods and nuts in `clearance_v17.py`; the pre-review model only had 0.96 mm). The LED gap never changes because the front never moves.
- **Locks:** ISO 10511 thin nylocs in the T-slots instead of square nuts. Same count.
- **Insulation:** PET wrap + one folded Mylar sheet below and one above (0.25 mm). Tray and rails are bare aluminium.
- The rail has a 47 mm notch so it stays ≥ 7 mm from the pack − arm and riser.

## 4a. Honest part count
| | Pieces |
|---|---|
| Deleted: G10 floor, G10 frame, 4 lower standoffs, 4 studs | −10 |
| Added for the cell mount: tray, 2 rails, Mylar liner | +4 |
| **Cell mount** | **−6** |
| Added for deck 1 (bounce, rail tie): 3 standoffs, 3 set screws, 3 screws | +9 |
| **Net** | **+3 pieces, ≈ −[SCS price] of SCS parts** (−[SCS price] before the [SCS price] liner) |

The mids are optional for the cells and earn their place on deck 1 (24 → 81 Hz) and on the rails sideways (3.6 → 12 g). Cheapest cut if Chris wants fewer: drop (−70, −57.5) → 48 Hz (−3 pieces). Not simulated: the rail's sideways strength without that tie; it is the one nearest the notch.

## 5. Results
FE: gmsh tet10 + CalculiX, checked on a cantilever (tip 0.1903 vs 0.1905 mm, f1 834 vs 835 Hz). Friction is ignored unless stated.

| Check | Value | Against |
|---|---|---|
| Rail, up (half the cells), as modelled | 0.13 mm/g, 18.6 MPa/g → local yield at **10 g** | 5 g (2.1×) |
| Rail, sideways, tied to deck 1 | 0.34 mm/g, 16.1 MPa/g → yield at **12 g** (30 g if the cells bear on the top 10 mm) | 5 g (2.4×) |
| Rail, sideways, deck 1 off (bench) | yields at 3.6 g: don't throw the bare module; clamp friction (7.6 g ⚠️) also holds it | — |
| Tray web, sideways | 0.02 mm/g, 5.3 MPa/g → yield at **37 g** | 5 g (7×) |
| Feet (4; the 2 front ones carry x) | 14 kN peak in the 0.10 m drop vs ≈ 27 kN bearing ⚠️ | 1.9× |
| Deck 1, 4 corners → +3 mid standoffs | sag 0.69 → **0.05 mm**; first mode 24 → **81 Hz**; 5 g stress 38 → 11 MPa | `fe_deck_supports.py` |
| End plate at 300 kgf | bow 0.112 mm, 39 MPa (99.5 %) | EVE 0.1 mm |
| End plate at 30 kN (EOL, EVE's rigid-fixture figure) | **399 MPa > 276**: would yield. Our frame is compliant and won't see 30 kN ⚠️ | open |

![shock](img/mount_shock.png)

Peak cell motion inside the module (Coulomb friction + gapped elastic stops, `shock.py`):
| Pulse | Up D46 | Up D47 | Up D47, no friction | Side D46 | Side D47 | Side D47, no friction |
|---|---|---|---|---|---|---|
| 10 g, 11 ms | 1.0 mm | 0.8 | 2.4 | 1.7 | 0.9 | 1.6 |
| 0.10 m drop | **10.5** | 3.5 | 4.7 | **10.5** | 2.3 | 2.7 |
| 33 g, 11 ms | **25.5** | 5.1 | 6.6 | **23.3** | 2.7 | 3.3 |

Elastic limit of both rails upwards: ≈ 1.6 kN. The 10 g pulse stays elastic (0.4 kN); a 0.10 m upside-down drop (3.7 kN) and 33 g (5.7 kN) bend the rails locally but the cells stay put. Replace the rails after a hard drop: $33 each.

**Rod height sweep** (end-plate bow at 300 kgf, rods at cell centre ± z): ±37 0.202, ±46 0.151, **±54 0.121**, ±61 0.113 mm. As built ±51.5 (nut clearance for the float; between ±46 and ±54, ≈ 0.13 mm): ±61 would hit the rails and the tray.

## 6. Traps
- **T1** A frame looks like a constraint in CAD. Compute its stiffness.
- **T2** An angle held only by one flange twists: 5.2 mm at 5 g until the web was captured in the end-plate slots.
- **T3** CalculiX with 4 threads gave non-linear garbage (a 7 kN case off by 13 %). Run single-threaded and check that results scale.
- **T4** Bolting a swelling module at both ends. Fix one end, float the other.

- **T5** The SCS quote tool found two errors my checks missed: the rail's rear slot broke out of the edge (now an open fork; deck 1 had the same), and an LED hole 0.55 mm from a rail slot (min 2.39; moved). Upload early.
- **T6** The clearance script found the first rail 5.4 mm from pack copper and two mains wires under 6 mm from the Z-strap. Both are now rules in the rail geometry and the wire router.

## 7. Open
- ⚠️ Friction μ 0.2, G10 modulus, LF105 edge radius, EOL growth and the UN formula are assumptions.
- ⚠️ Mylar on metal needs a hipot check after assembly (FS wants rigid insulation). Pack is floating with insulation monitoring.
- Matte black powder coat on tray and rails: adds cost. Not chosen: bare + Mylar. Adds a second insulation layer if wanted.
- ⚠️ End plate at EOL force: log stack length at service.

## 8. Regulations, read 2026-12-01 (not binding on this pack; Chris asked)
- Formula Student 2026 v1.1 (p. 93; T 3.3.1): EV 5.5.9 each cell's mounting to the T 3.3.1 loads (40 g longitudinal, 40 g lateral, 20 g vertical); EV 5.5.11 per-cell 0.05 MPa shear / 1.0 MPa compression; EV 5.5.12 friction mounting needs physical testing.
- ASC 2026 Rev C (p. 28): 8.4 enclosures electrically isolated with **non-conductive inside**; 8.4.A > 100 Ω/V; 8.4.B modules must not come loose, 5 G forward or vertical. ⚠️ bare aluminium tray and rails inside would not meet 8.4.
- **Deck 1 on four corner posts (`cad/analysis/mount/fe_deck_187.py`):** .125 in 3.51 mm at 5 g, 24 Hz; **.187 in 1.12 mm, 42 Hz**, 19 MPa; .250 in 0.50 mm, 63 Hz.
