Current task: auto-off built ahead, both limits off (0) until Chris answers FW-4
Blockers: none
Next step: pcb answer on the B2 spread rule (sensors, at-rest, warn vs latch), then implement with sim fixtures (BQ channels need the dk encoding); FW-4 answer sets the auto-off limits; bench items in README §0
Last result: auto-off idle timer (core/pc_idle, test_idle 14/0) wired into the core build: learns own draw in the first minute, 0.5 A band, AC/button/unknown current = use, 5 min warning, one FW-2 B off request; Kconfig BMS_IDLE_OFF_MIN and BMS_IDLE_OPEN_MIN default 0 until FW-4; /api/live auto_off_s and dashboard warning; test_live 20/0, 3 builds pass
