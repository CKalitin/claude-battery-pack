Current task: charging review fixes committed (34475da); ESP32 glue started (pc_apply, pc_temp, bcec866); charging re-review and break run on the fixed code running
Blockers: none
Next step: fold in the charging re-review; check the break run (mut5); then wire pc_step into the ESP32 loop behind a bench-only Kconfig switch (default off) and get it reviewed
Last result: core 143/0, sim 79/0, test_temp 14/0 (BQ 1 kΩ error removed, matches pcb ntc.md); dashboard draft 1 with review folded in (c24cefa)
