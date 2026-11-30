# Sense-flex tail, second outline (spine at y +17, 2026-11-30), for main-battery's CAD

`tail.dxf` (mm, layers OUTLINE, BEND, STIFFENER, EXPOSED, CENTRELINE, MARK), `tail.json` (outline points and key numbers), `tail.svg` (picture), `tail.py` (generator: `~/.venvs/flex/bin/python tail.py`, needs ezdxf and shapely). Outline only: no traces, no spine, no ring tabs. Not reviewed, not for fab.

| Item | Value |
|---|---|
| Flat coordinates | U 0 at pack x −135 on the cell tops, V = pack y (spine at +17) |
| Width | 8.0, necking 8 -> 6.5 over x −115...−112 (U 177.5...180.5), 6.5 to the tip |
| Bends | 1: U 19.50...26.02; 2: U 131.52...138.04 (inside R 4.0, neutral axis 4.15 at t 0.30) |
| Jogs | one in the vertical run: 24.3° (19 over 42, z 228...270), and 35.7° (11.5 over 16) on top; centreline corners R 10. 11.3 mm straight after bend 1; the second starts 9.3 mm after bend 2 |
| Centreline length to the tip | 198.8 mm |
| **View** | the side shown is DOWN on the cell tops and **UP at J201**. Contacts are on the far face |
| Stiffener (shown side) | x −111.5 to the tip, plus ears and pull tab |
| Ears | ± 4.5 half width, front at the FH12 front face |
| Pull tab | 4.9 mm wide, +y side, to pack y 36.75 |
| Pin 1 | +y edge (CELL4, pack y 27.25) |

**Assumptions to check ⚠️**
1. **Insertion depth 3.5 mm is a placeholder.** The catalog pages I read give exposed ≥ 3.5 and stiffener ≥ 4.5, not the depth. Measure a real FH12-12S-0.5SH, then change `D_INS`.
2. Connector front face taken at pack x −104.5 (F.Fab outline), not from a dimensioned drawing.
3. Ears overlap the housing side walls (slot half 3.29, body half 5.05). Whether the open lever lets them pass is unproven: check on a real part. My audit said "ears outside the 10.1 mm body"; that would not stop against the front, so it is corrected here.
4. t 0.30 in the bends is the envelope limit; a real single- or double-sided flex is thinner in the bend and 0.30 only at the stiffened tip.
5. Slack (5 mm) is not in the outline: add it in the straight runs if the CAD needs it.
