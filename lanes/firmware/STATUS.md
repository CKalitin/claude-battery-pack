Current task: phase 7 LED display: frame power limiter (core/pc_led) done; next the SOC bar and fault-code frames
Blockers: none
Next step: (lean overnight per ops, until 08:00 MST) then NVS calibration store (phase 8); bench-gated LED items
Last result: LED review 1 folded (3 majors: rail flag after a precharge retry, no 12 ms wait or frame flood when the self-test re-arms every 40 ms, DMA on the LED channel against torn frames; minors: no overwrite mid-frame, bring-up `led on` sends black first, no "0 E" for E_NONE, no false wake at the 49.7-day wrap); test_led 31/0, 3 builds pass
