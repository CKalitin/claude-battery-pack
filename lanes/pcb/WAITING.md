# Waiting for

Written by `watch-for` from the live list; don't edit. Each line can be set up again with the command below it. Times are Mountain.

- **W-28** PCBWay about the BMS order, until 2027-01-22
  - `watch-for mail 'PCBWay about the BMS order' --from pcbway.com --subject order`
- **W-29** PCBWay question about a board, until 2027-01-22
  - `watch-for mail 'PCBWay question about a board' --from pcbway.com --subject question`
- **W-46** Teensy replacement: seller's answer, tell Chris, until 2027-01-11
  - `watch-for mail 'Teensy replacement: seller'"'"'s answer, tell Chris' --from marketplace.amazon.ca`
- **W-47** Teensy replacement: 48 h are over, if the seller hasn't answered tell Chris to reopen the Amazon chat
  - `watch-for time 'Teensy replacement: 48 h are over, if the seller hasn'"'"'t answered tell Chris to reopen the Amazon chat' --at '2026-12-30 17:49'`
