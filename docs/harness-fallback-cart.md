# Harness fallback cart: build the rev U harnesses ourselves (2026-12-04, rev 3: wire cut to length, colour marking)

Fallback in case neither NextPCB (rev T) nor PCBWay (rev U) quotes in time for the 22:00 MST 2026-12-04 order deadline. Source: pcb's `lanes/pcb/cables/quote/harness-quote-U.zip` (`bom.csv`, quantities **per set**; README: 8 cable assemblies, C15+C16+C17 joined). Every price and stock figure was read live from the DigiKey Product Information V4 API on 2026-12-04 (US site in USD, CA site in CAD) and checked against the DigiKey.ca list.

Rev 2 (main-battery: "USD 1,595 for one set (93 % wire) isn't a usable fallback"): the 15 Alpha Wire 100 ft spools (USD 1,454) are replaced by 5 wires cut by the foot (DigiKey "Digi-Spool"), USD 22.51, plus 14 AWG solid bought by the metre in-store.

## Totals (1 set + spares)

| Block | USD | CAD | Where |
|---|---|---|---|
| Parts: housings, terminals, rings, splices, heat shrink, switch, fan, inlet | 112.84 | 170.57 | DigiKey |
| Wire: 6 lines cut by the foot (30 ft in all) | 24.13 | 35.87 | DigiKey Digi-Spool |
| Colour heat shrink 3/32 in, 4 ft each of red, blue and white, to mark leads that lost their sheet colour | 9.83 | 15.79 | DigiKey |
| **DigiKey subtotal** (30 lines) | **146.80** | **225.08** (DigiKey.ca list total, live). The list page prices a few lines slightly above the API's CA prices. I read all 30 list lines and their quantities on the page, and they match the table | DigiKey |
| L-com ACPWRC-C13LR right-angle C13 ×1 | 28.09 | – | l-com.com direct (DigiKey: not in stock) |
| L-com shipping and duty to Canada | ⚠️ ≈ 15–40 (estimate, not quoted) | – | read it at L-com checkout |
| 14 AWG solid T90 nylon, 1 m each of black, white and green (C16 tails, 190 mm needed) | ⚠️ ≈ 3–6 | ⚠️ price not shown online | Home Depot CA, cut by the metre in-store only (Southwire 14/1 T90 SIMpull, SKUs 1000803614 black, 1000803615 white, 1000803162 green). Or any 14 AWG solid offcut |
| **Parts total** | **≈ USD 180 + L-com shipping ≈ USD 195–220** | | target < USD 250 ✓ |
| Tools (optional, Amazon.ca) | – | 114.95 (159.94 with the Klein) | see Tools |
| Shipping DigiKey.ca | 0 | 0 | banner: "FREE SHIPPING on Orders over \$100 CAD" (read 2026-12-04); the order is CAD 225 |

- **DigiKey list (Chris's account, public read-only link):** https://www.digikey.ca/en/mylists/list/2YVH0A2J71. It now holds 30 lines; the 15 spool lines were deleted. To order: open it, click "Add to Cart", then pay. Nothing is in the cart and nothing was ordered.
- **Lead time:** every DigiKey line is in stock. DigiKey normally ships the same day; its banner on 2026-12-04 said high order volume "may require an additional business day". Courier to BC is typically 1–3 business days ⚠️ (not quoted). L-com's page shows both "Available for backorder" and "37 In Stock" ⚠️. Ships from the US, so expect courier transit plus duties.
- **5 sets:** ≈ USD 365 at DigiKey (wire cut at 5-set lengths) + 5 × 28.09 = 140.45 at L-com ≈ **USD 492**.
- ⚠️ DigiKey.ca prices are in CAD. Whether duties or brokerage are included was not checked on the site.

## Wire: what changed and why it still meets each sheet

Colours were cut to one per gauge, except mains and PE, as main-battery asked. Mark each lead at both ends with a 10 mm band of the sheet colour, using the red, blue and white 3/32 in heat shrink in the cart. Orange and brown get a white band with the net name written on it.

| Gauge | BOM (Alpha) | Now | Rating vs BOM | Lost colours (mark them) |
|---|---|---|---|---|
| 22 AWG signal | 3051, UL1569/1007, 300 V, 105 °C, OD 1.57, 7 colours | CNC Tech 1569-22 **black**, UL1569, 300 V, 105 °C, OD 1.60 | same style and rating ✓ | red, blue, brown, orange, white (C04 C06 C07 C08) |
| 22 AWG green/yellow (C03) | 3051 GY005 | CNC Tech 1569-22 green/yellow, UL1569, 300 V, 105 °C, OD 1.60 | same style ✓ | – |
| 18 AWG power + mains L | 3075, UL1015, 600 V, 105 °C, OD 2.82 | CNC Tech 1015-18 **black**, UL1015, 600 V, 105 °C, OD 2.79 | same style ✓ | C02 LOAD+ orange → black with a red mark and a white "LOAD+" label |
| 18 AWG C02 B+ | 3075 RD005 | CNC Tech 1015-18 **red**, 2 ft, UL1015, 600 V, 105 °C, OD 2.79 | same ✓ | kept: a C02 tail swapped in the 6-way Mini-Fit is a dead short across the 12.8 V pack |
| 18 AWG mains N | 3075 WH005 | CNC Tech 1015-18 white, UL1015, 600 V, 105 °C, OD 2.79 | same ✓ | – |
| 18 AWG mains PE | 3075 GY005 | CNC Tech 3239-18 green/yellow, UL3239 silicone, 3 kV DC, 150 °C, OD 2.48 | rating higher ✓ (3 kV is a DC rating; still far above 120 V AC). Silicone tears more easily: sleeve or grommet it wherever it passes sheet-metal edges ⚠️ | – |
| 14 AWG solid (C16 IDC tails) | 541401, THHN/THWN, 600 V, 90 °C | Southwire T90 nylon (TWN75/T90), 600 V ⚠️ rating as marked on the wire, not read online | building-wire class, as in the BOM | – |

**Insulation OD vs terminals:**
- JST XH SXH-001T-P0.6: 0.9–1.9 mm, from JST eXH.pdf (downloaded 2026-12-04). The 22 AWG wire is 1.60 mm ✓.
- JST VH SVH-21T-P1.1: 1.7–3.0 mm for the standard VHR housing, from JST eVH.pdf. The 1.7–2.2 limit applies only to the retainer-mountable housing, not VHR-6N. The 18 AWG wires are 2.79 and 2.48 mm ✓.
- Molex Mini-Fit Jr 39-00-0039, 18–24 AWG: ⚠️ the Molex drawing 039000039_sd.pdf didn't download, so the range is unread. The new ODs (1.60 and 2.79 mm) are within 0.03 mm of the BOM's Alpha ODs (1.57 and 2.82 mm) that pcb chose for the same terminal.
- Panduit PN18 rings: max insulation 3.7 mm (BOM) ✓.
- Conductor size: CNC 1015-18 is 34/0.0071 = 1,714 CM (0.87 mm²), slightly above JST's 0.83 mm² for #18 on SVH-21T-P1.1 (Alpha 3075 was 1,600 CM). It is sold as 18 AWG; the 20 N pull test on every 18 AWG VH and Mini-Fit crimp covers it ⚠️.
- 3/32 in heat shrink (2.36 mm expanded, 2:1) slides over the 1.60 mm 22 AWG wire ✓.
- TE 35605 PE splice: 4 × 2.48 mm leads bundle to about 6.0 mm, inside the 4.32–7.62 sleeve range ✓ (BOM: 6.8 mm).

## DigiKey lines (live 2026-12-04)

Spares rule: at least +2 per small part, about 10 % or more on terminals, the vendor's minimum put-up where one applies, and wire at least 30 % over the per-set length (minimum 2 ft).

| # | Item (cables) | MPN | DigiKey PN | Per set | Buy qty | Unit USD | Ext USD | Unit CAD | Ext CAD | Stock | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Mini-Fit Jr 2-way housing (C04 C06 C07) | 39-01-2020 | [WM3700-ND](https://www.digikey.com/en/products/detail/molex/0039012020/61315) | 3 | 5 | 0.27 | 1.35 | 0.4 | 2.00 | in stock |  |
| 2 | Mini-Fit Jr 4-way housing (C08) | 39-01-2040 | [WM3701-ND](https://www.digikey.com/en/products/detail/molex/0039012040/61376) | 2 | 4 | 0.31 | 1.24 | 0.46 | 1.84 | in stock |  |
| 3 | Mini-Fit Jr 6-way housing (C02) | 39-01-2060 | [WM3702-ND](https://www.digikey.com/en/products/detail/molex/0039012060/61379) | 1 | 3 | 0.37 | 1.11 | 0.55 | 1.65 | in stock |  |
| 4 | Mini-Fit Jr socket 18-24 AWG tin, LOOSE (bom: 39-00-0038 reel) | 39-00-0039 | [WM2501-ND](https://www.digikey.com/en/products/detail/molex/0039000039/61448) | 17 | 25 | 0.1312 | 3.28 | 0.1948 | 4.87 | in stock | same 5556 terminal as 39-00-0038, loose-piece packaging; 39-00-0038 is reel/cut-tape only and not in stock |
| 5 | JST VH 6-way housing (C16) | VHR-6N | [455-1187-ND](https://www.digikey.com/en/products/detail/jst-sales-america-inc/VHR-6N/608628) | 1 | 3 | 0.17 | 0.51 | 0.27 | 0.81 | in stock |  |
| 6 | JST VH socket 18-22 AWG (C16), strip of 100 (MOQ) | SVH-21T-P1.1 | [455-1133-100-ND](https://www.digikey.com/en/products/detail/jst-sales-america-inc/SVH-21T-P1-1/26213076) | 3 | 100 | 0.0811 | 8.11 | 0.1204 | 12.04 | in stock | smallest put-up is a 100-strip |
| 7 | JST XH 2-way housing (C06) | XHP-2 | [455-2266-ND](https://www.digikey.com/en/products/detail/jst-sales-america-inc/XHP-2/555485) | 1 | 3 | 0.1 | 0.30 | 0.16 | 0.48 | in stock |  |
| 8 | JST XH 3-way housing (C09) | XHP-3 | [455-2219-ND](https://www.digikey.com/en/products/detail/jst-sales-america-inc/XHP-3/1651017) | 1 | 3 | 0.1 | 0.30 | 0.16 | 0.48 | in stock |  |
| 9 | JST XH socket 22-28 AWG (C06 C09), strip of 500 (MOQ) | SXH-001T-P0.6 | [455-1135-500-ND](https://www.digikey.com/en/products/detail/jst-sales-america-inc/SXH-001T-P0-6/26213075) | 4 | 500 | 0.04206 | 21.03 | 0.06246 | 31.23 | in stock | smallest put-up is a 500-strip |
| 10 | Molex step-down splice 14-16 to 18-22 (C16) | 19164-0043 | [WM2964-ND](https://www.digikey.com/en/products/detail/molex/0191640043/2405408) | 2 | 4 | 2.09 | 8.36 | 3.1 | 12.40 | in stock |  |
| 11 | Panduit G joint 14 + 2x18 (C16) | JN418-212-DN | [298-JN418-212-DN-ND](https://www.digikey.com/en/products/detail/panduit-corp/JN418-212-DN/22672507) | 1 | 3 | 0.67 | 2.01 | 0.99 | 2.97 | in stock |  |
| 12 | **Superseded 24 Dec 2026: PN18-8R-C, insulated (orders-2026-12-24/digikey.md).** Panduit ring #8 (M4) uninsulated (C17) | P18-8R-C | [298-15163-ND](https://www.digikey.com/en/products/detail/panduit-corp/P18-8R-C/450198) | 1 | 3 | 0.68 | 2.04 | 1.01 | 3.03 | in stock |  |
| 13 | Panduit ring 5/16 (M8) 22-18 AWG (C02) | PN18-56R-C | [298-15492-ND](https://www.digikey.com/en/products/detail/panduit-corp/PN18-56R-C/451745) | 3 | 5 | 1.72 | 8.60 | 2.55 | 12.75 | in stock |  |
| 14 | Panduit ring #6 on M3 22-18 AWG (C03 C17) | PN18-6R-C | [298-15501-ND](https://www.digikey.com/en/products/detail/panduit-corp/PN18-6R-C/317909) | 8 | 10 | 1.412 | 14.12 | 2.097 | 20.97 | in stock |  |
| 15 | TE PIDG ring #8, PE splice 4x18 AWG (C17) | 35605 | [A27279-ND](https://www.digikey.com/en/products/detail/te-connectivity-amp-connectors/35605/293063) | 1 | 3 | 1.65 | 4.95 | 2.45 | 7.35 | in stock |  |
| 16 | Heat shrink 3:1 adhesive 1/4, 4 ft (C15 C17 boots, 36 mm/set) | Q5-3X-1/4-01-QB48IN-25 | [Q53X014B-ND](https://www.digikey.com/en/products/detail/qualtek/Q5-3X-1-4-01-QB48IN-25/754972) | 1 | 1 | 3.81 | 3.81 | 6.03 | 6.03 | in stock | 4 ft covers 5 sets |
| 17 | Heat shrink 3:1 adhesive 3/16, 4 ft (C07 boots, 24 mm/set) | Q5-3X-3/16-01-QB48IN-25 | [Q53X316B-ND](https://www.digikey.com/en/products/detail/qualtek/Q5-3X-3-16-01-QB48IN-25/754970) | 1 | 1 | 3.07 | 3.07 | 4.86 | 4.86 | in stock |  |
| 18 | Heat shrink 3:1 adhesive 3/8, 4 ft (C15 jacket, 40 mm/set) | Q5-3X-3/8-01-QB48IN-25 | [Q53X038B-ND](https://www.digikey.com/en/products/detail/qualtek/Q5-3X-3-8-01-QB48IN-25/754974) | 1 | 1 | 4.19 | 4.19 | 6.63 | 6.63 | in stock |  |
| 19 | Push button, silver (C07) | PV1F240SS | [PV1F240SS-ND](https://www.digikey.com/en/products/detail/e-switch/PV1F240SS/3777992) | 1 | 1 | 10.19 | 10.19 | 16.13 | 16.13 | in stock |  |
| 20 | Fan 80x80x15.4 12 V (C09) | CFM-8015CF-130-301 | [2223-CFM-8015CF-130-301-ND](https://www.digikey.com/en/products/detail/same-sky-formerly-cui-devices/CFM-8015CF-130-301/15765218) | 1 | 1 | 8.81 | 8.81 | 13.95 | 13.95 | in stock |  |
| 21 | IEC C14 inlet 6100-3 (C17); +1 spare for the PE solder joint | 3-144-633 | [486-3-144-633-ND](https://www.digikey.com/en/products/detail/schurter-inc/3-144-633/21665437) | 1 | 2 | 2.73 | 5.46 | 4.05 | 8.10 | in stock |  |
| 22 | 22 AWG black, all 22 AWG signal leads (C04 C06 C07 C08; replaces black/blue/brown/orange/red/white) | 1569-22-1-0500-001-1-TS (CNC Tech) | [1175-1569-22-1-0500-001-1-TS-DS-ND](https://www.digikey.com/en/products/detail/cnc-tech/1569-22-1-0500-001-1-TS/7065706) | 1840 mm | 10 ft | 0.556 | 5.56 | 0.826 | 8.26 | in stock | UL1569 300 V 105 °C, 17/0.0063 tinned, PVC, OD 1.60 mm; cut by the foot |
| 23 | 22 AWG green/yellow (C03 chassis reference) | 1569-22-1-0500-011-1-TS (CNC Tech) | [CN537GY-DS-ND](https://www.digikey.com/en/products/detail/cnc-tech/1569-22-1-0500-011-1-TS/7065715) | 140 mm | 2 ft | 0.65 | 1.30 | 0.97 | 1.94 | in stock | UL1569 300 V 105 °C, OD 1.60 mm; cut by the foot |
| 24 | 18 AWG black, C02 power taps + C15/C16 mains (replaces black/orange/red) | 1015-18-1-2000-001-1-TS (CNC Tech) | [1175-1015-18-1-2000-001-1-TS-DS-ND](https://www.digikey.com/en/products/detail/cnc-tech/1015-18-1-2000-001-1-TS/17799167) | 1212 mm | 6 ft | 0.726 | 4.36 | 1.078 | 6.47 | in stock | UL1015 600 V 105 °C, 34/0.0071 tinned, PVC, OD 2.79 mm; cut by the foot |
| 25 | 18 AWG white, mains neutral (C15 C16) | 1015-18-1-2000-002-1-TS (CNC Tech) | [1175-1015-18-1-2000-002-1-TS-DS-ND](https://www.digikey.com/en/products/detail/cnc-tech/1015-18-1-2000-002-1-TS/17799176) | 590 mm | 3 ft | 0.81 | 2.43 | 1.2 | 3.60 | in stock | UL1015 600 V 105 °C, OD 2.79 mm; cut by the foot |
| 26 | 18 AWG green/yellow, mains PE (C16 C17) | 3239-18-1-0500-011-1-TS (CNC Tech) | [CN105GY-DS-ND](https://www.digikey.com/en/products/detail/cnc-tech/3239-18-1-0500-011-1-TS/3766995) | 1510 mm | 7 ft | 1.266 | 8.86 | 1.88 | 13.16 | in stock | UL3239 3000 V 150 °C silicone, 34/0.0071 tinned, OD 2.48 mm; cut by the foot. No 600 V PVC green/yellow is sold by the foot on digikey.ca; this is the cheapest rated ≥ 600 V |
| 27 | 18 AWG red, C02 B+ (keeps polarity) | 1015-18-1-2000-004-1-TS (CNC Tech) | [1175-1015-18-1-2000-004-1-TS-DS-ND](https://www.digikey.ca/en/products/detail/cnc-tech/1015-18-1-2000-004-1-TS/) | 162 mm | 2 ft | 0.81 | 1.62 | 1.2 | 2.40 | in stock | UL1015 600 V 105 °C, OD 2.79 mm; cut by the foot |
| 28 | Heat shrink 3/32 in 2:1, red, 4 ft (colour marks) | F2213/32 RD103 (Alpha FIT 221) | [F2213/32RD103-ND](https://www.digikey.com/en/products/detail/alpha-wire/F2213-32-RD103/3718403) | – | 1 | 3.73 | 3.73 | 5.91 | 5.91 | in stock | |
| 29 | Heat shrink 3/32 in 2:1, blue, 4 ft (colour marks) | F2213/32 BL103 (Alpha FIT 221) | [F2213/32BL103-ND](https://www.digikey.com/en/products/detail/alpha-wire/F2213-32-BL103/3718390) | – | 1 | 3.73 | 3.73 | 5.91 | 5.91 | in stock | |
| 30 | Heat shrink 3/32 in 2:1, white, 4 ft (colour marks + written labels) | RNF-100-3/32-WH-STK (TE Raychem) | [484-RNF-100-3/32-WH-STK-ND](https://www.digikey.com/en/products/detail/te-connectivity-raychem-cable-protection/RNF-100-3-32-WH-STK/14319602) | – | 1 | 2.37 | 2.37 | 3.75 | 3.75 | in stock | |

### Substitutions vs bom.csv (#1 packaging; #2 wire)

1. **Molex 39-00-0038 → 39-00-0039.** It's the same Mini-Fit Jr 5556 socket (18–24 AWG, tin) in loose-piece packaging. DigiKey offers 39-00-0038 only on reel or cut tape (not in stock), or from a marketplace seller at USD 10 each (MOQ 50). 39-00-0039 is WM2501-ND, in stock, USD 0.1312 at 25+.
2. **Wire:** see "Wire: what changed" above. Every wire line is a substitution of the same UL style (or higher-rated for PE), with fewer colours.

### Not stocked at DigiKey
| Item | MPN | Source | Qty | Unit USD | Link |
|---|---|---|---|---|---|
| Right-angle locking C13, field-wireable, 14–18 AWG, 15 A 250 V (C15) | ACPWRC-C13LR | L-com direct (DigiKey 5073-ACPWRC-C13LR-ND: not in stock, USD 35.82) | 1 (5 sets: 5) | 28.09 (1–24) | https://www.l-com.com/locking-iec-c13-field-term-connector-right-angle-acpwrc-c13lr |

## Tools (optional, Amazon.ca, CAD, read 2026-12-04)
| Tool | For | ASIN | CAD |
|---|---|---|---|
| iCrimp IWS-3220M ratchet, 32–20 AWG open barrel | JST XH SXH-001T-P0.6 (22 AWG, fan 26 AWG) | B078WPT5M1 | 39.99 |
| iCrimp IWS-1424A, 24–14 AWG open barrel | Mini-Fit Jr 39-00-0039 on 18 and 22 AWG (the 5556 barrel is too big for the 3220M dies ⚠️); JST VH SVH-21T-P1.1 on 18 AWG (C16) | B01M1YK5FM | 26.99 |
| iCrimp ratchet set, 5 interchangeable jaws, insulated + non-insulated, AWG 20–2 | Panduit PN18 rings (red), P18-8R-C uninsulated ring, TE PIDG 35605 (yellow). ⚠️ Not proven for Molex 19164-0043: it is a Perma-Seal heat-shrink splice that ordinary insulated jaws can split; crimp gently, then shrink it with the heat gun. ⚠️ Not proven for Panduit JN418-212-DN, a Pan-Term closed-end splice; whether the set has a closed-end cavity wasn't checked | B0195VXA10 | 47.97 |
| Klein 3005CR ratcheting insulated crimper 10–22 AWG (alternative to the jaw set for insulated only) | insulated rings and splices | B07WMB61J5 | 44.99 |
| **Tools subtotal** (first three) | | | **114.95** (or 159.94 with the Klein) |

- ⚠️ Hobby tools, not the makers' tools. Genuine Molex 63819-0900 costs USD 382 and JST WC-110 USD 537 at DigiKey. Do a pull test on each terminal type before building: 20 N for 18–22 AWG and 13 N for 26 AWG (README pull test).
- ⚠️ Whether the IWS-1424A die profile suits VH terminals wasn't checked against JST's crimp spec.
- Also needed, assumed on hand: soldering iron and solder (C07 switch lugs, C14 inlet PE lug, C04 tinned ends), a heat gun, a wire stripper and a multimeter for continuity. **The mains hipot (1500 V AC, 1 s) in the README can't be done without a hipot tester.** ⚠️ That test is lost in the build-it-ourselves path unless one is borrowed.

## Open items
- ⚠️ Shipping time to BC and duties were not quoted at checkout (nothing was added to the cart).
- Labels: the README asks for heat-shrink labels with the text on each sheet. Write the cable ID on the white 3/32 in heat shrink (line 30) with a fine marker.
- TE 35605 is listed as a 10–12 AWG ring. That is correct: the BOM uses it as the PE splice for 4 × 18 AWG (6,496 CM, inside TE's 5,180–13,100 CMA range).
- PN18-56R-C was nearly sold out on 2026-12-04. 5 sets need 15, so buy soon.
