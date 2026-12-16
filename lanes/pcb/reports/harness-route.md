# Order two vendor-built harness sets on the new sheets, about $890

Two sets from a vendor, quoted on the updated cable sheets, cost about $890 landed, against $2,160 for the five old-sheet sets NextPCB quoted.

You asked for every agent to have the calculations ready wherever we are waiting on your decision, so that picking is instant. The harnesses are the open decision: NextPCB quoted them on 14 Dec, PCBWay still hasn't priced them, and the boards arrive between 31 Dec and 11 Jan. The harnesses need to arrive about then too.

![Landed cost of each harness route](fig/harness_route.png)

- **B, two vendor-built sets on the new sheets: about $890–1,140.** I recommend this. It's built and tested by the vendor, so it keeps your rule that you build no harness, and it gives you one spare set.
- **A, NextPCB's quote as it stands: $2,163.** That buys five sets, on sheets (rev T) that still use a splice Molex doesn't approve for solid wire.
- **D, the mains lid harness from a vendor and the seven low-voltage cables built by you: about $630–760.** It saves about $250 over B, but you would crimp a few dozen terminals yourself.
- **C, everything built by you: about $280–300**, including hobby crimp tools. The mains harness then never gets the vendor's 1500 V hipot test.
- **New since 14 Dec:** half of NextPCB's price ($196 of $405 per set) is the lid mains harness. That's why D is worth asking about.
- **What would change the answer:** a PCBWay price well under NextPCB's, or NextPCB charging much more per set at two sets than at five.

## Two sets on the new sheets is the right buy

One pack needs one set, and a second set covers a bad crimp or a damaged lead during assembly. At NextPCB's five-set price of $404.73 per set, two sets come to $809, or $888 with the 5 % card fee and about $38 of DHL. That is a floor. Vendors usually charge more per set for smaller runs, so I've drawn up to $250 more as the likely spread.

The order should wait for the next sheet revision, which I'm holding until PCBWay quotes. It replaces the C16 splice with a WAGO 221-412 and adds the crimp heights and strip lengths from the makers' documents. Ordering rev T now would build the lid harness with a splice whose maker says nothing about solid wire, and the lid harness is the one that carries 120 V.

## Five sets at $2,163 buys three sets you don't need

NextPCB's quote is $2,023.65 before fees for five of each of the eight cables. That is $1,250 more than B, for sets that would sit in a drawer, on sheets that are a revision behind. The only reason to take it is speed: Gretchen can place it today, with 10–15 working days lead time. The boards don't arrive before 31 Dec anyway, so that speed buys little.

## Building the low-voltage cables yourself saves about $250

The seven low-voltage cables (C02–C09) are $208 per set of NextPCB's price, and their parts cost about $100–130 from main-battery's DigiKey list (MB-33). With the hobby crimp set at about $82, D lands at $630–760. The mains harness stays vendor-built and hipot-tested in D, which is the part where a bad joint is a shock risk rather than a dead signal.

D means a few dozen crimps on Mini-Fit, JST XH and ring terminals with hobby tools, and a pull test on each type. It also means changing your 27 Nov rule, "Chris builds no harness: no crimping, no soldering, no cutting". I'd only pick D if the money matters more than your evenings.

## Building everything is cheapest but drops the mains test

C costs $277–302 for one set, tools included. It loses the vendor's 1500 V hipot test of the lid harness, and it puts the 14 AWG solid mains wiring, the IEC inlet and the PE bond in your hands. I don't recommend it for the mains part.

## What happens after you pick

- **B:** I finish the sheet revision (WAGO on C16, maker crimp values, the box-air NTC on J9), and ask NextPCB and PCBWay to quote two sets. Then I put both quotes in front of you to pay.
- **D:** the same, but quoting only the lid harness (C15–C17), and main-battery trims the DigiKey list to the low-voltage parts.
- **A:** I tell Gretchen to place the rev T order as quoted.
- **C:** main-battery's MB-33 cart is ready to pay.

## Appendix: numbers and sources

| Route | Calculation | US $ |
|---|---|---|
| A | 2,023.65 × 1.05 + 38 | 2,163 |
| B | 2 × 404.73 × 1.05 + 38, up to +250 for a small run (estimate) | 888–1,138 |
| D | 2 × 196.47 × 1.05 + 38 + 100–130 parts + 82 tools, up to +100 small run | 633–763 |
| C | 195–220 cart + 82 tools | 277–302 |

- NextPCB cable quote, Gretchen, 14 Dec 2026, rev T sheets: per-cable prices in /home/claude/pcb-work/nextpcb/cable-quote-1214/.
- DIY cart: main-battery MB-33, 4 Dec 2026, DigiKey list plus the L-com C13 plug and 14 AWG wire; hobby crimp tools CAD 114.95.
- Fee and shipping: 5 % NextPCB payment fee and $37.88 DHL, as on package GE8287098 (15 Dec).
- Estimates: the small-run spread for B and D and the low-voltage parts split for D. Neither has been quoted.
- PCBWay: Taylor had not priced the harnesses as of 16 Dec; the last word was "checking with the components supplier" on 14 Dec.
- Code: lanes/pcb/reports/harness_route.py.
