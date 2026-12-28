#!/usr/bin/env bash
# What mkbuild.sh sets per variant, without building (PIO is a stub), and that sign_fw.sh takes nothing but the pack build. usage: esp/test_mkbuild.sh
set -uo pipefail
H="$(cd "$(dirname "$0")" && pwd)"; T=$(mktemp -d); trap 'rm -rf -- "${T:?}"' EXIT; bad=0; n=0
t() { n=$((n + 1)); if ! eval "$2"; then echo "FAIL $1"; bad=$((bad + 1)); fi; }
mk() { env BMS_BUILD="$T/b" PIO=/bin/false "$@" > "$T/out" 2>&1; }   # PIO fails at once: only the settings are made
has() { grep -qx "$2" "$T/b/$1/sdkconfig.defaults" 2>/dev/null; }
mk bash "$H/mkbuild.sh" bu buotp rt on
t "bu: console without the OTP writer" 'has bu CONFIG_BMS_BRINGUP=y && ! has bu CONFIG_BMS_BRINGUP_OTP=y'
t "buotp: with it" 'has buotp CONFIG_BMS_BRINGUP=y && has buotp CONFIG_BMS_BRINGUP_OTP=y'
t "no K1101 unless asked" '! grep -rq "K1101_FITTED=y" "$T/b" --include=sdkconfig.defaults'
mk env K1101=1 bash "$H/mkbuild.sh" bu buotp rt
for v in bu buotp rt; do t "$v-k1101: own folder, option set" "has $v-k1101 CONFIG_BMS_K1101_FITTED=y && has $v-k1101 CONFIG_BMS_BRINGUP=y && ! has $v CONFIG_BMS_K1101_FITTED=y"; done
t "rt-k1101 still crashes on command" 'has rt-k1101 CONFIG_BMS_RESET_TEST=y'
mk env HWD=1 bash "$H/mkbuild.sh" buotp; t "HWD=1: own folder, own table" 'has buotp-hwd CONFIG_BMS_HWD=y && has buotp-hwd CONFIG_BMS_BRINGUP_OTP=y && ! has buotp CONFIG_BMS_HWD=y'
mk env HWD=1 K1101=1 bash "$H/mkbuild.sh" on; t "HWD=1 K1101=1: both in the name" 'has on-hwd-k1101 CONFIG_BMS_HWD=y && has on-hwd-k1101 CONFIG_BMS_K1101_FITTED=y'
mk env HWD=0 bash "$H/mkbuild.sh" on; t "HWD=0: not set" '! has on CONFIG_BMS_HWD=y'
F="$T/pack.conf"; good() { printf '# test values, invented\nCONFIG_BMS_K1101_FITTED=y\nCONFIG_BMS_LOADP_BLEED=n\nCONFIG_BMS_SHUNT_SIGN=-1\nCONFIG_BMS_AP_PASSWORD="not-a-real-one"\nCONFIG_BMS_OTA_TOKEN="not-a-real-token-1"\n' > "$F"; chmod 600 "$F"; }
pk() { rm -rf -- "$T/b/pack"; mk env SETTINGS="$F" bash "$H/mkbuild.sh" pack; }
good; pk
t "pack: core and the private settings" 'has pack CONFIG_BMS_CORE_BENCH=y && has pack CONFIG_BMS_K1101_FITTED=y && has pack CONFIG_BMS_SHUNT_SIGN=-1'
t "pack: nobody else reads the folder" '[ "$(stat -c %a "$T/b/pack")" = 700 ]'
t "pack: passwords not printed" '! grep -q "not-a-real" "$T/out"'
chmod 644 "$F"; pk; t "readable by others: refused" '[ ! -e "$T/b/pack/sdkconfig.defaults" ]'
rm "$F"; pk; t "no settings file: refused" '[ ! -e "$T/b/pack/sdkconfig.defaults" ]'
for k in K1101_FITTED LOADP_BLEED SHUNT_SIGN AP_PASSWORD OTA_TOKEN; do good; sed -i "/$k/d" "$F"; pk; t "$k missing: refused" '[ ! -e "$T/b/pack/sdkconfig.defaults" ] && grep -q '"$k"' "$T/out"'; done
good; sed -i 's/not-a-real-token-1/CHANGE-ME-ota-token/' "$F"; pk; t "placeholder password: refused" '[ ! -e "$T/b/pack/sdkconfig.defaults" ]'
good; echo 'CONFIG_BMS_HANG_TEST=1' >> "$F"; pk; t "any other setting: refused" '[ ! -e "$T/b/pack/sdkconfig.defaults" ]'
# built images, when there are any: BMS_IMAGES=<build folder>
for v in ${BMS_IMAGES:+$(ls "$BMS_IMAGES")}; do f="$BMS_IMAGES/$v/.pio/build/bms/firmware.bin"; [ -s "$f" ] || continue
  BMS_SIGN_KEY=/nonexistent bash "$H/sign_fw.sh" "$f" "$T/s.bin" > "$T/out" 2>&1; rc=$?
  case "$v" in on*|pack*) t "$v: gets past the refusal" "[ $rc = 2 ] && grep -q 'no signing key' '$T/out'" ;; *) t "$v: not signed" "[ $rc = 3 ]" ;; esac
  case "$v" in buotp*) t "$v: has the OTP writer" "grep -aq 'OTP_WRITE: ' '$f'" ;; *) t "$v: no OTP writer inside" "! grep -aq 'OTP_WRITE: ' '$f'" ;; esac
  echo "  image $v: $(head -1 "$T/out" | cut -c1-60)"; done
echo "mkbuild: $n checks, $bad failures"; [ $bad = 0 ]
