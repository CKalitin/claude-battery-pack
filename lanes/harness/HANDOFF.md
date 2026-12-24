# Handoff: harness (24 Dec 2026)
I am `harness`, a main agent of the battery pack project like `main-battery` and `pcb`, and nobody's helper (Chris, 24 Dec: "Youre a main agent for the battery pack project, not just a \"pcb teammate\""). I was called pcb-harness before.
**Goal:** every cable in the pack drawn, quoted, ordered or home-built. I own `lanes/pcb/cables/`, `lanes/pcb/reports/home-build-buy-list.md` and the harness part of `~/private-info/battery/pcb/`.

**Current answer:** 1 set. Ask PCBWay to confirm its price while NextPCB waits.

## Exact next step: Chris's answer on [PCB-30](https://projects.ckalitin.com/i/PCB-30)
Drafts, thread IDs and the C05 drawing to attach: `~/private-info/battery/pcb/harness-order-20261224/README.md`.
- **Send both:** record it with `issue decided`, reply in both threads word for word (`pcbway-confirm.txt`, `nextpcb-wait.txt`) with the C05 PDF, set PCB-30 to `wait`, start `watch-for mail` on both vendors. By 29 Dec, `issue reask` PCB-30 with prices side by side, even if PCBWay is silent.
- **NextPCB now:** send only `nextpcb-chosen.txt`, then show him the total when she answers.
- **Edit or Discuss:** change the drafts, `issue reask`, wait again.

## Prices (USD)
| | 1 set | 2 sets |
|---|---|---|
| NextPCB, 7 cables | 484.86 (≈ 549 delivered ⚠️) | 956.52 (≈ 1,044 ⚠️) |
| PCBWay, 18 Dec | 155.52 with the old C16; 104.64 without | not quoted |
- ⚠️ PCBWay's may be a 5-set rate, with no currency, shipping or lead time given.
- C05 isn't priced by either. No coupon applies, so 31 Dec is not a deadline.

## Cables (sheets rev AB)
- **Released for quotation:** C02, C04 to C09, C16. Vendors hold rev X, and rev Y for C16; both still match AB. C05 is new to them.
- **No production yet:** C06, C09 and C16, because the inverter rises at least 3 mm. C16 may lose its FG wire.
- **Blocked:** C13 and C14. The inverter has 2 contacts per pole and the sheets mate 1. Plan ⚠️: two 10 AWG wires per pole.
- **Don't cut yet:** C10 to C12. The buy list is on hold.
- **Before C05 production:** add a last-tie distance at the relay end.

## Waiting for
- **Chris:** PCB-30, and the continuity test on [MB-52](https://projects.ckalitin.com/i/MB-52). A beep from CN500-1 to DC minus means delete C16's FG wire.
- **main-battery:** new C06, C09 and C16 routes, confirmation that C02 holds, C13 / C14 routes and pack-end ring.
- Then: update `make_sheets.py`, bump REV, rebuild with `--budget --quote`, get a fresh review, send final drawings on his OK.

## Limits
- Never send an email without Chris's OK on that text. Never create or confirm an order, never pay.
- This repo is public: vendor people, mail, order numbers and his private limits stay in `~/private-info/battery/pcb/`. Read `private-decisions.md` there before recommending; never show it to a vendor.
- Lengths come only from main-battery's CAD run. Name the datum with every length.
- `pcb` owns the boards and `lanes/pcb/` STATUS, HANDOFF and decisions. Commit only my own files.

**Running jobs:** none. **Background:** `lanes/pcb/cables/README.md` (history, checks), `maker-rules.md` there.
