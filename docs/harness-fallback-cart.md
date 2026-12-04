# Harness fallback cart: build the rev U harnesses ourselves (2026-12-04)

Fallback in case neither NextPCB (rev T) nor PCBWay (rev U) quotes in time for the 22:00 MST 2026-12-04 order deadline. Source: pcb's `lanes/pcb/cables/quote/harness-quote-U.zip` (`bom.csv`, quantities **per set**; README: 8 cable assemblies, C15+C16+C17 joined). Every price and stock figure was read live from the DigiKey Product Information V4 API on 2026-12-04 (US site in USD, CA site in CAD) and cross-checked against the DigiKey.ca list total.

## Totals (1 set + spares)

| Block | USD | CAD | Where |
|---|---|---|---|
| Parts: housings, terminals, rings, splices, heat shrink, switch, fan, inlet | 112.84 | ≈ 170 | DigiKey |
| Wire: 14 spools of Alpha Wire 100 ft + 1 CNC Tech 25 ft | 1,454.08 | ≈ 2,160 | DigiKey |
| **DigiKey subtotal** (36 lines) | **1,566.92** | **2,361.62** (DigiKey.ca list total, live). The Ext CAD column sums to 2,329.97: the list page prices each line a little above the API's CA price (e.g. SXH strip 31.65 vs 31.23). I read all 36 list lines and their quantities on the page, and they match the table | DigiKey |
| L-com ACPWRC-C13LR right-angle C13 ×1 | 28.09 | – | l-com.com direct (DigiKey: 0 stock) |
| **Parts total** | **≈ 1,595** | | |
| Tools (optional, Amazon.ca) | – | 114.95 (159.94 with the Klein) | see Tools |
| Shipping DigiKey.ca | 0 | 0 | banner: "FREE SHIPPING on Orders over $100 CAD" (read 2026-12-04) |

- **DigiKey list (Chris's account, public read-only link):** https://www.digikey.ca/en/mylists/list/2YVH0A2J71. It holds all 36 DigiKey lines with the quantities below. To order: open it, click "Add to Cart", then pay. Nothing is in the cart and nothing was ordered.
- **Lead time:** every DigiKey line is in stock. DigiKey normally ships the same day; its banner on 2026-12-04 said high order volume "may require an additional business day". Courier to BC is typically 1–3 business days ⚠️ (not quoted). L-com's page shows both "Available for backorder" and "37 In Stock" ⚠️. Ships from the US, so expect courier transit plus duties.
- **5 sets** (the quote quantity): ≈ USD 1,735 at DigiKey + 5 × 28.09 = 140.45 at L-com ≈ **USD 1,875**. Each spool already covers 5 sets, so 5 sets cost only ≈ USD 170 more than 1 set.
- ⚠️ DigiKey.ca prices are in CAD. Whether duties or brokerage are included was not checked on the site.

## Wire is 93 % of the cost

The BOM names Alpha Wire 3051 / 3075 / 541401. DigiKey sells these only as 100 ft spools, at USD 70–141 each. One set needs between 60 mm and 1.5 m of each colour, so 15 spools come to USD 1,454.

**Not in the cart (economy option, ⚠️ needs pcb's OK):** Remington Industries 25 ft spools. DigiKey lists them with the same UL style, strand and rating: 22UL1007STRxxx25 is 22 AWG 7/30, 300 V, 105 °C, UL1007, like 3051; 18UL1015STRxxx25 is 18 AWG 16/30, 600 V, 105 °C, UL1015, like 3075. 14SLDxxxTHHN50 is 14 AWG solid 600 V nylon, 50 ft.

| Economy wire | USD |
|---|---|
| 22 AWG UL1007 25 ft: BLA BLU BRO RED WHI ORA (6 × 15.97) | 95.82 |
| 22 AWG green/yellow CNC Tech 3132 25 ft | 7.55 |
| 18 AWG UL1015 25 ft: BLA ORG RED WHI (4 × 20.44) ⚠️ the ORG part number didn't resolve in the API | 81.76 |
| 18 AWG green/yellow mains PE: keep Alpha 3075 GY005 (no 600 V UL1015 green/yellow 25 ft found) | 141.04 |
| 14 AWG solid THHN 50 ft: BLA GRE WHI (3 × 36.64) | 109.92 |
| **Total** | **≈ 436, saves ≈ USD 1,020** |

- ⚠️ **The Remington parts are DigiKey US Marketplace items (2328- prefix). The API returned no CAD price for them, so digikey.ca probably can't ship them to Canada.** Not verified at checkout.
- ⚠️ OD was not checked against the terminals: XH SXH-001T-P0.6 takes insulation up to about 1.6 mm (3051 is 1.57 mm), and Mini-Fit takes 1.3–3.1 mm.
- ⚠️ The THHN 50 ft listing shows no UL rating in its parameters; Alpha 541401 is listed UL THHN/THWN.

## DigiKey lines (live 2026-12-04)

Spares rule: at least +2 per small part, about 10 % or more on terminals, and the vendor's minimum put-up where one applies.

| # | Item (cables) | MPN | DigiKey PN | Per set | Buy qty | Unit USD | Ext USD | Unit CAD | Ext CAD | Stock | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Mini-Fit Jr 2-way housing (C04 C06 C07) | 39-01-2020 | [WM3700-ND](https://www.digikey.com/en/products/detail/molex/0039012020/61315) | 3 | 5 | 0.27 | 1.35 | 0.4 | 2.00 | 259067 |  |
| 2 | Mini-Fit Jr 4-way housing (C08) | 39-01-2040 | [WM3701-ND](https://www.digikey.com/en/products/detail/molex/0039012040/61376) | 2 | 4 | 0.31 | 1.24 | 0.46 | 1.84 | 200568 |  |
| 3 | Mini-Fit Jr 6-way housing (C02) | 39-01-2060 | [WM3702-ND](https://www.digikey.com/en/products/detail/molex/0039012060/61379) | 1 | 3 | 0.37 | 1.11 | 0.55 | 1.65 | 61818 |  |
| 4 | Mini-Fit Jr socket 18-24 AWG tin, LOOSE (bom: 39-00-0038 reel) | 39-00-0039 | [WM2501-ND](https://www.digikey.com/en/products/detail/molex/0039000039/61448) | 17 | 25 | 0.1312 | 3.28 | 0.1948 | 4.87 | 600837 | same 5556 terminal as 39-00-0038, loose-piece packaging; 39-00-0038 is reel/cut-tape only and 0 stock |
| 5 | JST VH 6-way housing (C16) | VHR-6N | [455-1187-ND](https://www.digikey.com/en/products/detail/jst-sales-america-inc/VHR-6N/608628) | 1 | 3 | 0.17 | 0.51 | 0.27 | 0.81 | 40258 |  |
| 6 | JST VH socket 18-22 AWG (C16), strip of 100 (MOQ) | SVH-21T-P1.1 | [455-1133-100-ND](https://www.digikey.com/en/products/detail/jst-sales-america-inc/SVH-21T-P1-1/26213076) | 3 | 100 | 0.0811 | 8.11 | 0.1204 | 12.04 | 12600 | smallest put-up is a 100-strip |
| 7 | JST XH 2-way housing (C06) | XHP-2 | [455-2266-ND](https://www.digikey.com/en/products/detail/jst-sales-america-inc/XHP-2/555485) | 1 | 3 | 0.1 | 0.30 | 0.16 | 0.48 | 174824 |  |
| 8 | JST XH 3-way housing (C09) | XHP-3 | [455-2219-ND](https://www.digikey.com/en/products/detail/jst-sales-america-inc/XHP-3/1651017) | 1 | 3 | 0.1 | 0.30 | 0.16 | 0.48 | 121111 |  |
| 9 | JST XH socket 22-28 AWG (C06 C09), strip of 500 (MOQ) | SXH-001T-P0.6 | [455-1135-500-ND](https://www.digikey.com/en/products/detail/jst-sales-america-inc/SXH-001T-P0-6/26213075) | 4 | 500 | 0.04206 | 21.03 | 0.06246 | 31.23 | 8000 | smallest put-up is a 500-strip |
| 10 | Molex step-down splice 14-16 to 18-22 (C16) | 19164-0043 | [WM2964-ND](https://www.digikey.com/en/products/detail/molex/0191640043/2405408) | 2 | 4 | 2.09 | 8.36 | 3.1 | 12.40 | 9594 |  |
| 11 | Panduit G joint 14 + 2x18 (C16) | JN418-212-DN | [298-JN418-212-DN-ND](https://www.digikey.com/en/products/detail/panduit-corp/JN418-212-DN/22672507) | 1 | 3 | 0.67 | 2.01 | 0.99 | 2.97 | 1500 |  |
| 12 | Panduit ring #8 (M4) uninsulated (C17) | P18-8R-C | [298-15163-ND](https://www.digikey.com/en/products/detail/panduit-corp/P18-8R-C/450198) | 1 | 3 | 0.68 | 2.04 | 1.01 | 3.03 | 4034 |  |
| 13 | Panduit ring 5/16 (M8) 22-18 AWG (C02) | PN18-56R-C | [298-15492-ND](https://www.digikey.com/en/products/detail/panduit-corp/PN18-56R-C/451745) | 3 | 5 | 1.72 | 8.60 | 2.55 | 12.75 | 26 | only 26 in stock |
| 14 | Panduit ring #6 on M3 22-18 AWG (C03 C17) | PN18-6R-C | [298-15501-ND](https://www.digikey.com/en/products/detail/panduit-corp/PN18-6R-C/317909) | 8 | 10 | 1.412 | 14.12 | 2.097 | 20.97 | 1316 |  |
| 15 | TE PIDG ring #8, PE splice 4x18 AWG (C17) | 35605 | [A27279-ND](https://www.digikey.com/en/products/detail/te-connectivity-amp-connectors/35605/293063) | 1 | 3 | 1.65 | 4.95 | 2.45 | 7.35 | 3429 |  |
| 16 | Heat shrink 3:1 adhesive 1/4, 4 ft (C15 C17 boots, 36 mm/set) | Q5-3X-1/4-01-QB48IN-25 | [Q53X014B-ND](https://www.digikey.com/en/products/detail/qualtek/Q5-3X-1-4-01-QB48IN-25/754972) | 1 | 1 | 3.81 | 3.81 | 6.03 | 6.03 | 3219 | 4 ft covers 5 sets |
| 17 | Heat shrink 3:1 adhesive 3/16, 4 ft (C07 boots, 24 mm/set) | Q5-3X-3/16-01-QB48IN-25 | [Q53X316B-ND](https://www.digikey.com/en/products/detail/qualtek/Q5-3X-3-16-01-QB48IN-25/754970) | 1 | 1 | 3.07 | 3.07 | 4.86 | 4.86 | 7924 |  |
| 18 | Heat shrink 3:1 adhesive 3/8, 4 ft (C15 jacket, 40 mm/set) | Q5-3X-3/8-01-QB48IN-25 | [Q53X038B-ND](https://www.digikey.com/en/products/detail/qualtek/Q5-3X-3-8-01-QB48IN-25/754974) | 1 | 1 | 4.19 | 4.19 | 6.63 | 6.63 | 7576 |  |
| 19 | Push button, silver (C07) | PV1F240SS | [PV1F240SS-ND](https://www.digikey.com/en/products/detail/e-switch/PV1F240SS/3777992) | 1 | 1 | 10.19 | 10.19 | 16.13 | 16.13 | 964 |  |
| 20 | Fan 80x80x15.4 12 V (C09) | CFM-8015CF-130-301 | [2223-CFM-8015CF-130-301-ND](https://www.digikey.com/en/products/detail/same-sky-formerly-cui-devices/CFM-8015CF-130-301/15765218) | 1 | 1 | 8.81 | 8.81 | 13.95 | 13.95 | 278 |  |
| 21 | IEC C14 inlet 6100-3 (C17); +1 spare for the PE solder joint | 3-144-633 | [486-3-144-633-ND](https://www.digikey.com/en/products/detail/schurter-inc/3-144-633/21665437) | 1 | 2 | 2.73 | 5.46 | 4.05 | 8.10 | 70 | 70 in stock |
| 22 | 22 AWG black (C04 C07 C08) (100 ft spool) | 3051 BK005 | [A2016B-100-ND](https://www.digikey.com/en/products/detail/alpha-wire/3051-BK005/204370) | 750 mm | 1 | 84.15 | 84.15 | 125 | 124.97 | 735 | one 100 ft spool covers 5 sets |
| 23 | 22 AWG blue (C07) (100 ft spool) | 3051 BL005 | [A2016L-100-ND](https://www.digikey.com/en/products/detail/alpha-wire/3051-BL005/204376) | 300 mm | 1 | 89.2 | 89.20 | 132.5 | 132.47 | 220 | one 100 ft spool covers 5 sets |
| 24 | 22 AWG brown (C06) (100 ft spool) | 3051 BR005 | [A2016N-100-ND](https://www.digikey.com/en/products/detail/alpha-wire/3051-BR005/204377) | 170 mm | 1 | 84.15 | 84.15 | 125 | 124.97 | 107 | one 100 ft spool covers 5 sets |
| 25 | 22 AWG green/yellow (C03) — SUBSTITUTE (3051 GY005 has 0 stock) | 3132-22-1-0500-011-1-TS (CNC Tech, 25 ft) | [CN100GY-25-ND](https://www.digikey.com/en/products/detail/cnc-tech/3132-22-1-0500-011-1-TS/3766885) | 140 mm | 1 | 7.55 | 7.55 | 11.21 | 11.21 | 7 | UL3132 silicone, 300 V, 150 °C, OD 1.60 mm, 7 in stock ⚠️ substitute, low-voltage chassis-reference lead only |
| 26 | 22 AWG orange (C08) (100 ft spool) | 3051 OR005 | [A2016A-100-ND](https://www.digikey.com/en/products/detail/alpha-wire/3051-OR005/204374) | 160 mm | 1 | 84.15 | 84.15 | 125 | 124.97 | 19 | one 100 ft spool covers 5 sets |
| 27 | 22 AWG red (C04 C08) (100 ft spool) | 3051 RD005 | [A2016R-100-ND](https://www.digikey.com/en/products/detail/alpha-wire/3051-RD005/204372) | 290 mm | 1 | 89.2 | 89.20 | 132.5 | 132.47 | 1590 | one 100 ft spool covers 5 sets |
| 28 | 22 AWG white (C06) (100 ft spool) | 3051 WH005 | [A2016W-100-ND](https://www.digikey.com/en/products/detail/alpha-wire/3051-WH005/204371) | 170 mm | 1 | 89.2 | 89.20 | 132.5 | 132.47 | 1239 | one 100 ft spool covers 5 sets |
| 29 | 18 AWG black (C02 C15 C16) (100 ft spool) | 3075 BK005 | [A2103B-100-ND](https://www.digikey.com/en/products/detail/alpha-wire/3075-BK005/204492) | 930 mm | 1 | 141.04 | 141.04 | 209.4 | 209.45 | 186 | one 100 ft spool covers 5 sets |
| 30 | 18 AWG green/yellow, mains PE (C16 C17) (100 ft spool) | 3075 GY005 | [A2103E-100-ND](https://www.digikey.com/en/products/detail/alpha-wire/3075-GY005/266612) | 1510 mm | 1 | 141.04 | 141.04 | 209.4 | 209.45 | 348 | one 100 ft spool covers 5 sets |
| 31 | 18 AWG orange (C02) (100 ft spool) | 3075 OR005 | [A2103A-100-ND](https://www.digikey.com/en/products/detail/alpha-wire/3075-OR005/204496) | 120 mm | 1 | 141.04 | 141.04 | 209.4 | 209.45 | 22 | one 100 ft spool covers 5 sets |
| 32 | 18 AWG red (C02) (100 ft spool) | 3075 RD005 | [A2103R-100-ND](https://www.digikey.com/en/products/detail/alpha-wire/3075-RD005/204494) | 162 mm | 1 | 141.04 | 141.04 | 209.4 | 209.45 | 180 | one 100 ft spool covers 5 sets |
| 33 | 18 AWG white (C15 C16) (100 ft spool) | 3075 WH005 | [A2103W-100-ND](https://www.digikey.com/en/products/detail/alpha-wire/3075-WH005/204493) | 590 mm | 1 | 141.04 | 141.04 | 209.4 | 209.45 | 157 | one 100 ft spool covers 5 sets |
| 34 | 14 AWG solid black (C16) (100 ft spool) | 541401 BK005 | [A541401B-100-ND](https://www.digikey.com/en/products/detail/alpha-wire/541401-BK005/3712701) | 60 mm | 1 | 75.18 | 75.18 | 111.7 | 111.65 | 69 | one 100 ft spool covers 5 sets |
| 35 | 14 AWG solid green (C16) (100 ft spool) | 541401 GR005 | [A541401G-100-ND](https://www.digikey.com/en/products/detail/alpha-wire/541401-GR005/3712710) | 70 mm | 1 | 70.92 | 70.92 | 105.3 | 105.32 | 27 | one 100 ft spool covers 5 sets |
| 36 | 14 AWG solid white (C16) (100 ft spool) | 541401 WH005 | [A541401W-100-ND](https://www.digikey.com/en/products/detail/alpha-wire/541401-WH005/3712725) | 60 mm | 1 | 75.18 | 75.18 | 111.7 | 111.65 | 31 | one 100 ft spool covers 5 sets |

### Substitutions vs bom.csv (#1 is a packaging change; #2 is a small spec change)
1. **Molex 39-00-0038 → 39-00-0039.** It's the same Mini-Fit Jr 5556 socket (18–24 AWG, tin) in loose-piece packaging. DigiKey offers 39-00-0038 only on reel or cut tape (0 stock), or from a marketplace seller at USD 10 each (MOQ 50). 39-00-0039 is WM2501-ND, 600 k in stock, USD 0.1312 at 25+.
2. **Alpha 3051 GY005 → CNC Tech 3132-22-1-0500-011-1-TS (green/yellow 22 AWG, 25 ft).** 3051 GY005 shows 0 stock at DigiKey (A2016E-100-ND). The CNC Tech wire is UL3132 silicone, 300 V, 150 °C, OD 1.60 mm, and is used only on C03 (the 140 mm low-voltage chassis-reference lead with M3 rings). ⚠️ DigiKey marks it "Discontinued at Digi-Key, Non-Stock, 7 in stock". It is UL3132 silicone with a 17-strand conductor, not the BOM's UL1569 7/30 PVC. DigiKey also lists a marketplace variant of the BOM part, 3937-3051GY005-ND (26 in stock, no price shown), which is the way back to the exact part.

### Not stocked at DigiKey
| Item | MPN | Source | Qty | Unit USD | Link |
|---|---|---|---|---|---|
| Right-angle locking C13, field-wireable, 14–18 AWG, 15 A 250 V (C15) | ACPWRC-C13LR | L-com direct (DigiKey 5073-ACPWRC-C13LR-ND: 0 stock, USD 35.82) | 1 (5 sets: 5) | 28.09 (1–24) | https://www.l-com.com/locking-iec-c13-field-term-connector-right-angle-acpwrc-c13lr |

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
- ⚠️ The economy wire swap needs pcb's sign-off (OD vs XH insulation range) and a check that digikey.ca will ship Marketplace items.
- Labels: the README asks for heat-shrink labels with the text on each sheet. They aren't in the cart; for our own build, write the cable ID on the boots or print sleeve labels (optional).
- TE 35605 is listed as a 10–12 AWG ring. That is correct: the BOM uses it as the PE splice for 4 × 18 AWG (6,496 CM, inside TE's 5,180–13,100 CMA range).
- PN18-56R-C has only 26 in stock. 5 sets need 15, so buy soon.
