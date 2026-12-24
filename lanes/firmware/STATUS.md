Current task: LED firmware for the REV C board (617 LEDs), and a precharge pump fix found on the way (a stopped pump could run one more burst); both uncommitted until reviewed
Blockers: none
Next step: two small review leftovers, end of mutate_core, then show the last trip on the dashboard after a restart
Last result: pump fix (a stop could start one more burst) and the display for the 617-LED REV C board committed; independent review passed twice, 3 ESP builds and host tests 0 failures; never run on hardware
Idle-ok: a helper fixes the minor findings, runs mutate_core and builds, and wakes me
