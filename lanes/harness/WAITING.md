# Waiting for

Written by `watch-for` from the live list; don't edit. Each line can be set up again with the command below it. Times are Mountain.

- **W-23** PCBWay cable price (PCB-30), until 2027-01-22
  - `watch-for mail 'PCBWay cable price (PCB-30)' --from pcbway.com --subject 'cable assemblies'`
- **W-24** NextPCB cable mail (PCB-30), until 2027-01-22
  - `watch-for mail 'NextPCB cable mail (PCB-30)' --from nextpcb.com --subject cable`
- **W-25** NextPCB cable quote (PCB-30), until 2027-01-22
  - `watch-for mail 'NextPCB cable quote (PCB-30)' --from nextpcb.com --subject 'quotation c0'`
- **W-27** PCBWay sponsorship mail (Liam), until 2027-01-22 (one person's address, not saved here)
  - `watch-for mail 'PCBWay sponsorship mail (Liam)' --from pcbway.com`
- **W-31** PCB-30: reask Chris with the PCBWay and NextPCB cable prices side by side; draft the promised mail to NextPCB
  - `watch-for time 'PCB-30: reask Chris with the PCBWay and NextPCB cable prices side by side; draft the promised mail to NextPCB' --at '2026-12-28 09:00'`
- **W-39** final-mech and final-build should be done: check main-battery's result, update cable drawings if one changed, then post on PCB-30 that they match the reviewed model
  - `watch-for time 'final-mech and final-build should be done: check main-battery'"'"'s result, update cable drawings if one changed, then post on PCB-30 that they match the reviewed model' --at '2026-12-24 05:15'`
