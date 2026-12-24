# Seventeen cables wire the pack, and every board pin matches the netlist

> **Out of date since 23 Dec 2026** (pack leads are now 10 AWG, fuses and rings moved, C09 comes with its fan). Build from the cable sheets in `lanes/pcb/cables/`, not from this page.

*Every cable assembly in the pack, what it does, where it goes and what is on each pin: from the cable sheets (rev {{REV}}) and the 17 Dec model.*

You asked for an explanation of every wiring harness and its pinout. Here is all of it in one place: each cable's job, a render of it in the pack, and a pin table with both ends, the wire, the length and the current.

- **17 cable assemblies, plus the cell flex.** Eight small cables carry signals and low power (C01, C03 to C09). Six carry pack current (C02, C10 to C14). Three in the lid carry 120 V and earth (C15 to C17).
- **10 are in the harness quote** (C02 to C04, C06 to C09, C15 to C17). You already have C01. C05 and C10 to C14 wait on relay and 10 AWG terminal checks.
- **The board end of every cable matches the BMS netlist.** I checked all {{CHECKED}} board-end wires of C01 to C08 and C03 against the board's KiCad netlist (rev C1): each lands on the pin and net the sheet says, and the two unfused taps reach their fuses F201 and F202.
- **New here:** pin tables for all 17 cables, renders of the seven that were not quoted, and the cell flex pinout. pcb's harness guide (PCB-33) has the prices and the vendor build notes for the ten quoted cables; I don't repeat them.

![Every cable joins the BMS board, the pack copper or the lid to the part it serves](fig/map.png)

## Eight small cables carry signals and low power

Each of these runs from a BMS header to one part, carries under 6 A, and uses 22 AWG wire or the part's own leads. Board headers are Molex Mini-Fit Jr: pins 1, 3 and 5 sit in one row, and 2, 4 and 6 in the other.

### C01 is the shunt cable you already have

C01 joins BMS header J2 (Mini-Fit 2x4) to the Tesla shunt's connector. The board talks to the shunt's chip over 5 V SPI on pins 3, 4, 6 and 7, powers it from pin 1, and reads its overcurrent flag on pin 8, which a 10k over 18k divider brings down to 3.2 V. Pin 2 has a wire but no net on the board. The shunt end is stripped and tinned.

{{TABLE:C01}}

![](fig/C01_shunt.png)

### C03 gives the insulation monitor its earth reference

One green/yellow wire with an M3 ring at each end: one through the board's plated hole H201, the other on the rear plate's bond nut. The insulation monitor measures each side of the pack against this point, so a pack wire chafed through to the shell shows as a fault.

{{TABLE:C03}}

![](fig/C03_imd_chassis.png)

### C04 drives the contactor coil through two solder sleeves

J4 pin 1 is pack voltage (+BATT) to the coil's X1. Pin 2 goes to X2, which the board's FET pulls low to close the contactor. The coil takes up to about 5 A for 75 ms at pull-in (cold, full pack), then its own economiser holds it at 0.23 A, which is the figure on the sheet. The cable ends in two stripped, tinned tips; at pack assembly you cut the GV14's own leads to 175 mm and join each tip with a TE CWT-9002 solder sleeve (heat gun, no iron).

{{TABLE:C04}}

![](fig/C04_gv14_coil.png)

### C05 drives the charger relay and senses the charger's output

J6 pin 1 feeds +BATT to relay pin 86 and pin 3 returns from pin 85 through the board's FET, so the board closes the relay. Pin 5 is AC sense: a thin lead to relay pin 30, the charger's own positive, riding on C10's piggyback terminal. A 200k over 15k divider turns the charger's 14.2 V into 0.99 V, which tells the board the charger has mains. Pins 2, 4 and 6 are empty.

{{TABLE:C05}}

![](fig/C05_relay_coil.png)

### C06 is a dry contact that holds the inverter off

J7's two pins are the two sides of a contact on the board's latching relay K1101. The other end plugs into the inverter's remote input CN301 (JST XHP-2). A pulse on INV_SET closes the contact, which shorts CN301 and holds the inverter off during precharge, when the pack is off, and on a fault; a pulse on INV_RESET lets it run. Polarity doesn't matter.

{{TABLE:C06}}

![](fig/C06_inverter_remote.png)

### C07 wires the lid button, soldered by the vendor

The only user control: a 19 mm E-Switch PV1F240SS in the lid. J8 pin 1 is the button input, pin 2 ground. The vendor buys the button, solders both leads to its lugs and boots the joints. 150 mm of each 300 mm lead is the lid's service loop.

{{TABLE:C07}}

![](fig/C07_lid_button.png)

### C08 runs pin for pin to the LED board

Same Mini-Fit 2x2 at both ends, J5 on the BMS to J1 on the LED board, wired 1:1. Pin 1 is 5 V switched by the board's eFuse (limit about 2.6 A), pin 2 the LED data line, pins 3 and 4 share the ground return.

{{TABLE:C08}}

![](fig/C08_led_link.png)

### C09 runs the fan from the inverter's header

The 80 mm rear fan (SameSky CFM-8015, 12 V 0.26 A) comes with bare 26 AWG leads. The vendor cuts them to 110 mm and fits a JST XHP-3 for the inverter's fan header CN100. Red goes to pin 1 (+12 V), black to pin 2. Pin 3, the inverter's speed output, stays empty because this fan has two wires.

{{TABLE:C09}}

![](fig/C09_inverter_fan.png)

## Six cables carry pack current

These land on the pack copper: the 5191 strap, the 2151 fuse block studs and the shunt's two sides (node A on the cell side, node B on the load side). C02 is a set of thin sense and supply taps; C10 to C14 are the 10 AWG charger and inverter leads.

### C02 powers the board and lets it see the pack

Three tails leave J3, each with an M8 ring. B+ (pin 2) lands on the 5191 strap-top stud and feeds the board's 5 A fuse F201. LOAD+ (pin 4) lands on the 2151 inverter stud, through the board's 2 A fuse F202, for precharge and the load-side voltage. GND (pin 6) lands on shunt node A, so the shunt measures the pack's current but not the board's own. B+ and LOAD+ are unfused until the board, so wire plus board copper must stay within 178 mm: B+ is at most 172.7 mm and LOAD+ 126.7 mm, which is why their tolerance is +5/-0.

{{TABLE:C02}}

![](fig/C02_power_taps.png)

### C10 and C11 carry charger current through the relay

C10 runs from the charger's V+ screw terminal (a 10 AWG ferrule) to relay pin 30 on a piggyback FASTON, which also carries C05's AC-sense lead. C11 runs from relay pin 87 across the pack to the 2151 charger stud on an M8 flag ring. When the relay is open the charger is cut off from the pack.

{{TABLE:C10}}

![](fig/C10_charger_pos_relay.png)

{{TABLE:C11}}

![](fig/C11a_relay_end.png)

![](fig/C11b_stud_end.png)

### C12 returns charger current to shunt node B

The charger's V- terminal goes straight to shunt node B, so the shunt counts charge current.

{{TABLE:C12}}

![](fig/C12_charger_neg.png)

### C13 and C14 plug the inverter in through one Anderson pair

The inverter's DC input is an Anderson PP45 pair: red to the 2151 inverter stud (C13), black to shunt node B (C14). Each is 10 AWG for up to 41 A.

{{TABLE:C13}}

![](fig/C13_inverter_pos.png)

{{TABLE:C14}}

![](fig/C14_inverter_neg.png)

## Three lid cables carry 120 V and earth

C15, C16 and C17 are built and high-voltage tested as one lid harness: 1500 V AC for 1 s with L and N joined against earth, and under 0.1 ohm earth continuity end to end. Every mains lead is 600 V wire, routed and tied apart from the low-voltage wiring.

### C15 brings mains from the lid inlet to the charger

Two 18 AWG leads, L and N, soldered and booted on the lid inlet's lugs (Schurter 6100-3) by the vendor, ending in a right-angle L-com C13 that plugs into the charger's inlet. The inlet's earth lead belongs to C17.

{{TABLE:C15}}

![](fig/C15_mains_in.png)

### C16 joins the inverter output to the outlet's solid tails

The inverter's AC output CN500 (JST VHR-6N) uses pin 6 for L, pin 4 for N and pin 1 for earth (FG). The outlet only takes 14 AWG solid wire, so L and N each meet a 65 mm solid tail in a WAGO 221-412, and FG meets the green tail and C17's outlet earth lead in one crimped G joint. You press the three tails into the outlet's slots when you fit the lid.

{{TABLE:C16}}

![](fig/C16_mains_out.png)

### C17 earths the inlet, outlet, charger and lid at one splice ring

One M4 ring (TE 35605) on the front plate's earth stud holds four leads: the inlet's earth lug, the outlet's G joint, the charger's C13 earth screw and the lid stud. Three short bonds tie the shell to it: body B's front wall to the same stud, and each body half's rear wall to the rear plate. A fault to any metal part goes to earth and trips the supply's breaker.

{{TABLE:C17}}

![](fig/C17a_pe_bonds_front.png)

![](fig/C17b_pe_bonds_rear.png)

## The cell flex brings ten sense lines to J1

J1 is a 12-pin Hirose FH12 (0.5 mm pitch) for the flex circuit that runs over the cells. It carries the five cell taps and five temperature sensors to the cell monitor.

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | Cell 4 tap (top of the stack) | 7 | Temperature sensor 1 |
| 2 | Cell 3 tap | 8 | Temperature sensor 2 |
| 3 | Cell 2 tap | 9 | Temperature sensor 3 |
| 4 | Cell 1 tap | 10 | Temperature sensor 4 |
| 5 | Cell 0 tap (pack negative) | 11 | Temperature sensor 5 |
| 6 | Ground | 12 | Ground |

## Six cables still wait on parts or checks

C05 and C10 to C14 are drawn and routed but not quoted:

- **C05, C10 and C11 wait on the charger relay.** A review refused the FASTON pull on the 10 AWG relay leads, and the relay may move. C05's AC-sense lead rides on C10's piggyback terminal, so it follows C10.
- **C12 to C14 wait on 10 AWG parts.** The ferrule and the M8 ring and flag-ring part numbers are still open, and the charger and inverter screw terminals haven't been checked on the real units. The PP45's 4.45 mm insulation limit is from a search summary, not Anderson's drawing.

The lengths above are the current sheet values; they change only if the relay or the terminals do.

## Appendix A. Method and sources

- Pin tables: generated from pcb's cable sheets, lanes/pcb/cables/make_sheets.py rev {{REV}} (the single source for the vendor drawings). Lengths run from the housing mating face, ring hole centre, ferrule tip or FASTON tip; the tolerance is +10/-0 unless the table says otherwise.
- Board check: each board-end wire is matched to the BMS KiCad netlist (rev C1, exported 17 Dec), where J2 to J8 are J202 to J208 and H201 is the chassis hole. The build stops if any pin disagrees.
- Renders: cad/render_harness17.py on model d96ec21c (17 Dec), one per cable; with the lid hidden, lid-end leads stop where the lid would be.
- Board numbers (fuses, dividers, eFuse limit, coil current): the control-board report of 17 Dec (MB-41).
- Rebuild: ~/.venvs/cad/bin/python docs/harness-pinouts/src/build.py.
