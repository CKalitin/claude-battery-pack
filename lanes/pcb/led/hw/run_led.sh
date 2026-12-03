#!/bin/bash
set -o pipefail
cd "$(dirname "$0")"; /usr/bin/python3 led_gen.py 2>&1 | grep -v Debug | tail -12 || { echo GEN FAILED; exit 1; }; /usr/bin/python3 led_fill.py 2>&1 | grep -v Debug; /usr/bin/python3 led_names.py 2>&1 | grep -v Debug | tail -4; /usr/bin/python3 led_silk.py 2>&1 | grep -v Debug; /usr/bin/python3 led_stack.py; /usr/bin/python3 led_silkmin.py 2>&1 | grep -v Debug
true
