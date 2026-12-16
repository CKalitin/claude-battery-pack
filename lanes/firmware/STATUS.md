Current task: OTA (plan phase 8): st_ota guard and verify rule (26/0), 2 x 3 MB slot partition table, rollback glue in main.c; ESP builds queued behind heavy-run
Blockers: none
Next step: confirm the 8 MB builds (queued: another agent holds both heavy-run slots); then /api/ota per spec/ota.md "Before /api/ota ships"
Last result: OTA guard v2 (min cell 3.20 V instead of SOC, outputs sensed off, E_X2 and BQ DSG refusal), test_ota 31/0; review 1 blockers folded or listed as handler prerequisites
