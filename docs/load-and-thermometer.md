# DC load and thermometer for the temperature run (checked 24 Dec 2026)

**175 A, cheapest found:** four 12 V 600 W water-heater elements in a big tub, about C$200 for the elements (217 A with all on), plus tub, fittings, switches and lead. Simpler and safer to wire: a 3000 W inverter and two 1500 W heaters, about C$291 before tax (⚠️ inverter's continuous rating not read).
**At least 80 A, cheapest found:** two of those elements, about C$101 (108 A). Borrowing would be free, but no public UBC page lists a suitable load, so ask the team and the MECH Electronics Shop first.

Prices are CAD before tax. US$1 = C$1.4339, €1 = C$1.5350 ([Bank of Canada](https://www.bankofcanada.ca/valet/observations/FXUSDCAD,FXEURCAD/json?recent=3), 24 Dec 2026).

**What I'd do (main-battery):**
1. Ask the team and the MECH Electronics Shop for a DC load that takes 175 A at 13 V. That is free, and it holds the current steady.
2. If neither has one, use four elements in a tub of at least 60 L. The current steps are then about 54, 108 and 163 A, not 40, 80, 120 and 150 A, so the run's steps need rewriting around them.
3. An inverter as the load has large input capacitors. Plugged in while the pack closes, they can make the precharge fail (build plan 13.4: contactor first, load second), so it needs its own DC switch.
4. Thermometer: rent the REED for a week, or buy the UNI-T for about the price of two weeks. Tape every probe tip with Kapton on both.

## Loads
| Way | What | Max steady A at 13 V | Price | Catch | Link |
|---|---|---|---|---|---|
| Borrow | UBC Solar | ? | free | ask the team | - |
| Borrow | UBC MECH Electronics Shop | ? | ⚠️ not stated | lends to MECH students and faculty; no item list | [page](https://technicalservices.mech.ubc.ca/electronics-shop/services-and-rates) |
| Borrow | ECE Capstone Equipment Pool | none listed | - | for Capstone students; no load or thermometer in the list | [page](https://eng-services.ece.ubc.ca/?p=2246) |
| Borrow | Engineering Physics Project Lab | none listed | - | its page names no load; ask | [page](https://projectlab.engphys.ubc.ca/for-students/lab-resources) |
| Rent | Chroma 63204A-150-400, 4 kW | 400 (needs only 1.8 V, [datasheet](https://www.chromausa.com/pdf/63200A%20High%20Power%20DC%20Electronic%20Load%20-%20062026.pdf)) | quote only | Transcat; minimum period and shipping not stated ("weekly and monthly") | [list](https://transcat.ca/rental-equipment/power-supply/electronic-load-rental) |
| Rent | Chroma 63201, 2.6 kW | 200 (300 A, 1 V, [datasheet](https://assets.testequity.com/te1/Documents/pdf/chr63200.pdf); power limit) | €225 = C$345 a week | Leasametric, Europe; ⚠️ shipping to Canada and import cost unknown | [page](https://www.leasametric.com/en/product-category/dynamic-loads/page/2/) |
| Rent | Megger Torkel 930 battery load unit | ⚠️ about 66 alone (my derivation); 183 with one TXL830 extra load ([user guide](https://assets.testequity.com/te1/Documents/pdf/megger/Megger_Torkel-900-Series_User-Guide_0325.pdf)) | C$220 a day, C$733 a week, plus shipping | ITM (Canada); no TXL830 rental found, so likely short of 175 A | [ITM](https://www.itm.com/product/rental-megger-torkel-930-battery-load-bank) |
| Buy | 600 W 12 V elements, 1" NPT, in a tub | 54 each; 3 = 163, 4 = 217 | C$51 each with shipping (US$20.83 + 14.40) | homemade; see below | [eBay](https://www.ebay.ca/itm/880086581903) |
| Buy | MotoMaster 3000 W modified-sine inverter + 2 x 1500 W fan heaters | ⚠️ about 199 (2250 W of heat) | C$240 (sale) + 2 x C$25 = C$291; pure sine C$420 instead of C$240 | ⚠️ continuous rating, DC current and heater low setting not read | [inverter](https://www.canadiantire.ca/en/pdp/motomaster-power-inverter-3000w-includes-battery-cables-0112107p.html), [heater](https://www.canadiantire.ca/en/pdp/for-living-portable-space-fan-heater-1500w-white-0435866p.html), [pure sine](https://www.canadiantire.ca/en/pdp/motomaster-eliminator-pure-sine-wave-12v-power-inverter-3000w-includes-battery-cables-and-wired-remote-0112139p.html) |
| Buy | Aluminium-case power resistors + fan, e.g. 14 x 1 ohm 200 W | 182 | ⚠️ unit price not read (listing spans C$3 to C$97 across sizes) | 169 W each needs a large heatsink; many joints | [eBay](https://www.ebay.ca/itm/226725029917) |
| Buy | Carbon pile tester, 500 A | 500 for seconds only | C$130 (sale) | made for 15 s tests ([Clore manual](https://cloreautomotive.com/wp-content/uploads/2022/01/1874-12-Volt-Carbon-Pile-Battery-Load-Tester-1.pdf); MotoMaster's not read). **Not usable for an hour** | [Canadian Tire](https://www.canadiantire.ca/en/pdp/motomaster-battery-tester-500-amp-load-12v-0113017p.html) |
| Buy used | Chroma 63201 | 200 at 13 V | C$1,796 "as-is, powers on"; C$3,447 + 431 shipping from China; US dealer US$4,716 = C$6,762, does not ship to Canada | high cost, untested units | [as-is](https://www.ebay.ca/itm/366663915244), [China](https://www.ebay.ca/itm/206578708837) |
| Buy new | Maynuo M9716, 2.4 kW, 240 A | ⚠️ 184 (power limit; minimum voltage not checked) | US$3,350 = C$4,804 | ships from Hong Kong | [Newegg](https://www.newegg.com/p/0AF-037T-00026) |

### How the steps would be made
- **Elements:** each is 0.24 ohm (from its 12 V, 600 W rating). Switch them in one at a time: 54, 108, 163, 217 A. Adding one 300 W element gives 27 A steps: 27, 54, 81, 108, 135, 163, 190 (⚠️ 300 W price not read). No exact 175 A without a trim resistor or long cable. Current falls as the battery sags.
- **Heat:** 175 A for 54 min is about 7.4 MJ, which warms 60 L by about 30 °C. 140 A for 88 min is about 9.8 MJ, 39 °C. A 20 L bucket would boil.
- **Element dangers:** elements must be fully under water before power. Mount them through the tub wall with the terminals dry. Exposed 13 V terminals: a dropped tool is a dead short. Switching needs DC-rated breakers or switches.
- **Inverter:** heater at 750 W is about 66 A, 1500 W about 133 A, 2250 W about 199 A (assumes 87 % efficiency ⚠️). For about 175 A use 1500 W plus about 500 W of halogen or incandescent lamps (about 177 A). Coarse steps. Current rises as the battery sags. Dangers: 120 V mains, hot heaters, inverter overheating or low-voltage cutoff.

### Lead with SB175
Grey SB175 plug (the colour must match the pack's grey housing), Anderson 6325G1 with two 1/0 AWG contacts, US$13.95 = C$20 ([Battery Mart](https://www.batterymart.com/p-6325g1-sb-175-gray-industrial-plug.html), price taken from the pack's BOM, not reopened; shipping to Canada not checked). Add 1/0 copper cable (the BOM notes UL 200 A), crimped lugs with a large crimper, and a fuse near the plug. For the inverter, the lugs go on its studs. For elements, they go to a bus bar with one switch and branch wire per element. Cable and fuse not priced.

## Thermometers (4 channels, type K, to 150 °C)
| Way | What | Isolated channels? | Price | Catch | Link |
|---|---|---|---|---|---|
| Rent | REED SD-947 kit, logs to SD card | ⚠️ not stated, assume no | C$25 a day, C$83 a week, C$250 a month | ⚠️ number of probes in the kit not confirmed; shipping extra may apply | [ITM rentals](https://www.itm.com/category/thermocouple-thermometers-rentals) |
| Buy | UNI-T UT325F, logs, USB and Bluetooth | **No**: manual forbids a voltage between probes and says use insulated probes ([manual](https://lemona.lt/Files/Instrukcijos/Pdf/UT325F%20User%20Manual%20(English).pdf)) | US$111.14 = C$159 | the listing may differ in included probes | [eBay](https://www.ebay.ca/itm/387001133762) |
| Buy | Graphtec GL260, 10 channels | ⚠️ yes for the GL240 it replaces ([maker spec via Dataq](https://dataq.com/products/graphtec/gl240/)); GL260 not checked | US$1,295 = C$1,857 | cost | [MicroDAQ](https://microdaq.com/graphtec-gl260-data-logger.php) |

**With a non-isolated meter:** insulate every junction from the metal (a layer of Kapton tape, or probes with insulated tips) and check with an ohmmeter that no probe conducts to the metal or to another probe. Cheap bead probes clamped bare on two joints at different potentials would short through the meter.

## Not found / not checked
- No UBC page listing a DC load or 4-channel thermometer. Library, makerspaces and other departments' labs not properly checked.
- No Vancouver rental shop with a DC load found. No published Canadian price for an electronic-load rental. TRS-RenTelco, Electro Rent and ATEC not quoted.
- Transcat also lists bigger regenerative loads and a 12-48 V load bank; their current at 13 V was not confirmed.
- Princess Auto pages did not render. Amazon.ca is blocked in the browser and is not used here.
- Used HP/Agilent and Kikusui loads not priced.
