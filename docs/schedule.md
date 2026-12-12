# Schedule: target now **before 30 Dec 2026** (Chris, PCB-7, 2026-12-01; was ~22 Dec)

Older heading: to ~22 Dec 2026 (Chris, relayed by pcb 2026-12-01: "2 weeks is super expensive, I want the battery complete in 3. Reevaluate.")

Nothing is ordered. Boards: `lanes/pcb/schedule.md` (flex fits; LED doesn't; BMS not shown). This is everything else. Delivery is to BC. Web figures are search summaries of vendor pages (undated, not opened) ⚠️ unless noted; "calc" is arithmetic on them.

| Item | Lead | Order by | Fits 22 Dec? | Note |
|---|---|---|---|---|
| **Cells, 8 × LF105** | Docan Houston: 1–2 d + 2–5 d to Blaine (their words, cells.md) | **Docan quote lapses ≈ 6 Dec** | **Not shown; first risk** | Docan confirmed EVE 105 Ah and sent a (pallet-level) report on 30 Nov; batch of our 8 and M6 stud height open. Question: MB-5. Full Battery ≈ 20 Dec arrival is too late. No Canadian stock with Grade A evidence found; Amazon.ca 22 Dec–13 Jan. Chris: wait, no emails. Chinese-origin duty 7 %, surtax ⚠️ unread |
| **Inverter NTS-400P-112** | none at DigiKey, maker lead 17 weeks (API, 2026-12-01); Findchips 0 at Avnet, RS, Sager; TRC not readable; Jameco (browser, 2026-12-01): USD 104.95 + 27% tariff, 2-week lead, non-returnable | now | **not shown** | In stock, not chosen: NTS-250P-112 (same case, 250 W, under 300 W). Question: MB-6 |
| SCS parts | 2–4 business d + bends 1–3 d + powder coat 3–5 d (some pages say 7–10) + 2–4 d to Canada: **8–16 business d [calc]** | by about 3 Dec | yes to barely (16 days from 3 Dec is about 24 Dec) | G10 .125 stock at SCS was empty in Nov ⚠️; live ship date only shows in the cart. SCS < $2,000 |
| Harnesses, vendor-built | no lead time found (Loombotic, NextPCB) ⚠️ | – | **not shown** | Chris wants to build none himself |
| Charger NPB-360-12TB | 64 in stock (Sager, 2026-11-27) | 10 Dec | likely | |
| Contactor GV141BAX | 24 in stock (2026-11-24) | 10 Dec | likely | |
| Blue Sea 5191, 2151, MRBF fuses | retail, in stock 2026-11-24/25 | 10 Dec | likely | sponsorship replies (OptiFuse, Eaton) may not come in time: buy retail if so |
| Fan, relay, C13, PP45, rods, fasteners | stocked items | 10 Dec | likely | several not priced |
| Assembly, bench test, firmware | about 4–5 days ⚠️ my estimate | parts by ≈ 16 Dec | depends on the rows above | Torque table has 3 unknowns; no hardware tested |

**Main reads:** (1) cells decide the date; (2) the inverter may be a single unit in stock; (3) BMS and LED boards from pcb. To land 22 Dec, everything needs ordering by about **3–4 Dec**, which needs Chris's payment.
BMS at NextPCB: quote says 19–29 working days (pcb, quote of 30 Nov): misses 22 Dec; PCBWay assembly time still not shown. Board now at md5 066c80a9 after two reviews.
**Not read:** live SCS cart date, live inverter stock, harness lead time, cell surtax, carrier cut-offs before Christmas.

Sources: [SCS lead times](https://sendcutsend.com/lead-times-new/), [SCS powder FAQ](https://sendcutsend.com/faq/what-is-the-production-time-for-powder-coating/), [SCS Canada](https://sendcutsend.com/canada/), [DigiKey NTS-400P-112](https://www.digikey.hk/en/products/detail/mean-well-usa-inc/NTS-400P-112/15667042), cells.md, converters.md, harnesses.md, lanes/pcb/schedule.md.

Issues: MB-9 (schedule, replaces MB-4), MB-5 (cells question), MB-6 (inverter question).


> **2026-12-12: inverter shipped.** TRC order #WEB54563 (NTS-400P-112) was out for delivery on 11 Dec 17:12 UTC, with estimated delivery 12 Dec (TRC email). The 15 Dec cut-off check is no longer needed; the 250 W fallback is dropped.
>
> **Inverter dates (Chris, 3 Dec):** need it by **Sun 20 Dec**; order cut-off **Tue 15 Dec**, normal shipping ("Ok Dec 15 cutoff"). On 15 Dec, if no NTS-400P seller has confirmed delivery by 20 Dec in writing, the 250 W choice (NTS-250P-112, re-check DigiKey stock) goes to Chris in MB-6.
