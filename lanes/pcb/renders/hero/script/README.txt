PCB-16 hero renders. Run: script/run.sh (KiCad 10 kicad-cli + Python PIL).
Board files are NOT modified: prep.py writes render-only copies to work/ with
black mask / white silk (BMS, LED), amber polyimide coverlay (flex), and simple
stand-in VRML models for parts KiCad 10 ships no model for (Molex Mini-Fit Jr
5569, Keystone 3517 fuse clips, ESP32-S3-WROOM-1U, Inolux IN-PI20TAT pixels,
small TI/Infineon packages). Stand-ins are approximate in shape (not maker CAD).
group_top.jpg: top views at one common px/mm scale (approx., from Edge.Cuts bbox).
