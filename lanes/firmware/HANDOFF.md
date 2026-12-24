# Handoff, firmware (2026-12-24)
**Goal:** firmware and website of the pack. Now: build the dashboard Chris approved in chat ("alright I love it", D11).
**Design to copy:** `web/ideas/` (README, `ideas.src.html`, pictures); live page https://claude.ai/artifact/Tx28RsknpTeuo88EMBexcP. Pages Live and Analysis. Control goes in a "Pack control" menu, demo buttons outside the page, units everywhere, no capitals (they turn mΩ into MΩ), light mode.
**Open threads**
1. Website control (close, open, clear fault from the website): uncommitted in this checkout (fw/core/pc_ctl, pc_webctl, esp/main/main.c, selftest, sim, spec, web). Review found N1: website open during a lid button press closes the pack again on release; N2: second press while a close is kept. A helper is fixing both. Then: fresh re-check, all mutation tests, commit, push, update FW-3, rebuild the demo (`web/demo`).
2. History storage: a helper works in its own git worktree, spec will be `fw/spec/history.md`. Review it, merge after thread 1.
3. Then build the page into `web/dashboard/index.html`; tests `web/test/web_test.py`.
4. LED map in firmware is the old 309-pixel board; REV C has 596 matrix and 21 slot LEDs.
5. FW-6: answered in chat, but `issue decided` can't read pasted messages; platform asked to fix it (message 1232). Then: `issue decided FW-6 --quote "alright I love it" --source chat`.
**Later:** a better drawing of the shunt (Chris).
**Waits for hardware:** the bench list. Nothing has run on hardware.
**Rules:** the repo is public; the Tufte book (`~/library/tufte-visual-display/`) stays out of every repo; the reviewer of safety logic is always fresh.
