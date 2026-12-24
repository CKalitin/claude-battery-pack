# Handoff, firmware (2026-12-24)
**Goal:** firmware and website of the pack. The dashboard Chris approved ("alright I love it", D11) is built and on master.
**State (all on master, nothing has ever run on hardware)**
- Website control (close, open, clear fault), rules in `fw/spec/web-control.md`.
- Stored history, `fw/spec/history.md`: 1 s rows 10 min, 1 min rows 24 h, 10 min records at least 18 days in flash partition `hist`. The first install needs one USB flash (new partition). Over 2 days on without a break loses the oldest records (accepted).
- Page `web/dashboard/index.html`; tests `web/test/dash_test.py`, `dash_server.py`, `dash_mutate.py`. Design source: `web/ideas/`.
- Demo `web/demo/` (README there): https://claude.ai/artifact/Uj47B8k7M88qJhY68otdBy
- X1b names the blown 50 A inverter fuse (main-battery, 1334), simulated in `test_core.c`. The fault is kept in RAM only.
- Independent review cleared 8cddc74d; the later changes are its small fixes, the page's 15 s limit and the "Recording stopped" sentence, checked by tests and by me, not by the reviewer.
**Open threads**
1. FW-6 (dashboard) is in review with Chris: act on what he says. FW-3: website control.
2. Front display runs on the REV C board (617 LEDs, top row = 21 round holes since MB-57). FW-7 asks Chris: fill (today) or digits (drawn only in `fw/sim/led_preview.py`). Then a front-LED warning before auto-off. An LED eFuse fault (E_LED) still blocks closing: kept, a short on that rail is a reason.
3. A client on the pack's Wi-Fi that sends a few bytes every 4 s can hold the web task without limit (ESP-IDF reads the header). Lid button and protection don't depend on it.
4. Delete the old JSON history format, nothing on the page needs it any more (check first).
5. Better drawing of the shunt (Chris: "later problem").
6. Last fault after a restart: done, on master (`fw/core/pc_last`; known limits in `runtime-safety.md` §5). One page check ("over 5 min without use: forgotten") failed once in 14 runs, cause unknown; it now shows which half fails.
**Before the first live output (bench):** longest gap between ticks with two phones loading history; switch-off with a full queue; time of one record write, erase and NVS save; free heap and stack margins; blown-fuse test with the DC output unloaded; pump scope traces and LED rail current; chattering lid contact. Lists in `history.md`, `web-control.md`, `runtime-safety.md`.
**Rules:** the repo is public; the Tufte book stays out of every repo, page and artifact; the reviewer of safety logic is always fresh.
8. Before the boards arrive (about 11 Jan), after the safety hunt: six items in `fw/spec/bringup-fw.md`, last section (pack build settings and passwords from a private file, plain bring-up build, ALERT after the simulator check, hang test, LOAD+ per gate pulse, insulation monitor). Tell main-battery and pcb when the build step changes.
9. Promised ops (message 1641), after the safety hunt: flashing from the host. Send chip, USB type and ID; files, offsets, flash settings and read-back check per build; bootloader by hand; checklist for "pack image released"; whether a bare dev board with this chip exists.
