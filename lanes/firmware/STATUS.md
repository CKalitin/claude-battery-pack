Current task: plan phase 4 balancing: review 1 folded; waiting on bench checks
Blockers: none
Next step: bench: cell-4 bit, Cell Balance Interval read-back, die temperature on first run; imd_r0 waits for bench; idle timer when FW-4 is answered
Last result: balancing review 1 folded: a failed 0 write is retried until it takes, read-back moved to the start of the next second (the write needs up to 1 s), 2 ms busy wait instead of a 10 ms tick, read failure shown as null, 0 before self-test reruns, off above 5 A charge too (end of charge only), spec reading-offset corrected (0.7 mV, not the bleed); test_bal 23/0, 3 builds pass
