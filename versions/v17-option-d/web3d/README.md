# Web 3D model of the v17 pack

`pack.glb` and `pack3d.json` feed the 3D tab of the battery project page (http://ckalitin-server:8380/p/battery/3d). To regenerate them after a CAD build, run `~/.venvs/cad/bin/python cad/export_web17.py`. It reads the built STLs in `cad/out_tower17/stl`, the routed wires in `cad/harness17_paths.json` and pcb's cable sheets (`~/agents/pcb/lanes/pcb/cables/make_sheets.py`), checks the result and prints PASS or FAIL per check. Then run `project model battery versions/v17-option-d/web3d/pack3d.json` to publish. Every input is an argument (`--stl`, `--paths`, `--step`, `--sheets`, `--out`), so the export can be the last step of the build. `--check-image x.png` also renders a group-coloured check view; it needs a display (`xvfb-run -a`). The script never imports or rebuilds `tower17` or `harness17`.

## What is in the GLB
- One mesh node per part. The node name is the STL stem.
- Units are mm, +z is up, in the model's own frame: x is length (front is +x), y is width, the module is centred at x = 0 and the body bottom is at z = 0.
- There are no materials. Colour comes from each part's `function` in the manifest.
- Normals are split at 30° creases, so sharp edges stay sharp.
- Parts with the same geometry share one mesh and differ only by a node translation.
- Parts over 3,000 triangles are decimated with fast_simplification: fasteners by 80 %, the hole-grid plates by 80 %, other parts over 8,000 triangles by 60 %. A decimated part is kept only if it stays closed, keeps its Euler number (so no hole closes up) and stays within 0.4, 0.3 or 0.15 mm of the original. Otherwise a smaller reduction is tried, and in the end the original is kept.
- Wires (`w_*` nodes with a routed path) are rebuilt as closed tubes along the routed path. A single conductor uses the real OD from its cable sheet wire. A multi-wire cable uses the modelled bundle envelope. The antenna coax is 1.13 mm.

## pack3d.json schema
- Top level:
  - `title`, `version` (git short commit), `uncommitted_cad_changes`, `date`, `model_built` (time of the newest STL);
  - `units` "mm", `up` "+z", `model` "pack.glb", `axes`;
  - `step`: the STEP file of the same build, and `step_exists`;
  - `normals`, `cable_sheets_rev`, `standin_note`.
- `functions`: id → {`name`, `color`}. Colour shows what a part does, in the house scheme: orange carries current, dark grey is structural metal, light blue-grey is a cell, green is a PCB, yellow is plastic, pink is rubber or foam, black is an insulator, mid grey is a fastener, warm grey is a bought electrical unit, and red is the enclosure's Gloss Red sheet. Wires have the function `wire`.
- `groups`: a list of {`id`, `name`, `description`, `default`, `count`}. `default` is solid, transparent or hidden. The body, the lid and the front and rear plates default to transparent, so the inside shows at first sight.
- `parts`: one entry per GLB node:
  - `node`, `group`, `function`, `label` (real part name and MPN where the docs give one, with ⚠️ where the docs flag a value);
  - `note` (optional): one line on what the part is for, from the design files only;
  - `anchor`: a point on the part's outer surface, the closest mesh point above the bbox top centre (on a wire, at its midpoint);
  - `bbox`: [[min], [max]];
  - `standin` (optional): what is simplified or unconfirmed when the modelled shape isn't the real one (an envelope, an unconfirmed dimension, or no maker CAD);
  - `open` (optional): true if the mesh is not closed;
  - `decimated` (optional): the reduction that was applied;
  - `real`: what the part actually looks like, as "#rrggbb" (every part), with `real_source`. Sources are the BOM and docs: powder coats from docs/enclosure.md, materials from docs/hardware-bom.md and bom.md, "all PCBs black" and the orange flex from Chris (2026-12-01), and wire insulation from pcb's cable sheets. A multi-wire cable has no jacket, so it shows its dominant conductor colour, with black on a tie. Where no doc gives the colour, the maker's standard finish is used and "(colour assumed)" is added to `standin`, or `real_note: "colour assumed"` is set when the shape is real;
  - on wires only: `color` (the harness colour of the renders) and `harness` (the cable ID).
- `harnesses`: one entry per cable (C01 to C17 from docs/harness-pinouts, plus H7 for the antenna coax):
  - `id`, `name` (what it does), `color`, `nodes` (its wire nodes), `parts` (its plugs, lugs, rings, barrels and ties);
  - `sheet_name`, `status`, `end_a`, `end_b`, `sheet_rev` (from pcb's cable sheets);
  - `from` and `to`, each {`text`, `pt`}: the first run's ends;
  - `length_mm`, and for a single run also `cut_length_mm`, `gauge` and `od_mm`;
  - `colours`.
- Each harness also has `runs`: one per wire node, with
  - `node`, `name` (short title, at most 32 characters), `from` and `to` ({`text`, `short` (at most 28 characters), `id`, `part`, `pt`}; the path runs from `from` to `to`). `id` is shared by every run that ends at the same terminal, and a second ring stacked on the same stud gets its own id. The export checks that ends with one id lie within 15 mm of each other and have the same `short`, and that ends with different ids are more than 2 mm apart;
  - `length_mm` (the routed length), `cut_length_mm` (from the cable sheet), `od_mm` and `od_source`, `gauge`, `colours`;
  - `conductors` (pin, signal, lands_on, awg, wire, colour, colour_hex, cut length, tolerance, amps), `path` (polyline, 0.1 mm) and an optional `note`.
