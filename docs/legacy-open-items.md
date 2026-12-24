# Open items and documentation gaps carried from the old CLAUDE.md (v14 to v16.3)

Moved here on 2026-12-24 when CLAUDE.md became `@AGENTS.md`. Kept word for word; many are closed or superseded in v17 (see `versions/v17-option-d/README.md`, which is the current open-items list).

## Known documentation gaps (fix these)
- ~~**MEAN WELL NPB-450 / NTS-400P selection:** never compared~~ → closed by `docs/converters.md` (2026-11-27: ≈ 40 units compared, combined units included).
- ~~**NF-A14 fan**~~ → dropped in option D; the inverter's 40 mm fan is justified in `docs/converters.md` §4.
- ~~**BQ76952:** no recorded comparison~~ → `docs/afe.md` (2026-11-27).
- ~~**Enclosure material and powder coat**~~ → `docs/enclosure.md` (2026-11-27; SCS calls it Gloss Red).
- **Service bays (`v14-design-notes.md` §12):** only option 2, the chosen one, is written up. Options 1 and 3, and the diagrams of them, aren't in the repo.
- ~~**Budget (README):** undated~~ → `docs/budget.md` (option D, dated, 2026-11-27).
- **Full Battery:** named as the vendor in v07–v13 with no reason given.

## Open items (v16.1)
- ⚠️ **Inverter at 400 W continuous isn't proven**: the pack fan gives it 0.2–0.6× MEAN WELL's forced-air condition (docs/cooling.md). Bench test; then rear blanking sheet or the MEAN WELL 4020 fan.
- ⚠️ Tesla J1 part number and strip end (docs/signal-wiring.md §7). NPB-450 DF11 pinout and GV141BAX coil exit closed 2026-11-27.
- ✓ EOL swelling: M6 316 A4-70 rods (D36). ⚠️ end-plate local stress at the nuts at 30 kN not modelled.
- ⚠️ **Architecture rework (D38, docs/architecture.md): B + GV14 (W 204) chosen, then paused 2026-11-27. The new rule is that everything fits within the cell top-face footprint; next is a new charger and inverter (docs/handoff-converters.md).**
- ⚠️ 4020 inverter fan doesn't fit (35.8 mm under the lid, docs/cooling.md option C). NTS-400P terminal side confirmed from MEAN WELL's photo (TB1 at +y).
- Pack busbars are bend-legal Zs since v16.2 (D28) but still priced as v16.1 flat .187 blanks ⚠️ re-quote bent; ⚠️ 14 mm band neck under the − riser (4.9 A/mm²). G10 .063/.125 out of stock at SCS (docs/v16-bom.md).

## Open items (v14)
- ✓ LF105 3C / 30 s burst: EVE rev E Tables 2, 13 (cells.md T4 closed); firmware derates by SOC/temperature.
- ⚠️ Which end the MEAN WELL NPB-450 / NTS-400P connectors are on. If the charger's AC inlet is on its −y half, flip the unit: only 12.5 mm to the risers there.
- ⚠️ True dims for the EV200, the JJN-500 blades and the MRBFs; LF105 terminal thread.
- ⚠️ SendCutSend bend rules for COP-187/250 copper. Lid slot hole-to-bend distance (2.4 mm).
- ⚠️ Shunt: bolt thread, connector part number, resistance characterization (deferred).
- Control board area is tight (4-layer). Schematic not started.
- Charger wake: button only (owner decision D33).
- Later: ESP32-hosted telemetry dashboard (`docs/telemetry-ideas.md`); re-estimate the budget; blog notes (`docs/blog-notes.md`).

