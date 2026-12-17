Current task: NVS calibration store (plan phase 8): pure part done (st_cal), next the NVS glue and the bring-up console commands
Blockers: none
Next step: imd_r0 waits for the bench IMD ratio; idle timer when FW-4 is answered; meanwhile a bench bring-up checklist for the calibration fields (how to measure each)
Last result: token lockout review folded: a request with no token header is refused without counting (cross-origin posts can't hold the lockout), refusals close the connection, README and api.md state the 16-character assumption; test_ota 47/0, 3 builds pass
