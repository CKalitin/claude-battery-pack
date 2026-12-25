# Firmware updates over Wi-Fi (plan phase 8), draft 2, 2026-12-16 (review 1 folded)

## What it must do
1. Load new firmware over the pack's own Wi-Fi without opening the lid (Chris will update often during bench work).
2. Never brick the board: a new image that crashes, or fails its boot self-test, rolls back to the last good one by itself.
3. Never run an image that isn't ours: only images signed with our key are accepted.
4. Never update while the pack is working: contactor open, charger relay off, no latched fault in progress.
5. Nothing irreversible on the chip without Chris's OK (eFuses).

## Design
| Part | Choice | Why |
|---|---|---|
| Flash layout | 8 MB (ESP32-S3-WROOM-1U-N8, pcb esp32-s3.md): nvs 24 kB at 0x9000 (unchanged, so the fault log in NVS survives), otadata 8 kB, phy 4 kB, **ota_0 3 MB, ota_1 3 MB**, about 1.9 MB spare | Two slots for A/B updates; today's app is 0.87 MB, so 3 MB leaves room for the dashboard and history |
| Rollback | ESP-IDF app rollback (`CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE`). A new image boots as "pending verify" and marks itself valid once Wi-Fi is up and it has served an HTTP request (/status or the dashboard's /api/live poll), within 5 min; otherwise it rolls back. A pack fault does not roll back (a fix for that fault must be able to install). While pending, the contactor may not close, so a crash before verify never reboots with it closed. A reset before verify boots the old image | Requirement 2 |
| Signature | **Signed apps without secure boot** (`CONFIG_SECURE_SIGNED_APPS_NO_SECURE_BOOT`, ECDSA or RSA-3072 key; the app checks each update's signature before switching slots). No eFuse is burned | Requirement 3 without anything irreversible. Full Secure Boot V2 (bootloader verified by the ROM, eFuse key digest) is stronger but **permanent**: it is a separate question for Chris before the pack build |
| Key | Signing key in `~/.config/bms-signing/` on the server, mode 600, never in git; the public key is built into the app | Secrets rule |
| Transport | `POST /api/ota` on the pack's soft-AP, image in the body, streamed into the idle slot; HTTP authentication (phase 8 item) required | WPA2 alone is shared by anyone who joins the AP |
| Guard | Refused unless: core in READY (contactor open), charger relay off, no precharge or self-test running, lowest cell ≥ 3.20 V ⚠️ (an update reboots; the pack must come back; cell voltages exist in every build, SOC does not), no E_X2 or active BQ discharge fault, every output off and sensed off | Requirement 4 |
| Reboot | After the slot is written and verified: all outputs already low (READY), log "OTA to <version>", restart | `esp_restart` drops every output first (`safe_off.c`), then resets; `hal_esp` starts with them low |

## Before `/api/ota` ships (review 1 blockers and majors)
- The start also refuses while the 10 ms tick has marked a close that the published core state does not show yet (web-control.md, review 2 m3).
- Re-check the guard just before `esp_ota_set_boot_partition` and `esp_restart`, and block closing for the whole upload (a press during the upload could otherwise close the contactor before the restart).
- Signing: **done 2026-12-16 (host side).** `sdkconfig.defaults` turns on signed apps without secure boot (RSA-3072, verify on update only, no eFuse); the key is in `~/.config/bms-signing/` (mode 600). PlatformIO does not sign, so `esp/sign_fw.sh` signs each OTA image and refuses to finish unless the right key verifies and a wrong-key and an unsigned image are both rejected (run on the core-on build: PASS). ⚠️ Still to prove on the bench: the running app's `esp_ota_end` rejects the wrong-key and unsigned images.
- **Bench images are never signed (2026-12-24):** `sign_fw.sh` refuses the self-test build without the core (`off`), the bring-up console (`bu`, `rt`) and the images that hang on purpose (`hang*`), because the pack itself does not check which variant it is sent. Tested on all seven images. They go on by USB only.
- HTTP authentication; received bytes must equal Content-Length.
- Guard inputs in every build: **done** (min cell 3.20 V instead of SOC; outputs commanded or sensed on; E_X2 or an active BQ discharge fault refuse). Other latched faults do NOT refuse, by decision (review 1 M5): a fix for a fault must be able to install, and with the contactor open a restart is safe.
- Review 2 (2026-12-16): self-test reruns, precharge retries and long-press clears are blocked while an upload runs and an upload never commits while one runs (`s_job`); whole upload ≤ 120 s; the reply is sent after the final check; build token 16-64 characters or OTA is off. ⚠️ Flash erase in `esp_ota_begin` stalls non-IRAM code (the 10 ms loop, ALERT handling) for a moment: acceptable only because the contactor is open.
- USB flashing after an OTA: **closed 2026-12-16.** PlatformIO's espidf builder (platform espressif32, `builder/frameworks/espidf.py` "Process OTA partition and image") generates an empty `ota_data_initial.bin` and adds it to FLASH_EXTRA_IMAGES at the otadata offset, so every USB upload blanks otadata and the bootloader runs the freshly flashed ota_0.

## Host-testable part
`selftest/st_ota.{h,c}`: the guard (requirement 4) as a pure function of core state, relay, battery and job flags, and the "mark valid" rule (Wi-Fi up and a request served, 5 min). The ESP glue only calls `esp_ota_*`.

## Open
- ⚠️ Chris: Secure Boot V2 + flash encryption (irreversible eFuses) for the pack build, or signed apps only? To ask once the OTA path works on the bench.
- ⚠️ HTTP authentication scheme (phase 8): token in NVS set over USB, or a password page. Decide with the OTA handler.
- ⚠️ 3.20 V lowest-cell floor for an update: a guess, to tie to the measured boot current.
