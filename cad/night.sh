#!/bin/bash
# check run, then the morning render set only if the run has 0 interferences
LOG=$HOME/renders/full_run.log
if bash /home/claude/agents/main-battery/cad/full_run.sh /home/claude/agents/main-battery/cad $LOG; then bash /home/claude/agents/main-battery/cad/morning.sh; else echo "RUN NOT CLEAN: no renders started (see run_summary above)"; fi
