Current task: watchdog done (review folded, pcb closed the reset-pin question); bench-gated items remain
Blockers: none
Next step: bench items in README §0 (watchdog forced-hang test with coil gates scoped); idle timer when FW-4 is answered
Last result: watchdog review 1 folded: SHUTDOWN hold feeds (blocker: unfed it could turn SHUTDOWN into a BQ reset loop), watchdog/panic resets count toward the B0 3-in-60 s latch and the reason is printed, OTP reads feed, paused around Wi-Fi start; 3 builds pass
