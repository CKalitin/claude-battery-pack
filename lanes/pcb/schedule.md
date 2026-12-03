# 3-week schedule check (Chris, 2026-12-01: "2 weeks is super expensive, I want the battery complete in 3. Reevaluate.")
Target: about **22 Dec 2026** (Tue). Dates are working days from an order on Thu 3 Dec. Lead times are the fab pages' own numbers on 2026-12-01 unless marked ⚠️. Nothing is ordered; ordering needs Chris.

| Board | Lead time on the page | Arrives (order 3 Dec) | Fits? |
|---|---|---|---|
| Flex bare, JLCPCB (ED copper) | build 4-5 d, ship 2-4 business d | 11-16 Dec | yes |
| Flex bare, NextPCB (rolled copper) | build 6 d, ship 2-5 business d | 15-18 Dec | yes, less margin |
| Flex with 10 parts assembled | no assembly lead time read ⚠️ | unknown | not shown |
| BMS, NextPCB turnkey (quote 2026-11-30, older files) | **19-29 working days** (parts up to 12-20 days for K1101) | about 30 Dec to mid Jan if ordered 3 Dec | **no** |
| BMS, PCBWay turnkey | boards 4-5 d; **assembly + parts "PCB+Assembly+IC: ?"**, components not priced, audit pending ⚠️ | unknown | **not shown: biggest unknown.** Needs the interlock review passed, then new files, then their audit (1-2 d ⚠️) before an order |
| LED, NextPCB turnkey as in the cart | boards 48 h, **parts 18 d**, assembly 3-5 d, ship 2-5 business d | about 30 Dec or later if 18 is working days; about 28 Dec-4 Jan if calendar ⚠️ | **no** (pixel IN-PI20TAT5R5G5B drives it) |

## What removes the risk
1. **Parts from DigiKey, consigned:** all 70 distinct MPNs on the two BOMs plus the flex fuse, clips and NTCs were in stock at DigiKey in enough quantity for 5 boards (2026-12-01; USBLC6-2SC6 confirmed on a second lookup). Skips a fab's sourcing time; adds DigiKey's shipping to China and customs (time not read ⚠️), and needs Chris's order.
2. **LED pixel that is easy to buy:** WS2812B-2020-V6 (LCSC lists 620 k) could be bought by the fab, but pinout, land pattern and brightness against the Inolux part are not checked ⚠️ and the board would need re-routing if they differ.
3. **LED board last:** it has no part in the pack's protection path (intent: front panel); the battery can run without it. Chris decides whether "complete" includes it.
4. **Hand-fit the flex's 5 fuses and 5 NTCs** from DigiKey (0603) instead of fab assembly: removes the unread assembly time; **agreed (Chris, 3 Dec, relayed by ops: "I can hand solder, I am compienent and hand soldered the HVC.")**, not WQFN. Also covers F201/F202 and the 3517 clips on the BMS, and K1101 left off the BMS order (PCB-19).
5. **Coupon: dropped.** Flex ships with chip fuses, so no waiting on a test.

Not read: PCBWay assembly lead time, NextPCB flex assembly time, DigiKey to China transit, customs near Christmas, main-battery's machined-part lead times.
