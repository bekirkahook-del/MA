#!/bin/bash
cd "$(dirname "$0")"
for f in 0*.mp4; do
  case $f in *-pol.mp4) continue;; esac
  o=${f%.mp4}-pol.mp4; [ -f "$o" ] && continue
  ~/.venvs/jv/bin/python /home/user/MA/social/studio/polish.py $f $o --sr anime --grain 0 --fps 24 --max $([ "$f" = 01-alarm.mp4 ] && echo 49 || echo 34) > /dev/null 2>&1 && echo "pol $o" || echo "FAIL $o"
done
echo POLDONE
