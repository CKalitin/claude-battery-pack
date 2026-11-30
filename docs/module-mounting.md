# Module mounting: how the cells are held, and why (D47, 2026-11-30)

Brief (Chris, 2026-11-30): "extreme iteration on module mounting … the best part is no part … it must be beautiful … properly constrained … professional guidelines where they fit a hobby pack."
Blog post: [It Must Be Beautiful](https://ckalitin.github.io/posts/must-be-beautiful/) (an elegant design gets the function with the least complexity; a loose wire ended UBC Solar's FSGP 2025).

**Result: the cassette.** One bent aluminium **cell tray** + two identical **top rails** + the two end plates and four rods we already had. It deletes the G10 floor ($97–105), the G10 frame ($96) and 4 standoffs. Every cell is held in all six directions by metal, not by friction, and the module is fixed at the front and free to grow at the rear.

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

## 2. What was wrong before (measured, not guessed)
| Part (D46) | Finding | Where |
|---|---|---|
| G10 frame ($96) | As a sideways beam it sags **36 mm at 5 g**. All sideways support was friction | `screening.py` |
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
| **C10** | **Bent tray + two top rails (the cassette)** | **−5** | **Chosen**: tray = floor + frame + seam cover in one part |

## 4. The design
- **Tray** (5052 .090, 2 bends): 30 mm webs hold the cell bottoms sideways; covers the shell seam; ties both body halves.
- **Top rails** (5052 .090, 1 bend, the same part turned 180°): flange 0.5 mm over the cell shoulders (up), web beside the cells (sideways). The web drops into a slot in each end plate, so it can't twist. The four deck-1 standoffs clamp it: **no new fastener at the ends**.
- **Mid supports:** three more of the same 15 mm standoffs on set screws in M4 taps in the rails. They tie the rails to deck 1 and stop the deck bouncing.
- **End-plate feet:** two 10 × 3.8 mm feet per plate drop through the tray *and* the shell floor. Lengthways load goes end plate → shell floor directly.
- **Exact constraint:** the front end plate is the datum. −y feet locate y (0.15 mm), +y feet float (0.6 mm). Rear slots (feet, screws, rails, deck 1) give 3 mm for swelling. The LED gap never changes because the front never moves.
- **Locks:** DIN 985 nylocs in the T-slots instead of square nuts. Same count.
- **Insulation:** PET wrap + one folded Mylar sheet below and one above (0.25 mm) + powder coat.
- The rail has a 42 mm notch so it stays 8 mm from the pack − arm.

## 5. Results
FE: gmsh tet10 + CalculiX, checked on a cantilever (tip 0.1903 vs 0.1905 mm, f1 834 vs 835 Hz). Friction is ignored unless stated.

| Check | Value | Limit |
|---|---|---|
| Rail, up (half the cells) | 0.15 mm/g, 10.6 MPa/g → yield at **18 g** | 5 g (3.6×) |
| Rail, sideways (tied at 2 points) | 0.38 mm/g web, 17.6 MPa/g → yield at **11 g** | 5 g (2.2×) |
| Tray web, sideways | 0.1 mm, 37 MPa peak at 5 g; 246 MPa peak at 33 g | 193 MPa |
| Feet (4 total, 2 carry) | 14 kN peak in the 0.10 m drop vs ≈ 27 kN bearing ⚠️ | 1.9× |
| Deck 1 | 0.25 mm sag at 1 g, first mode **38 Hz** (was 0.69 mm, 24 Hz) | — |
| End plate at 300 kgf | bow 0.112 mm, 39 MPa (99.5 %) | EVE 0.1 mm |
| End plate at 30 kN (EOL, rigid-fixture figure) | **399 MPa > 276**: would yield. Our frame is compliant, so it won't see 30 kN ⚠️ | open |

![shock](img/mount_shock.png)

Peak cell motion inside the module (Coulomb friction + gapped stops):
| Pulse | Up D46 | Up D47 | Up D47, no friction | Side D46 | Side D47 |
|---|---|---|---|---|---|
| 10 g, 11 ms | 1.0 mm | 0.8 | 2.6 | 1.7 | 0.9 |
| 0.10 m drop | **10.5** | 3.7 | 5.1 | **10.5** | 2.3 |
| 33 g, 11 ms | **25.5** | 5.5 | 7.2 | **23.3** | 2.7 |

At 33 g the rails bend permanently but keep the cells (the stop force, 5–7 kN, is above their 2.8 kN elastic limit). They are elastic to 10 g even with all friction lost.

**Rod height sweep** (end-plate bow at 300 kgf, rods at cell centre ± z): ±37 0.202, ±46 0.151, **±54 0.121**, ±61 0.113 mm. Kept ±54: ±61 would hit the rails and the tray.

## 6. Traps
- **T1** A frame looks like a constraint in CAD. Compute its stiffness.
- **T2** An angle held only by one flange twists: 5.2 mm at 5 g until the web was captured in the end-plate slots.
- **T3** CalculiX with 4 threads gave non-linear garbage (a 7 kN case off by 13 %). Run single-threaded and check that results scale.
- **T4** Bolting a swelling module at both ends. Fix one end, float the other.

## 7. Open
- ⚠️ Friction μ 0.2, G10 modulus, LF105 edge radius, EOL growth and the UN formula are assumptions.
- ⚠️ Mylar on metal needs a hipot check after assembly (FS wants rigid insulation). Pack is floating with insulation monitoring.
- ⚠️ SCS quote for .090 5052 parts not taken yet.
- ⚠️ End plate at EOL force: log stack length at service.
