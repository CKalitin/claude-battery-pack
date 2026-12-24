# Dashboard redesign: ideas (2026-12-24)
Working sketches for Chris, made-up data. Source of the design rules: Tufte, The Visual Display of Quantitative Information, ch. 6 (p. 123-137) and double-functioning labels (p. 149-152); he asked for maximum data-ink.
- `pack_lines.py OUT.json`: line drawing of the pack (11 kB) from main-battery's `versions/v17-option-d/web3d/pack.glb`; taps, NTCs and the current path from main-battery's `docs/dashboard-model.md`, LEDs from `cad/led_pixels17.json` (309 pixels: the older LED board; REV C has more, map to update). Current path confirmed by main-battery, 2026-12-24.
- `ideas.src.html`, `build_ideas.py PACK.json OUT.html`: the page. Live copy (private to Chris): https://claude.ai/artifact/Tx28RsknpTeuo88EMBexcP
- Bug found by Chris: the page's capital-letter labels turn mΩ into MΩ. The values are milliohms.

## Round 2 (2026-12-24, after Chris's notes on round 1)
- Rule: zero is always labelled where a zero means something (power, current, charge, energy, sag, difference from average). Voltage and temperature keep their own range, marked by a cut at the foot of the scale.
- Current: the real busbars are tinted by current and the dots follow their centrelines (main-battery's CAD boxes), replacing the straight red lines he didn't like.
- Each parallel pair is one block with its voltage; the first screen fits 1920x1080, 1280x720, 768x1024, 390x844, 360x640 and 844x390.
- Dropped: numbers plotted as their own marks (round 1 idea 4, "took it a little bit too far"), now plain hourly bars; the box plot (idea 3), now one row per pair in mV from the average.
- Added: when will it be empty.
- The explosion gaps (80, 215 and 95 mm) are invented to show the layers.
