Current task: corrected ring model and lift-out exemption being checked in a copy (~/.cache/ringfix, logs ~/renders/ringfix.*), then the same edits go into cad/; SendCutSend price from the new DXFs
Blockers: none
Next step: if the copy is clean: apply both edits in cad/, commit outputs, paths and ties, confirm lid lengths and C02 route to harness, live SendCutSend price, lift MB-31, tell ops
Last result: 16:58: independent gap measurement: every gap with a floor passes (docs/reviews/worst-gaps-2026-12-24.md), smallest margin 2.4 mm against 2 across the main fuse. Full check: 1 model clash (ring) and 1 missing exemption (two lid earth leads), assembly PASS
