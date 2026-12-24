# Refitting the Z-strap (B+) with the flex plugged in J201: not bare

Asked by main-battery, 24 Dec 2026. Run: `ngspice -b <file>.cir`. Ideal contact, 13.6 V pack, 6.6 µF on B+, wire inductance estimated (B+ 0.25 µH, GND 0.35 µH) ⚠️. Not measured on hardware.

The first touch of B+ charges the board's input capacitors through the wires. The GND wire's inductance lifts board ground by about 8 V for a few µs, while the flex holds the cell inputs at the cells' potential.

| Case | VC0 to VSS, minimum | Current out of VC0 | BQ76952 limit (SLUSE13B §7.1) |
|---|---|---|---|
| J201 in, bare contact | −1.3 V (clamped by the pin's diode, modelled) | 0.24 A peak, 0.5 µC | VSS − 0.3 V: **exceeded for a few µs** |
| J201 in, B+ first joined through 100 Ω | −0.01 V | 0 | ✓ |
| J201 out | 0 V | 0 | ✓ |

- Contact resistance 0.03 to 0.5 Ω and GND 0.2 to 0.5 µH change VC0 only between −1.2 and −1.4 V.
- Strap out, J201 in, ground connected: inside the limits. VC1 to VC16 are limited to VSS + 85 V, not to BAT; §16.3 allows cells to attach in any order as long as VC0 is tied to VSS (R405 + R406).
- Rule: strap out with J201 in is fine; J201 comes out before the strap (or the B+ ring) goes back on, and goes in again last. FH12 is rated 20 mating cycles.
