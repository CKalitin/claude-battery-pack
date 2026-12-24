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

## Round 3 (2026-12-24, after Chris's notes on round 2)
- Time sheet: regular clock ticks, events in their own row (crowded ones become a count); click and drag zooms (two fingers on touch), Zoom out or double-click steps back; energy bars and cell balance follow the zoom.
- Busy stretches: where the current swings over a third of its range 5 times or more within 12 px, the lines become a band (lowest to highest) with the average.
- White-grid bars, which he loved, now in seven charts: energy by hour and by day, typical day, energy by power, hours by charge level, hours by temperature, daily peak.
- Runway also for charging. First-screen text breaks by fact. Sag: zeros marked on the scales, no lines. Contactor see-through so the current is visible behind it.
- Cell voltages: BQ76952 is specified to 5 mV at 25 °C and 10 mV from 0 to 60 °C (SLUSE13B, VCELL(ACC)), so a spread of a few mV is within its error.
- Data is invented; temperatures are a first-order lag (90 min, 0.18 °C per A), not a thermal model.
- Later: a better drawing of the shunt.

## Final sketch (2026-12-24, go-ahead from Chris: "alright I love it"; the real dashboard copies this)
- Two pages: **Live** (pack, sheet of time, energy, balance, empty or full) and **Analysis** (two weeks; each heading is a question and the line under it is the answer from the data).
- Voltage is two graphs: the pack, and each pair from the average in mV. The pairs-in-volts graph is deleted (Chris, 2026-12-24); each pair's volts are on the pack drawing.
- One time axis: thick while a load runs, grey while charging, a hairline when idle, so frequent switching looks like a barcode. Times of changes are dark; clock times fill the gaps.
- Percentages with their times where the charge turns.
- Pictures: `ideas_pack.png`, `ideas_time.png`, `ideas_zoom.png` (busy day), `ideas_full.png`, `ideas_plots.png` (Analysis).

## Fast switching: no averages (Chris, 2026-12-24: "you're averaging over important data")
The busy stretch was drawn as a grey band with the mean through it: about 150 W, a power the pack never ran at, while the pointer read 4 or 340 W. The mean is gone from every row.
- Every recorded value is drawn at its own level. Crowded switches keep dark levels; only the uprights thin out. The filled area is still the energy.
- The pointer reads "4 to 343 W" where three switches or more lie within 8 px; zooming in shows each switch.
- The firmware's history must follow the same rule: a stored mean of a switching minute can never be drawn as a value.
- Checked on both sample days: every level drawn in the power row is a recorded one, and no recorded one is missing.
- For the real page: draw the pointer (line, dots, values) on its own layer. The sketch redraws the whole chart on each pointer move, 137 ms at best on the loaded server (165 ms before this change).
