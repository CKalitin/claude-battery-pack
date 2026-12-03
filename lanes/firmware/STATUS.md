Current task: G0b (boot: coil energised uncommanded → BQ SHUTDOWN) implemented, review pending; waiting on pcb facts for the spec
Blockers: pcb: spec §1-4 facts, I1r REG2 order, GPO subcommand TRM pages
Next step: one fresh reviewer pass over G0b + spec draft 1 once pcb answers; dashboard review
Last result: G0b in selftest.c/main.c, sim 66/0 (open-coil model fixed), host 168/0; burst cap 300 A interim (MRBF); dashboard draft 0
