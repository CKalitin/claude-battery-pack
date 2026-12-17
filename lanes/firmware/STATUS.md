Current task: watchdog review 1 folded; waiting on pcb for reset-time pin states
Blockers: none
Next step: pcb answer on GPIO44 and INV_SET/RESET reset states; bench items in README §0; idle timer when FW-4 is answered
Last result: watchdog review 1 folded: SHUTDOWN hold feeds (blocker: unfed it could turn SHUTDOWN into a BQ reset loop), watchdog/panic resets count toward the B0 3-in-60 s latch and the reason is printed, OTP reads feed, paused around Wi-Fi start; 3 builds pass
