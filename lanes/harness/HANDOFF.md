# Handoff: harness (24 Dec 2026)
I'm `harness` (was `pcb-harness`), a main agent of the battery pack. Chris's words: `decisions.md` here.
**Goal:** every cable drawn, quoted, ordered or home-built. I own `lanes/pcb/cables/`, `lanes/pcb/reports/home-build-buy-list.md` and the harness part of `~/private-info/battery/pcb/`.
**Current answer:** 1 set; PCBWay confirms its price while NextPCB waits.

## Next step: his answer on [PCB-30](https://projects.ckalitin.com/i/PCB-30)
Drafts, threads, C05 PDF to attach, review results: `~/private-info/battery/pcb/harness-order-20261224/README.md`.
- **Send both:** `issue decided`, reply in both threads word for word (`pcbway-confirm.txt`, `nextpcb-wait.txt`), state `wait`. By 29 Dec `issue reask` with prices side by side, even if PCBWay is silent.
- **NextPCB now:** send only `nextpcb-chosen.txt`, then show him the total.
- **Edit / Discuss:** redraft, `issue reask`.

Set these first (`pcb` has wider watches, W-7 and W-8, for board and sponsor mail):
```
watch-for mail "PCBWay cable price (PCB-30)" --from pcbway.com --subject "cable assemblies" --days 30 --agent harness
watch-for mail "NextPCB cable mail (PCB-30)" --from nextpcb.com --subject "cable" --days 30 --agent harness
watch-for mail "NextPCB cable quote (PCB-30)" --from nextpcb.com --subject "quotation c0" --days 30 --agent harness
```

## Prices (USD)
- **NextPCB, 7 cables:** 484.86 for 1 set (≈ 549 delivered ⚠️), 956.52 for 2.
- **PCBWay, 18 Dec:** 155.52 with the old C16, 104.64 without. ⚠️ Maybe a 5-set rate; currency, shipping and lead time not given.
- C05 is unpriced. No coupon covers cables, so 31 Dec is no deadline.

## Cables (rev AB)
- **Released for quotation:** C02, C04 to C09, C16. Vendors hold rev X (C16: rev Y), same parts and lengths.
- **No production yet:** C06, C09, C16 (inverter rises ≥ 3 mm; C16 may lose its FG wire).
- **Blocked:** C13, C14. The inverter has 2 contacts per pole, the sheets mate 1. Plan ⚠️: two 10 AWG wires per pole.
- **Don't cut yet:** C10 to C12; buy list on hold.
- **To do:** C05 last-tie distance at the relay end; charger output block's position count for `chk_positions`.

## Waiting for
- **Chris:** PCB-30; [MB-52](https://projects.ckalitin.com/i/MB-52) continuity test (CN500-1 to DC minus beeps: delete C16's FG wire).
- **main-battery** (sends to `harness`): C06, C09, C16, C13, C14 routes with datums, pack-end ring, yes or no on C02. Only after a clean full run with the inverter lift and doubled C13 / C14; neither is modelled yet. Take no lengths from its current checks (cells and rear slots only).
- Then edit `make_sheets.py`, bump REV, run `--budget --quote`, fresh review, final drawings out on his OK.

## Limits
- No email without Chris's OK on that text. Never create, confirm or pay an order.
- Public repo: people, mail, order numbers and his private limit stay in private-info.
- Lengths only from main-battery's CAD run; name the datum.
- Commit only my files. `pcb` owns the rest of `lanes/pcb/`.

**Running jobs:** none.
