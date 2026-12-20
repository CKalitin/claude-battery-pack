# One vendor-built harness set may fit your $500; two need a sponsor

One set from a vendor costs about $460–600 landed and two sets about $890–1,140, so two sets fit your $500 cap only if a sponsor covers $390–640.

On 16 Dec you picked vendor-built sets on the updated drawings (B in my first version of this report) and said: "I want most of the cost sponsored, if i pay more than $500 I'm upset." Then you asked whether you could buy just one set. The boards arrive between 31 Dec and 11 Jan, so the harnesses should be ordered this week.

![Landed cost of each harness route against the $500 cap](fig/harness_route.png)

- **One vendor set: about $460–600.** At NextPCB's five-set price it is $463 with fees and shipping, under the cap; small runs often cost more per set, which could push it past $500.
- **Two vendor sets: about $890–1,140.** I still recommend two, because the spare covers a bad crimp or a damaged 120 V lid harness without another 10–15 working days. It needs a sponsor.
- **NextPCB's quote as it stands: $2,163** for five sets on the old drawings. Nobody should buy this.
- **Building the low-voltage cables yourself: about $630–760** for two sets, with the lid harness still vendor-built. That breaks your rule that you build no harness.
- **Building everything: about $280–300**, but then the 120 V lid harness gets no high-voltage test.
- **New since my first version of this report:** you capped your share at $500, so I added the one-set bar. The updated drawings (rev V) also add a temperature-probe cable, which I expect to add $15–25 per set.
- **What would change the answer:** NextPCB's real one- and two-set prices (asked 16 Dec), PCBWay's price, and whether [NextPCB sponsor contact] or [PCBWay sponsor contact] will sponsor.

## Two sets need $390–640 from a sponsor

Two sets at NextPCB's per-set rate come to $888 landed. Small runs usually cost more per set, so I've allowed up to $250 more. To keep your share at $500, a sponsor would have to cover $390–640. NextPCB covered $500 of the boards and PCBWay $200, so either one covering this much is plausible but not certain.

## One set may fit the cap, with no spare

One set is $463 at the five-set rate and up to about $600 if NextPCB charges a small-run premium. Without a spare, a damaged low-voltage cable can be rebuilt from DigiKey parts for $100–130. A damaged lid harness means a re-order and another 10–15 working days.

## The old five-set quote costs $1,275 more

NextPCB's quote of 14 Dec is $2,023.65 before fees for five of each cable, on drawings a revision behind. Landed, that's $1,275 more than two sets ($2,163 against $888), and the three extra sets would sit in a drawer. The updated drawings replace the lid splice with a WAGO 221-412 lever connector, because Molex doesn't say its splice takes solid wire. The lid harness carries 120 V, so that matters.

## Building cables yourself saves money but breaks your rule

The seven low-voltage cables are $208 of NextPCB's $405 per set, and their parts cost about $100–130. With an $82 hobby crimp set, building them yourself while the lid harness stays vendor-built lands at $630–760 for two sets. You set the rule "Chris builds no harness: no crimping, no soldering, no cutting" on 27 Nov. Building everything costs $277–302 but skips the 1500 V test on the lid harness.

## Next: prices at one and two sets

- NextPCB has the updated drawings at one and two sets (asked 16 Dec through its quote tool). Its price comes by email, usually within a working day.
- PCBWay still has the old drawings; the email asking it to quote the new ones, and the sponsor asks to [NextPCB sponsor contact] and [PCBWay sponsor contact], wait on your OK.
- When the prices come in, I'll put a table of your share at one and two sets from each vendor next to this chart.

These are estimates from one five-set quote; the small-run spread is my guess, not a vendor's number.

## Appendix: numbers and sources

| Route | Calculation | US $ |
|---|---|---|
| NextPCB quote, 5 sets | 2,023.65 × 1.05 + 38 | 2,163 |
| Vendor, 2 sets | 2 × 404.73 × 1.05 + 38, up to +250 for a small run (estimate) | 888–1,138 |
| Vendor, 1 set | 404.73 × 1.05 + 38, up to +140 for a small run (estimate) | 463–603 |
| You build the low-voltage cables | 2 × 196.47 × 1.05 + 38 + 100–130 parts + 82 tools, up to +100 small run | 633–763 |
| You build everything | 195–220 cart + 82 tools | 277–302 |

- NextPCB cable quote, [NextPCB support contact], 14 Dec 2026, rev T drawings: /home/claude/pcb-work/nextpcb/cable-quote-1214/.
- DIY cart: main-battery issue MB-33, 4 Dec 2026, DigiKey list plus the L-com C13 plug and 14 AWG wire; hobby crimp tools CAD 114.95.
- Fee and shipping: 5 % NextPCB payment fee and $37.88 DHL, as on package order-4 (15 Dec).
- Estimates: the small-run spread and the low-voltage parts split; the temperature-probe cable's cost. None has been quoted.
- Rev V drawings: lanes/pcb/cables/quote/harness-quote-V.zip; code for the chart: lanes/pcb/reports/harness_route.py.
- Changelog: 16 Dec first version (B recommended); 17 Dec rebuilt to the report model, one-set bar and the $500 cap added after your answer.
