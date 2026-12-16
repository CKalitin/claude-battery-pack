Current task: OTA (plan phase 8): /api/ota handler written (token auth, guard at begin, commit and restart, close and self-test blocked during upload, length check); fresh review next
Blockers: none
Next step: fresh review of the handler; fold; then bring-up build to the new layout, then mutation run on st_ota
Last result: /api/ota handler, test_ota 38/0, selftest 184/0, both ESP builds pass (29 % of the 3 MB slot)
