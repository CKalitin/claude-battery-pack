Current task: OTA (plan phase 8): guard, verify rule, 8 MB 2-slot layout and rollback in; both ESP builds pass
Blockers: none
Next step: /api/ota handler per spec/ota.md prerequisites (guard recheck at commit, close blocked during upload, signing with negative tests, HTTP auth); the bring-up build needs the same partition switch
Last result: OTA guard v2 (min cell 3.20 V instead of SOC, outputs sensed off, E_X2 and BQ DSG refusal), test_ota 31/0; review 1 blockers folded or listed as handler prerequisites
