#!/bin/bash
set -o pipefail
cd "$(dirname "$0")"; /usr/bin/python3 led_gen.py 2>&1 | grep -v Debug | tail -12 || { echo GEN FAILED; exit 1; }; /usr/bin/python3 led_fill.py 2>&1 | grep -v Debug; /usr/bin/python3 led_names.py 2>&1 | grep -v Debug | tail -4; /usr/bin/python3 led_silk.py 2>&1 | grep -v Debug
kicad-cli pcb drc --severity-all --schematic-parity --format json -o /tmp/led.json led.kicad_pcb | grep Found
python3 -c "
import json,collections
d=json.load(open('/tmp/led.json'));print(collections.Counter(v['type'] for v in d['violations']))
for v in d['violations'][:8]+d['unconnected_items'][:6]: print(v['type'],[(i['description'][:50],round(i['pos']['x']-130,1),round(350.9-i['pos']['y'],1)) for i in v['items']])"
