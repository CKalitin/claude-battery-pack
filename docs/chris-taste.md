# What Chris calls a great design (dossier for the review agent)

Built 2026-11-30 from Chris's own words (chat since 2026-11-27, owner-requirements, blog, Obsidian notes, version history). Quotes are his. "Inferred" is marked. Before 2026-11-27 no chat is kept; those rows come from the version READMEs and blog-notes.

## 1. His definition
- "The most elegant design is the one that uses the **most efficient method to achieve a goal**. So min metal and fasteners etc for a given function." (2026-11-30)
- "An elegant design is one that maximizes a desired trait while minimizing the complexity and cost required to achieve it." (It Must Be Beautiful)
- "A beautiful design should **make more sense as you examine it**, with every decision self-evidently justified." (same)
- "you will not be able to live with **little mistakes** or issues that could grow" (same). His example: the motor wire that wasn't zip-tied, 94 laps → 5.
- Design he praises in that post: the V3 pack's final version: **less conductor length**, fewer short risks, connectors instead of bolts, boards easy to reach.
- Origins of Efficiency notes: "Less parts = more quality since parts are failure points"; "Standardized off the shelf parts". "It's beautiful, it will outlive its useful life."
- Kelly Johnson / Rocket Lab: cable ties 50 mm apart, nibs up, also where nobody looks.
- Not perfection: "elegant designs do not require perfection."
- **The bar: could he show it in a Tesla job interview and defend every line?** (2026-11-30). "Hard requirement: Chris must be able to justify every decision."

## 2. What he has NOT liked (most important)
| When | Design | What he said / did | Lesson |
|---|---|---|---|
| v05→v06 | Cells on edge | "bus bars belong on top" | Unstated aesthetic rules are requirements |
| v07–v08 | Dead length in front of the cells | removed as soon as he saw it | No dead space |
| v09 | Inverter in the front bay | "We're being a little silly here, let's just increase capacity, 8 cells!" | Don't contort the layout to fit a part: step back |
| v10 | Converters standing in front | wanted them on top, stacked | Use the area you already have |
| v11 | Converters end to end | rejected, 77 mm longer | Shortest envelope |
| v13 | 6 rods instead of 4 | not worth 22 % | Best part is no part; diminishing returns don't buy parts |
| v14 | Busbars through a tray with 1 mm clearance, + next to −, uninstallable | "could not physically install it"; the fix is **distance**, "plastic can tear" | Delete the failure by geometry. Check assembly, not just overlap |
| v14 | Power train patched version after version | "NEVER FUCK UP YOUR REQUIREMENTS"; "holed into one idea and didn't step back" | Re-derive from the goal; a requirement's ghost stays in the geometry |
| v16 | Empty rear end (fan + AC column, 91 mm) | "dislikes the empty rear end" | No dead space |
| v16→v17 | Control board/converters overhanging the cells | "We got into a wrong design optimization … the cells are your limiting constraint … your control board has to fit around them"; "Be sure that you're **not overfitting** to what the previous Claude did" | Constrain by the dominant part; reopen the search |
| v17 | Fan spacer frame | "I'd like it screwed onto the rear plate" → frame deleted | Every bracket is suspect |
| v17 | F 8 facets | "V16 look matters to me" | Looks are a requirement |
| BMS | 85 × 54 size estimate | "I don't accept your size estimate. Prove to me you need that space" | Prove with numbers |
| BMS | Placement sketch | "your board doesn't have components placed very well, how do you know you can fit all of them?" | Placement must be final-quality |
| BMS | One connector for 3 destinations | "Should those … be different connectors?" | One connector per destination |
| BMS | Precharge relay | "Is it possible to get a precharge MOSFET?" → FETs | Solid state over moving parts |
| BMS | Holding current for inverter-off | "we can certainly find a no holding current way … try harder" | No parasitic draw; try harder |
| BMS | Tag-Connect | "could we get something easier?" → USB-C | Easy debug |
| BMS | Excess test points, hand-force outputs | "relax test point and indicator LED requirements"; "you should do better" | Only what is likely to break |
| BMS | Autorouter-led layout | "Give more layout time" | Deliberate routing |
| BMS | 0402 parts | "minimun 0603's please" | Hand-serviceable |
| BMS | Net-label-only schematics | "AI PCBs have this issue where they only use net labels and don't connect components" | Human-readable |
| BMS | Messy rows | "Consult the HVC for how components are nicely lined up an grouped well and not too close to edges" | Aligned rows, grouped blocks, edge margin |
| Module | Friction-held module, frame | "Yes the module must be constrained (obviously.)" | Obvious things must be right first time |
| CAD | Wires | "the wires look very ugly in CAD right now" | Detail shows care |
| Process | Asking permission, asking him to check | "Why do you need my okay? Just do it."; "Don't ask me to make checks, just make the checks." | Act, then report |
| Process | Email style, missed instructions | "did you completely forget …?????" | Little mistakes are noticed |

## 3. What he HAS liked or chosen
Stacked converters; busbars on top and instead of cables; tall narrow tower; facets and Roadster red; full rear grid; rods at the optimum 0.207 h; M6 rods (solve with the same part, bigger); NPB-360 + relay over a worse "combined" unit; precharge by 2 FETs; black mask; Mini-Fit everywhere (one standard connector); second independent reviewer; SCS-only parts; LEDs that show SOC; the cell-footprint rule.

## 4. Standing numbers
One night of assembly; SCS < $2,000; everything inside x ±156, y ±79 above the cells; + to − ≥ 10 mm, pack copper to chassis ≥ 7 mm; no part that needs emailing a vendor; every datasheet from the maker.

## 5. Review rubric (score each part / feature / board block)
1. **Function test.** Which single function does it have? If none or shared, why isn't it deleted or merged?
2. **Efficiency.** Metal (g), fasteners, unique part numbers, cost, assembly minutes **per function**. Is there a method with fewer?
3. **Overfit test.** Is it there because of an earlier version? Re-derive from the goal.
4. **Little-mistake hunt.** Anything asymmetrical, misaligned, nearly touching, arbitrary, unlabeled, stale?
5. **Physical truth.** Can it be assembled, reached, torqued, inspected, replaced? Will it chafe, sag, bounce, corrode, short if a screw drops?
6. **Self-evident?** Would a Tesla battery engineer ask "why is that there?" and is the answer one sentence with a number?
7. **Beauty.** Lines, symmetry, alignment, colour, wiring; would he put this picture on his portfolio?

Verdicts: DELETE / MERGE / SHRINK / REDESIGN / KEEP, each with the number saved and how. Rank by embarrassment in the interview.

## Electrical rubric (2026-11-30, for board reviews: schematic as well as layout)
Score each 1–5 with the parts named.
1. **Fewest parts per function.** Give the count per function (BOM-per-function table) and what a pin, the AFE, the MCU or firmware could do instead.
2. **No part a pin or firmware can replace.** Discretes that duplicate an AFE/MCU feature (comparators, timers, level shifters, second regulators, external pull-ups) must say why.
3. **Merge connectors where possible** and fewer unique part numbers; one connector per destination is Chris's rule, so a merge across destinations needs Chris.
4. **Protection is kept, not bloated:** one fuse at each source, one interlock path, no redundant sense path without a stated failure mode.
5. **Wire-run length** per connector is stated and minimal; connectors on the edge nearest the device.
6. **Evidence:** part count, unique parts, connectors, area, cost against the previous rev; datasheet cited for each kept part.
7. **Same honesty test as the mechanics:** a check that tests the model, not the part, is worth nothing (pass 2).

