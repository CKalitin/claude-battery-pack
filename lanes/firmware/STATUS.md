Current task: OTA (plan phase 8): guard, verify rule, 8 MB 2-slot layout and rollback in; both ESP builds pass
Blockers: none
Next step: /api/ota handler (guard recheck at commit, close blocked during upload, HTTP auth, length check); bring-up build to the new layout
Last result: OTA signing: signed apps on (no eFuse), dev key in ~/.config/bms-signing, esp/sign_fw.sh signs and proves wrong-key and unsigned images are rejected (PASS); both ESP builds pass with the 8 MB 2-slot layout
