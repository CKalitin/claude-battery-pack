# History for the dashboard (2026-12-24)
Code: `core/pc_hist.c` (last 24 h), `core/pc_days.c` (two weeks), `esp/main/hist_esp.c` (locks, flash, clock). Format for the page: `web/api.md`. Display only: no safety decision reads it. ⚠️ Nothing here has run on hardware.

## Requirements
| # | Requirement | Source |
|---|---|---|
| 1 | 24 h at 1 min and 10 min at up to 1 s: charge, current, four pair voltages, five cell temperatures, lowest and highest current in each interval | dashboard sketch, `web/ideas/` |
| 2 | 14 days through a reboot: power every 10 min, Wh out and in, peak power and its time, hours per charge level and per temperature, Wh per power level, sag against current | the same, Analysis page |
| 3 | A load that switches between 0 and 340 W is drawn as levels at 0 and 340 W, never as a line at 150 W, also when it switches several times a minute | Chris, 2026-12-24: "it all just averages out to something that doesn't look quite accurate we need a really solid solution here because this is decreasing data ink you're averaging over important data" |
| 4 | Time the pack was off, or had no readings, shows as a gap | brief |
| 5 | No flash write near the safety path, no waiting in the 10 ms core tick | `esp/main/ledger_nvs.c`, `main.c` core_tick |

## Budget
| What | Value | Source |
|---|---|---|
| Module | ESP32-S3-WROOM-1U-N8: 8 MB flash, no PSRAM | `spec/interface.md:39`, `lanes/pcb/bms/design/parts/esp32-s3.md:1` |
| Flash used by partitions | up to 0x620000; 1.9 MB behind it was free | `fw/esp/partitions.csv` |
| App size before this change | 945,765 B of a 3 MB slot | build log, core on, 2026-12-24 06:22 |
| Static RAM before | 78,056 B, of which history 24,104 B (16 B a point; the old "18 kB, 12 B a point" was wrong) | the same build, `nm` |
| Data RAM segment | 341,760 B, of which 165,864 B taken (87,808 B by code in RAM) | linker map of that build |
| Flash writers today | fault log (also one "dealt with" entry after a fault, at rest only), calibration, energy record (at most every 10 min), all in NVS (24 kB); firmware update | `log_nvs.c`, `cal_nvs.c`, `ledger_nvs.c`, `web.c` |
| Sector erase | typ. 70 ms, max 500 ms; 100,000 cycles; 20 years retention | module datasheet v1.8, flash table |

**New RAM: 90,072 B static, 66 kB more than before** (measured on the compiled object). Free heap at boot is then about 199 kB, calculated: 110 kB left in the data segment, plus about 57 kB and 32 kB that ESP-IDF adds after start-up (`heap/port/esp32s3/memory_layout.c`). Wi-Fi, TCP and the web server come out of that. ⚠️ Free heap has never been measured on a board; print `esp_get_minimum_free_heap_size()` with two phones connected. If it is short, `PC_DAYS_QUEUE` (48 B each) and the 1 s ring (28 B a second) are the two sizes to cut.

## How a switching load is kept
Each interval is sorted, at every 10 ms sample, into up to 8 groups of similar current. At its end they are split into a **low and a high level**. Stored: mean current of each level, share of time at the high one, the four pair voltages at each level, the number of switches, and the true lowest and highest current.
- `low + (high − low) × share` is the mean current, exact for any load. The levels themselves are exact for a load with two levels. With three or more, each side is the mean of its levels; lowest and highest current then show that there is more.
- Voltages count for a level only from 0.3 s after a change, because the voltage chip scans up to 189 ms late (`sim/README.md`). A level never held that long has no voltage of its own (marked missing). If neither was, both hold the plain mean.
- A switch is a change of more than 2 A held for 50 ms. Changes the same way within 1 s are one ramp, so a soft start counts once and a charge taper not at all.
- What is lost: the moments of the switches inside a minute older than 10 min. With one switch in the minute, the share and the neighbouring minutes give it back.

### Options compared
RAM for 24 h at 1 min. Events are 12 B (time step, current, four voltages); two per period.

| Option | RAM | 24 h answer | 0 / 340 W |
|---|---|---|---|
| Mean, lowest, highest (first draft) | 37 kB | 37 kB | the share follows from the mean, but no voltage per level |
| (a) plus pair voltages at the lowest and highest sample | 49 kB | 49 kB | share = (mean − low) / (high − low), exact only for two levels **and** no inrush: one 20 ms inrush of 90 A in the minute turns 50 % into 14 % |
| (b) store on change, cap 48 kB (4,000 events) | 48 kB | up to 48 kB | exact, but it reaches back 24 h only for periods over 43 s: 11 h at 20 s, 1.1 h at 2 s. Uncapped, a day needs 1,037 kB at 2 s, 104 kB at 20 s, 11.5 kB at 3 min, 3.5 kB at 10 min |
| (c) both | 97 kB | up to 97 kB | exact while the events last, then (a) |
| **Chosen: (a) with measured levels, share and switch count, and 1 s rows for the last 10 min** | 58 + 17 kB | 58 kB | both levels, share, energy and sag at every period tested, for all 24 h |

Chosen because its size doesn't depend on the load. (b) fails for exactly the load Chris described. (c) adds 48 kB to recover moments that are under one pixel wide in the 24 h view.

Tested, one hour of 0 / 340 W with ±0.2 A noise and voltages 190 ms late, periods 2 s, 20 s, 3 min and 10 min (and 3 s on, 17 s off): levels within 0.3 A, share of time and energy within 0.5 %, sag of every pair within 1 mV, every switch counted within 1. The 1 s rows hold the levels within 0.5 A. The 10 min records return the same levels, voltages, share, energy, switches and full peak power for the four periods, tested without noise or delay.

## Two weeks
One 48 B record every 10 min of time since boot; layout in `core/pc_days.h`. Every chart is computed from it by the page:

| Chart | From |
|---|---|
| Landscape, typical day | energy ÷ covered seconds; levels, share and switches for a switching load |
| Each day | sum of energy out, in, with the measured time beside it |
| Peak | highest power over 0.5 s, and its time: no inrush spike, yet a load on for 1 s counts in full |
| Hours per charge level, per temperature | covered seconds of each record at its mean charge, hottest cell; the rest is "not known" |
| Wh per power level | 11 levels of 50 W, sorted at every 10 ms sample, so switching isn't averaged |
| Resistance | current and pack voltage at the two levels: slope = (V low − V high) ÷ (I high − I low). It needs no open-circuit voltage, which the pack can't know. ⚠️ Slow switching includes more of the cells' slow response than fast switching, so compare records with similar switch counts |

- **Covered seconds** (`cov_s`) count exactly the time the energy was integrated over: current and voltage both good, samples at most 2 s apart. A record with the shunt or the voltages missing for 5 min says 300, not 600. The energy is never filled in or scaled up; what the page must do with it is in `web/api.md`. Charge and temperature have no coverage of their own: without the shunt the charge estimate becomes unknown too, until the next full charge or long rest, and the record then holds the mean of the part where it was known. Temperature hours lose the time without shunt to "not known": incomplete, not wrong.
- **Log:** new partition `hist`, 128 kB, 32 sectors of 85 records, written in a ring. It always holds at least 18 days. A record with a wrong checksum (half written, worn) is skipped. If the log wraps into its oldest sector while an answer is being sent, only the rest of that sector is missing from the answer.
- **Wear:** 144 records a day are 6.9 kB and 1.7 sector erases a day over 32 sectors: one erase per sector every 19 days, 100,000 cycles after about 5,200 years. Switching the pack off adds one record each time.
- **When it writes:** only in READY with every output off and no firmware update running, the rule of the energy record, never in the same tick as the energy record, and only after the lid button has been up and untouched for 1 s. One job per 10 ms tick:
  - a write of one record (48 B, two flash pages at most, about 1 ms ⚠️ bench). A full queue takes 288 ticks, about 3 s. One at a time, because a record that reads back wrong is written again further on: with several in one write, the good second copy would come after newer records and be skipped.
  - an erase, typ. 70 ms, max 500 ms, about every 14 h of records. The main loop sees nothing meanwhile, so it counts as activity, like a self-test (`s_jobs`, web-control.md rule 6): a press that begins in it or within 1 s after it doesn't close the pack, and a website code that was open then is refused.
- **If the flash fails** four times in a row, nothing more is written until the next boot. What is in flash can still be read, new records stay in RAM, and the answer says so (`web/api.md`).
- **What runs in every 10 ms tick:** adding one sample to three sums, no flash, no wait: if the web task holds the lock, the sample is skipped. The main task runs at priority 6, above the web server (5), so making an answer (thousands of checksums, about 60 ms at a stretch, estimate) can't hold up the tick. Once a minute one row, every 10 min one record with its checksum; copies are 40 to 48 B. After a stop of the loop, one empty row per missed second (28 B) or minute. ⚠️ Times are read from the code, not measured.
- **While the contactor is closed or the pack charges** records wait in RAM, 2 days at most; after that the oldest are lost and show as a gap. They survive a watchdog or crash reset (RAM that isn't cleared, checked by checksum ⚠️ bench), not a power loss.
- **Lost at a sudden power loss:** everything since the outputs were last off. At a crash: the unfinished record, up to 10 min. At a normal switch-off: nothing. The 24 h rows are RAM only and start empty at each boot; the page can fill older time from the 10 min records.

## Slow phones
One web task serves everyone, also a website open. A history answer or the dashboard page (`index.html`) that isn't out after 15 s is cut off (`SEND_S` in `web.c`), and the browser sees a failed load, not a short one. **Known limit: the 15 s are not strict.** They are checked between chunks. The server's 5 s send timeout starts again after every bit of progress, so a phone that takes a few bytes every few seconds can stretch the 1 kB chunk being sent well past that.
Calculated: two dated weeks are 97 kB and need 6.5 kB/s. The most the pack can send is 144 kB (the whole log and queue, all undated) and needs 9.6 kB/s. TCP sends at most 5,760 B per round trip here, so 144 kB fits up to a round trip of 0.6 s. Phones saving power answer in about 0.1 to 0.3 s: 2.5 to 7.5 s. ⚠️ bench.
**Why 15 s for the page too:** it is 80 kB, 14 round trips. At 0.3 s each it takes 4.2 s, which leaves about 11 s for lost packets; the limit is reached at 5.3 kB/s or a round trip of 1.1 s. That is less than the two weeks need, so a phone that can read the history can load the page. A longer limit would only help phones that can't use the page afterwards, and would keep a website open waiting longer.

What else can hold the web task (read from the code, 2026-12-24):
| Answer or request | Limit |
|---|---|
| `/status`, `/log`, `/api/live`, replies of control and self-test | none in total, but at most 4 kB: they fit in the 5.7 kB send buffer, so the task normally doesn't wait for the phone. With older data still unsent: 5 s without progress |
| Any request: header, and the short body of a control request | 5 s without data, no limit in total: a client that sends a few bytes every 4 s holds the task. It has to be on the pack's Wi-Fi. Open |
| Website close, open, clear | the wait for the main loop has its own time limit (`wc_poll`) |
| Refused request | 0.3 s more; a refused update with the right password 10 s |
| Firmware update | 25 s without data, 120 s for the upload; erasing the slot before it and checking the image after it come on top. Nothing else is answered meanwhile, so both phones show old values. The contactor is open during an update |

## Time
The firmware knows only the time since boot: it is its own Wi-Fi network without internet, so no NTP, and the board has no clock chip.
- The page sends its own time with each history request (`now=`). Earlier than 2026-12-01 or later than 2100 is refused.
- Records keep the time since boot and a boot number. The clock is only an offset, so it can't reorder or stretch anything. Learned late, it dates the whole boot, including records already in flash. The last time sent wins, so a right phone corrects a wrong one.
- A boot no browser visited stays undated (`unix_s` 0), in its place between its neighbours: usable for the level and temperature charts, not for the calendar.
- If a boot would end after a later one began, one clock was wrong. The later one is believed and the earlier boot loses its date.
- A reset without power loss should keep the chip's clock running ⚠️ bench.
- **Known limit: the boot number can repeat.** It comes from the newest stored record. If the power is lost before a boot stored its first one, the next boot gets the same number. No stored record is affected, because that boot left none. The page takes a smaller time since boot as a restart too. Not noticed: the same number again with a time since boot already past the old one, after a longer outage with the page left open; reloading the page cures it.
- Anyone on the pack's Wi-Fi can send a wrong time. It changes dates on the page, nothing else, and causes no extra flash write.

## Other options that lost
| Option | Why not |
|---|---|
| Records in NVS | 24 kB in all, shared with the fault log; 14 days need 97 kB |
| File system (LittleFS, SPIFFS) | another library, and it erases when it likes, not when the outputs are off |
| Writing while the contactor is closed | a write stops both cores, an erase for up to 500 ms, during which no trip works |
| 14 days in RAM | 97 kB more, and lost at every power-off |
| Separate daily histograms | all of them follow from the records |
| JSON for the new data | about 130 kB for 24 h (estimate) against 58 kB, and slower to make. Delta coding saves more but needs a decoder; `Int16Array` reads the rows as they are |

## Tests
`make test_hist test_days && python3 test_hist.py && ./test_days` in `fw/sim`. `mutate_hist.py` holds the mutants; run it through `heavy-run`.
2026-12-24, after the independent review: `test_hist` 64 checks, `test_hist.py` 7, `test_days` 259, page tests 206, 0 failures. 81 mutants, all caught in one full run. ESP builds: off 970,957 B, core on 997,405 B, bring-up 990,885 B of the 3 MB slot; static RAM 128,544, 144,056 and 130,992 B.

## Open
- ⚠️ The new partition needs one flash over USB. An update over Wi-Fi doesn't change the partition table; without the partition the history works from RAM only and says so on the console.
- ⚠️ Bench: longest gap between two 10 ms ticks while two phones load history; minimum free heap, and the stack margin of the main task and of the web task, with Wi-Fi, two pages open and an update; time of one record write, one erase, one NVS save and one two-week answer over weak Wi-Fi; switch-off with a full queue after 2 days closed (how long it takes, and no watchdog reset); shunt noise against the 2 A band; delay of the pair voltages against 0.3 s; RAM and clock through a watchdog reset.
- Delete the old JSON format (`pc_hist_json`, about 45 lines) once the new page is in.
- For Chris: is losing records beyond 2 days of uninterrupted closed contactor acceptable? More costs 6.9 kB of RAM a day.
