Current task: none; waiting for the boards and pcb's bench checks
Blockers: none for the work; the pack image waits for the bench checks (bench check 30 on every board: LOAD+ offset)
Next step: Follow bench check 36: if the BQ reads about 3 °C low, pcb adds three offset rows; run gen_otp.py and rebuild. Then item 14 of fw/spec/bringup-fw.md before the 175 A step.
Last result: scope tests dropped (Chris, MB-56): waits lengthened, crash and hang checks are yes/no with an LED; reviewed, all host tests pass, nothing run on hardware (29 Dec)
Idle-ok: waiting for the boards (about 11 January 2027)
