---
name: mech-design
description: Design a mechanical assembly end to end (enclosure, sheet-metal and copper parts, bought parts, fasteners, harness routing, assembly order, fab quotes) to the standard of an experienced mechanical engineer, as gated phases whose exit checks must pass before the next phase starts. Covers requirements and owner rules, interface lock, modelling bought parts from makers' drawings, layout and clearance budgets, design for the fab process (SendCutSend sheet, bends, reliefs, coat, copper, G10), fasteners and joints, structural load cases and thermal derating, protective earth through coat, fits and tolerance stacks, top-down assembly with tool sweeps, wiring length and routing, automated checks with positive controls, independent review, cost and live quotes, and release with decision issues. Use for any new enclosure, bracket, busbar or pack layout, any change to a part going to a fab, or any mechanical option put to the owner. For an independent review of mechanical work, use the mech-review skill.
---

# Mechanical design

The bar: an assembly an experienced mechanical engineer would sign off and send to the fab without redrawing a part. Every part can be made by the named fab from the flat you send it, goes in top-down with a tool that reaches it, and every number has a source. The owner never catches a basic error: that is the reviewer's job, and before that, yours.

Read **LESSONS.md** first. It lists every correction the owner has already had to give. Repeating one is the worst kind of mistake.

## Rule zero: the best part is no part (Chris, 19 Dec 2026)
> "many of the decisions I've seen you make, I delete. The good decisions you make, I probably keep and don't really notice, but every single decision you make that is a bad one, I delete. The best part is no part. … You seem to not have had this insight at all."

On 19 Dec he deleted, one after another, a nylon spacer and wing nut, butt splices, Kapton tape, a deck tab and two WAGOs, each a "fix" that added a part. The rule had been written below as rule 8, and it was still broken, because it was read as a rule about designs, not about fixes.
- **Deletion pass first, every time.** Before proposing or modelling ANY fix, answer: which part, feature, hole, wire or step can be removed so the problem goes away? Try moving or re-orienting what already exists, or letting an existing fastener do a second job (as the relay ear on the deck-2 post screw does).
- **Adding a part needs a written "why no deletion works" line**, in the issue and in the decision row. No line, no part.
- **Time budget:** the CAD change itself takes 10 minutes or less. The full delivery (geometry, docs, parts list, checks, independent review) takes about 30 minutes. Geometry is built and published to the owner's 3D page first; checks report but never hide a change. Run the 1-minute smoke check (parse plus `--fast` interference) before any full run.

## Hard rules
1. **Drawing or nothing.** Every bought part is modelled from the maker's drawing (document, page, revision) before anything depends on it. Never from memory, a reseller summary or a render.
2. **Checks must not read their own inputs.** A check compares the model with an independent source (a datasheet table, a standard, the fab's rule), never with the constants the model was built from. "All pass" on model geometry is not "buildable".
3. **Prove every new check fails.** Plant the fault it targets (an old bad version, a moved hole) and show it FAILS before trusting its PASS. Keep that positive control in the check's docstring.
4. **The verdict comes from the summary script**, never a hand-written filter. Every stage's output is kept; a missing stage is NOT CLEAN.
5. **Options must be manufacturable before they are offered.** Near ordering, every option shown to the owner has its flat drawn, passes the fab's DFM and has had an independent review. Early concepts are allowed only when labelled as concepts.
6. **Purchased parts are never modified**: no new holes, cuts or bends. Fasten only through their own holes; model a fastener in every current-carrying factory hole.
7. **Every part goes in top-down** in the written order, swept along its insertion path, with a straight tool path to every fastener. A clean interference check does not prove assembly.
8. **The best part is no part.** For every part ask which single function it has and what fails without it. Every bracket is suspect.
9. **Flag every unconfirmed value with ⚠️.** Cite the maker's document and revision.
10. **Write down every exploration**, losing options included: requirements, candidates with numbers, path taken, sources, traps, buy links with dated prices, open items.
11. **Independent review at every gate that needs judgement**, by a fresh-context reviewer (`mech-review`), fresh each pass. Nothing goes to the owner as clean, ready or for a decision without it.
12. **Long jobs in the background** through the machine's heavy-job queue; one full build at a time; batch edits and re-route once per batch.
13. **Report doubt with the result:** what was verified on the real part, what is estimated, and what no check covers.
14. **Every load case is proven, not assumed.** Load cases come from the governing rule (cited); each is shown by hand calc or FE with its inputs and their sources. Friction counts only with a calc at the governing load (and a test where the rule asks for one). Heat sources are checked against the maker's derating.
15. **Every coated metal part is earthed through bare metal.** A masked area or capped PEM at every bond, the path traced from the PE lug to every metal panel, and a bench bond test; never a star washer relied on to bite through coat.
16. **Every mating pair has a stated fit**: the clearance it needs and the tolerance stack that delivers it (cut, sheet, coat, bought-part tolerance). Nothing locates on nominal.
17. **After any caught error, audit all open work**, by a fresh reviewer, not only the same class (LESSONS 47).
18. **Makers' installation rules are cited rows** (Chris, 2026-12-06): for every bought part, each maker rule on how it is installed (torque, bend radius, cut-out, keep-out, hole pattern, panel thickness, screw penetration, crimp/mating) is a row in `docs/maker-rules.md`: the maker's words, the document with its revision and page, our value, and PASS/FAIL/OPEN. A bought part with no row fails the check (`cad/makers17.py`, in the full run); OPEN rows fail `makers17.py --release`. Choosing a part from its datasheet is not checking how it is installed.

## Gates
Each phase has **entry** criteria, the **work**, and **exit checks**. A phase is done when its exit-check evidence is on record where the project keeps it: run logs and the summary verdict, review files, the version README and decision table, and the issue thread when the owner is involved (main-battery's locations: `references/tooling-main-battery.md`, "Where gate evidence lives"). No separate gate files. Going back a phase is normal; skipping one is not. A change that moves an interface re-opens phase 1 for everything that touches it.

| # | Phase | Exit gate (all must hold) | Read |
|---|---|---|---|
| 0 | Requirements and owner rules | every requirement a number or "don't care", with its source; owner rules listed; request ledger rows with done-tests | references/requirements.md |
| 1 | Interface lock | envelope, mounting, connector positions and wire-run lengths in one source file; owner-facing positions agreed | references/interfaces.md |
| 2 | Bought-part models | each bought part modelled from the drawing, cited, with asserts from a second source; its maker's installation rules entered as cited rows in docs/maker-rules.md (`makers17.py` PASS) | references/bought-parts.md |
| 3 | Layout and clearance budget | clearance rules typed with sources; fast check CLEAN; no dead space; looks reviewed in a fast render | references/layout.md |
| 4 | Part design for the fab | every made part has a flat with bend lines; bend/relief/hole-to-bend/edge/min-feature/coat checks PASS; one part uploaded to the fab's live tool | references/fab-rules.md |
| 5 | Fasteners and joints | every hole matches a fastener row; stack, engagement, stock length, torque and tool access written per joint | references/fasteners.md |
| 5a | Loads and heat | every load case from phase 0 (governing rule cited) proven by hand calc or FE with cited inputs; every heat source vs the maker's derating; margin ≥ 1 per case, or ⚠️ with the bench test named | references/loads.md |
| 6 | Assembly sequence | written order; sweep of every rigid part (wires included as obstacles); every fastener has a tool path; service removals pass | references/assembly.md |
| 7 | Wiring and harness | every lead routed, length from the route, bend R ≥ 3 × OD, unfused runs within limit, plugs reachable, harness drawings match the model | references/wiring.md |
| 8 | Automated checks | full run CLEAN by the summary script; every check has a positive control; ALLOW/DEFLECT entries each justified and physically possible | references/checks.md |
| 9 | Independent review | fresh `mech-review` pass: no BLOCKER, every MAJOR fixed or justified in the decision table, re-reviewed after fixes | mech-review skill |
| 10 | Cost, BOM and live quotes | made-part cart priced live from the flats; hardware BOM complete; lead times vs the need-by date; caps met or the overrun in an issue; **any part changed for cost re-runs phases 4 and 8 and gets a fresh review before it goes to the owner** | references/cost.md |
| 11 | Release | tag; STEP, flats, BOM, drawings, renders in the version folder; open structure/thermal/earth items closed or accepted by the owner in an issue; owner decisions as issues with only manufacturable, reviewed options | references/release.md |

**What the owner signs off, and only this:**
- requirements he sets: look, envelope, cost cap, schedule, a new constraint (phase 0);
- interface changes he will see or use (phase 1);
- option trades (9→11);
- accepting an open risk that blocks release (an unproven load case, an untested earth bond).

Everything else takes the reasonable default, recorded with its reason in the decision table: don't ask permission for steps the task needs (owner rule: "Complete your tasks; don't ask permission"; LESSONS 39). Release goes to him as a `review` issue with the result, not as a question. Show him rendered images, numbers and tables in an issue, never file paths.

## Decision presentation (owner rules, summary)
Full text: `references/decisions.md`. Every decision is one issue, `issue ask`, in this order: the issue (1–3 sentences) → question + options (each with cost, time, risk, what it changes, what is lost) → recommendation + why → context → extra (collapsed). A render or plot inline. A table when several numbers per option. Every option has passed phase 4 and phase 9. After his reply, update the card in the same step (`decided` with his exact words, `reask`, or `unask`).

## Project implementation (main-battery pack)
The phases and references are generic; project numbers in them are marked as examples, and the main-battery values live in `references/tooling-main-battery.md`. this repo's tools implement them. See `references/tooling-main-battery.md` for what each script does, what it covers and what it doesn't:
`cad/full_run.sh` (export → route → bends → plugs → run → flats → clearance → assembly, under `heavy-run`), `cad/run_summary.py` (verdict), `cad/bendcheck17.py`, `cad/flats17.py` (DFM), `cad/fasteners17.py`, `cad/clearance_v17.py`, `cad/assembly_v17.py` (incl. `DEFLECT`), `cad/wire_router.py`, `cad/harness17.py`, `cad/ties17.py`, `cad/bends17.py`, `cad/plugaudit17.py`, `cad/bom_v17.py`, `cad/render_tower17_plain.py` (fast), `cad/render_blender.py` (beautiful).

## Owner standards this skill was built for
Christopher Kalitin (built the high-voltage controller (HVC) for UBC Solar's battery; blog ckalitin.com). His taste file is `docs/chris-taste.md`; read it before a design decision and give it to every reviewer.
- Elegance = the most efficient method for a goal: "min metal and fasteners etc for a given function".
- Busbars on top; no dead space; full rear hole grid; looks are requirements (rear as beautiful as the front).
- Everything above the cells inside the cells' footprint.
- SendCutSend or a catalog for every made part; SCS order under the sponsorship cap.
- Assembly in about one night; he hand-solders board parts but never builds harnesses.
- Terse reports, conclusion first, units on every number.

When the owner corrects you, add the rule to LESSONS.md **in the same turn**, and fix the check that missed it, not only the part.
