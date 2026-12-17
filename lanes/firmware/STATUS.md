Current task: phase 7 LED display: frame power limiter (core/pc_led) done; next the SOC bar and fault-code frames
Blockers: none
Next step: bench-gated LED items (k 0 j 0 bottom left, blue power-up current, brightness levels); next plan item: NVS calibration store (phase 8)
Last result: LED review 1 folded (3 majors: rail flag after a precharge retry, no 12 ms wait or frame flood when the self-test re-arms every 40 ms, DMA on the LED channel against torn frames; minors: no overwrite mid-frame, bring-up `led on` sends black first, no "0 E" for E_NONE, no false wake at the 49.7-day wrap); test_led 31/0, 3 builds pass
