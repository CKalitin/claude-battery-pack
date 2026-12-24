# Changes waiting for the next sheet revision (after rev AG)
**All of these are in rev AH (24 Dec), which is on hold until main-battery's full pack check passes.** Kept as the record of sources until then; the lengths that count are in `lanes/pcb/cables/README.md`.

| Cable | Change | Source |
|---|---|---|
| C02 | LOAD+ length void (stud moved); add C02 to `VOID`. Unfused limit 178 mm: see the sum below | main-battery, 24 Dec |
| C06, C09, C13, C14, C16 | New lengths; C13 and C14 get two wires per pole, a ring each | main-battery, 24 Dec |
| C10, C12 | Charger end: bare strands, strip 12 to 13, not tinned, **no ferrule**, M4 clamp at 1.5 N.m, wire enters from above. Routes about 78 mm (C10) and 224 mm (C12) ⚠️ | charger drawing, main-battery 1370 |
| C15 | L and N 350 (were 320), PE 460 (was 430) ⚠️. C13 end made first, on the bench, and stays in the charger from build step 2; lid end soldered at step 17. Cord leaves sideways toward +y; jacket shrink ends 3 mm or less outside the cord hole. Inlet from Newark, 80AK6874 | main-battery 1370 |
| C15 | Insulation test, 500 V DC, L and N tied together to earth, **never between L and N**: C15 alone before its C13 goes in, 100 Mohm or more; again at step 17 with the charger on, 20 Mohm or more (covers the inlet joints). Replaces "unplug C15's C13" in `HOME_MAINS`; C16 still comes off CN500 | main-battery 1370, 1374; MEAN WELL NPB-360-SPEC 2026-07-06, SAFETY: isolation resistance I/P-FG 100 Mohm at 500 V DC, withstand 2 kV AC |
| C16 | Delete "FG wire may be deleted": the earth wire stays | Chris's reading, 23 Dec |
| C17 | Front-body lead 110 to 120 | main-battery's connector review |

## C02 LOAD+ sum
Unfused length = cut - 14.3 (housing end) - 15.0 (ring end) + 31 (board copper), and must be 178 or less. Cut is at least route + 32.6 (17.6 + 15.0), plus slack, and may come out 5 over. So the route may be at most 138.7 mm with no slack, or **128.7 mm with the project's 10 mm of slack**. main-battery agrees (1374): its 147 mm was the wire's unfused length (178 - 31), and it holds the route at 128.7 mm or less, expecting about 100.

## Settled with main-battery (1374)
- The splice crimp and the inlet soldering happen at step 17 with the lid upside down on the bench beside the pack's front end, on the 150 mm loops. Before that the Z-strap comes out and dry cardboard covers the open top. main-battery writes this into step 17.

## Asked main-battery (24 Dec, about 1375): C17's front M4 rings
Go back from the bare P18-8R-C to the insulated PN18-8R-C, so Chris's red crimper does it and the CT-200 (CAD 125) isn't bought. The bare ring was chosen only to clear the light pipe, deleted 4 Dec. main-battery checks the longer sleeve (about 17.6 mm from the stud, was 14) in the CAD. Once it confirms: C17 sheet, `R4_PN` in `make_sheets.py`, buy-list line 2 and the tools table.

## Ring sleeves are longer than modelled (24 Dec)
Panduit A41543 rev 15A, opened 24 Dec ([PDF](https://www.panduit.com/PanProductResource/en/PN18-6R-C/PartDrawings.pdf)). Hole centre to sleeve end, ±1.5 mm:

| Ring | Sleeve end, mm | In the CAD |
|---|---|---|
| PN18-6R-C (C03, C17) | 17.0 | 10 to 11 |
| PN18-8R-C (proposed for C17) | 17.8 | not modelled |
| PN18-56R-C (C02) | 21.3 (0.84 in; the sheet prints 21.8 mm) | 15 |

- ⚠️ Sleeve outside diameter isn't on the drawing: 5.1 to 6.0 scaled off the picture, so use 6.0 until one is measured.
- The wire can't bend before the sleeve ends. main-battery is re-checking the wall and rear rings; I also asked for C03's board end and C02's three rings. **C02, C03 and C17 lengths wait for that check.**
