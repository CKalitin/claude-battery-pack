Current task: phase 2 simulator done and reviewed (64/0); ESP32 build queued in heavy-run; spec draft 0 awaiting pcb fact check
Blockers: pcb: hardware facts for spec §1-4, I1r REG2/CONFIG_UPDATE order, GPO subcommand TRM pages; main-battery: MRBF 500 A/30 s curve
Next step: ESP32 build result; then phase 3 safety core (state machine, close sequence, G0 shutdown) once the spec is reviewed; dashboard mock (phase 6) meanwhile
Last result: sim review folded in: E_X2 now first in st_monitor (stuck ALERT/SPI hid the shutdown), drive_lower failures reported, pin_low pull-up glitch removed, spec R1b/B1/400 A lockout narrowed
