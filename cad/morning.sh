#!/bin/bash
# Morning render set: whole-pack, close-ups, ortho; then the views that cut or strip geometry, each in its own Blender run.
cd ~/agents/main-battery/cad; BL=~/.cache/blend/app/blender
C=$(python3 -c "
import re
s=open('render_blender.py').read(); i=s.index('CLOSE = {'); print(' '.join(re.findall(r'^    \"(\w+)\":',s[i:s.index('ORTHO = {',i)],re.M)),'ortho_front ortho_side ortho_top')")
$BL -b -P render_blender.py -- hero rear open harness top module exploded feet corner $C --samples 64 --w 1920 --threads 4 > /tmp/morning.log 2>&1
$BL -b -P render_blender.py -- current current_code --samples 64 --w 1920 --threads 4 >> /tmp/morning.log 2>&1
$BL -b -P render_blender.py -- conv conv_code --samples 64 --w 1920 --threads 4 >> /tmp/morning.log 2>&1
$BL -b -P render_blender.py -- section --samples 64 --w 1920 --threads 4 >> /tmp/morning.log 2>&1
echo MORNINGDONE; grep -c RENDERED /tmp/morning.log
