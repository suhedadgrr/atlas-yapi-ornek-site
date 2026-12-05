#!/bin/sh
B="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"
cd "$(dirname "$0")"
r(){ "$B" -b --factory-startup -P "$@" 2>&1 | grep -E "^OK|Error|Traceback" ; }
r scene_ext.py -- still 0 1 1600 96 key-day-f1.png
r scene_ext.py -- still 0 96 1600 96 key-day-f96.png
r scene_ext.py -- still 1 96 1600 96 key-night-f96.png
r scene_ext.py -- json 0
r scene_ext.py -- interior 0 1600 192
r scene_ext.py -- interior 1 1600 192
r scene_ext.py -- manzara 0 1600 128
for t in 1+1 2+1a 3+1 4+1; do r scene_plan.py -- $t 1600 128; done
echo ALLDONE
