#!/bin/sh
B="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"
cd "$(dirname "$0")"
idle(){ n=0; while [ $n -lt 4 ]; do if tasklist | grep -qi blender.exe; then n=0; else n=$((n+1)); fi; sleep 5; done; }
r(){ idle; "$B" -b --factory-startup -P "$@" 2>&1 | grep -E "^OK|Error|Traceback" ; }
idle; [ -f ../render/interior-night.png ] || r scene_ext.py -- interior 1 1600 192
idle; [ -f ../render/manzara.png ] || r scene_ext.py -- manzara 0 1600 128
for t in 1+1 2+1a 4+1; do idle; [ -f "../render/plan-$t.png" ] || r scene_plan.py -- $t 1600 128; done
echo RESTDONE
