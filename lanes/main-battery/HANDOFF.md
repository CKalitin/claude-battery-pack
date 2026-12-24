# main-battery handoff (24 Dec 2026, 15:10 Vancouver)
**Goal:** Chris requires a ONE-NIGHT build (hard requirement, 24 Dec); only PCB soldering and testing may sit outside it.
**Current answer:** it doesn't fit. An independent estimate from the step list: 27 h likely, 37 h bad case, two people; about 22 h builder. The earlier 8.4 h is void. Module, assembly, closing and first power alone are about 800 builder minutes; the target is 420 likely.
**Next step (ops 1719, 1727):** one ranked list to ops: minutes saved, cost, delivery, recheck, safety. Versions (a) strict night, (b) sub-assemblies on board-test days. Features Chris asked for are listed, not cut. Live bars come first in a session. No safety check dropped. If nothing safe reaches 420, say so and give the smallest number of sessions. Then a blind re-estimate. ops puts ONE question to Chris.
**Running:** full CAD check with 25.5 mm series bars (log ~/renders/full_run.log; a .summary older than the log is the previous run). Helpers write to /tmp/claude-1001/s/865490562701/scratchpad/bp/{oneway,cuts,blind,night}/.
**Uncommitted on purpose:** cad/tower17.py (BAR_W 25.5) until the check is clean; then DXFs, cart with M3 taps, price, bom_v17.py, bom.md, README step 00, + to - 10 mm, case 7 mm, flex holes.
**Orders:** none paid. SendCutSend (MB-31) on HOLD: parts are changing. MB-52's list must show the hold.
**Design facts found today**
- In-bar fits flipped and then bypasses the 250 A fuse: needs a one-way shape.
- Lid earth stud: at (167.5, 60) only one ring direction is free. About (122, 42) takes four single PN18-8R-C (model, not routed).
- Cable vendor can make every lead (harness: USD 500 to 550 a set, about 3 weeks, estimates); drawing rev AI on hold until the design settles; send harness both ends, angle, route length, slack.
- firmware can hold 40 A until cleared and stop a charge after 8 h (EVE 4.3.2); both need Chris's yes. A released pack image is a precondition for the night.
**Detailed plan:** docs/build-plan/ (long reference; the one-night plan is cut from it later). Pictures are stopped; cad/draw_build_figs.py output is drafts only.
**Waiting on Chris:** orders MB-52, tools MB-56, shunt plug type (ops asks), PCB-30, MB-29 fuses, Docan's arrival mail.
