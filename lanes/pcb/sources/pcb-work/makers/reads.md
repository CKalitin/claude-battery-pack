# Maker-document reads (fetched 2026-12-10)

✓ = read in the maker's own document or page. ⚠️ = not stated, partial, or inferred. PDFs are in `dl/<part>/`. Quotes from table cells are written as "cell | cell".

## URL key
- U1 https://www.molex.com/pdm_docs/sd/039000038_sd.pdf
- U2 https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/productspecificationpdf/555/5556/PS-5556-001-001.pdf
- U3 https://static.chipdip.ru/lib/832/DOC011832814.pdf (Molex ATS, but a distributor-hosted copy)
- U4 https://www.jst-mfg.com/product/pdf/eng/eXH.pdf
- U5 https://www.jst-mfg.com/product/pdf/eng/eVH.pdf
- U6 https://www.panduit.com/PanProductResource/en/PN18-6R-C/PartDrawings.pdf (and .../PN18-56R-C/PartDrawings.pdf, same file)
- U7 https://www.panduit.com/en/products/wire-terminations/ring-terminals/insulated-ring-terminals/pn18-6r-c.html (and pn18-56r-c.html)
- U8 https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocNm=35605&DocType=Customer+Drawing&DocLang=English
- U9 same URL pattern with DocNm=62253
- U10 https://www.molex.com/pdm_docs/sd/191640043_sd.pdf
- U11 https://www.molex.com/en-us/products/part-detail/191640043
- U12 https://configured-product-images.s3.amazonaws.com/Datasheets/PV1.pdf (E-Switch datasheet; link found on e-switch.com's PV1 page)
- U13 https://www.e-switch.com/wp-content/uploads/2025/05/Soldering_Guidelines-1.pdf
- U14 https://www.panduit.com/PanProductResource/en/PLT1M-C/PartDrawings2.pdf
- U15 https://www.panduit.com/en/products/wire-routing-management-protection/cable-wire-ties-mounts-straps/cable-wire-ties/plt1m-c.html
- U16 https://www.panduit.com/PanProductResource/en/GTS-E/InstallationDocuments.pdf
- U17 https://www.molex.com/pdm_docs/sd/039012020_sd.pdf
- U18 https://www.andersonpower.com/content/dam/app/ecommerce/product-pdfs/DS-PP1545.pdf
- U19 https://p1.aprimocdn.net/idealindustries/a68f1038-9b0d-47cb-b811-b3f00073abb3/ap-web_product-assets_default_instructions_1S1072_Original%20file.pdf (Anderson's document CDN, linked from andersonpower.com)
- U20 https://www.andersonpower.com/product-lines/powerpole/
- U21 https://www.panduit.com/PanProductResource/en/FSD82-12-C/PartDrawings.pdf
- U22 https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/1173/AI.pdf (Phoenix sheet, DigiKey mirror)
- U23 https://www.panduit.com/PanProductResource/en/PN10-56R-D/PartDrawings.pdf
- U24 https://www.panduit.com/PanProductResource/en/DPF10-250FIB-D/PartDrawings.pdf
- U25 https://www.panduit.com/PanProductResource/en/DNF10-250FIB-D/PartDrawings.pdf (covers DNF18/14/10)

## 1. Molex 39-00-0038 (Mini-Fit Jr female crimp terminal, tin over brass, reel)
| field | value | exact quote | doc, rev, page | URL | conf |
|---|---|---|---|---|---|
| Wire range | 18-24 AWG single; 22+22 double | "18-24" / "22+22 \| 39-00-0038 \| 5556 T \| CHAIN" | SD 55560000-SD rev A3 (2021-04-14), sh 2 | U1 | ✓ |
| Insulation OD | 1.3-3.1 mm | "INS. RANGE ⌀ (1.3-3.1) .051-.122" | same | U1 | ✓ |
| Max insulation OD | 3.10 mm (18-24 AWG) | "Stranded Copper 18-24 AWG \| 3.10 mm / 0.122 Inches" | PS-5556-001 rev H2 (2026-06-22), sh 7 | U2 | ✓ |
| Hand tool | 63819-0901 | "Order No. 63819-0901" | ATS 638190901 rev A (2018-04-24), p1 | U3 | ✓ (non-molex host) |
| Strip length | 3.00-3.30 mm | "3.00-3.30 .118-.130" | ATS p1 | U3 | ✓ |
| Crimp height 18 AWG | 1.00-1.10 mm, ref.; width 1.69 ref.; pull ≥ 88.0 N | "18 \| 0.80 \| 1.00-1.10 \| .039-.043 \| 1.69 ... 88.0" | ATS p3 | U3 | ✓ |
| Crimp height 22 AWG | 0.80-0.90 mm, ref.; width 1.63 ref.; pull ≥ 39.1 N | "22 \| 0.35 \| 0.80-0.90 \| .031-.035 \| 1.63 ... 39.1" | ATS p3 | U3 | ✓ |
| Insulation OD with this tool (IPC-620 class 2) | 1.70-2.30 mm | "To achieve IPC/WHMA-A-620 Class 2 crimps, the following overall wire insulation diameter ranges are recommended: 18 AWG Profile: 1.70-2.30mm ... 20-24 AWG Profile: 1.70-2.30mm" | ATS p3 | U3 | ✓ |

Note: the hand tool's recommended OD (1.70-2.30 mm) is much narrower than the terminal's 1.3-3.1 mm. A newer ATS revision may exist on molex.com (the direct guess returned 404).

## 2. JST SXH-001T-P0.6 (XH)
Document: JST "XH CONNECTOR" catalogue, no number or rev printed (PDF dated 2025-07-30).
| field | value | exact quote | page | URL | conf |
|---|---|---|---|---|---|
| Contact wire range | AWG 28-22 | "SXH-001T-P0.6 #28 to #22 (0.08 to 0.33) 0.9 to 1.9" | 3 | U4 | ✓ |
| Contact insulation OD | 0.9-1.9 mm | same | 3 | U4 | ✓ |
| Series spec | AWG 30-22, OD 0.9-1.9 mm | "Conductor size/ AWG #30 to AWG #22  Insulation O.D./ φ 0.9 mm to φ 1.9 mm" | 1 | U4 | ✓ |
| Variant, do not confuse | SXH-001T-P0.6N: AWG 26-22, OD 1.3-1.9 mm | "SXH-001T-P0.6N #26 to #22 ... 1.3 to 1.9" | 3 | U4 | ✓ |
| Housings | XHP-2, XHP-3 | "2 XHP-2" / "3 XHP-3" | 4 | U4 | ✓ |
| Headers | B2B-XH-A, B3B-XH-A | "2 B2B-XH-A" / "3 B3B-XH-A" | 5 | U4 | ✓ |
| Mating pairing | by circuit count within the XH series | cover: "Wire-to-Board connectors/Crimp style and Mating style". No sentence "XHP-n mates with BnB-XH-A" | 1 | U4 | ⚠️ implied by series tables |

## 3. JST SVH-21T-P1.1 (VH)
Document: JST "VH CONNECTOR" catalogue, no number or rev printed (PDF dated 2026-01-09).
| field | value | exact quote | page | URL | conf |
|---|---|---|---|---|---|
| Wire range | AWG 22-18 (0.33-0.83 mm²) | "SVH-21T-P1.1 #22 to #18 (0.33 to 0.83) 1.7 to 3.0" | 2 | U5 | ✓ |
| Insulation OD | 1.7-3.0 mm (1.7-2.2 mm in retainer-type housing) | "When using the retainer mountable type housing, the applicable wire insulation outer diameter is φ 1.7 to φ 2.2." | 2 | U5 | ✓ |
| Current | 10 A (AWG 16, standard header); 7 A (AWG 18, shrouded header) | "7A AC/DC *When using AWG #18 with the shrouded type header." | 1 | U5 | ✓ |
| Housing / header | VHR-6N; B6P-VH (standard type) | "6 VHR-6N" (p2); "6 B6P-VH" (p3) | 2, 3 | U5 | ✓ parts; ⚠️ no "mates with" sentence |

## 4. Panduit PN18-6R-C and PN18-56R-C
Drawing A41543, item rev N41543BA/15, rev 15A dated 06-15-26 as printed, "3PC. NYLON INSULATED 22-18 BARREL, RING TERMINALS", sheet 1 of 1.
| field | value | exact quote | doc, page | URL | conf |
|---|---|---|---|---|---|
| Wire range (both) | 22-18 AWG, solid or stranded | "#22-18 AWG [0,5-1,5 mm2] SOLID OR STRANDED COPPER WIRE." (note 5A) | A41543 | U6 | ✓ |
| Wire entry diameter | 4.1 mm min ref | "Ø.160 [4,1] MIN REF." | A41543 | U6 | ✓ |
| Max insulation OD | no line labelled "max insulation OD" on the drawing | not stated in A41543 rev 15A | | U6 | ⚠️ |
| Web attribute PN18-6R-C | 4.1 mm | "Insulation Diameter Range (mm) \| 4.1 – 4.1" | product page | U7 | ✓ page |
| Web attribute PN18-56R-C | 3.8 mm and 4.1 mm, both listed | "Insulation Diameter (mm) \| 3.8" and "Insulation Diameter Range (mm) \| 4.1 – 4.1" | product page | U7 | ⚠️ internally inconsistent |
| Strip length | 5.6 mm +0.8/-0 | "WIRE STRIP LENGTH: 7/32\" +1/32 -0 [5,6mm +0,8 -0]" | A41543 note 6 | U6 | ✓ |
| Studs | -6R: #6/M3.5; -56R: 5/16"/M8 | table | A41543 | U6 | ✓ |

## 5. TE 35605 (PIDG ring, 12-10 AWG)
Drawing C-35605 rev F (26AUG02), "TERMINAL, RING TONGUE, PIDG, WIRE SIZE, 12-10 AWG".
| field | value | exact quote | where | URL | conf |
|---|---|---|---|---|---|
| CMA range | 5180-13100 CMA (2.63-6.64 mm²) | "CIRCULAR MIL AREA: 2.63mm² -6.64mm² (5180-13100)" | title block (not a numbered note), sh 1 | U8 | ✓ |
| AWG | 12-10, solid or stranded | "12-10 AWG SOLID OR STRANDED" | sh 1 | U8 | ✓ |
| Insulation OD | 4.32-7.62 mm | "WIRE INSUL DIA, 4.32-7.62 [.170-.300]" | note 2 | U8 | ✓ |
| Stud | #8 (4.34 mm hole) | "(FOR #8 STUD)" | sh 1 | U8 | ✓ |

## 6. TE 62253-2 (FASTON 250 piggyback receptacle)
Drawing C-62253 rev H (27NOV2012), application spec 114-2082.
| field | value | exact quote | where | URL | conf |
|---|---|---|---|---|---|
| Wire range | 14-10 AWG | "WIRE SIZE IS #14-#10 AWG." | note 3 | U9 | ✓ |
| Insulation range | 3.81-5.08 mm | "INSULATION RANGE IS 3.81-5.08 [.150-.200] DIA." | note 4 | U9 | ✓ |
| Mating tab | 0.81 ± 0.025 mm | "MATING TAB THK TO BE 0.81±0.025 [.032±.001]" | note 2 | U9 | ✓ |
| Form | brass, tin; strip on reel | "CONTINUOUS STRIP ON REELS" | note 1 / table | U9 | ✓ |

## 7. Molex 19164-0043 (Perma-Seal step-down butt splice)
Drawing SD-19164-029 PSD 001 rev B (2024-06-21).
| field | value | exact quote | where | URL | conf |
|---|---|---|---|---|---|
| Wire ranges | "A" end 22-18 AWG (red stripe); "B" end 16-14 AWG; blue sleeve | "191640043 \| SBA-631 \| ... \| 22-18 \| 16-14 \| BLUE \| RED" | table | U10 | ✓ |
| Max insulation OD | 4.95 mm | "MIWD .195 (4.95)"; note 5 "MWID = MAXIMUM WIRE INSULATION DIAMETER." | table, note 5 | U10 | ✓ |
| Barrel ID min | A 1.80 mm; B 2.24 mm | ".071 (1.80)" / ".088 (2.24)" | table | U10 | ✓ |
| Solid wire | not addressed | not stated in SD-19164-029 rev B or on the part page (page text has no "solid"/"stranded" hit). The two linked specs, PS-19902-013 (box counts) and PS-19902-011 (cosmetic), don't address it | | U10, U11 | ⚠️ treat as not approved |

## 8. E-Switch PV1F240SS soldering
| field | value | exact quote | doc, page | URL | conf |
|---|---|---|---|---|---|
| PV1-specific soldering | none | not stated in PV1 datasheet dated 8.27.2025 (4 pages; only "Solder Termination" drawing) | | U12 | ✓ checked |
| Generic hand solder | ≤ 30 W iron, tip 345 °C, 2-3 s, 0.030-0.040" solder | "Recommend soldering irons of 30 watt maximum with a tip temperature of 345°C (650°F) for 2-3 seconds and solder of 0.030 - 0.040 diameter." | E-Switch "Recommended Soldering Guidelines" catalogue page (PDF dated 2022-07-26), 1 p | U13 | ⚠️ company-wide, not PV1 |
| Also on PV1 datasheet | nut torque 0.8 N·m, panel 1-8 mm, cutout 19.00 +0.20/-0 mm | "Mounting Nut Torque: 0.8Nm" | p1, p2 | U12 | ✓ |
| Ratings | 2 A 36 VDC | "Electrical Rating: 2A, 36VDC" (distributors say 48 VDC) | p1 | U12 | ✓ |

## 9. Panduit PLT1M-C
| field | value | exact quote | doc, rev | URL | conf |
|---|---|---|---|---|---|
| Max bundle | 22 mm (.87") | "PLT1M ... .87 (22)" | PLT series drawing W10001CA rev 36A (10.02.24) | U14 | ✓ |
| Page range | 1.5-22.1 mm; loop tensile 80 N | "Bundle Diameter Range (mm) \| 1.5 – 22.1" | product page | U15 | ✓ |
| Tool | GTS-E (also GS2B-E, PTS, PPTS, STS2 listed by Panduit) | "For Use With GTS-E, GS2B-E, PTS, PPTS, STS2" (PLT1M-M datasheet, sibling pack size) | https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8583/PLT1M-M-Datasheet.pdf | | ✓ |
| GTS-E tension | dial 1-3 for miniature (2.5 mm wide) | chart A/B: "MIN .098\" (2.5mm)" over "1 – 3" | GTS-E operating instructions PA27725A01 rev 03 (9-2017), chart A-B | U16 | ✓ (PLT1M width .098" per U14) |

## 10. Molex 39-01-2020 / -2040 / -2060 (5557-02R / 04R / 06R)
Drawing SD-5557-003 PSD 000 rev K1 (2024-03-04), "RECEPTACLE HOUSING DUAL ROW 2-24 CKT".
| field | value | exact quote | where | URL | conf |
|---|---|---|---|---|---|
| Part map | -2020 = 5557-02R, -2040 = 04R, -2060 = 06R; natural, UL94V-2 | "39-01-2020 \| 5557-02R" etc. | sh 2 | U17 | ✓ |
| Mates with | 5559 and 172762 plugs; 5566 and 5569 headers | "PART MATES WITH MOLEX PLUG #5559,#172762-0*** AND HEADERS #5566, #5569." | note 5 | U17 | ✓ |
| Terminals | 5556, 45750 | "PART TO BE USED WITH MOLEX FEMALE TERMINAL #5556, #45750." | note 6 | U17 | ✓ |
| Live mating | forbidden | "CONNECTORS ARE NOT TO BE MATED OR UNMATED WHILE CIRCUITS ARE LIVE." | note 8 | U17 | ✓ |
| Current sharing | not designed for it | "PART IS NOT DESIGNED FOR CURRENT SHARING." | note 7 | U17 | ✓ |
| Latch | thumb latch on one long face | drawn on sh 1; no wording in the drawing notes except "BUBBLE IS ACCEPTABLE ON LATCH AREA" (note 13) | sh 1 | U17 | ✓ drawing |
| Polarisation | keyed pocket shapes | "13.0 POLARIZATION AND KEYING OPTIONS" (figures only) | PS-5556-001 rev H2, sh 23 | U2 | ✓ |

## 11. Anderson 1327 / 1327G6 (PP45 housing)
| field | value | exact quote | doc, rev, page | URL | conf |
|---|---|---|---|---|---|
| Part numbers | 1327 red, 1327G6 black (standard); 1327FP / 1327G6FP finger-proof | "Black \| 1327G6-BK \| 1327G6" | DS-PP1545 rev 12 (2026-0059) | U18 | ✓ |
| Genderless | yes | "Powerpole® connectors from Anderson Power™ feature an interchangeable, genderless design with color-coded housings." | web page (not in DS-PP1545 text) | U20 | ✓ page |
| Mating limit | standard and finger-proof don't mate | "Will not mate with finger proof housings." / "Will not mate with standard housings." | DS-PP1545 rev 12 | U18 | ✓ |
| Contact retention | contact snaps over a stainless spring in the housing | "contact slips under the barrier and snaps over the end of the retaining spring (See Figure 5). Tug slightly to make sure contact is locked in place." | 1S1072 REV 14, p2 | U19 | ✓ |
| Spring / retention force | stainless; min 20 lbf (90 N) | "Contact Retention Spring \| Stainless Steel"; "Min. Contact / Spring Retention Force \| 20 \| 90" | DS-PP1545 rev 12 | U18 | ✓ |
| Housing stacking | side by side "hood up", dovetails slid together | "Hold connector side-by-side in the \"hood up\" position." | 1S1072 REV 14, p2 | U19 | ✓ |

## 12. FER10: Panduit FSD82-12-C (insulated ferrule, 10 AWG / 6 mm2, 12 mm pin)
DigiKey 298-10290-ND, $0.74 (qty 1), in stock yes (2026-12-12). Goes into the NPB-360-12TB screw terminal; the terminal's own max pin length / strip was not read here ⚠️.
| field | value | exact quote | doc, rev, page | URL | conf |
|---|---|---|---|---|---|
| Wire | 10 AWG / 6 mm², wire class G, H, I, K, M only | "10 | [6,00] | YELLOW | G, H, I, K, M" (table cells) | Panduit A41667, N41667BA/30, sh 2 of 3 | U21 | ✓ (UL3321 stranding class not checked ⚠️) |
| Max insulation OD | 6.1 mm (covers 4.45) | "0.24 [6,1]" under "MAX. WIRE INSUL. DIA." | Panduit A41667, N41667BA/30, sh 2 of 3 | U21 | ✓ |
| Pin length / overall | P 12 mm, L 20 mm | "0.79 [20,0] | 0.47 [12,0]" (columns L, P) | Panduit A41667, N41667BA/30, sh 2 of 3 | U21 | ✓ |
| Sleeve ID | 3.6 mm | "0.14 [3,6]" (column I.D.) | Panduit A41667, N41667BA/30, sh 2 of 3 | U21 | ✓ |
| Strip | 15.9 mm (+0.8/-0) | "5/8 [15,9]"; "+1/32 -0" | Panduit A41667, N41667BA/30, sh 2 of 3 | U21 | ✓ |
| Material / temp | tinned copper, polypropylene collar, 105 °C | "A. STAMPING: COPPER, TIN PLATED"; "A. 221 F [105 C] MAX. OPERATING TEMPERATURE" | Panduit A41667, N41667BA/30, sh 2 of 3 | U21 | ✓ |
| UL | certified E472545 | "CERTIFIED SAFETY US-CA E472545" (mark) | Panduit A41667, N41667BA/30, sh 2 of 3 | U21 | ✓ |
| Tools | CT-1002 (also CT-1090, CT-1123, CT-1160, CT-1170, CT-1200, CT-1201); CT-1003 is NOT UL with this part | "CT-1002 / ++CT-1003 / CT-1090 ..."; "++TOOL/PART NOT A UL LISTED COMBINATION" | Panduit A41667, N41667BA/30, sh 2 of 3 | U21 | ✓ |

Alternate checked, not picked: Phoenix AI 6 -12 YE 3200548 (277-2199-ND, $0.44): l1 20 / l2 12 mm, sleeve ID 3.6, collar ID 6.2 mm ("6 mm2 | 20.0 mm 12.0 mm 3.6 mm 0.2 mm 6.2 mm 0.3 mm", Phoenix 103090s_en_01, 2011-07-05, p3, U22). Its 2010 catalog extract lists only "CSA, UCSA" ⚠️ UL not shown.

## 13. R8_10: Panduit PN10-56R (nylon ring, 12-10 AWG, 5/16 in / M8)
Order code PN10-56R-D: DigiKey 298-11952-ND, $0.93 (qty 1), in stock yes (2026-12-12).
| field | value | exact quote | doc, rev, page | URL | conf |
|---|---|---|---|---|---|
| Wire | 12-10 AWG stranded or solid | "#12-10 AWG [4,0-6,0 mm2] STRANDED AND SOLID COPPER" | Panduit A41186, N41186BA/14 (rev 14, 2/26), sh 1 | U23 | ✓ |
| Hole | 8.4 ± 0.3 mm, 5/16 in stud | "PN10-56R | MS25036-113 | 5/16\" | ... .33 [8,4]" (H) | Panduit A41186, N41186BA/14 (rev 14, 2/26), sh 1 | U23 | ✓ |
| Insulation grip | 3.05-5.72 mm (covers 4.2-4.45) | "Ø .120 [3,05] MIN WIRE INSULATION"; "Ø .225 [5,72] MAX WIRE INSULATION" | Panduit A41186, N41186BA/14 (rev 14, 2/26), sh 1 | U23 | ✓ |
| Overall length / width | L 30.7 ± 1.0, W 13.2 ± 0.3 mm | "1.21 [30,7] .52 [13,2]" | Panduit A41186, N41186BA/14 (rev 14, 2/26), sh 1 | U23 | ✓ |
| Hole centre to barrel rear | M 24.1 ± 1.0 mm | "M ± .04 [1,0]" = ".95 [24,1]"; drawing shows M from hole centre to sleeve end | Panduit A41186, N41186BA/14 (rev 14, 2/26), sh 1 | U23 | ✓ (M's meaning read from the figure) |
| Strip | 7.1 mm (+0.8/-0) | "WIRE STRIP LENGTH: 9/32\" +1/32 -0 [7,1 mm +0,8 -0]" | Panduit A41186, N41186BA/14 (rev 14, 2/26), sh 1 | U23 | ✓ |
| Build | 0.040 in tinned copper, brass sleeve, nylon | "STAMPING: .04\" [1,02] THK. COPPER, TIN PLATED"; "SLEEVE: BRASS, TIN PLATED" | Panduit A41186, N41186BA/14 (rev 14, 2/26), sh 1 | U23 | ✓ (brazed barrel seam not stated ⚠️) |
| Rating / UL | 600 V, 105 °C, UL listed E52164 | "UL LISTED AND CSA CERTIFIED FOR: A. 600V. MAX. BLDG. WIRE"; "221 F. (105 C) MAX. TEMP. RATING" | Panduit A41186, N41186BA/14 (rev 14, 2/26), sh 1 | U23 | ✓ |
| Tools | CT-1550 / CT-1551 (not UL with 10 AWG solid), CT-2500, CT-100 and others | "*CT-1550 / *CT-1551"; "* NOT UL/CSA WITH #10AWG SOLID COPPER WIRE" | Panduit A41186, N41186BA/14 (rev 14, 2/26), sh 1 | U23 | ✓ |

## 14. F8_10: no catalog M8 flag terminal for 10 AWG found; nearest = straight ring (PN10-56R, section 13)
Searched 2026-12-12: DigiKey API (flag ring / flag terminal / right angle ring, 10-12 AWG, 5/16; TE 36269-36274, ABB C10-516A/F and flagterm, JST FG5.5, Hoff-Trex, Molex, Heyco) and two web searches. Flags found for 12-10 AWG stop below M8. A 5/16 flag exists only in other wire sizes. Not exhaustive: TE, ABB and Molex catalogues were not browsed (te.com refused downloads).
| field | value | exact quote | doc, rev, page | URL | conf |
|---|---|---|---|---|---|
| TE 36272 (nearest flag) | non-insulated 90° flag, 10-12 AWG, 1/4 in stud: does not fit M8. DigiKey A28058-ND, $1.88, in stock yes | DigiKey parameters: "1/4 Stud", "Crimp, Flag", "Brazed Seam" | DigiKey API 2026-12-12 | - | ⚠️ distributor data |
| JST FG5.5 (flag) | sizes seen -3.5, -4, -5 (up to #10); no -8 returned | DigiKey descriptions only | DigiKey API | - | ⚠️ |
| ABB C10-516 (shorter straight ring, bare) | 12-10 AWG, 5/16, overall 24.9 mm, width 12.7 mm; needs heat shrink. 6308-C10-516-ND, $1.27, MOQ 50, in stock yes | DigiKey parameters: "Length - Overall 0.980\" (24.89mm)" | DigiKey API 2026-12-12 (ABB page did not load) | - | ⚠️ |

## 15. QC10: Panduit DPF10-250FIB (fully insulated .250 x .032 receptacle, 12-10 AWG)
Order code DPF10-250FIB-D: DigiKey 298-11506-ND, $1.30 (qty 1), in stock yes (2026-12-12).
| field | value | exact quote | doc, rev, page | URL | conf |
|---|---|---|---|---|---|
| Tab | 6.3 x 0.8 mm | ".250 X .032 [6,3 X 0,8]" | Panduit A41462, N41462BA/13 (09.21.12), sh 1 | U24 | ✓ |
| Wire | 12-10 AWG, stranded only | "12-10 | 4,0-6,0 | YELLOW"; "STRANDED COPPER WIRE ONLY" | Panduit A41462, N41462BA/13 (09.21.12), sh 1 | U24 | ✓ |
| Insulation OD | 3.6-6.0 mm (covers 4.2-4.45) | MAX ".22 [6,0]", MIN ".14 [3,6]" | Panduit A41462, N41462BA/13 (09.21.12), sh 1 | U24 | ✓ |
| Size | L 24.4 ± 0.8, W 8.9, H 5.8 mm | ".96 [24,4] .35 [8,9] .23 [5,8]" | Panduit A41462, N41462BA/13 (09.21.12), sh 1 | U24 | ✓ |
| Strip | 9.5 mm (+0.8/-0) | "3/8 +1/32 -0 [9,5 +0,8 -0]" | Panduit A41462, N41462BA/13 (09.21.12), sh 1 | U24 | ✓ |
| Rating | 600 V, 105 °C, UL listed; current rating not stated | "221F [105 C] MAX. OPERATING TEMPERATURE"; "600V. MAX. BLDG WIRE" | Panduit A41462, N41462BA/13 (09.21.12), sh 1 | U24 | ✓ (amps ⚠️) |
| Material | tin-plated brass, nylon; no barrel sleeve | "STAMPING: CDA 260 BRASS, TIN PLATED" | Panduit A41462, N41462BA/13 (09.21.12), sh 1 | U24 | ✓ (closed/brazed barrel not stated ⚠️) |
| Tools | CT-1550 / CT-1551 | "CT-1550 CT-1551" (TOOL CHART, DPF10 rows) | Panduit A41462, N41462BA/13 (09.21.12), sh 1 | U24 | ✓ |

## 16. QC18: Panduit DNF18-250FIB (picked over TE 2-520184-2, whose drawing could not be read)
Order code DNF18-250FIB-M: DigiKey 298-10280-ND, $0.67 (qty 1), in stock yes (2026-12-12).
| field | value | exact quote | doc, rev, page | URL | conf |
|---|---|---|---|---|---|
| Tab | 6.3 x 0.8 mm | ".250 X .032 [6,3 X 0,8]" | Panduit A41196, N10923BA/20 (rev 20, 10/17/2019), sh 1 | U25 | ✓ |
| Wire | 22-18 AWG, stranded only | "22-18 | 0,5-1,0 | RED"; "STRANDED COPPER WIRE ONLY" | Panduit A41196, N10923BA/20 (rev 20, 10/17/2019), sh 1 | U25 | ✓ |
| Insulation OD | max 3.6 mm (covers 3.4); no minimum given | ".14 [3,6]" under "MAX. WIRE INSUL. DIA." | Panduit A41196, N10923BA/20 (rev 20, 10/17/2019), sh 1 | U25 | ✓ |
| Size | L 21.3 ± 0.8, W 8.9, H 5.6 mm | ".84 [21,3] | .35 [8,9] | .22 [5,6]" | Panduit A41196, N10923BA/20 (rev 20, 10/17/2019), sh 1 | U25 | ✓ |
| Strip | 7.1 mm (+0.8/-0) | "9/32 +1/32 -0 [7,1 +0,8 -0]" | Panduit A41196, N10923BA/20 (rev 20, 10/17/2019), sh 1 | U25 | ✓ |
| Rating | 600 V, 125 °C (UL) / 105 °C (CSA), UL listed; amps not stated | "257 F [125 C] MAX. OPERATING TEMPERATURE (UL)"; "600V. MAX. VOLTAGE RATING" | Panduit A41196, N10923BA/20 (rev 20, 10/17/2019), sh 1 | U25 | ✓ (amps ⚠️) |
| Tools | UL: CT-1525, CT-2500; Panduit approved: CT-100A, CT-160, CT-260, CT-600A | "UL LISTED AND CSA CERTIFIED: CT-1525, CT-2500 (CT-2520CH)" | Panduit A41196, N10923BA/20 (rev 20, 10/17/2019), sh 1 | U25 | ✓ |

TE 2-520184-2 (A27817-ND, $0.34): DigiKey parameters only: 18-22 AWG, .250 x .032, 21.72 mm, red, fully insulated. te.com drawing 520184 returned 403; the DigiKey-hosted DXF is a view model with no dimensions or ratings ("THIS IS NOT A CONTROLLED DRAWING."). Insulation OD range and strip length NOT confirmed ⚠️.

## 17. Node B 90 deg upturned ring, 10 AWG, M8: Klauke 41R8 (2026-12-12)
Pick: Klauke 41R8 (tubular lug, 90 deg angled, standard type, 6 mm2, M8, tinned copper). One miss: the tongue reaches 10.0 mm from the hole centre (limit 8.5 mm = OD 17) and is 14 mm wide.
Buy: Cablectrix (UK) https://www.cablectrix.com/Products/R-Series-90Deg-Angled-Lugs/41R8 , GBP 20.42 ex VAT per pack of 50, page read 2026-12-12 (⚠️ distributor; stock not stated). No DigiKey part (API keyword "41R8"); Mouser not checked directly, none seen in web search.

Sources: A = Klauke STEP "41R8.stp" (dated 2020-09-18), linked from the series page, https://cdn.klauke.com/resources/media?key=f92dc88b-5da9-455e-94cb-64fd9f3831ba&languageCode=en&type=document (dl/klauke-41R8/41R8.stp; measured with CadQuery). B = https://www.klauke.com/gb/en/angled-tubular-cable-lugs-cu-90-right-angled-standard-type-4956 (dl/klauke-41R8/series_4956.html; no rev). C = Klauke Hauptkatalog EN 2014, printed p.36 (PDF p.15), distributor-hosted copy https://delsabv.nl/wp-content/uploads/KLAUKE.pdf (dl/klauke-cat/).

| field | value | exact quote | doc, rev, page | conf |
|---|---|---|---|---|
| Wire | 6 mm2 nominal, barrel ID 3.5 mm; maker states class 2 stranding only (⚠️ UL3321 is finer stranded) | "For multi-stranded round shaped conductors e.g. VDE 0295 Class 2" | C p.36 | ✓ (10 AWG fit ⚠️ inferred) |
| Stud hole | M8, d2 8.4 mm (web, STEP) / 8.5 mm (catalog) | "41R8 ... M8 ... 3,5 9 14 8,4 6,5 10,0 13" | B; C p.36 | ✓ |
| Tongue width b | 14 mm | same row (b) | B, C | ✓ |
| Hole centre to tongue tip c1 | 10.0 mm (FAILS OD 17 by 1.5 mm radially; nose is an R10.5 arc) | same row (c1); A: z = +10.0 | B, C, A | ✓ |
| Thickness | 1.40 mm (two 0.67 mm walls of the flattened tube); two lugs 2.8 mm; stamped text adds ~0.1 | not dimensioned in B/C; A faces at y = ±0.70 | A | ✓ (from maker model, no tolerance) |
| Hole centre to barrel axis | 16.25 mm (l3 13 + d4/2) PASS 17 ± 2 | l3 "13", d4 "6,5"; A: barrel axis 16.25 | B, C, A | ✓ |
| Barrel top above ring top face | 14.1 mm (15.5 above the bottom face) PASS <= 24 | A: barrel top y = 14.8, ring faces y = ±0.7 | A | ✓ |
| Barrel | OD 6.5, bore depth a = 9 mm | d4 "6,5", a "9" | B, C | ✓ |
| Total from hole centre | 19.5 mm to the barrel back, 10 mm to the tip, ±7 mm wide | A bounding box x ±7.0, z -19.5..10.0 | A | ✓ |
| Material | copper EN 13600, tin plated | "Copper acc. to EN 13600"; "Tin-plated to protect against corrosion" | C p.36 | ✓ |
| UL | cULus mark printed on the 41R page; file number and tool conditions not found | logo only | C p.36 | ⚠️ |
| Crimp tool | chart for standard tubular lugs: K05 hex (6-50 mm2), K5 indent (6-50), K50 (0.75-10), others | "6-50 K5 / K05" | C printed p.55 (PDF p.34) | ✓ (UL-listed tool/die ⚠️) |

Nearest misses:
- Klauke 162R8 (DIN 46235 90 deg, 10 mm2, M8): l3 13, c1 10, b 13, bore d1 4.5 (loose for 10 AWG); catalog printed p.74. No thickness read.
- Klauke 42R8 (10 mm2): b 15, c1 10, l3 13, bore 4.5. Klauke F-series 90 deg (fine stranded) starts at 10 mm2 (742F8: b 16, c1 9.0, bore 5.5). Klauke 161R (6 mm2) has no M8.
- Weidmueller KWN-M8/-6 90 (1496140000): DigiKey 281-1496140000-ND, USD 1.38, MOQ 100, in stock no; DigiKey gives only width 15.00 mm; maker datasheet returned 403. NOT CHECKED against the envelope.
- Burndy YAV10R / YAV10R3 (right angle, 12-10 AWG): stud #8-#10 or 1/4 in only, Z 0.25 in. Does not fit.
- Ferrules Direct SBF10516S (90 deg, 10 AWG, 5/16, USD 0.46): no maker drawing; table dims unlabelled. Rejected.
- Cembre, Cimco 183162: no 90 deg drawing found. Phoenix, Wuerth, TE, Panduit, Molex, JST, Nichifu, Heyco, Ancor, nVent, Bussmann, Mueller: not browsed catalogue by catalogue (searches and DigiKey API turned up nothing for 10 AWG M8 90 deg).
