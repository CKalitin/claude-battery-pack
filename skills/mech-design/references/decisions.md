# Putting a decision to the owner (from ~/.claude/CLAUDE.md, Issues section)

- **Anything for Chris is an issue** on http://ckalitin-server/issues; chat replies are one line naming the issue.
- **Order** (Chris, 2026-12-01: "In order, I must be told: The issue, Options, Recommendation, Context, Extra context"):
  1. `--issue`: the problem in 1–3 plain sentences, and why a decision is needed now.
  2. `--question` (one sentence he can answer by tapping) + `--option`s, each with what happens: cost, time, risk, what it changes, what is lost.
  3. `--recommend` + `--why`.
  4. `--context`: what the part is and where it sits; current numbers; his earlier words quoted; what you tried; constraints; deadline; what you'll do after each answer.
  5. `--extra`: sources, checks done, part numbers, alternatives ruled out.
- **Visual inline:** `![caption](file)` with the render, flat pattern or plot it's about. A table when there are several numbers per option.
- **Layout:** headings, short one-fact bullets, max data ink. Never "see X" or a file path.
- **Only manufacturable, reviewed options** near ordering (MB-17). `issue ask/reask/state review` need `--reviewed`.
- **After his reply:** `issue decided ID --quote "his exact words"` (verbatim, never your summary: "I DID NOT DECIDE THAT"), or `reask`, or `unask`, in the same step.
- **Don't ask permission for steps your task needs**; decide where there's a reasonable default and say so. Stop only for passwords, money, speaking for him, physical actions, irreversible acts.
- **Never write "good catch"** when he finds your error; own it, fix the check that missed it, record the lesson.
