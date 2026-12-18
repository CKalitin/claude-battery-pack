# You can crimp the low-voltage harnesses with three hobby tools

*Every termination on both ends of every cable: what the part is, what it looks like, how many there are and what makes it. From the cable sheets (rev W), the 18 Dec tool prices and maker photos.*

You asked for a rundown of the crimps on both sides of each harness, to judge which you could make yourself. The ten quoted cables need {{NQ}} crimps per set, all with ordinary terminals. Three hobby crimpers costing CAD 114.95 together cover every one of them; the makers' own tools would cost over USD 1,500.

- **Build the seven low-voltage cables yourself** (C02, C03, C04, C06, C07, C08, C09). They are 26 crimps, 2 solder joints and 2 tinned tips. The vendor charges USD 208.26 a set for them at the 5-set rate.
- **Leave the lid harness with the vendor** (C15, C16, C17, USD 196.47 a set). Its crimps are just as easy, but it carries 120 V and the vendor hipot-tests it at 1500 V before shipping. You lose that test if you build it, unless you add an insulation tester.
- **The six cables outside the quote** (C05, C10 to C14) add {{NL}} crimps, two more priced tools (CAD 69.98) and a tube-lug crimper. They still wait on the relay layout. Two of them end in a Klauke 41R8 tube lug, which needs a tube-lug crimper I haven't priced.
- **The weak point is the Mini-Fit Jr pin.** There are 17 of them, and the cheap open-barrel crimper isn't proven on that terminal. Crimp three spares and pull-test them before building.

![Mini-Fit Jr pins are almost half of the crimps, and one tool makes them](fig/crimps_by_tool.png)

This would reverse your 27 Nov rule that every harness arrives built and tested ("I want to make none myself"). The rest of this report gives you what you need to decide.

## Three hobby tools cover the quoted cables

The makers specify tools that cost hundreds of dollars each. The hobby versions crimp the same terminals well enough for one or two sets, provided each terminal type passes a pull test first: 20 N for 18 to 22 AWG and 13 N for the fan's 26 AWG leads. A luggage scale does it.

| Tool | Makes | Crimps per set | Price (Amazon.ca, 18 Dec) | Maker's tool (DigiKey) |
|---|---|---|---|---|
| iCrimp IWS-1424A open-barrel, 24 to 14 AWG | Mini-Fit Jr and JST VH pins | 20 (+3) | CAD 26.99 | Molex 63819-0900, USD 252.13 (not stocked) |
| iCrimp IWS-3220M micro open-barrel, 32 to 20 AWG | JST XH pins | 4 | CAD 39.99 | JST WC-110, USD 536.51 |
| iCrimp 5-jaw ratchet set (insulated and bare jaws) | Every ring, FASTON, the splice ring and the G joint | 14 (+9) | CAD 47.97 | Panduit CT-1551, USD 419.91 |
| Klein 34055 ferrule crimper | 10 AWG ferrules | (+2) | CAD 34.99 | not looked up |
| iCrimp Powerpole crimper | Anderson PP45 contacts | (+2) | CAD 34.99 | Anderson 1309G3, USD 376.83 |

Numbers in brackets are for the six cables outside the quote. You'll also need what you already use for the BMS: a soldering iron, a heat gun for the solder sleeves and heat shrink, a wire stripper and a multimeter.

Fit is the open question. The IWS-1424A is sold for open-barrel terminals in this wire range, but nobody has checked its die against Molex's or JST's crimp spec. The fallback cart of 4 Dec noted the same.

![](fig/kinds.png)

## Seven low-voltage cables are 26 crimps and a little soldering

Each strip below shows the two ends of one cable: the maker's photo of the terminal on each end, and the wire between them. The frame colour says what that end takes.

### C02: three Mini-Fit pins and three M8 rings

![](fig/s_C02.png)

- **BMS end:** Mini-Fit Jr 2x3 housing (Molex 39-01-2060), pins in positions 2, 4 and 6.
- **Pack end:** three insulated rings for 18 AWG on M8 studs.
- **Watch:** B+ and LOAD+ must stay short (162 and 120 mm, +5/-0), because they are unfused until the board.
- **Vendor price:** USD 23.11 a set.

### C03: one wire with a ring at each end

![](fig/s_C03.png)

- **Both ends:** M3 insulated ring (Panduit PN18-6R-C) on 22 AWG green/yellow.
- **Watch:** nothing; it's the easiest cable here.
- **Vendor price:** USD 19.65 a set.

### C04: two Mini-Fit pins and two tinned tips

![](fig/s_C04.png)

- **BMS end:** Mini-Fit Jr 2x1 (39-01-2020).
- **Coil end:** strip 9.5 mm and tin. At pack assembly each tip joins a GV14 lead in a TE CWT-9002 solder sleeve, which you'd do even with the vendor's cable.
- **Vendor price:** USD 16.18 a set.

### C06: Mini-Fit at the board, JST XH at the inverter

![](fig/s_C06.png)

- **BMS end:** Mini-Fit Jr 2x1.
- **Inverter end:** JST XHP-2 housing, two SXH-001T-P0.6 pins on 22 AWG. XH pins are small (2.5 mm pitch), so these take the micro crimper and some care.
- **Vendor price:** USD 19.65 a set.

### C07: Mini-Fit at the board, soldered at the button

![](fig/s_C07.png)

- **BMS end:** Mini-Fit Jr 2x1.
- **Button end:** solder each lead to the PV1F240SS's lugs and boot it with heat shrink (Qualtek Q5-3X-3/16). You'd buy the button yourself.
- **Vendor price:** USD 60.33 a set. This one has the most to save, because the vendor's price includes the button and the soldering.

### C08: Mini-Fit at both ends

![](fig/s_C08.png)

- **Both ends:** Mini-Fit Jr 2x2 (39-01-2040), wired pin for pin. Eight pins, the most of any cable.
- **Vendor price:** USD 28.89 a set.

### C09: the fan's own leads into a JST XH

![](fig/s_C09.png)

- **Fan end:** nothing to crimp: cut the fan's 26 AWG leads to 110 mm.
- **Inverter end:** JST XHP-3, pins in positions 1 and 2. 26 AWG is the small end of the XH pin's range, so pull-test one at 13 N first.
- **Vendor price:** USD 40.45 a set, including the fan.

## The lid harness crimps are easy, but its hipot test isn't

The lid harness is 12 crimps (3 JST VH pins, 6 insulated M3 rings, the bare M4 ring, the splice ring and the G joint shared by C16 and C17), 3 solder joints on the inlet, 2 WAGO connectors and 3 screw clamps. None of that is harder than the low-voltage cables. What the vendor adds is a 1500 V AC hipot of the whole assembly, a pull test on the inlet's solder joints and an earth continuity check under 0.1 ohm. You can do the continuity check with a multimeter, but not the hipot.

### C15: solder at the inlet, screw clamps at the C13

![](fig/s_C15.png)

- **Inlet end:** L and N soldered to the Schurter 6100-3's lugs and booted (Qualtek Q5-3X-1/4).
- **Charger end:** screw clamps inside the right-angle L-com C13: strip and tighten, no crimp.

### C16: three JST VH pins, then WAGOs and a G joint

![](fig/s_C16.png)

- **Inverter end:** JST VHR-6N, SVH-21T-P1.1 pins in positions 6 (L), 4 (N) and 1 (earth). The IWS-1424A covers 18 AWG; fit to JST's VH spec is unverified.
- **Outlet end:** L and N each meet a 14 AWG solid tail in a WAGO 221-412 (strip 11 mm, close the lever). Earth meets the green tail and C17's outlet lead in a Panduit JN418-212-DN closed-end splice. You press the three tails into the outlet when you fit it either way.

### C17: one splice ring holds four earth leads

![](fig/s_C17a.png)

![](fig/s_C17b.png)

![](fig/s_C17c.png)

- **Splice ring:** TE 35605, a 12 to 10 AWG ring, takes four 18 AWG leads in one barrel. Twist them together, crimp once and tug each lead.
- **Wall bonds:** five insulated M3 rings and one bare M4 ring (Panduit P18-8R-C) on the front stud.
- **Other ends:** the inlet's earth lug (soldered), the C13's earth screw and the G joint shared with C16.

## Six more cables wait on the relay layout and need three more tools

None of these is quoted yet. Building them yourself removes the wait on a vendor, but not these:

- **The relay layout** holds C05, C10 and C11. A review refused the FASTON pull on the 10 AWG relay leads, and the relay may move.
- **The 10 AWG rings were settled on 12 Dec** and go into the next sheet revision: a straight Panduit PN10-56R-D on the two 2151 studs (C11, C13), and a Klauke 41R8 at shunt node B (C12, C14). The 41R8 is a bare tube lug whose barrel turns up 90 degrees; its fit at node B passed the clearance check.
- **The 41R8 needs its own tool:** a hex or indent crimper for 6 mm2 tube lugs. The jaw set doesn't crimp tube lugs. I haven't priced one, and Klauke rates the lug for class 2 strand, coarser than the 10 AWG wire (⚠️ check with the first crimp).

### C05: Mini-Fit at the board, FASTONs at the relay

![](fig/s_C05.png)

- **BMS end:** Mini-Fit Jr 2x3, pins in positions 1, 3 and 5.
- **Relay end:** three insulated 6.3 mm FASTONs for 18 to 22 AWG (for example TE 2-520184-2). The AC-sense lead's FASTON plugs onto C10's piggyback.

### C10 and C11: charger current through the relay

![](fig/s_C10.png)

![](fig/s_C11.png)

- **C10:** a 10 AWG ferrule (Phoenix 3200548) in the charger's V+ screw terminal, then a bare piggyback FASTON (TE 62253-2) on relay pin 30. No hand tool is listed for the piggyback at 10 AWG; the bare jaw of the 5-jaw set is untested on it.
- **C11:** an insulated 10 AWG FASTON (Panduit DNF10-250FIB) on relay pin 87, then a straight M8 ring (Panduit PN10-56R-D) on the 2151 charger stud.

### C12: ferrule at the charger, Klauke tube lug at node B

![](fig/s_C12.png)

### C13 and C14: Anderson PP45 at the inverter

![](fig/s_C13.png)

![](fig/s_C14.png)

- **Inverter end:** Anderson 261G2-LPBK contacts in red (1327) and black (1327G6) PP45 housings. The Powerpole crimper makes them, and they click into the housing.
- **Pack end:** C13 takes a straight M8 ring (Panduit PN10-56R-D) on the 2151 stud, and C14 a Klauke 41R8 tube lug at node B.

## Appendix A. Method and sources

- **Counts:** recounted by script from pcb's cable sheets (lanes/pcb/cables/make_sheets.py, rev W). A splice or connector that holds several wires counts as one crimp; the build stops if the counts change. C01 is left out: you already have it.
- **Vendor prices:** NextPCB quotation of 14 Dec, five sets of each, from pcb's harness guide (PCB-33). Prices for one or two sets on rev W are still due.
- **Tool prices:** read from Amazon.ca and the DigiKey API on 18 Dec. Klein's 3005CR (CAD 46.90) is an alternative to the jaw set for insulated terminals only. The makers' tool pairings for XH, PIDG and the piggyback come from distributor listings, not the makers' documents.
- **Photos:** from DigiKey's product pages. The 10 AWG straight ring is shown by the similar Panduit PV10-56R-L; the Klauke 41R8 is rendered from Klauke's own STEP model.
- **Corrected 18 Dec:** the first version said no 10 AWG M8 flag ring was stocked. That part was replaced on 12 Dec (pcb's maker_rules.py), and this version shows the parts chosen then.
- **Rebuild:** ~/.venvs/cad/bin/python docs/harness-crimps/src/build.py.
