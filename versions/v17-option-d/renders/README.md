# v17 renders
| Files | Model | Rendered (UTC) |
|---|---|---|
| `v17b_01`…`v17b_11_current` (hero, rear, open, harness, top, module, exploded, feet, section, corner, high-current paths) | fuses on the BMS board, ESP32 = Espressif model in 03, 04, 05 (06:30-06:47; the other views show a box), P3 261 mm. **Not yet:** charger brackets (D51), new flex outline and R 7, B+ tie and coax move | 2026-12-01 05:43–06:21 |
| `v17b_11_current_code`, `v17b_12_conv`, `_conv_code` (re-rendered 06:25-06:30) | high-current path only (red +, blue −, gold series bars) | 2026-12-01 03:15–03:17 |
| `v17b_12_conv`, `_conv_code` | how the charger and inverter connect, from the rear | 2026-12-01 03:57–03:59 |
| `v17p_*`, `facet_*` | older plain renders of early v17 | 2026-11-27…28 |

Drafts (32–48 samples). Earlier versions of each file are in git history. Full-size PNGs are not in git (`cad/out*/` is ignored). Re-render: `heavy-run ~/.cache/blend/app/blender -b -P cad/render_blender.py -- <views>`.
