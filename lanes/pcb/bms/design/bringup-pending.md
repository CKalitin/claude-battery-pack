# Edits waiting for `bringup.md` and `bench-checks.md` (24 Dec 2026)
Held while the reviewer reads ddef4c1a. Apply in one batch with the review's findings, then delete this file. Step numbers stay.

From `firmware` (its message 1674):
- Before every boot, self-test or close attempt: discharge LOAD+ below 1 V and **measure** it. 4.7 mF with 5 kΩ: about 1 min. 470 µF with only R_BLEED 100 k: about 2 min. Without R_BLEED: hold a resistor across by hand, then remove it. Above 1 V, P1 to P3 stay "not tested". Between about 7.4 V and B+ − 2 V at 470 µF a pulse gives a false E_PRE_OPEN.
- Steps 8 to 9 use the OTP console build in one power-up; from step 10 on, the plain bring-up build again (firmware still has to add it).
- After OTP the cell simulator can trip COV (3643 mV) and hold ALERT low, so gated commands are refused. A power cycle clears it but brings the check back; firmware will fix it.
- 21b: B+ 12.8 V, at most 13.2 V; cells 3.00 to 3.60 V; plausible spare flex sensors; shunt frames needed. With 12 Ω instead of the GV14 it reaches CLOSED, then opens with E_DROP after about 2.4 s: the correct result.
- 16c can't be read in the pack build until firmware prints LOAD+ per pulse. Its limits are confirmed at 12.8 V.
- The watchdog test build doesn't exist yet; firmware adds it.

From firmware's 1678 and 1681:
- Step 15 and bench 9: test GV14_EN, PRE_EN1 and CHG_RLY_EN too, through a panic, an `esp_restart` and a core reset. A CPU-only reset does not release the pins (`parts/gv14-driver.md` section 7a).
- New bench rows: BQ host watchdog drives DDSG and DCHG low, and what it does when SPI returns; DDSG and DCHG in CONFIG_UPDATE; +5 V ramp down and +3V3 off with +5 V up; a download started over USB; shunt counter against data when read faster than it converts.

From `harness` (its message 1679):
- Step 22, before J203 goes in: C02 pin 4 to the 2151 inverter stud, pin 6 to node A, pin 2 to its own loose ring, each under 1 Ω, and no steady short between any two pins (pins 4 and 6 see the inverter's input capacitors by then, so that reading can start low and climb). A black ring on the 5191 stud would send pack current through the board's ground and C01.
- Step 19: C01 joins the shunt pigtail by signal, not by number (`cables/pin-check-AH.md` section 2).
