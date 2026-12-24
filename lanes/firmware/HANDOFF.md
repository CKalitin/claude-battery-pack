# Handoff, firmware (2026-12-24)
**Goal:** firmware and website of the pack. Now: build the dashboard Chris approved in chat ("alright I love it", D11).
**Design to copy:** `web/ideas/` (README, `ideas.src.html`, pictures); live page https://claude.ai/artifact/Tx28RsknpTeuo88EMBexcP. Pages Live and Analysis. Control goes in a "Pack control" menu, demo buttons outside the page, units everywhere, no capitals (they turn mΩ into MΩ), light mode.
**Open threads**
1. Website control (close, open, clear fault): committed 68a225dc, independent review passed, planted faults 143, 101 and 108 all caught. Before a live output: measure the main loop's gaps on the bench (`web-control.md`, risks). Still to do: post on FW-3.
2. History storage: branch `worktree-agent-af45450ba28d589a5` in `.claude/worktrees/`, design `fw/spec/history.md` there. mutate_hist 63 of 63, ESP build OK. Being added: energy marked unknown while the shunt is missing. Being merged in that branch by a helper, together with the page swap in 3 and the ESP builds (conflict at the end of main.c `core_tick`: keep the history block, drop the `s_hist_last_s` block, take the `s_core_pub` line with `s_close_start = false`). Then a short fresh review of the merged main.c, and push. Needs one USB flash (new partition). Over 2 days on without a break loses the oldest records (accepted).
3. Real page: `web/dashboard/next.html` with `web/test/next_test.py`; copy over `index.html` after 1 and 2, then retire `web_test.py`. 201 checks. The demo (`web/demo`) is being rebuilt on it.
4. Blown 50 A inverter fuse (main-battery, 2026-12-24, message 1334): LOAD+ is tapped after that fuse, so precharge then charges only the inverter side and the contactor closes on an SB175 rail that wasn't precharged. To do, after 1 is committed (spec, tests, fresh review): warn on dashboard and log when the inverter is commanded on and draws about 0 A; name the existing X1b fault (`pack_core.c`, LOAD+ below B+ while closed) "contacts, inverter fuse or LOAD+ wire open".
5. LED map in firmware is the old 309-pixel board; REV C has 596 matrix and 21 slot LEDs.
6. FW-6: decision recorded 2026-12-24 (build it, with his four changes); post results there.
**Later:** a better drawing of the shunt (Chris).
**Waits for hardware:** the bench list. Nothing has run on hardware.
**Rules:** the repo is public; the Tufte book (`~/library/tufte-visual-display/`) stays out of every repo; the reviewer of safety logic is always fresh.
