# Hardware BOM: fuses, fasteners, standoffs, consumables (v17, 2026-12-03)

**What this is:** the orderable list of every small part the build needs that SendCutSend, the harness vendor, the board houses and the catalog lines in [bom.md](bom.md) §2 don't already cover. **Nothing here is bought. Quotes only.** Chris places every order.

**Grand total: ≈ USD 262** (261.94): 66.24 of spare fuses + 195.70 of hardware and consumables. Of that, 32.00 is estimated (⚠️ "est."); the rest are prices read on 2026-12-03. Shipping to Canada is not included: three main suppliers (Bolt Depot, DigiKey, McMaster) plus Fisheries Supply for the fuses.

| Section | USD |
|---|---|
| Fuses (spares only) | 66.24 |
| Power-joint hardware | 23.73 |
| Module | 21.78 |
| Decks, bay, BMS, converters | 31.78 |
| Shell, lid, front | 8.43 |
| Bench consumables | 109.98 |
| **Total** | **261.94** |

**How it was built:**
- Joints and lengths come from bom.md §3a and the audit joint table ([audit-2026-12-03-assembly.md](reviews/audit-2026-12-03-assembly.md)).
- Counts were cross-checked against the model by counting the separate solid bodies in each fastener STL in `cad/out_tower17/stl` (no CAD build). Where the model and §3a disagree, both counts are given.
- Spares: about 20 %, at least 1–2 per line, or the smallest pack.
- Prices:
  - Bolt Depot: read from boltdepot.com product tables, 2026-12-03, single-piece prices.
  - DigiKey: from the DigiKey API (US site, USD), 2026-12-03.
  - McMaster: disc springs read from the DIN 6796 table, 2026-12-03. The M10 ISO 4017 bolt, shims and joint compound are ⚠️ not read.
- **Material:** A2 (18-8) stainless for the plain fasteners. Class 8.8 zinc for the two serrated flange bolts, because Bolt Depot stocks DIN 6921 only in 8.8. Nylon wherever the model calls for nylon.

**Already bought elsewhere, not counted here:**
- bom.md §2: P7 Blue Sea 5191, P8 Blue Sea 2151, P9 the three in-pack MRBF fuses, P11 SB175 housing and contacts, P13 lid parts (snap-in), P19 M6 316 rod (2 m, Zoro), P20–P22 bumpers and edge trim.
- Supplied with the cells or blocks: the Docan M6 terminal nuts (one per stud), and the Blue Sea stud nuts on the 5191 and 2151 (fuse tabs, strap-top nut, B+, LOAD+ and charger/inverter rings).
- SCS parts: clinch nuts (S-M3-0) and the PEM FH-M3-10 flush stud.
- Harness vendor (harnesses.md W1): every ring, lug, ferrule, FASTON, boot and harness heat shrink, including the B+ / LOAD+ / GND / chassis rings.
- BMS board fuses F201/F202: pcb's board BOM.

### Fuses

| # | Item | Spec | Used at | Need | Buy | Unit (USD) | Line (USD) | Supplier | |
|---|---|---|---|---|---|---|---|---|---|
| F1 | MRBF fuse 250 A, spare | Blue Sea / Eaton MRBF 250 A, 10 kA at 14 V | spare for the 5191 main fuse (the 3 in-pack fuses are bom.md P9) | 0 | 1 | 22.08 each | 22.08 | [Fisheries Supply (bom.md P9 price 2026-11-25)](https://www.fisheriessupply.com/) | ⚠️ price not re-read today; Canada shipping not checked |
| F2 | MRBF fuse 50 A, spare | as above, 50 A | spare for the 2151 inverter fuse | 0 | 1 | 22.08 each | 22.08 | Fisheries Supply (as F1) | ⚠️ as F1 |
| F3 | MRBF fuse 30 A, spare | as above, 30 A | spare for the 2151 charger fuse | 0 | 1 | 22.08 each | 22.08 | Fisheries Supply (as F1) | ⚠️ as F1 |

### Power-joint hardware (bay and pack straps)

| # | Item | Spec | Used at | Need | Buy | Unit (USD) | Line (USD) | Supplier | |
|---|---|---|---|---|---|---|---|---|---|
| J1 | Serrated flange bolt M8 × 20 | DIN 6921, full thread, serrated, class 8.8 zinc, 13 AF | node A (under the − strap flange) | 1 | 2 | 0.39 each | 0.78 | [Bolt Depot #17567](https://boltdepot.com/Product-Details?product=17567) |  |
| J2 | Serrated flange bolt M10 × 20 | DIN 6921, full thread, serrated, class 8.8 zinc, 15 AF | 5191 mount (under the + strap flange) | 1 | 2 | 0.59 each | 1.18 | [Bolt Depot #17572](https://boltdepot.com/Product-Details?product=17572) |  |
| J3 | Hex bolt M8 × 25 | full-thread hex (ISO 4017 / DIN 933 identical at M8, 13 AF), A2 18-8 | node B, in the bay-plate hex pocket | 1 | 2 | 0.53 each | 1.06 | [Bolt Depot #5982](https://boltdepot.com/Product-Details?product=5982) |  |
| J4 | Hex bolt M6 × 20 | full-thread hex, 10 AF, A2 18-8 | Z-strap foot, in the hex pocket (×20 not ×16: the DIN 6796 disc spring adds 2.0 mm) | 1 | 2 | 0.21 each | 0.42 | [Bolt Depot #5965](https://boltdepot.com/Product-Details?product=5965) | ⚠️ tip room above the foot nut not re-checked with +4 mm |
| J5 | Hex bolt M10 × 20, **16 mm AF** | **ISO 4017** (16 AF; DIN 933 is 17 AF and does NOT fit the 16.5 mm bay-plate pocket), A2 or 8.8 | 2151 mount, in the hex pocket | 1 | 2 | 4.00 est. each | 8.00 | [McMaster ISO 4017](https://www.mcmaster.com/products/iso-4017/) | ⚠️ price not read (McMaster table did not parse); Bolt Depot's M10 is 17 AF |
| J6 | Hex nut M8 | DIN 934 / ISO 4032, A2, 13 AF, 6.5 high | node A 1, node B 1 | 2 | 4 | 0.17 each | 0.68 | [Bolt Depot #4778](https://boltdepot.com/Product-Details?product=4778) |  |
| J7 | Hex nut M10 | DIN 934, A2, 17 AF, 8 high | 5191 mount | 1 | 2 | 0.32 each | 0.64 | [Bolt Depot #4779](https://boltdepot.com/Product-Details?product=4779) |  |
| J8 | Thin (jam) nut M10 | DIN 439 / ISO 4035, A2, 17 AF, 5.0 high (read) | 2151 mount (D19: under the SB175) | 1 | 2 | 0.34 each | 0.68 | [Bolt Depot #13574](https://boltdepot.com/Product-Details?product=13574) |  |
| J9 | Hex nut M6 | DIN 934, A2, 10 AF, 5.2 high | Z-strap foot | 1 | 3 | 0.11 each | 0.33 | [Bolt Depot #4776](https://boltdepot.com/Product-Details?product=4776) |  |
| J10 | Flat washer M8 | DIN 125, A2 | node A 1, node B 1 | 2 | 4 | 0.08 each | 0.32 | [Bolt Depot #4518](https://boltdepot.com/Product-Details?product=4518) |  |
| J11 | Flat washer M6 | DIN 125, A2 | Z-strap foot | 1 | 3 | 0.06 each | 0.18 | [Bolt Depot #4516](https://boltdepot.com/Product-Details?product=4516) |  |
| J12 | Serrated flange nut M8 | DIN 6923, A2, 8 high (as modelled) | GV141BAX studs A1, A2 | 2 | 3 | 0.44 each | 1.32 | [Bolt Depot #12010](https://boltdepot.com/Product-Details?product=12010) | ⚠️ Gigavac may ship nuts with the contactor (unread); buy anyway |
| J13 | Disc spring M6 / ¼" | DIN 6796, 6.4 ID × 14 OD × 1.5, h 2.0 | SB175 studs 2 (¼-20, 6.35 fits 6.4 ID) + Z-strap foot 1 | 3 | 3 | 3.63 pack of 25 | 3.63 | [McMaster 91477A161](https://www.mcmaster.com/91477A161/) | ⚠️ material of 91477A (steel finish) not read |
| J14 | Disc spring M8 | DIN 6796, 8.4 ID × 18 OD × 2.0, h 2.6 | GV14 studs (audit M4) **only if the real stud is ≥ 2.6 mm longer than modelled** | 0 | 2 | 3.59 pack of 10 | 3.59 | [McMaster 91477A181](https://www.mcmaster.com/91477A181/) | ⚠️ BLOCKED: with the modelled 15.7 stud the nut already passes the stud by only 1.35 mm; a 2.6 mm disc leaves it short |
| J15 | Flat washer ¼" SAE | 18-8, 9/32 ID × 5/8 (15.9) OD, as modelled | SB175 180BBS studs | 2 | 4 | 0.07 each | 0.28 | [Bolt Depot #2947](https://boltdepot.com/Product-Details?product=2947) |  |
| J16 | Nylon-insert lock nut ¼-20 | 18-8 | SB175 180BBS studs | 2 | 4 | 0.16 each | 0.64 | [Bolt Depot #2554](https://boltdepot.com/Product-Details?product=2554) | ⚠️ standard height ≈ 8 mm vs 6 mm modelled: re-check 2 mm under the bay |

### Module

| # | Item | Spec | Used at | Need | Buy | Unit (USD) | Line (USD) | Supplier | |
|---|---|---|---|---|---|---|---|---|---|
| M1 | Split lock washer M6 | DIN 127, A2 | cell terminal nuts (Docan supplies the M6 nuts), 8 cells × 2 | 16 | 20 | 0.07 each | 1.40 | [Bolt Depot #4813](https://boltdepot.com/Product-Details?product=4813) | ⚠️ audit M5 prefers serrated-flange nuts or Nord-Lock (BD 27179, 4.01 each = 64 USD for 16); Docan nut torque still unknown |
| M2 | Nylon-insert lock nut M6 | DIN 985, A2, 10 AF, 6.0 high (read; same as the modelled rear ISO 7042) | module rods, both ends (one nut type, torque.md) | 8 | 10 | 0.11 each | 1.10 | [Bolt Depot #4795](https://boltdepot.com/Product-Details?product=4795) | rear end was ISO 7042 all-metal in the model; same height |
| M3 | Button head M4 × 20 | ISO 7380, A2, hex socket | module hold-down, up from under the shell | 4 | 6 | 0.13 each | 0.78 | [Bolt Depot #6626](https://boltdepot.com/Product-Details?product=6626) |  |
| M4 | Thin (jam) nut M4 | DIN 439 / ISO 4035, A2, 7 AF, **2.2 high (read: 1.95–2.20)** | end-plate captive pockets: hold-down 4 + deck-1 standoffs 4 (model) [+ 4 T-nuts in §3a] | 8 | 15 | 0.05 each | 0.75 | [Bolt Depot #13570](https://boltdepot.com/Product-Details?product=13570) | model has 8 pockets (tnuts.stl), §3a says 12: covered either way |
| M5 | Hex standoff M4 M-F 25 mm | Würth 971250477, stainless, 7 AF, male 8 mm | deck-1 standoffs into the end-plate nuts | 4 | 5 | 2.37 each | 11.85 | [DigiKey](https://www.digikey.com/en/products/detail/würth-elektronik/971250477/9488862) |  |
| M6 | Shim washer 4 × 8 × 0.5 | DIN 988, steel | under the 25 mm deck-1 standoffs (model is 25.5) | 4 | 10 | 5.00 est. pack | 5.00 | [McMaster shim washers](https://www.mcmaster.com/products/shim-washers/) | ⚠️ price and part not read |
| M7 | Button head M4 × 12 | ISO 7380, A2 | deck-1 screws 4 + relay 1 + PE stack 1 + IMD stack 1 | 7 | 10 | 0.09 each | 0.90 | [Bolt Depot #6624](https://boltdepot.com/Product-Details?product=6624) |  |

### Decks, bay, BMS, converters

| # | Item | Spec | Used at | Need | Buy | Unit (USD) | Line (USD) | Supplier | |
|---|---|---|---|---|---|---|---|---|---|
| D1 | Hex standoff M4 F-F 25 mm, nylon | Keystone 25535, nylon 6/6, 6 AF | deck 1 → bay plate (model has **5**, §3a says 4) | 5 | 6 | 1.25 each | 7.50 | [DigiKey](https://www.digikey.com/en/products/detail/keystone-electronics/25535/1532207) |  |
| D2 | Pan head M4 × 12, nylon | nylon 6/6, Phillips | bay standoffs bottom 5 + deck-2 posts bottom 4 (nylon chosen, audit m3) | 9 | 11 | 0.22 each | 2.42 | [Bolt Depot #21905](https://boltdepot.com/Product-Details?product=21905) |  |
| D3 | Pan head M4 × 10, nylon | nylon 6/6, Phillips | bay top 5 + deck-2 top 4 | 9 | 11 | 0.20 each | 2.20 | [Bolt Depot #21903](https://boltdepot.com/Product-Details?product=21903) |  |
| D4 | Hex standoff M4 F-F 50 mm, nylon | Davies SH1003-J, nylon + brass insert, 8 AF | deck-2 posts | 4 | 5 | 0.99 each (5+) | 4.97 | [DigiKey](https://www.digikey.com/en/products/detail/davies-molding-llc/SH1003-J/9918923) |  |
| D5 | Flat washer M4 | DIN 125, A2, 0.8 thick | deck-2 posts 2 each (8) + plate screws 12 + PE/IMD 2 | 22 | 27 | 0.05 each | 1.35 | [Bolt Depot #4514](https://boltdepot.com/Product-Details?product=4514) |  |
| D6 | Hex standoff M3 F-F 45 mm, nylon | Essentra CBTS150A, all nylon, 5.5 AF | BMS posts (H201–H204) | 4 | 5 | 1.62 each (5+) | 8.11 | [DigiKey](https://www.digikey.com/en/products/detail/essentra-components/CBTS150A/4104550) | ⚠️ only 199 in stock; thread depth unread (audit m4) |
| D7 | Pan head M3 × 8, nylon | Würth 97790803111 | BMS posts bottom, into deck 2 | 4 | 6 | 0.26 each | 1.56 | [DigiKey](https://www.digikey.com/en/products/detail/würth-elektronik/97790803111/10056388) |  |
| D8 | Pan head M3 × 10, nylon | Würth 97791003111 | BMS H202–H204 (no washer) | 3 | 5 | 0.26 each | 1.30 | [DigiKey](https://www.digikey.com/en/products/detail/würth-elektronik/97791003111/10056389) |  |
| D9 | Button head M3 × 10 | ISO 7380, A2 | BMS H201 (metal, with the chassis ring) | 1 | 2 | 0.06 each | 0.12 | [Bolt Depot #7220](https://boltdepot.com/Product-Details?product=7220) |  |
| D10 | Button head M3 × 5 | ISO 7380, A2 | flex taps 5 + charger side 4 + inverter base 4 | 13 | 16 | 0.06 each | 0.96 | [Bolt Depot #18787](https://boltdepot.com/Product-Details?product=18787) | ⚠️ MEAN WELL max screw penetration unread; inverter-base head gap over the charger (audit M3) still open |
| D11 | Button head M3 × 16 | ISO 7380, A2 | charger feet (×14 not stocked; 16 gives ≈ 4 mm past the nyloc) | 2 | 4 | 0.07 each | 0.28 | [Bolt Depot #7222](https://boltdepot.com/Product-Details?product=7222) |  |
| D12 | Nylon-insert lock nut M3 | DIN 985, A2 | charger feet 2 + lid PE bond 1 | 3 | 5 | 0.07 each | 0.35 | [Bolt Depot #4792](https://boltdepot.com/Product-Details?product=4792) |  |
| D13 | Nylon-insert lock nut M4 | DIN 985, A2 | relay bracket | 1 | 2 | 0.08 each | 0.16 | [Bolt Depot #4793](https://boltdepot.com/Product-Details?product=4793) |  |
| D14 | Internal-tooth lock washer M3 | DIN 6797 J, A2 | flex taps 5 (sense joint, torque.md) + lid PE bond 1 | 6 | 10 | 0.05 each | 0.50 | [Bolt Depot #7128](https://boltdepot.com/Product-Details?product=7128) |  |

### Shell, lid, front

| # | Item | Spec | Used at | Need | Buy | Unit (USD) | Line (USD) | Supplier | |
|---|---|---|---|---|---|---|---|---|---|
| S1 | Button head M4 × 8 | ISO 7380, A2 | front + rear plates into the tapped body tabs | 12 | 14 | 0.08 each | 1.12 | [Bolt Depot #6622](https://boltdepot.com/Product-Details?product=6622) |  |
| S2 | Hex nut M4 | DIN 934, A2 | PE stack + IMD stack | 2 | 4 | 0.07 each | 0.28 | [Bolt Depot #4774](https://boltdepot.com/Product-Details?product=4774) |  |
| S3 | External-tooth lock washer M4 | DIN 6797 A, A2 | PE lug (front +y top) + IMD ring (rear −y top): bites the powder coat | 2 | 4 | 0.06 each | 0.24 | [Bolt Depot #7120](https://boltdepot.com/Product-Details?product=7120) |  |
| S4 | Button head M3 × 6 | ISO 7380, A2 | lid to body clinch nuts | 6 | 8 | 0.06 each | 0.48 | [Bolt Depot #7218](https://boltdepot.com/Product-Details?product=7218) |  |
| S5 | Flat washer M3 | DIN 125, A2 | lid screws (Ø4.5 float holes) | 6 | 8 | 0.05 each | 0.40 | [Bolt Depot #4513](https://boltdepot.com/Product-Details?product=4513) |  |
| S6 | Button head M3 × 12 | ISO 7380, A2 | LED board through diffuser into the standoffs | 4 | 6 | 0.07 each | 0.42 | [Bolt Depot #7221](https://boltdepot.com/Product-Details?product=7221) |  |
| S7 | Hex standoff M3 M-F 10 mm | Würth 971100324, brass Ni, 5.5 AF, male 6 mm (≤ 7.95 tap depth ✓) | LED standoffs into the end-plate M3 taps | 4 | 5 | 0.61 each | 3.05 | [DigiKey](https://www.digikey.com/en/products/detail/würth-elektronik/971100324/9488623) |  |
| S8 | Round spacer M3 × 3 mm, nylon | Harwin R30-6700394, 3.2 ID × 5.0 OD | LED board → diffuser (led_spacers, in no BOM before) | 4 | 5 | 0.29 each (5+) | 1.44 | [DigiKey](https://www.digikey.com/en/products/detail/harwin-inc/R30-6700394/2264507) | ⚠️ 0 in stock at DigiKey today |
| S9 | Fan screws | fan-maker thread-forming screws for the 80 × 15 frame (#6-32 class) | fan, from outside | 4 | 4 | 0.25 est. each | 1.00 | with the fan (P4 not chosen) | ⚠️ part not chosen |

### Bench consumables

| # | Item | Spec | Used at | Need | Buy | Unit (USD) | Line (USD) | Supplier | |
|---|---|---|---|---|---|---|---|---|---|
| C1 | Solder sleeve | TE Raychem CWT-9002 (0.105", 22 AWG); CWT-9001 if the GV14 leads are 24 AWG | C04 GV14 coil splice: 2 used + 2 spare | 2 | 4 | 0.81 each | 3.24 | [DigiKey](https://www.digikey.com/en/products/detail/te-connectivity-raychem-cable-protection/CWT-9002/573480) |  |
| C2 | Threadlocker, medium | Loctite 242 Blue, 6 mL | DIN 439 captive nuts, hold-down. **Not** on the flex tap screws (current path) | 1 | 1 | 9.59 each | 9.59 | [Bolt Depot #18792](https://boltdepot.com/Product-Details?product=18792) |  |
| C3 | Polyimide tape ½" | Bertech PPTA-1/2, 36 yd | bus_A edge under the flex, flange-bolt heads (README step 1), pocket windows; replaces bom.md P23's tape | 1 | 1 | 13.95 roll | 13.95 | [DigiKey](https://www.digikey.com/en/products/detail/bertech/PPTA-1-2/14670716) |  |
| C4 | Polyimide tape 20 mm | Olimex KAPTON-TAPE20MM, 33 yd | outer pocket windows on the end plates (§3a) | 1 | 1 | 5.14 roll | 5.14 | [DigiKey](https://www.digikey.com/en/products/detail/olimex-ltd/KAPTON-TAPE20MM/19204413) |  |
| C5 | Cable tie 4" (100 mm), 18 lb | Panduit PLT1M-C, natural nylon 6/6, UL | 20 modelled ties + bundle ties; replaces the tie part of bom.md P25 | 20 | 50 | 0.22 each (25+) | 11.10 | [DigiKey](https://www.digikey.com/en/products/detail/panduit-corp/PLT1M-C/280033) |  |
| C6 | Heat-shrink assortment | Molex 0766500027 polyolefin kit | inlet solder joints (A1, Chris at lid assembly), spare boots | 1 | 1 | 18.47 kit | 18.47 | [DigiKey](https://www.digikey.com/en/products/detail/molex/0766500027/2115999) | ⚠️ kit contents not read |
| C7 | Joint compound for bare copper | oxide-inhibiting compound for Cu–Cu bolted joints (e.g. NO-OX-ID A-Special or Panduit CMP-100) | Z-strap foot (audit A6) and other bare-copper faces, thin film | 1 | 1 | 10.00 est. tube | 10.00 | [McMaster electrical joint compound](https://www.mcmaster.com/products/electrical-joint-compound/) | ⚠️ price not read; DigiKey's Panduit CMP-100-1 is 0 stock. Not the silicone dielectric grease |
| C8 | Fast-set epoxy | MG Chemicals 8332-25ML | bead round the 3 hex heads in the bay-plate pockets (README) | 1 | 1 | 30.49 each | 30.49 | [DigiKey](https://www.digikey.com/en/products/detail/mg-chemicals/8332-25ML/6035517) | any 5-min epoxy works; this is the DigiKey price |
| C9 | Scotch-Brite pad + isopropyl alcohol | bench | clean copper faces before assembly | 1 | 1 | 8.00 est. | 8.00 | local hardware | ⚠️ estimate |

**Overlap with bom.md:** C3 replaces P23's tape (10.00 est.), and C5 replaces the cable-tie part of P25. P24's lugs and heat shrink are now the harness vendor's (W1), except C6. When bom.md is next re-totalled, take those amounts out of P23, P24 and P25 so nothing is counted twice.

## Findings from building this list (for main-battery)
1. **⚠️ The M10 bolt for the 2151 must be ISO 4017 (16 mm AF).** The bay-plate pocket is cut for 16.0 + 0.5 mm (`bay17.py` HEX["M10"]). Bolt Depot's metric M10 hex bolt is 17 mm AF (DIN 933; read on the product page) and won't go in. Order it from McMaster ISO 4017 (J5). Don't substitute a DIN 933 bolt.
2. **⚠️ The DIN 6796 disc spring under the GV14 nuts (bom.md "Overnight audit", audit M4) doesn't fit as modelled.** The stack is Cu 3.175 + G10 3.175 + an 8.0 mm flange nut on a 15.7 mm stud, so the nut passes the stud end by only 1.35 mm. An M8 disc adds 2.6 mm and leaves the nut short of the stud end. J14 is listed but blocked until the stud length is read from Sensata's drawing (audit M13). The SB175 (11.45 mm past) has room for its disc springs.
3. **Z-strap foot bolt goes from M6 × 16 to M6 × 20** (J4), because the disc spring adds 2.0 mm. ⚠️ The tip room above the foot nut hasn't been re-checked.
4. **The model has 5 bay standoffs** (and 5 top and 5 bottom screws). §3a says 4. The audit and the model agree on 5 bay-plate holes. This list uses 5.
5. **These were missing from §3a:**
   - the bay standoffs themselves (D1);
   - the 4 inverter base screws (D10, `screws_inv`);
   - the 4 LED 3 mm spacers (S8);
   - the GV14 nuts (J12);
   - the SB175 washers and nuts (J15, J16);
   - every disc spring (J13, J14);
   - the M8 / M6 / M10 nuts and washers on the power joints (J6–J11).
6. **Rod nuts:** the model has an ISO 7042 all-metal nut at the rear and a nyloc at the front. torque.md says "one nut type". Bolt Depot's M6 nyloc reads 6.0 mm, the same height as the modelled ISO 7042, so M2 is a nyloc at both ends. Change the model's comment, or keep ISO 7042 (⚠️ supplier not found).
7. **SB175 ¼-20 lock nut:** a standard nyloc is about 8 mm tall, against the 6 mm modelled (⚠️ height not read). There's 25 mm under the bay to deck 1. Check it in the next run.
8. **§3a lists the PE / IMD stack twice** (as "PE / IMD stacks" and as "PE lug … IMD ring"). It is one stack each, 2 in total (`screws_pe`, `screws_imd`).
9. **End-plate captive nuts:** the model has 8 pockets (`tnuts.stl`); §3a says 12 ("+ T-nuts 4"). M4 buys 15, which covers both.
10. **Flex tap screws:** torque.md says M3 × 6, while the BOM and the model say M3 × 5. This list uses M3 × 5 with an internal-tooth washer (D14) and **no threadlocker** (it is a current path).
11. **Still open, not decidable from here:**
    - the inverter base screw head over the charger (audit M3: countersunk, or posts 3 mm longer);
    - MEAN WELL's maximum screw penetration for D10;
    - the fan screws (fan not chosen).

## Coverage: bom.md §3a rows → lines here
| §3a joint | Lines |
|---|---|
| Cell terminals (M6 nuts Docan + lock washer, 16) | M1 (nuts are Docan's) |
| Flex taps into copper (M3 × 5, 5) | D10, D14 |
| Module rods (2 m rod) | rod = bom.md P19; nuts M2 |
| Module hold-down (M4 × 20, 4) | M3 + M4 + C2 |
| End-plate captive nuts DIN 439 M4 (12) | M4, C2, C4 (Kapton over the windows) |
| Deck-1 standoffs (M4 M-F 25 + 0.5 shim, 4) | M5, M6, M4 |
| Deck-1 / bay / deck-2 bottom screws (M4 × 12) | deck 1: M7 (steel, into the M-F standoff); bay + deck 2: D2 (nylon) |
| Bay / deck-2 top screws (nylon M4 × 10) | D3 |
| Deck-2 posts (nylon F-F 50 + 2 × DIN 125) | D4, D5 |
| BMS posts (M3 nylon F-F 45, 4) | D6 |
| BMS posts bottom (M3 × 8 nylon) | D7 |
| BMS top (README step 11) | D8 (H202–H204), D9 (H201) |
| Charger feet (M3 × 14 + nyloc) | D11 (× 16, stock), D12 |
| Charger side (M3 × 5, 4) | D10 |
| Relay bracket (M4 × 12 + nyloc) | M7, D13 |
| PE / IMD stacks (M4 × 12 + star + DIN 934, 2) | M7, S3, S2, D5 |
| Lid to body (M3 × 6 + washer, 6) | S4, S5 |
| Front / rear plates (M4 × 8 + washer, 12) | S1, D5 |
| Lid PE bond (FH-M3-10 + internal-tooth + nyloc) | stud = SCS; D14, D12 |
| LED board (M3 × 12, 4) | S6, S8 (spacers) |
| LED standoffs (M3 M-F 10, 4) | S7 |
| Node A (DIN 6921 M8 × 20 + washer + DIN 934) | J1, J10, J6, C3 (Kapton over the head) |
| Node B (M8 × 25 + washer + nut) | J3, J10, J6, C8 (epoxy bead) |
| Strap foot (M6 × 16 + washer + nut) | J4 (now × 20), J11, J9, J13, C7, C8 |
| 5191 mount (DIN 6921 M10 × 20 + DIN 934) | J2, J7, C3 |
| 2151 mount (ISO 4017 M10 × 20 + DIN 439) | J5, J8, C8 |
| Fan (4 thread-forming) | S9 ⚠️ |
| *(not in §3a)* GV14 studs | J12 (+ J14 blocked) |
| *(not in §3a)* SB175 studs | J15, J16, J13 |
| *(not in §3a)* bay standoffs, inverter base, LED spacers | D1, D10, S8 |
| *(not in §3a)* C04 coil splice | C1 |
| *(not in §3a)* MRBF spares | F1–F3 |

**In the build but with no line here (each has a reason):**
- **Bought elsewhere or supplied:**
  - Blue Sea stud nuts and Docan terminal nuts (supplied with the blocks and cells);
  - harness rings, ferrules and FASTONs (harness vendor);
  - clinch nuts and the PEM stud (SCS);
  - bumpers and edge trim (bom.md P20–P22);
  - the rear-plate black film strip (P23, not tape).
- **Tools, not parts:** a torque driver for 0.5–8 N·m, a deep 10 mm socket for the terminal nuts, an M4 tap to chase the powder coat, and a heat gun for C1.
- ⚠️ **Not resolved:** Gigavac and Anderson may ship hardware with the GV14 and the 180BBS (unread). If they do, J12, J15 and J16 become spares.

## ⚠️ items (18 lines)
- **Price not read (5):**
  - J5: M10 ISO 4017, McMaster;
  - M6: DIN 988 shim;
  - C7: joint compound;
  - S9: fan screws;
  - C9: bench supplies.
- **Fuse prices (3):** F1–F3 use the 2026-11-25 P9 price; Fisheries Supply's Canada shipping is not checked.
- **Stock (2):** S8 (0 at DigiKey) and D6 (199 in stock).
- **Fit or spec unconfirmed (8):**
  - J4: tip room;
  - J12: maker may supply nuts;
  - J13: material;
  - J14: blocked by the stud length;
  - J16: nut height;
  - M1: lock type and Docan torque;
  - D10: screw penetration and head gap;
  - C6: kit contents.
