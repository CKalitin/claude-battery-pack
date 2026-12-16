# Firmware updates over Wi-Fi (plan phase 8), draft 1, 2026-12-16

## What it must do
1. Load new firmware over the pack's own Wi-Fi without opening the lid (Chris will update often during bench work).
2. Never brick the board: a new image that crashes, or fails its boot self-test, rolls back to the last good one by itself.
3. Never run an image that isn't ours: only images signed with our key are accepted.
4. Never update while the pack is working: contactor open, charger relay off, no latched fault in progress.
5. Nothing irreversible on the chip without Chris's OK (eFuses).

## Design
| Part | Choice | Why |
|---|---|---|
| Flash layout | 8 MB (ESP32-S3-WROOM-1U-N8, pcb esp32-s3.md): nvs 24 kB, otadata 8 kB, phy 4 kB, **ota_0 3 MB, ota_1 3 MB**, log 64 kB (NVS fault log), spare | Two slots for A/B updates; today's app is 0.87 MB, so 3 MB leaves room for the dashboard and history |
| Rollback | ESP-IDF app rollback (`CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE`). A new image boots as "pending verify"; it marks itself valid only after the boot self-test runs to the end and Wi-Fi is up. A reset before that, or a crash, boots the old image | Requirement 2 |
| Signature | **Signed apps without secure boot** (`CONFIG_SECURE_SIGNED_APPS_NO_SECURE_BOOT`, ECDSA or RSA-3072 key; the app checks each update's signature before switching slots). No eFuse is burned | Requirement 3 without anything irreversible. Full Secure Boot V2 (bootloader verified by the ROM, eFuse key digest) is stronger but **permanent**: it is a separate question for Chris before the pack build |
| Key | Signing key in `~/.config/bms-signing/` on the server, mode 600, never in git; the public key is built into the app | Secrets rule |
| Transport | `POST /api/ota` on the pack's soft-AP, image in the body, streamed into the idle slot; HTTP authentication (phase 8 item) required | WPA2 alone is shared by anyone who joins the AP |
| Guard | Refused unless: core in READY (contactor open), charger relay off, no precharge or self-test running, battery ≥ 20 % ⚠️ (an update reboots; the pack must come back) | Requirement 4 |
| Reboot | After the slot is written and verified: all outputs already low (READY), log "OTA to <version>", restart | A reset holds every output low (hal_esp init) |

## Host-testable part
`selftest/st_ota.{h,c}`: the guard (requirement 4) as a pure function of core state, relay, battery and job flags, and the "mark valid" rule (self-test finished + Wi-Fi up). The ESP glue only calls `esp_ota_*`.

## Open
- ⚠️ Chris: Secure Boot V2 + flash encryption (irreversible eFuses) for the pack build, or signed apps only? To ask once the OTA path works on the bench.
- ⚠️ HTTP authentication scheme (phase 8): token in NVS set over USB, or a password page. Decide with the OTA handler.
- ⚠️ 20 % battery floor for an update: a guess, to tie to the measured boot current.
