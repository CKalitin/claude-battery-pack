## 16. Not proven yet, and where the numbers come from

This pack has never been built. The drawings, the copper, the boards and the firmware have been checked on paper and in the model, by several independent reviewers, but no part of it has carried current. This section lists what that leaves open, and which step finds out.

### What could stop the build

| Open point | Why it's open | Settled in |
|---|---|---|
| No released pack firmware | the images so far are for the bench, and none has run on a real board ⚠️ | 7.39, 7.40 |
| Does the contactor open if the firmware crashes or hangs? | the firmware now drops its outputs at a crash at once, and after a hang within about 1 s. Tested on a computer only ⚠️. A chip that is stuck but still answers its watchdog isn't covered | 7.31a and 7.39a, before the contactor or charger is connected |
| Does the inverter's ripple switch the pack off under load? | the pack opens when the four pairs added up and the chip's own pack voltage are over 0.6 V apart for 1 s. In a simulation the ripple could trip that falsely on a board whose chip already reads near its 0.5 V error ⚠️ | 7.28 on the bench at rest, 13.9 under load <!-- src: bench-checks.md 34 --> |
| Eight vendor cables have no date | prices are asked, nothing is ordered | before sitting I |
| The charger's sense wire in one push-on with a 10 AWG wire | outside the terminal maker's approved wire pairs ⚠️; there is no second design | two samples in 6.4 |
| The plug on the shunt's own cable: 8 or 10 ways | nobody has looked at yours yet | 6.23 |
| No spare cell | one bad cell stops the build | 5.1, 5.2 |
| The contactor's wire gauge | not in the maker's sheet; thinner than 22 AWG needs another splice sleeve | 8.5 |

### What the first tests have to show

| Open point | What is known | Settled in |
|---|---|---|
| Does the charger start without a battery on it? | the maker's manual limits its no-battery cut-off to larger models; for this one that is an inference ⚠️ | 8.1 |
| Is the inverter's neutral tied to its case? | not stated by the maker. If it is, the outlet needs a GFCI adaptor | 8.3 |
| The main fuse in a dead short | it can break 10 kA. A short right beside it could exceed that (the bare module: about 16 kA, an estimate) ⚠️ | not testable; this is why the metal around it is taped |
| Contact faces of the cells | copper bar on a cell face whose plating the seller doesn't state. No joint paste is used there: the cell maker mentions none, and paste conducts | 13.9, 13.10, by temperature and second tightening |
| Heat at 400 W and above | calculated. At 175 A about 87 °C at the main fuse in a 25 °C room with the fan running, about 110 °C with it standing still, which is probably the normal state when only the DC outlet is in use ⚠️. Blue Sea gives no temperature limit for the fuse or its block | 13.9, 13.11. Until 13.11 has passed: 40 A at most |
| Which way the case moves against the pack's poles | the leak detector and the display's ground can pull it, so a small reading isn't a fault by itself | 11.2, 12.1 |
| A mains wire that nearly touches the case | not measured: no 500 V test is done. The GFCI outlet and the earthed case cover the wall side; on the inverter's side only 13.6 line 4 shows it | 3.6, 12.18, 13.6 |
| The leak alarm (insulation monitor) | **it won't work at first:** the firmware can't store its calibration yet | after a later firmware |
| Charge ends by itself | the charger never switches its own output off. The control board has to open its relay ⚠️ | first charge, 13.8, with you beside it |

### Torques that are ours, not a maker's

Rows marked ⚠️ in the torque card come from a calculation or a general rule: the plate screws, the two shunt joints, the strap foot, the main fuse block's mounting, the small earth screw on the board and the M4 screw in the minus rail. Each stays under the weakest part we know of. The 24 h waits are our own rule too.

### Limits that are ours

Where a step's limit has no source, the text says so. The most used ones: two cells of a pair within 0.010 V, all cells within 0.020 V, and an earth joint that has doubled since its first reading counts as moving.

### What the pack is not

- Not certified by anybody. It has your own tests, and nothing else, between it and the wall. Don't leave it charging alone before it has done several full cycles with you beside it.
- Not for loads with large input capacitors on the 12 V outlet. The slow start of the contactor covers about 17 mF (calculated). <!-- src: 10 ohm precharge, 0.5 s limit, 3 time constants: 0.5/(3x10) = 16.7 mF --> A bigger one, such as another inverter, can stop it from closing.
- Not waterproof, and not for a car or a boat.

### Sources

| Subject | Source |
|---|---|
| Cells | EVE LF105 specification PBRI-LF105-D06-01 rev E; your own caliper and meter readings of 23 December |
| Charger | MEAN WELL NPB-360 datasheet, 2026-07-06, and the NPB/NPP manual, version 13, 2025-09 |
| Inverter | MEAN WELL NTS-400P datasheet and manual |
| Contactor | Sensata GV14 datasheet |
| Fuse blocks and fuses | Blue Sea Systems 5191 and 2151 product pages; Eaton MRBF data |
| DC outlet | Anderson SB175 drawing and instructions |
| Relay | TE Power Relay F4 datasheet, revision 0217 |
| Clinch nuts and studs | PEM catalogue |
| Terminals and plugs | Panduit, Molex, Anderson, JST and L-com drawings |
| Everything else | the pack's own model, cut files, board files and firmware, as of 24 December 2026 |
