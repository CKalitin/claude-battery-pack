# Handoff, firmware (2026-12-24)
**Goal:** firmware and website of the pack. Now: build the dashboard Chris approved in chat ("alright I love it", D11).
**Design to copy:** `web/ideas/` (README, `ideas.src.html`, pictures); live page https://claude.ai/artifact/Tx28RsknpTeuo88EMBexcP. Pages Live and Analysis. Control goes in a "Pack control" menu, demo buttons outside the page, units everywhere, no capitals (they turn mΩ into MΩ), light mode.
**Open threads**
1. Website control (close, open, clear fault): uncommitted in this checkout. N1/N2 (lid button against website open) fixed 2026-12-24. Before the commit: mutate_ctl, mutate_webctl, mutate_core, ESP builds off/on/bu, fresh review. Then push, update FW-3, rebuild the demo (`web/demo`).
2. History storage: branch `worktree-agent-af45450ba28d589a5` in `.claude/worktrees/`, design `fw/spec/history.md` there. Needs mutate_hist and an ESP build, then merge (conflict in main.c `core_tick`: keep both sides). Needs one USB flash (new partition). Weak spot: over 2 days closed without a break loses the oldest records; look at short writes into pre-erased flash after the bench has measured the stall.
3. Real page: `web/dashboard/next.html` with `web/test/next_test.py`, replaces `index.html` after 1 and 2.
   - Page built 2026-12-24 (122 checks on a pretend pack, 0 failures); still to port from `web_test.py`: second fault while a question is open, hidden-tab password timer.
4a. Blown 50 A inverter fuse (main-battery, 2026-12-24, message 1334): LOAD+ is tapped after that fuse, so precharge then charges only the inverter side and the contactor closes on an SB175 rail that wasn't precharged. To do, after 1 is committed (spec, tests, fresh review): warn on dashboard and log when the inverter is commanded on and draws about 0 A; name the existing X1b fault (`pack_core.c`, LOAD+ below B+ while closed) "contacts, inverter fuse or LOAD+ wire open".
4. LED map in firmware is the old 309-pixel board; REV C has 596 matrix and 21 slot LEDs.
5. FW-6: decision recorded 2026-12-24 (build it, with his four changes); post results there.
**Later:** a better drawing of the shunt (Chris).
**Waits for hardware:** the bench list. Nothing has run on hardware.
**Rules:** the repo is public; the Tufte book (`~/library/tufte-visual-display/`) stays out of every repo; the reviewer of safety logic is always fresh.
