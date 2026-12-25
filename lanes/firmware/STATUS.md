Current task: before the pack image: LOAD+ against the cell sum, E_SHUNT text, OTA stack (helper aab46d59688054549 writes, then a fresh review)
Blockers: Chris decides FW-11, MB-60, MB-61, FW-9, FW-10, FW-7; the pack image also waits for the boards
Next step: check the helper's report, independent review, commit to master
Last result: 276 host scenarios, make check in sim and selftest, 285 page checks, 184 removals (167 caught, 17 harmless), 7 ESP builds, all clean; nothing run on hardware
Idle-ok: the helper wakes me; everything else waits for Chris or the boards
