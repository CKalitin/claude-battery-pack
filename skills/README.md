# Mechanical skills (main-battery, 2026-12-04)

| Skill | Use |
|---|---|
| `mech-design/` | Design a mechanical assembly end to end as gated phases: requirements → interface lock → bought-part models → layout/clearance → part design for the fab → fasteners → loads and heat → assembly → wiring → automated checks → independent review → cost/quotes → release. `LESSONS.md` holds every correction the owner has made. |
| `mech-review/` | Independent review at each gate, as a fresh-context subagent that sees only artifacts: checklist (from LESSONS.md), briefs, protocol, PASS / FAIL / NOT CHECKED with BLOCKER / MAJOR / MINOR. |

Installed for every session on this VM as symlinks, the same way as pcb's skills: `~/.claude/skills/mech-design`, `~/.claude/skills/mech-review` → this folder (the `main-battery` clone). Edit them here and commit.

## How they were built
Structure, frontmatter, gate and review style copied from pcb's `lanes/pcb/skills/` (pcb-design, pcb-review). Content from `docs/mech-process.md` (moved here; that file is now a pointer), the "Hardware and mechanical design" section of `~/.claude/CLAUDE.md`, this repo's CLAUDE.md working rules, `docs/owner-requirements.md`, `docs/chris-taste.md`, `docs/v16-decisions.md`, `docs/requests.md`, issues MB-1…MB-25 and the review files in `docs/reviews/` (passes 1–11, lid reviews 1–4, rear-inlet, the 2026-12-03 audits). The phases are generic (project numbers in them are marked as main-battery examples); `mech-design/references/tooling-main-battery.md` maps them to this repo's scripts, project numbers and where gate evidence lives.

## Open
- `scripts/`: generic versions of bendcheck (DXF bend/relief/feature rules), a fastener-table hole check and a mesh-to-mesh clearance-set checker, lifted from `cad/` once the pack is ordered.
