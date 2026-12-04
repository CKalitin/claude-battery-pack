# North American PCB fab + assembly: sponsorship survey (2026-12-04)

Request (Christopher Kalitin, word for word): "Also have PCB or sub agent look into every single manufacturer of PCBs on this continent and if they'd be willing to sponsor the project (have a history of it) and assemble and deliver on time, and not for too expensive, <$1000 per board I'll sst"
This came after a reply on X from Aaron Holtzman: "Why are your PCBs so slow? Ask Canadian circuits in Vancouver to sponsor you."
Reading: a ceiling of about **USD 1,000 per board design** for the assembled quantity; assembled boards **in Vancouver within about 2 weeks of the order** (target: by about Dec 22); a sponsorship history.

Quotes only: no orders, accounts, forms or messages were sent. ⚠️ = estimate or unconfirmed.

## Conclusion
- **No North American house publishes an instant turnkey price without an account or an emailed BOM.** Every price below is a ⚠️ estimate. The real numbers need an emailed quote. CCI, Bittele and Circuits Central quote by email, and Screaming Circuits, Sierra and MacroFab quote from an uploaded BOM after you sign up.
- **The ~2-week window is realistic in North America.** The BMS parts that set the lead time (BQ7695204PFBR 450, ESP32-S3-WROOM-1U-N8 1,444, LMR604305SBRAKRQ1 2,890) are in DigiKey stock today. Fab plus assembly runs about 5–10 working days at every house below.
- **DigiKey check of every BOM line (API, exact MPN, 5 boards, 2026-12-04):** 63 of 72 lines are in stock. Two show 0 stock: SRP5030TA-3R3M (Bourns inductor) and ERJ-3EKF1502V (a passive with plenty of alternates). Seven weren't found by exact MPN and need a manual look ⚠️: CC0603JRNPO9BN101, Keystone 3517, RC0805FR-072M2L, USBLC6-2SC6, RC1206FR-07820RL, CC0603KRX7R8BB104, SK6805-EC20.
- **China isn't uniformly a month:** that's PCBWay/NextPCB (NextPCB parts 18 days, 2026-12-01). JLCPCB quoted boards 24 h plus assembly 3–4 days for the LED, and BMS delivery 16–22 Dec if ordered on 2 Dec (fab-notes), so about 2–3 weeks door to door.
- **One parts catch on the LED board:** its pixel, the OPSCO SK6805-EC20, is not stocked at DigiKey (0 results, 2026-12-04). A North American turnkey build would need the Inolux **IN-PI20TAT5R5G5B** instead (DigiKey stock 8,440, enough for 5 boards at 1,545 pcs) or pixels shipped in by the customer. The current `led/hw/fab/led-bom.csv` lists the SK6805-EC20.
- **Price:** for the 5-board quantity, a paid North American quick-turn turnkey build probably costs more than USD 1,000 per design ⚠️. It probably fits at **qty 2** or with a sponsor discount. For comparison, the paid China quotes for qty 2 assembled are BMS 203.64 + parts (rev C) and LED 142.97–191.10 at JLCPCB (fab-notes).
- **Sponsorship:** the programs found are written for **college teams and nonprofits**. Christopher's build is a personal open project. Pitch it as an open-source student engineering project by a UBC student who built the high-voltage controller for UBC Solar's battery.

## Ranking
Board facts: **BMS rev C** is 4 layers, 213.4 × 65 mm (21.5 in²), 178 placements (TQFP-48 AFE, WQFN-9 regulator, ESP32-S3 module with 12 via-in-pad holes), ENIG, black mask. **LED REV B** is 2 layers, 160 × 264.9 mm (65.7 in²), 623 placements (309 pixels), black mask.

| # | House (location) | Fab + turnkey assembly | BMS lead / price (qty 2–5) | LED lead / price (qty 2–5) | To Vancouver | Sponsorship evidence | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | **Canadian Circuits Inc. (CCI), Surrey BC** | Own fab plant (rush 12/24/30 h, then 2–10 days and 2–6 weeks); prototype PCBA line in Surrey since May 2025 (SMT, THT, fine pitch, BGA). Whether they source parts (turnkey) is not stated ⚠️ | Fab 2–5 days + assembly ⚠️ unknown: **~1–2 weeks ⚠️**; price by email ⚠️ | same ⚠️ | **Pick up or drive: about 40 min, no customs** | No sponsorship page or team sponsorships found. Testimonial from **UBC Electrical Engineering** for "12 different jobs … for our course". The PCBA line is new, so they have a marketing reason to say yes ⚠️ | **Ask first.** Closest by far, and it is the shop Aaron named. Sponsorship is untested. |
| 2 | **Screaming Circuits (MEC), Canby OR** | Turnkey, partial turnkey or consigned; online instant quote and lead time after BOM upload (account needed) | ⚠️ ~5–10 working days; ⚠️ $1.0–2.5k for 5 | ⚠️ ~5–10 working days; ⚠️ $1.2–3k for 5 (623 placements) | FedEx/UPS 1–2 days + customs; CUSMA duty-free if US-made; GST 5 % + brokerage ⚠️ | **Current "Screaming Sponsorship" program** for college and nonprofit teams: Portland State Aerospace Society (rocketry), Wisconsin Racing FSAE (sponsored since 2017; "PCBA builds, components sourcing, and assembly"). Has an application form | **Strongest sponsorship fit in the US.** Assembly is their core business. |
| 3 | **Bittele Electronics (7pcb), Markham ON (+ Shenzhen)** | Full turnkey. Prototype assembly in 24/48 h or 5/10 days; quick-turn service "as little as 6 days" (2020) | ⚠️ 6–10 working days; ⚠️ $1.5–3k for 5 (their offshore page: turnkey for a 1.5 × 2.7 in board at qty 10 "can begin at $1100", so these larger boards cost more) | ⚠️ 6–10 days; ⚠️ $2–3.5k | FedEx domestic 1–3 days, no customs. Some fab may come from Shenzhen ⚠️ | Long student record: sponsorship program with approval (2012), **Georgia Tech solar car** (2013, custom PCBs), Waterloo students; "at cost or free" for student projects. No current sponsorship page (/sponsorship is a 404). The 2012 ept.ca article is gone (404), and the Waterloo and "at cost or free" claims weren't re-read today ⚠️ | **Good backup in Canada.** Sponsorship history is real but dated. |
| 4 | **Sierra Circuits / ProtoExpress, Sunnyvale CA** | Turnkey Pro: fab, parts and assembly in-house, online quote after BOM upload (login) | **7, 10 or 15 days only**: the BMS's via-in-pad EPAD vias rule out the 5-day turn, which is "temporarily unavailable" anyway. ⚠️ $1.5–3k | 7 days ⚠️; ⚠️ $1.5–3k | Courier 1–3 days + customs | Sponsored **UW Hyperloop** (built and assembled a CAN board), UW FSAE boards (Design News); Sierrathon contest. A claimed Stanford Solar Car sponsorship isn't supported by the cited page, so it was dropped | Fast and capable, probably pricey. Sponsorship evidence is self-reported. |
| 5 | **AdvancedPCB (formerly Advanced Circuits), Aurora CO** | Full turnkey, partial and consigned; fab "same day – 5 day" | ⚠️ 5–10 days; ⚠️ $1.5–3k | ⚠️ 5–10 days | Courier + customs | **Formal student offers:** $66 4-layer / $33 2-layer specials, but **neither board qualifies**: the BMS fails the special's terms (green mask, ≥ 0.010 in holes, qty ≥ 4, no slots), and the LED is 65.7 in², over the 60 in² limit. **50 % off multilayer fab up to $500**, student-funded projects only; asks for the logo and a link. Offers must ship to a university address | Clear rules, but they cover fab only, not assembly. |
| 6 | Bay Area Circuits, Fremont CA | Own fab; assembly through local EMS partners | ⚠️ 1–2 weeks | ⚠️ | Courier + customs | "PCBs for Education" (2017): **CalSol** (Berkeley solar car, 4 years) and UF Solar Gators. The program page no longer exists (404) ⚠️ | Solar-car history, but assembly is subcontracted. |
| 7 | MacroFab, Houston TX / Guadalajara MX | Turnkey platform, account needed; **guaranteed 10-day option** for < 50 units, ≤ 6 layers | 10 days guaranteed; ⚠️ $1–2.5k | 10 days | Courier + customs | Only an event sponsorship (MakeHarvard 2018) | Reliable turn, no team sponsorship. |
| 8 | Circuits Central, Markham ON | Turnkey (buys parts and PCBs), no minimum, **24 h** assembly when parts are in stock | ⚠️ ~1 week incl. fab | ⚠️ | Domestic, no customs | None found | Fast Canadian fallback, paid. |

Flex cell-sense board (446 × 86 mm, bare): CCI, Candor, Sierra and AdvancedPCB all list flex or rigid-flex. Whether a 446 mm flex fits their panel is not checked ⚠️.

## Bare-board reference prices (published, no login)
- AdvancedPCB $66/$33 student specials: **neither board qualifies.** The BMS needs black mask, ENIG and 0.2 mm vias; the special is green LPI with a 0.010 in minimum hole (https://advancedpcb.com/en-us/66-each-special). The LED, at 65.7 in², is over 60 in². The usable student offer is 50 % off multilayer fab up to $500.
- OSH Park (https://oshpark.com/pricing, checked by the reviewer): 4-layer $10/in² per 3 would be $215 for the BMS, but **OSH Park can't build it**: purple only, 0.5 oz inner copper (the BMS needs 1 oz) and a 10 mil minimum drill. The LED as 2-layer After Dark (black) at $5/in² per 3 is **$328.50 for 3**, but After Dark ships in 12–21 days, too slow.

## Rejected or not suitable
| House | Why |
|---|---|
| Candor Circuit Boards (Toronto) | Fab only; no assembly found. **Sponsors UBC Orbit** (silver logo on ubcorbit.com) and appears on UW Midnight Sun's sponsor pages: a good ask for bare or flex boards later |
| Royal Circuits / Advanced Assembly (Summit Interconnect) | No online turnkey for individuals; no sponsorship found |
| Tempo Automation (SF) | Wound down (2023–24 layoffs, manufacturing moved to Network PCB) |
| Sunstone Circuits | Merged into American Standard Circuits (2023); bare boards; only a MakeHarvard sponsorship |
| Saturn Electronics (MI) | Sponsored MSU FSAE in 2015; bare fab focus, no prototype turnkey found |
| OSH Park | Bare boards only, no assembly, no sponsorship |
| San Francisco Circuits, Rush PCB, PCB Unlimited, PCBMinions | Brokers or offshore production ⚠️; no sponsorship found |
| Imagineering (IL) | No sponsorship or quick-turn turnkey details found |
| Mexico: NWC Circuits, Pentalogix (closure notice on its page), Mexican PCB Solutions | No online prototype turnkey; production EMS. MacroFab's Guadalajara plant is counted above |
| BC: SAPA Technologies, Dena Technologies (Burnaby), Pacific Design Engineering, Quadrant Electronics, Dyco Circuits and Omni Circuit Boards (Richmond), Enigma Interconnect | Production EMS or design houses; their sites didn't load or show no prototype turnkey; no sponsorship found ⚠️ (not contacted) |
| Eurocircuits, Aisler | Europe (not this continent). Eurocircuits has a student team program |
| PCBWay, NextPCB, JLCPCB | China: the current path. About 1 month at PCBWay/NextPCB; about 2–3 weeks at JLCPCB |

## Method
- Web search plus each house's own pages, read with curl or headless Chromium (2026-12-04). DigiKey stock checked through the DigiKey API (CA site, USD).
- Lead times are as published; real dates need a quote.
- Instant quotes tried: Bittele's onlinequote.7pcb.com refused the connection, and MacroFab's site returned Access Denied to the headless browser. Screaming Circuits, Sierra and MacroFab need an account, which the rules forbid.
- Price estimates ⚠️ scale the China quotes by about 3–5× for North American labour, plus quick-turn setup of about $300–800. They are not quotes.
- Review: a fresh reviewer checked the top 5 rows against the cited pages (see "Reviewer pass" at the end).

## Sources
- CCI: https://www.canadiancircuits.com/contact/ (address, sales@canadiancircuits.com, 604-599-8600) · https://www.canadiancircuits.com/capabilities/lead-times/ · https://www.canadiancircuits.com/pcb-services/pcb-assembly-services/ · https://www.canadiancircuits.com/about/testimonials/ (UBC EE) · https://www.canadiancircuits.com/canadian-circuits-inc-unveils-rapid-prototype-pcb-assembly-service-to-accelerate-innovation/ (May 2025)
- Screaming Circuits: https://www.screamingcircuits.com/about-us/sponsorships · https://www.screamingcircuits.com/capabilities/pcb-assembly · https://archive.psas.pdx.edu/news/2007-10-10/
- Bittele: https://www.7pcb.com/offshore-pcb-assembly ($1100 context) · https://www.7pcb.com/Quick-turn-PCB-assembly · https://www.7pcb.com/PCB-Assembly-Turn-Time · https://www.ept.ca/2012/08/bittele-strategy-climbs-turnkey-pcb-assembly-ladder/ · https://www2020.theautochannel.com/news/2013/11/07/095006-bittele-electronics-supported-georgia-tech-engineering-team-with-custom-pcbs.html · https://news.thomasnet.com/companystory/bittele-supports-university-of-waterloo-engineering-students-20004985 · https://iconnect007.com/article/124921/bittele-electronics-offers-new-quickturn-pcb-assembly-service/124924/smt
- Sierra: https://www.protoexpress.com/products/turnkey-pro/ · https://www.protoexpress.com/blog/uw-hyperloop-sponsor-sierra-circuits/ · https://www.protoexpress.com/blog/stanford-solar-car-unveil-sundae/ · https://www.designnews.com/motion-control/university-of-washington-students-create-award-winning-motorsports-pcb-design-part-two
- AdvancedPCB: https://advancedpcb.com/en-us/company/students/ · https://advancedpcb.com/en-us/66-each-special · https://advancedpcb.com/en-us/solutions/pcb-assembly/
- Bay Area Circuits: https://iconnect007.com/article/105433/bay-area-circuits-pcbs-for-education-program-provides-support-to-collegiate-solar-vehicle-teams/105436/pcb · https://calsol.berkeley.edu/2017/05/04/thank-you-bay-area-circuits/ · https://bayareacircuits.com/quick-turn-and-full-turn-key-pcb-assembly-services/
- MacroFab: https://www.macrofab.com/blog/macrofab-announces-production-manufacturing-10-day-prototyping-updates-online-pcb-platform · https://macrofab.com/blog/trip-makeharvard-2018
- Circuits Central: https://www.circuits-central.com/services-capabilities/pcb-prototyping-and-quick-turn-assembly/
- Candor: https://ubcorbit.com/ (silver sponsor logo) · https://iconnect007.com/article/145086/candor-elevates-pcb-fabrication-services-with-continued-facility-upgrades/145083/pcb
- Tempo: https://iconnect007.com/article/137323/network-pcb-assumes-manufacturing-services-from-tempo-automation/137326/smt
- Christopher's earlier PCBWay-sponsored write-up: https://ckalitin.com/posts/analog-bms-project/

## Draft emails (top 3; nothing sent)

### 1. Canadian Circuits Inc.: sales@canadiancircuits.com (contact page https://www.canadiancircuits.com/contact/, 604-599-8600)
Subject: Sponsorship request: two assembled prototype boards for an open battery pack (UBC student)

Hello,

I'm a UBC engineering student, and I built the high-voltage controller for UBC Solar's battery. I'm building a 1 kWh+ battery pack that I'm designing end to end in the open with Claude, Anthropic's AI. The design, CAD and every board are public on GitHub (github.com/CKalitin/claude-battery-pack), and I write the build up on my blog (ckalitin.com) and on X.

Aaron Holtzman suggested on X that I ask you. I'd rather have the boards made in Surrey than overseas. Would CCI consider sponsoring, in full or in part, fabrication and assembly of these two boards?

- BMS board: 4 layers, 213 × 65 mm, ENIG, black mask, 178 parts (TQFP-48, ESP32-S3 module), 2 to 5 assembled.
- Front LED board: 2 layers, 160 × 265 mm, black mask, 623 parts (309 2020 RGB pixels), 2 to 5 assembled.

Gerbers, BOMs with manufacturer part numbers, and pick-and-place files are ready; I can supply the LED pixels if you can't source them. I'd like them assembled by about December 22 if that's possible. What turn time could you do, and can you source the parts?

Could you also quote 2 of each, in case full sponsorship isn't possible?

In return, I'd write up the build with CCI credited and photos of the boards, on my blog, GitHub and X, as I did for my earlier analog BMS board, which PCBWay made free for a review (ckalitin.com/posts/analog-bms-project). I can pick the boards up.

Thank you,
Christopher Kalitin

### 2. Screaming Circuits: Screaming Sponsorship application (https://www.screamingcircuits.com/about-us/sponsorships)
Subject: Screaming Sponsorship: open-source battery pack boards (UBC student)

Hello,

I'm a UBC engineering student, and I built the high-voltage controller for UBC Solar's battery. I'm building an open 1 kWh+ battery pack, designed end to end with Claude, Anthropic's AI, and published on GitHub (github.com/CKalitin/claude-battery-pack), my blog (ckalitin.com) and X.

I'd like to apply for your sponsorship program for assembly of two boards, turnkey:

- BMS board: 4 layers, 213 × 65 mm, ENIG, black mask, 178 parts (TQFP-48 AFE, ESP32-S3 module with thermal vias in its pad), 2 to 5 assembled.
- Front LED board: 2 layers, 160 × 265 mm, black mask, 623 parts (309 2020 RGB pixels), 2 to 5 assembled. I can supply the LED pixels if you can't source them.

The key parts are in DigiKey stock, and Gerbers, BOMs and pick-and-place files are ready. I'm aiming to have the boards in Vancouver by about December 22. What turn time is realistic for you?

Could you also quote 2 of each, in case full sponsorship isn't possible?

In return, Screaming Circuits would be credited in the build write-up on my blog, GitHub and X, with photos of the boards, as I did for my earlier analog BMS board, which PCBWay made free for a review (ckalitin.com/posts/analog-bms-project).

Thank you,
Christopher Kalitin

### 3. Bittele Electronics: sales@7pcb.com (contact page https://www.7pcb.com/contact; 2013 sponsorship contact support@7pcb.ca ⚠️)
Subject: Student sponsorship request: assembled boards for an open battery pack

Hello,

I'm a UBC engineering student, and I built the high-voltage controller for UBC Solar's battery. I'm building an open 1 kWh+ battery pack, designed end to end with Claude, Anthropic's AI, and published on GitHub (github.com/CKalitin/claude-battery-pack), my blog (ckalitin.com) and X. I know Bittele has supported student projects before, such as Georgia Tech's solar car team. Would you consider sponsoring, in full or in part, turnkey assembly of these two boards?

- BMS board: 4 layers, 213 × 65 mm, ENIG, black mask, 178 parts (TQFP-48, ESP32-S3 module), 2 to 5 assembled.
- Front LED board: 2 layers, 160 × 265 mm, black mask, 623 parts (309 2020 RGB pixels), 2 to 5 assembled.

Gerbers, BOMs with manufacturer part numbers, and pick-and-place files are ready; I can supply the LED pixels if you can't source them. I'd like them delivered to Vancouver by about December 22. What turn time could you offer?

Could you also quote 2 of each, in case full sponsorship isn't possible?

In return, Bittele would be credited in the build write-up on my blog, GitHub and X, with photos of the boards, as I did for my earlier analog BMS board, which PCBWay made free for a review (ckalitin.com/posts/analog-bms-project).

Thank you,
Christopher Kalitin

## Open items
- ⚠️ No real North American price yet. The emails above ask for one; or sign up at Screaming Circuits or Sierra (Christopher's call) for an instant turnkey quote.
- ⚠️ A North American turnkey LED build means switching the BOM to the IN-PI20TAT5R5G5B pixel, or consigning SK6805-EC20 from LCSC. The pixel choice belongs to the pcb lane.
- ⚠️ Whether CCI sources parts (turnkey) or wants a kit.

## Reviewer pass (fresh subagent pcb-na-sponsor-review, 2026-12-04)
Result before fixes: 1 blocker, 5 majors, 6 minors. All are fixed above except #11, which is outside this file.
- BLOCKER: the AdvancedPCB $66 special doesn't fit the BMS (green mask, 0.010 in holes) → corrected.
- MAJOR: OSH Park can't build the BMS (0.5 oz inner copper, 10 mil drill, purple), and After Dark takes 12–21 days → corrected.
- MAJOR: "China is a month" contradicted JLCPCB's 2–3 weeks → corrected in the conclusion, the rejected table and email 1.
- MAJOR: the Sierra–Stanford sponsorship wasn't supported → dropped.
- MAJOR: "all parts in DigiKey stock" wasn't verified → every line checked (63/72 in stock; the rest listed); email 2 softened.
- MAJOR: Bittele's "$1100" was misread (offshore, small board) → cited with its context; estimate raised.
- MINOR: Bittele dead links, the China BMS comparison, the pixel offer in the emails, CCI's rush wording → fixed. Still open: the BMS fab-notes title says "rev B" for the rev C board (pcb lane file, not this survey).
- PASS: CCI contact, its May 2025 PCBA launch and UBC EE testimonial; the Screaming Sponsorship program (PSAS, Wisconsin Racing since 2017); Bittele turn times; Sierra Turnkey Pro turns and via-in-pad limit; AdvancedPCB 50 % offer; board facts (21.50 in², 65.70 in², 178 and 623 placements); the blog claim; email style.
