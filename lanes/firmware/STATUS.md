Current task: none; waiting for the boards and pcb's bench checks
Blockers: none for the work; the pack image waits for the bench checks (bench check 30 on every board: LOAD+ offset)
Next step: Follow bench check 36: if the BQ reads about 3 °C low, pcb adds three offset rows; run gen_otp.py and rebuild. Then item 14 of fw/spec/bringup-fw.md before the 175 A step.
Last result: 2026-12-25: round 6 and the console and page lines for bench checks 23, 28, 35 and 36 are on master; all host, page and planted-fault tests pass. Nothing has run on hardware.
Idle-ok: waiting for the boards (about 11 January 2027) and for Chris's answers
