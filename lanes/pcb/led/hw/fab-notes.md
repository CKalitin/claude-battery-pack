# Front LED board fab notes (draft, not released)

- 2 layers, FR-4 1.6 mm, 1 oz, black mask both sides ⚠️ (mask colour follows the BMS default), silk: white, capacitor outlines on the front, text on the back, ENIG ⚠️ (HASL alternative), min trace/space 0.2/0.2 (0.25/0.3 at caps), min drill 0.3, min via 0.6/0.3.
- 271 plated-free air holes (267 × Ø6.0, 4 × Ø4.6) and 5 open arcs in the outline, 4 × Ø3.4 and 1 × Ø3.0 (J1 peg) NPTH. **Holes within 1 mm of edges: check webs.**
- PCBA: 309 pixels, 309 × 100 nF, R1, 2 × 22 µF, all on the front, two pixel rotations (0° and 180°): check the first article against the datasheet pin 1 (VDD).
- **Reflow peak ≤ 240 °C**; pixels MSL-sensitive: use within 72 h of opening, bake 60 ± 5 °C 24 h if not (Inolux v1.3 p 10-11).
- Hand-solder after reflow, back side: J1 (Mini-Fit 2×2) and F1 (Schurter 0001.2511.PT, leads bent to 31.1 mm pitch, clipped flush on the front, ≤ 2 mm proud). **Mask pixel 1 and pixel 41 (0.45 and 0.98 mm from J1 joints); iron limits (260 °C, 5 s, Inolux p 12) apply to the pixels only: shield them and solder J1 and F1 normally.**
- Panel: 5 mm rails on both 264.9 mm sides, mouse-bite tabs clear of the notches; 3 fiducials on the board (F.Cu 1 mm, mask 2 mm).
- Not checked by any fab: mask webs at 0.5 mm pads, F1 lead bend, J1 tails into the 3.0 mm diffuser gap.
