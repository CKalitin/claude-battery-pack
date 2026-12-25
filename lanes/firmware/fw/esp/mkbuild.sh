#!/usr/bin/env bash
# Sync and build the three ESP32 firmware variants outside /tmp (RAM-backed, shared): off (core off), on (CORE_BENCH), bu (bring-up + OTP).
# rt = bench reset test; hang, hangint, hangpre = TEST IMAGES that hang by themselves (spec/runtime-safety.md §11). Only built when named.
# Usage: esp/mkbuild.sh [off|on|bu|rt|hang|hangint|hangpre ...]   (default: off, on, bu). Build folders: ${BMS_BUILD:-~/.cache/bms-fw-build}/<variant>. Run through heavy-run.
set -euo pipefail
FW="$(cd "$(dirname "$0")/.." && pwd)"; B="${BMS_BUILD:-$HOME/.cache/bms-fw-build}"; PIO="${PIO:-$HOME/.venvs/pio312/bin/pio}"
vs=("$@"); [ ${#vs[@]} -eq 0 ] && vs=(off on bu)
rc=0
for v in "${vs[@]}"; do
  d="$B/$v"; mkdir -p "$d/src"
  cp "$FW/esp/platformio.ini" "$FW/esp/partitions.csv" "$d/"
  cp "$FW/esp/sdkconfig.defaults" "$d/sdkconfig.defaults"
  case "$v" in
    off) ;;
    on)  echo "CONFIG_BMS_CORE_BENCH=y" >> "$d/sdkconfig.defaults" ;;
    bu)  printf 'CONFIG_BMS_BRINGUP=y\nCONFIG_BMS_BRINGUP_OTP=y\n' >> "$d/sdkconfig.defaults" ;;
    rt)  printf 'CONFIG_BMS_BRINGUP=y\nCONFIG_BMS_RESET_TEST=y\n' >> "$d/sdkconfig.defaults" ;;
    hang)    printf 'CONFIG_BMS_CORE_BENCH=y\nCONFIG_BMS_HANG_TEST=1\n' >> "$d/sdkconfig.defaults" ;;
    hangint) printf 'CONFIG_BMS_CORE_BENCH=y\nCONFIG_BMS_HANG_TEST=2\n' >> "$d/sdkconfig.defaults" ;;
    hangpre) printf 'CONFIG_BMS_CORE_BENCH=y\nCONFIG_BMS_HANG_TEST=3\n' >> "$d/sdkconfig.defaults" ;;
    *) echo "unknown variant $v"; exit 2 ;;
  esac
  printf 'cmake_minimum_required(VERSION 3.16.0)\ninclude($ENV{IDF_PATH}/tools/cmake/project.cmake)\nproject(bms)\n' > "$d/CMakeLists.txt"
  cp "$FW"/esp/main/*.c "$FW"/esp/main/*.h "$FW"/esp/main/CMakeLists.txt "$FW"/esp/main/Kconfig.projbuild "$d/src/"
  find "$FW/selftest" "$FW/core" -maxdepth 1 \( -name '*.c' -o -name '*.h' \) ! -name 'test_*' -exec cp {} "$d/src/" \;
  cp "$FW/../web/dashboard/index.html" "$d/src/index.html"
  # a changed sdkconfig.defaults only takes effect without the generated sdkconfig.<env>,
  # and a changed Kconfig default too (an existing sdkconfig keeps the old value otherwise)
  cat "$d/sdkconfig.defaults" "$d/src/Kconfig.projbuild" > "$d/.defaults.now"
  if [ -f "$d/sdkconfig.bms" ] && ! cmp -s "$d/.defaults.now" "$d/.defaults.last"; then rm -f "$d/sdkconfig.bms"; fi
  mv "$d/.defaults.now" "$d/.defaults.last"
  if (cd "$d" && "$PIO" run > "$d/build.log" 2>&1) && python3 "$FW/esp/check_iram.py" "$d/.pio/build/bms/firmware.elf" >> "$d/build.log" 2>&1; then echo "$v=ok $(grep -h 'Flash:' "$d/build.log" | tail -1)"; else rm -f "$d/.pio/build/bms/firmware.bin"; echo "$v=FAIL (see $d/build.log)"; grep -hE " error:|^FAIL iram|Error" "$d/build.log" | head -5 || true; rc=1; fi
done
exit $rc
