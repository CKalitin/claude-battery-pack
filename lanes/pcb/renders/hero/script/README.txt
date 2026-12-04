PCB-16 hero renders. Run: script/run.sh (KiCad 10 kicad-cli + Python PIL).
Board files are NOT modified: prep.py writes render-only copies to work/ with
black mask / white silk (BMS, LED), amber polyimide coverlay (flex), and simple
stand-in VRML models for parts KiCad 10 ships no model for (Molex Mini-Fit Jr
5569, Keystone 3517 fuse clips, ESP32-S3-WROOM-1U, Inolux IN-PI20TAT pixels,
small TI/Infineon packages). Stand-ins are approximate in shape (not maker CAD).
group_top.jpg: top views at one common px/mm scale (approx., from Edge.Cuts bbox).

v2 (2026-12-04, Chris on J206: "what's up with the shadows on the connectors here?"):
- Cause: KiCad's lower side lights (elevation -67 deg) shine up through plated holes.
  v1's 0.64 mm square pin stubs sat in 1.8 mm drills, so light leaked round them and
  painted jagged sawtooth arches on the housing faces next to the pins.
  Ruled out by test renders: normals, coplanar faces, SSAO, reflections, shadows, procedural textures.
- Fix: prep.py adds a plug_<board>_<ref>.wrl to every through-hole part: a pin that fills
  each drill (+0.05 mm) through the board, with solder fillets top and bottom. Mounting
  holes, vias and the flex bolt tabs stay open.
- Also: the stand-ins are flat-shaded with explicit normals, sit 0.05 mm above the board,
  and have no coplanar faces. run.sh renders with --quality user and a private config
  (floor and shadows on, SSAO off), and every render goes through heavy-run.
- crop.py writes zoom crops for review (crops/ in the work dir, not committed).
