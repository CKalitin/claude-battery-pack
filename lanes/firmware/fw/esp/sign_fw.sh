#!/usr/bin/env bash
# Sign an app image for OTA (spec/ota.md) and prove the signature check both ways before it is ever served.
# usage: sign_fw.sh <firmware.bin> [out.bin]   key: ~/.config/bms-signing/bms_sign.pem (mode 600, never in git)
# needs espsecure.py (esptool 4.x) on PATH or in $ESPSECURE.
set -euo pipefail
IN=${1:?firmware.bin}; OUT=${2:-${IN%.bin}_signed.bin}; K=${BMS_SIGN_KEY:-$HOME/.config/bms-signing/bms_sign.pem}
ES=${ESPSECURE:-espsecure.py}; T=$(mktemp -d); trap 'rm -rf -- "${T:?}"' EXIT
# only pack images may go over Wi-Fi: hang images carry TEST IMAGE (main.c), self-test images without the core "core off: build with", bench consoles the greeting "bringup console (fw" (bringup.c)
[ -s "$IN" ] || { echo "no image: $IN"; exit 2; }
if grep -aqiE 'TEST IMAGE|core off: build with|bringup console \(fw' "$IN"; then echo "REFUSED: $IN is not a pack image, flash it by USB only"; exit 3; fi
[ -r "$K" ] || { echo "no signing key at $K"; exit 2; }
"$ES" sign_data --version 2 --keyfile "$K" -o "$OUT" "$IN" >/dev/null
"$ES" verify_signature --version 2 --keyfile "$K" "$OUT" >/dev/null || { echo "FAIL: signed image does not verify"; exit 1; }
openssl genrsa -out "$T/wrong.pem" 3072 2>/dev/null
"$ES" sign_data --version 2 --keyfile "$T/wrong.pem" -o "$T/wrong.bin" "$IN" >/dev/null
if "$ES" verify_signature --version 2 --keyfile "$K" "$T/wrong.bin" >/dev/null 2>&1; then echo "FAIL: wrong-key image verified"; exit 1; fi
if "$ES" verify_signature --version 2 --keyfile "$K" "$IN" >/dev/null 2>&1; then echo "FAIL: unsigned image verified"; exit 1; fi
echo "signed: $OUT (right key PASS, wrong key rejected, unsigned rejected)"
