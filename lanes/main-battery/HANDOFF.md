# Handoff: main-battery (24 Dec 2026, 14:58 Vancouver)

**Goal now.** A build plan for v17 option D that fits **one night**. Chris, 24 Dec 14:54, on seeing 100 hours: "Holy fuck 100 hours?????? I have the requirement of a one night build for a reason. If it's mainly like PCB testing that's ok and can be done when it comes in, otherwise not al all". So: PCB soldering, flashing and testing may sit outside the night. Nothing else may be assumed to.

**Current answer.** The full plan (`docs/build-plan/`, 16 sections, 99 h by first-time estimates) is drafted and committed. Split: PCB 19.5 h; physical build 51.3 h; parcels, tools, cells, bought-part tests 18.6 h; first power and load tests 10 h. It is the detailed reference; the one-night plan is being cut from it.

**Exact next step (ops message 1697, in this order).**
1. Hours split to ops (sent 14:58).
2. Re-plan the physical build and the checks for one night: per step delete, merge, buy ready-made, do in parallel, or replace a duplicate check. Honest times for someone who crimps and solders well.
3. Challenge each 24 h wait at its source (all are our own rule; EVE gives none).
4. Name changes to the unpaid SendCutSend and DigiKey carts that save build time, with cost, before he pays.
Never drop a real safety check, a live-cell precaution or a wait a source requires. What can't fit: list with hours and the design or order change that would remove it; that is Chris's decision (an issue).

**Also running.** A blind check of every bar and cell direction from the CAD (ops wants the result at once). Pictures: stopped on Chris's order.

**Rules easy to forget.** Repo is public; private data in `~/private-info/battery/`. Never pay or order. Every question to Chris is an issue. Run `issue` only from the repo folder. SendCutSend order under USD 2,000 (now 1,878.26). No DigiKey stock counts.

**Where.** `docs/build-plan/` (`sittings.py` prints hours, `build_doc.py` makes the PDF), scratchpad `/tmp/claude-1001/s/865490562701/scratchpad/bp`. Orders: MB-28 DigiKey, MB-30 McMaster, MB-31 SendCutSend, MB-32 Bolt Depot, MB-54, MB-55; tools MB-56; build plan MB-58.
