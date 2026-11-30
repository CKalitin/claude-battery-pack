# LED board review 1 (independent, board commit a58fe94, 2026-11-30): 0 BLOCKER, 4 MAJOR, 7 MINOR

| # | Finding | Action |
|---|---|---|
| M1 | Pack GND 0.45 mm from M3 shanks, under metal hexes | ✓ copper-free 5 mm round H1-H4 both layers; main-battery makes standoffs, spacers, screws nylon. Notch tabs (chassis) stay within 7 mm of copper (0.9 mm): pours pulled back 1.5 mm (0.9 mm above the right notch, where the pixel pads are 1.4 mm away anyway); tabs get Kapton ⚠️ **main-battery puts this exception to Chris** |
| M2 | 5 air holes break the outline, 4 thin webs | ✓ merged into Edge.Cuts; (18,1) (18,19) (20,1) (20,19) now Ø4.6 (web ≥ 1 mm) |
| M3 | J1 joints 0.25-0.40 mm from pixels and caps | ✓ C1, C310 moved; J1 pads Ø2.5. LED1 0.45 and LED41 0.98 mm: iron ≤ 260 °C, mask the pixel, solder J1 first (fab note) ⚠️ |
| M4 | No fiducials, rails | ✓ 3 fiducials; 5 mm rails on the long sides, mouse-bite tabs clear of the notches (fab note) |
| m1 | Parity issues | ✓ led_names.py, library ID on pixels ⚠️ re-run parity |
| m2 | Silk pin labels misleading | ✓ one 2-line block; pin 1 triangle |
| m3 | No test points | 5 V, GND, DATA probe at J1's tails; DOUT_END not added, NOTE |
| m4 | One via per bridge end | ✓ doubled where room |
| m5 | led_drop.py misses spokes | ✓ noted in the script's use: mV totals only |
| m6 | Two rotations, no F.Silk pin 1 | fab note: check first article; CPL rotation check at the fab |
| m7 | Stale docs | ✓ led-link.md; spec by main-battery |

Reviewer's addendum: not checked: J1 tail length, plug to lid, header and cable clearance; stock and fab capability; thermal; signal edges; 22 µF derating; notch-tab x overlap (0.9 mm is CAD offsets only). It saw LED41 and LED138 without 5 V in its 0.3 mm grid (KiCad: 0 unconnected; thin spokes suspected): **inspect both by hand.** m4 is eleven islands, not ten. The "repair" wording in M3 is the reviewer's extension of datasheet p 12. It also broke the 500 MB cap twice (1,149 and 694 MB); that may have added to the memory pressure.
