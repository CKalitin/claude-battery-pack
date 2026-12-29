# Firmware decisions

Chris's decisions and the standing rules for the firmware lane. Each one is quoted from Chris and dated.

| # | Decision | Chris's words | Where / when | Done in firmware |
|---|---|---|---|---|
| D1 | Firmware owns all firmware (safety-critical included), the software and the web GUI, in lanes/firmware/fw and lanes/firmware/web | "you own all firmware, safety-critical firmware included, which you must be very careful with. You also own the software and web GUI." | brief, 2026-12-03 | in place |
| D2 | Safety logic needs a written spec, host tests and an independent fresh reviewer before it is called done | "Safety logic (contactor close/open, faults, cell limits) gets a written spec, host tests, and an independent reviewer subagent before it is called done." | brief, 2026-12-03 | standing rule; every safety module so far has all three |
| D3 | Lid button B: press to wake, then press again. A press never does anything risky; risky actions go on the web page | "Decision: B"; "Don't make clicking the button do anything potentially dangerous, like hold 3 seconds if precharge hasn't completed. That can be implemented on the site." | FW-2, 2026-12-03 | done 2026-12-16: a 10 s hold opens the contactor and switches off in one hold; there is no button override for B31 |
| D4 | Auto-off after 1 hour with no use | "How much current is a small load? 100 mA? 1 hour" | FW-4, 2026-12-17 | done: BMS_IDLE_OFF_MIN 60 (10 min with the contactor open), band 500 mA; 3 fresh reviews (spec/ask-autooff.md) |
| D5 | No checkpoint cron while idle | "it seems you're getting pinged over and over again and wasting tokens, consult ops" | chat, 2026-12-18 | cron deleted; recreate only when real work resumes |
| D6 | Wake is button-only: plugging in the charger does nothing until the button is pressed | D33 (main-battery's decision log) | 2026-11-27 | firmware follows it |
| D7 | The website may close the contactor over Wi-Fi (was Q-2) | "Why not close over Wi-Fi? TCB packets are pretty reliable. I'd say being able to close over Wi Fi is good protocol. What do you think" | chat, 2026-12-24 | firmware agrees; to build. Firmware's own additions: website password, an "are you sure" step, all the same close checks as the button |
| D8 | The website may clear a latched fault, behind an "are you sure" button (was Q-3) | "Yes, I'd like the website to be able to clear a latched vault but only with, you know, like are you sure button" (dictated) | chat, 2026-12-24 | to build; same clear rules as the button |
| D9 | Dashboard charts: beautiful first, but functional: zero always labelled; numbers-as-marks plot dropped; values at the crossing point; volts on the cells; the page fits every display | "maybe zero should always be labeled maybe we should make that a roll"; "plot four which I don't like at all other than that I love it all"; "I want the label to actually be at the intersection point"; "this has to be an amazing Ui for the for every single display" (dictated) | chat, 2026-12-24 | round 2 of the sketches follows it; whether to build it is asked on FW-6 |
| D10 | Dashboard round 3: drag to zoom like Grafana; clock times on the axis; charts must stay readable on a busy day; more bar charts; time to full as well as empty; first-screen text broken by fact | "I also want the Grafana functionality to be able to like zoom in and highlight some specific data"; "I might want actual times"; "I also want this to be for charging as well"; "energy by the hour my God I love the ... bar chart" (dictated) | chat, 2026-12-24 | in the sketches; go-ahead to build is asked on FW-6 |
| D11 | Build the dashboard as sketched. Two cell graphs, no toggle; analysis on its own part of the website; percentages where the charge turns; events and clock times on one axis | "I think have two graphs is the right answer"; "maybe you can add another portion of the website for this kind of analysis"; "charge down to this percentage charged up to this percentage now this percentage"; "think of some like really nice and really elegant way to integrate both"; "alright I love it" (dictated) | chat, 2026-12-24 | final sketch in `web/ideas/`; the build starts with the history storage |
| D12 | No averages in the time charts: every recorded value is drawn at its own level, crowded switches show both levels, the pointer reads lowest to highest. The history storage must keep the levels too. The pairs-in-volts graph is deleted: pack voltage, and each pair from the average | "you're averaging over important data"; "we need a really solid solution here"; "Actually delete cell pairs voltage just have like main pack voltage in each pair" | chat, 2026-12-24 | replaces the two cell graphs of D11 |

## First brief, all done (2026-12-03)
- "Move the existing drafts in lanes/pcb/bms/fw (esp/, selftest/) there with git mv, in agreement with pcb." Done 2026-12-03; pcb agreed.
- "find ALL the prior work … Write lanes/firmware/README.md mapping what exists, what is stub, and what is missing." Done: README.md.
- "Start with the doc map, then a plan as an issue for Chris to look at in the morning (state review, with --reviewed)." Done: FW-1, in review.

## Decided by teammates, not by Chris
- B2 cell-temperature spread (pcb, selftest-spec commit fb691120): 5 cell sensors; warn above 10 K, fail above 20 K. There is no at-rest condition. Done and reviewed 2026-12-18.

## 2026-12-29 (Chris, on the issues; words verbatim)
- **FW-11, timing changes and the contactor lock:** "I don't care, do whatever make it safe". The safe version stays as built; changes that slow a protection stay out.
- **FW-10, safety timers:** "You absolutely know the right answer to this. It's fine You know what's safe. One good reading obviously doesn't reset the count." Stays as built (a good reading takes back a quarter of its length).
- **FW-9, main chip frozen:** "We're not wiring anything by hand, but if the battery chip comes off and we can't talk to it, obviously that's a failure situation and unsafe". The BQ host watchdog stays (OTP only after bench checks 23 and 21a). No hand-wired watchdog chip, also if check 23 fails: then the next board revision.
- **On these questions:** "all of these fucking firmware issues are not useful at all and the answer is so blindingly obvious". Safety fixes with a clear right answer are decided here and reported, not asked.
- **FW-7, look of the front lights:** "We'll iterate on this later and delete it first. Delete the issue". Issue deleted; the digits stay as built until Chris comes back to it. Don't open a new issue for it.
