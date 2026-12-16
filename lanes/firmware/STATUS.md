Current task: OTA (plan phase 8): /api/ota handler, review 2 folded; bench proof of the signature rejection still open
Blockers: none
Next step: (lean until midnight per ops) bring-up build to the 2-slot layout; mutation run over st_ota; USB-flash otadata check (spec item 5)
Last result: OTA review 2 folded (no self-test, retry or clear during an upload; upload ≤ 120 s; reply after final check; token 16-64 chars); test_ota 41/0, selftest 184/0, both builds pass
