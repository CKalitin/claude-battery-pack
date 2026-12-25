#!/usr/bin/env bash
# Sync and build the ESP32 firmware variants outside /tmp (RAM-backed, shared): off (core off), on (CORE_BENCH, placeholder passwords), bu (bring-up console, no OTP writer).
# buotp = the console WITH the OTP writer (bring-up steps 8 and 9 only). pack = on with the settings of a private file, SETTINGS (default ~/.config/bms-fw/pack.conf, mode 600,
# never in git): one line each for CONFIG_BMS_K1101_FITTED, _LOADP_BLEED, _SHUNT_SIGN, _AP_PASSWORD, _OTA_TOKEN. K1101=1 before the command fits any variant for the inverter relay; folder <variant>-k1101.
# HWD=1 = for a board whose OTP was written with the host-watchdog table (bq76952.md 7.4, only after bench check 23): buotp, on, pack ...; folder <variant>-hwd (with K1101=1: <variant>-hwd-k1101).
# rt = bench reset test; hang, hangint, hangpre = TEST IMAGES that hang by themselves (spec/runtime-safety.md §11). Only built when named.
# Usage: esp/mkbuild.sh [off|on|bu|buotp|pack|rt|hang|hangint|hangpre ...]   (default: off, on, bu). Build folders: ${BMS_BUILD:-~/.cache/bms-fw-build}/<variant>. Run through heavy-run.
set -euo pipefail
FW="$(cd "$(dirname "$0")/.." && pwd)"; B="${BMS_BUILD:-$HOME/.cache/bms-fw-build}"; PIO="${PIO:-$HOME/.venvs/pio312/bin/pio}"
vs=("$@"); [ ${#vs[@]} -eq 0 ] && vs=(off on bu)
rc=0
for v in "${vs[@]}"; do
  d="$B/$v"; [ "${HWD:-0}" = 1 ] && d="$d-hwd"; [ "${K1101:-0}" = 1 ] && d="$d-k1101"
  if [ "$v" = pack ]; then
    S="${SETTINGS:-$HOME/.config/bms-fw/pack.conf}"; no() { echo "$v=REFUSED: $1"; exit 2; }
    [ -f "$S" ] || no "no settings file $S"
    [ "$(stat -c %a "$S")" = 600 ] || no "$S must have mode 600"
    for k in K1101_FITTED LOADP_BLEED SHUNT_SIGN AP_PASSWORD OTA_TOKEN; do [ "$(grep -c "^CONFIG_BMS_$k=" "$S")" = 1 ] || no "BMS_$k missing or doubled in $S"; done
    ! grep -vqE '^CONFIG_BMS_(K1101_FITTED|LOADP_BLEED|SHUNT_SIGN|AP_PASSWORD|OTA_TOKEN)=|^#|^$' "$S" || no "another setting in $S"
    ! grep -q '^[^#]*CHANGE-ME' "$S" || no "placeholder password in $S"
    mkdir -p "$d"; chmod 700 "$d"
  fi
  mkdir -p "$d/src"
  cp "$FW/esp/platformio.ini" "$FW/esp/partitions.csv" "$d/"
  cp "$FW/esp/sdkconfig.defaults" "$d/sdkconfig.defaults"
  case "$v" in
    off) ;;
    on)  echo "CONFIG_BMS_CORE_BENCH=y" >> "$d/sdkconfig.defaults" ;;
    pack) echo "CONFIG_BMS_CORE_BENCH=y" >> "$d/sdkconfig.defaults"; grep '^CONFIG' "$S" >> "$d/sdkconfig.defaults" ;;
    bu)  printf 'CONFIG_BMS_BRINGUP=y\n' >> "$d/sdkconfig.defaults" ;;
    buotp) printf 'CONFIG_BMS_BRINGUP=y\nCONFIG_BMS_BRINGUP_OTP=y\n' >> "$d/sdkconfig.defaults" ;;
    rt)  printf 'CONFIG_BMS_BRINGUP=y\nCONFIG_BMS_RESET_TEST=y\n' >> "$d/sdkconfig.defaults" ;;
    hang)    printf 'CONFIG_BMS_CORE_BENCH=y\nCONFIG_BMS_HANG_TEST=1\n' >> "$d/sdkconfig.defaults" ;;
    hangint) printf 'CONFIG_BMS_CORE_BENCH=y\nCONFIG_BMS_HANG_TEST=2\n' >> "$d/sdkconfig.defaults" ;;
    hangpre) printf 'CONFIG_BMS_CORE_BENCH=y\nCONFIG_BMS_HANG_TEST=3\n' >> "$d/sdkconfig.defaults" ;;
    *) echo "unknown variant $v"; exit 2 ;;
  esac
  if [ "${HWD:-0}" = 1 ]; then echo "CONFIG_BMS_HWD=y" >> "$d/sdkconfig.defaults"; fi
  if [ "${K1101:-0}" = 1 ]; then echo "CONFIG_BMS_K1101_FITTED=y" >> "$d/sdkconfig.defaults"; fi
  printf 'cmake_minimum_required(VERSION 3.16.0)\ninclude($ENV{IDF_PATH}/tools/cmake/project.cmake)\nproject(bms)\n' > "$d/CMakeLists.txt"
  cp "$FW"/esp/main/*.c "$FW"/esp/main/*.h "$FW"/esp/main/CMakeLists.txt "$FW"/esp/main/Kconfig.projbuild "$d/src/"
  find "$FW/selftest" "$FW/core" -maxdepth 1 \( -name '*.c' -o -name '*.h' \) ! -name 'test_*' -exec cp {} "$d/src/" \;
  cp "$FW/../web/dashboard/index.html" "$d/src/index.html"
  # a changed sdkconfig.defaults only takes effect without the generated sdkconfig.<env>,
  # and a changed Kconfig default too (an existing sdkconfig keeps the old value otherwise)
  cat "$d/sdkconfig.defaults" "$d/src/Kconfig.projbuild" > "$d/.defaults.now"
  if [ -f "$d/sdkconfig.bms" ] && ! cmp -s "$d/.defaults.now" "$d/.defaults.last"; then rm -f "$d/sdkconfig.bms"; fi
  mv "$d/.defaults.now" "$d/.defaults.last"
  if (cd "$d" && "$PIO" run > "$d/build.log" 2>&1) && python3 "$FW/esp/check_iram.py" "$d/.pio/build/bms/firmware.elf" >> "$d/build.log" 2>&1; then echo "$(basename "$d")=ok $(grep -h 'Flash:' "$d/build.log" | tail -1)"; else rm -f "$d/.pio/build/bms/firmware.bin"; echo "$(basename "$d")=FAIL (see $d/build.log)"; grep -hE " error:|^FAIL iram|Error" "$d/build.log" | head -5 || true; rc=1; fi
done
exit $rc
