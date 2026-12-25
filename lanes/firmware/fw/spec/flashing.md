# Flashing the board, and releasing a pack image

Written 24 December 2026 for ops (message 1641). **Never done on a board yet.** Values come from the build (`flasher_args.json`), the image header and `partitions.csv`.

## Chip and USB
- ESP32-S3-WROOM-1U-N8: 8 MB flash, no PSRAM. Its own USB port (USB Serial/JTAG), so no driver chip.
- USB ID 303a:1001 ✓ (esptool `loader.py` and the board file); check with `lsusb`. On Linux it appears as `/dev/ttyACM*`.
- USB alone powers the logic. Flash with **no pack, no bench bank and nothing on the output** connected.

## Files and offsets
Build fresh with `mkbuild.sh`, then all from `~/.cache/bms-fw-build/<variant>/.pio/build/bms/` (or the folder in `BMS_BUILD`):

| Offset | File | Holds |
|---|---|---|
| 0x0 | `bootloader.bin` | bootloader |
| 0x8000 | `partitions.bin` | partition table |
| 0xf000 | `ota_data_initial.bin` | "start the first slot"; needed, or an earlier Wi-Fi update keeps starting from the second slot |
| 0x20000 | `firmware.bin` | the firmware |

Settings: dio, 80 MHz, 8 MB. Not touched by flashing: settings and calibration (0x9000) and history (0x620000).

## Which variant

| Variant | For | On a pack? |
|---|---|---|
| `off` | self-test only, closes nothing | no use |
| `bu` | bring-up console with the OTP command | **never with real cells** |
| `rt` | crashes on command, bench | never |
| `hang`, `hangint`, `hangpre` | hang on purpose, bench | never |
| `on` | the pack firmware | only after the checklist below |

## Steps
`ES=~/.platformio/packages/tool-esptoolpy/esptool.py`, `P=/dev/ttyACM0`, inside the build folder:

1. Right chip and flash size: `python3 $ES --chip esp32s3 -p $P flash_id` must say ESP32-S3 and 8MB.
2. New board only: `python3 $ES --chip esp32s3 -p $P erase_flash`. Never on a calibrated board: it deletes the calibration.
3. Write: `python3 $ES --chip esp32s3 -p $P write_flash --flash_mode dio --flash_freq 80m --flash_size 8MB 0x0 bootloader.bin 0x8000 partitions.bin 0xf000 ota_data_initial.bin 0x20000 firmware.bin`
4. Read back: the same line with `verify_flash` in place of `write_flash`, **before the firmware has run** (in step 3 put `--after no_reset` in front of `write_flash`): the first start may rewrite 0xf000.
5. Reset, open the console on the same port and compare the start text with the variant.

## Bootloader by hand
Normally esptool does this over USB. If the port doesn't appear or keeps vanishing: hold IO0 to GND, touch EN to GND for a moment, let go of EN, then of IO0 (pads IO0, EN, GND on the board). After flashing, touch EN to GND once more, or the board stays in the bootloader. ⚠️ Pad positions: pcb.

## Trying it without our board
Any ESP32-S3 board with 8 MB flash and its USB port wired out can test the USB steps, the web page and Wi-Fi. The self-test fails there (no battery chip), so nothing closes. No such board is on record in this project.

## Checklist: pack image released
Every box needs a date and evidence. **Today: not released.**
- [ ] MB-60 (40 A first, then steps), MB-61, FW-9, FW-10 and FW-11 built, tested and reviewed (decided by ops on 24 December 2026, message 2016; Chris can overrule)
- [ ] Release conditions in `bringup-fw.md`, item 11
- [ ] LOAD+ compared with the sum of the cells, PACK offset stored per board (bench check 30)
- [ ] Opening time after a crash, a hung loop and blocked interrupts measured with a dummy load (bench check 9): within 1 ms, 1.0 s, 0.3 s
- [ ] Bring-up steps and bench checks passed on this very board; OTP written and read back
- [ ] Built from a clean commit on master, commit number written down; `make check` in `sim` and `selftest`, `make` in `hosttest`, page tests, all clean
- [ ] Real Wi-Fi password and website password set at build time, outside git; no "placeholder password" warning at start
- [ ] Only variant `on`; `sign_fw.sh` accepts it (it refuses all others); sha256 of the signed file written down
- [ ] Written, read back, start text checked, self-test passes on the board
