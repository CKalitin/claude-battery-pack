Current task: OTA (plan phase 8): st_ota guard and verify rule (26/0), 2 x 3 MB slot partition table, rollback glue in main.c; ESP builds queued behind heavy-run
Blockers: none
Next step: confirm the 8 MB builds (queued: another agent holds both heavy-run slots); then /api/ota per spec/ota.md "Before /api/ota ships"
Last result: OTA review 1 folded: no close while a new image is unverified, verify = Wi-Fi up and a request served in 5 min (pack faults no longer roll back), return codes checked; handler prerequisites in spec/ota.md; test_ota 26/0
