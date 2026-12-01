#!/bin/bash
# check run, then the morning render set only if the run has 0 interferences
bash /tmp/flex2.sh > /tmp/flex2.log 2>&1
if grep -q "interferences: none" /tmp/flex2.log; then bash /home/claude/agents/main-battery/cad/morning.sh; else echo "RUN NOT CLEAN: no renders started"; fi
