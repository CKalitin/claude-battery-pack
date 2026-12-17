Current task: phase 7 LED display: frame power limiter (core/pc_led) done; next the SOC bar and fault-code frames
Blockers: none
Next step: fresh review of the LED path (pc_led, main.c display block, hal_led_frame); bench: k 0 j 0 shows bottom left
Last result: LED display driven from main.c: wakes 30 s on a press, state change or fault, then rail off (1.5 W idle saved); fault code or charge bar, capped at 1 A; test_led 31/0, 3 builds pass; FW-4 updated with the lower idle draw (4.7 W)
