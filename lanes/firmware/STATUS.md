Current task: plan phase 4 balancing: policy spec + pure core done, waiting on pcb fact check before HAL wiring
Blockers: none
Next step: pcb fact check (CB_ACTIVE_CELLS, cell-4 bit, timeout), then fresh review, then HAL wiring and /api/live balancing; imd_r0 waits for bench; idle timer when FW-4 is answered
Last result: spec/balancing.md + core/pc_bal.c (≤2 non-adjacent cells, above 3.40 V, 15/5 mV hysteresis, off when hot, discharging, faulted or a reading is bad); test_bal 20/0, adjacency mutant caught
