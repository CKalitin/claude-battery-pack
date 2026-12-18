# Eight cable assemblies connect the BMS board, the inverter and the 120 V lid

*Seven low-voltage cables carry power taps, controls and the display link; one lid harness carries 120 V in and out. Together they cost $404.73 a set.*

You asked what each quoted harness is for and where it goes, so you can judge both why it exists and how it's built. This guide gives each cable on one page: its job, what each end plugs into, the wires and current, and why it has that length. Each page has a render of the cable in the pack, highlighted in one colour, with every end numbered and named.

- **Seven low-voltage cables ($208.26 a set)** run from the BMS board's headers to the pack copper, the contactor coil, the inverter, the lid button and the LED board. They also include the inverter's fan lead.
- **One lid harness ($196.47 a set)** carries 120 V: mains in from the lid inlet to the charger, inverter output to the lid outlet, and the protective-earth bonds that tie the lid and shell to earth.
- **Every cable ends on a part that has its own terminal or lead**, so a cable is the only way to reach it. The single board-to-board cable is the LED link.
- **Six more cables aren't in this quote:** the charger relay leads and the four 10 AWG charger and inverter DC leads are waiting on terminal checks. You already have the shunt cable.
- **New here:** one page per cable with its own render. The drawing sheets (rev W) are attached to the issue for the build details.

| Cable | Job | From | To | Wires | Price per set (5-set rate) |
|---|---|---|---|---|---|
| C02 | Board power and pack sensing | BMS J3 | 5191 strap stud (B+), 2151 inverter stud (LOAD+), shunt node A (GND) | 3 × 18 AWG | $23.11 |
| C03 | Chassis reference for the insulation monitor | BMS hole H201 | rear-plate bond nut | 1 × 22 AWG | $19.65 |
| C04 | Contactor coil drive | BMS J4 | GV14 coil leads (spliced at assembly) | 2 × 22 AWG | $16.18 |
| C06 | Inverter on/off | BMS J7 | inverter CN301 | 2 × 22 AWG | $19.65 |
| C07 | Lid button | BMS J8 | lid push button | 2 × 22 AWG | $60.33 |
| C08 | Display link | BMS J5 | LED board J1 | 4 × 22 AWG | $28.89 |
| C09 | Inverter fan | rear fan | inverter CN100 | fan's own 2 × 26 AWG | $40.45 |
| C15, C16, C17 | 120 V lid harness | lid inlet, inverter CN500, earth stud | charger inlet, lid outlet, lid and shell bonds | 18 AWG and 14 AWG solid | $196.47 |

## The board takes its power and pack voltages through one three-tail cable (C02)

C02 feeds the BMS board and lets it see the pack. It leaves BMS header J3 as three separate tails, each ending in an M8 ring:

- **B+ (red, 162 mm)** lands on the strap-top stud of the 5191 fuse block. It powers the board (5 V buck, contactor and relay coils). The board fuses it at 5 A. Peak current is about 6.5 A for 75 ms while the contactor pulls in.
- **LOAD+ (orange, 120 mm)** lands on the 2151 inverter stud. Through it the board precharges the inverter's input (up to 1.46 A for under a second) and measures the load-side voltage. The board fuses it at 2 A.
- **GND (black, 340 mm)** lands on the cell side of the shunt (node A). It's the board's ground, so the shunt measures the pack current and not the board's own.

B+ and LOAD+ are short on purpose. They are unfused until they reach the board, so wire plus board copper must stay within 178 mm. That's why their tolerance is +5/−0 mm, not +10.

![C02 in the pack](fig/hg_C02_power_taps.png)

## A single earth wire gives the insulation monitor its reference (C03)

C03 is one green/yellow 22 AWG wire, 140 mm long, with an M3 ring at each end. One end bolts through the BMS board's plated hole H201, the other to the bond nut on the rear plate. The insulation monitor on the board measures the resistance from each side of the pack to this chassis point. A pack wire chafed through to the shell shows up as a fault before anyone touches it.

![C03 in the pack](fig/hg_C03_imd_chassis.png)

## The contactor coil is driven through a short twisted pair (C04)

C04 connects BMS header J4 to the GV14 contactor's coil. The board switches the coil at up to 3.9 A for 75 ms to close the contactor, then the coil's own economiser holds it at 0.23 A.

The GV14 has its own flying leads, so this cable ends in two stripped, tinned tips (130 mm), not a connector. At pack assembly you cut the coil leads and join each to a tip with a solder sleeve. The pair is twisted (1 turn per 25 mm) to keep the coil's switching noise off the signal wiring.

![C04 in the pack](fig/hg_C04_gv14_coil.png)

## The board can switch the inverter off through its remote input (C06)

C06 runs from BMS header J7 to the inverter's remote connector CN301 (170 mm, 22 AWG). The board closes a latching relay across these two wires to hold the inverter off. It does that during precharge, when the pack is off, and on a fault. Without it the inverter would start as soon as its input rose and stall the precharge. It's a dry contact, so polarity doesn't matter.

![C06 in the pack](fig/hg_C06_inverter_remote.png)

## The lid button wakes and controls the pack (C07)

C07 is the only user control: a 19 mm anti-vandal push button in the lid, wired to BMS header J8. A press wakes the BMS, a short press closes or opens the contactor, and long presses clear faults or shut the pack down.

The vendor buys the button, solders the leads to its lugs and boots each joint. The leads are 300 mm, of which 150 mm is a service loop so the lid can open with the button attached. This is the dearest low-voltage cable ($60.33) because it includes the button and the soldering.

![C07 in the pack](fig/hg_C07_lid_button.png)

## The LED display gets power and data over a 4-wire link (C08)

C08 links BMS header J5 to the LED board's J1, pin for pin, 160 mm long. Pin 1 is 5 V, switched on the BMS board by an eFuse that limits it to about 2.6 A (2.78 A at the top of its tolerance). Pin 2 is the LED data line. Pins 3 and 4 are both ground, to share the return current. Both ends carry orange labels so it can't be plugged into J3, the other header of the same type.

![C08 in the pack](fig/hg_C08_led_link.png)

## The rear fan plugs into the inverter, not the BMS (C09)

C09 is the 80 mm rear fan's own lead, cut to 110 mm and fitted with the 3-pin JST plug that matches the inverter's fan header CN100. The inverter powers the fan (12 V, 0.26 A) and controls it, so the BMS isn't involved. The fan comes with bare leads, so the vendor buys it and fits the plug. Pin 3, the speed-control output, stays empty because this fan has no speed input.

![C09 in the pack](fig/hg_C09_inverter_fan.png)

## The lid harness carries 120 V and ties every metal part to earth (C15, C16, C17)

The three lid cables are built and high-voltage tested as one assembly, because they share the earth splice.

- **Mains in (C15):** the lid's IEC inlet goes to a right-angle C13 plug on the charger's inlet. Two 18 AWG wires, L and N, 320 mm with a 150 mm lid loop. It carries up to 5 A, the charger's input at 100 V.
- **Mains out (C16):** the inverter's AC output, connector CN500, goes to the lid's NEMA 5-15 outlet. The outlet only takes 14 AWG solid wire, so 18 AWG stranded leads (270 mm) join short 14 AWG solid tails (65 mm) in two WAGO 221-412 lever connectors for L and N. The ground joins at a wire joint.
- **Earth bonds (C17):** one M4 ring on the front-plate earth stud joins four leads: the inlet earth, the outlet ground, the charger earth and the lid stud. Three short jumpers bond the shell walls to it. Any fault to the case trips the supply's breaker, not you.

Every 120 V lead is 600 V-rated wire, kept apart from low-voltage wiring and tested at 1500 V before shipping.

![C15 in the pack](fig/hg_C15_mains_in.png)

![C16 in the pack](fig/hg_C16_mains_out.png)

![C17 at the front earth stud](fig/hg_C17a_pe_bonds_front.png)

![C17 at the rear plate](fig/hg_C17b_pe_bonds_rear.png)

## Six cables are left out of this quote until their terminals are checked

| Cable | What it is | Why it's out |
|---|---|---|
| C01 | Shunt cable, BMS J2 to the Tesla shunt | You already have it |
| C05 | Charger relay coil and AC sense, BMS J6 | Its AC-sense wire rides on C10's piggyback terminal, so it follows C10 |
| C10, C11 | Charger + through the charger relay | The 10 AWG FASTON pull test failed review, and the relay may move |
| C12, C13, C14 | Charger − and inverter ± (10 AWG) | Terminal parts not chosen; the inverter and charger screw terminals aren't checked on the units |

The antenna lead is a bought coax pigtail, so it isn't a cable assembly.

## Appendix: sources

- Cable definitions, lengths and the release checks: lanes/pcb/cables/make_sheets.py (rev W, commit 86fe01b0). Drawing sheets: harness-sheets-W.pdf, attached to the issue.
- Routes and lengths in the pack: main-battery's cad/harness17.py and docs/harnesses.md (model d96ec21c, 17 Dec). Renders: main-battery's cad/render_harness17.py (commit 5e2357f0). With the lid hidden, lid-end leads stop where the lid would be.
- Prices: NextPCB cable quotation of 14 Dec, five sets of each (on rev T drawings). Prices for 1 and 2 sets on rev W are still due from NextPCB and PCBWay.
- Board side: BMS intent.md, connector table (J3–J8, H201).
