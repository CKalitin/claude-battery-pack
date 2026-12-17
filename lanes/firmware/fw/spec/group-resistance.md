# Per-group resistance (plan phase 5), draft 1, 2026-12-17

## Why
Each cell group is 2 LF105 cells in parallel. If one cell of a pair loses its connection (a loose busbar bolt, a cracked weld), the pack still works. But that group's capacity halves and the remaining cell carries the whole group current. Voltage limits catch it only late, at the ends of charge and discharge. The group's resistance is the early sign: it about doubles.

## How (core/pc_res.c, host-tested in sim/test_res.c)
- Once a second the firmware pairs the current and the four group voltages with those of the second before.
- When the current changed by at least 30 A between them, each group's resistance is R = −ΔV / ΔI. The event is dropped whole if any group comes out negative or above 5 mΩ, which means noise, a bad sample or relaxation.
- The first event sets the values, and later ones move them 1/8 of the way (a moving average).
- After 8 events, a group at 1.6 × the median of the four **and** at least 0.15 mΩ above it is flagged ⚠️. If two groups stand out, nothing is flagged, since that is not the one-open-cell pattern.
- Expected values: one LF105 is about 0.32 mΩ AC (cells.md), so a pair is about 0.16 mΩ plus busbar and sense-path resistance. An open cell adds about 0.16–0.3 mΩ or more to its group.

## What it does
**A warning only, never a trip.** `/api/live` carries `group_res_uohm` (µΩ, null until 8 steps) and `group_odd` (1-based or null). The dashboard shows "check for an open cell in that pair".

## Limits ⚠️
- The value is a 1 s resistance, not a pure ohmic one: it includes some polarisation, and the BQ scan and shunt frame are not taken at the same instant. Comparing the four groups cancels most of that, because they share the same current and timing.
- The thresholds (30 A, 1.6 ×, 0.15 mΩ, 8 events) are first guesses. Check them on the bench by unbolting one cell of a pair and watching the flag.
- It needs real load steps (the inverter or a DC load switched on and off). A pack that only charges at 20 A never gets a verdict.
- The value is kept in RAM only and restarts at every boot.
