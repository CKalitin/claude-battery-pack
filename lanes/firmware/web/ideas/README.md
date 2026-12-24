# Dashboard redesign: ideas (2026-12-24)
Working sketches for Chris, made-up data. Source of the design rules: Tufte, The Visual Display of Quantitative Information, ch. 6 (p. 123-137) and double-functioning labels (p. 149-152); he asked for maximum data-ink.
- `pack_lines.py OUT.json`: line drawing of the pack (11 kB) from main-battery's `versions/v17-option-d/web3d/pack.glb`; taps, NTCs and the current path from main-battery's `docs/dashboard-model.md`, LEDs from `cad/led_pixels17.json` (309 pixels: the older LED board; REV C has more, map to update). Current path confirmed by main-battery, 2026-12-24.
- `ideas.src.html`, `build_ideas.py PACK.json OUT.html`: the page. Live copy (private to Chris): https://claude.ai/artifact/Tx28RsknpTeuo88EMBexcP
- Bug found by Chris: the page's capital-letter labels turn mΩ into MΩ. The values are milliohms.
