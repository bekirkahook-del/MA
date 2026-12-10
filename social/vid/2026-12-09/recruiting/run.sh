#!/bin/bash
# zero-credit video: our stills -> our LTX animation -> our polish
cd "$(dirname "$0")"
REF=/home/user/MA/social/vid/lib/jake-nyc/01-alarm.png,/home/user/MA/social/vid/lib/jake-nyc/05-salad.png
while IFS=$'\t' read -r n still motion <&3; do
  [ -f stills/$n.png ] || ~/.venvs/jv/bin/python /home/user/MA/social/studio/stills.py stills/$n.png --prompt "$still" --ref $REF $([ $n = 02-coffeechat ] && echo "--face 0.3 --seed 11") < /dev/null > stills/$n.log 2>&1 || echo "FAIL still $n"
  [ -f ltx/$n.mp4 ] || ~/.venvs/jv/bin/python /home/user/MA/social/studio/ltx_i2v.py stills/$n.png ltx/$n.mp4 --prompt "Pixar-style 3D animated film shot. $still. $motion. Smooth natural motion, cinematic." < /dev/null > ltx/$n.log 2>&1 || echo "FAIL ltx $n"
  [ -f ltx/$n-pol.mp4 ] || ~/.venvs/jv/bin/python /home/user/MA/social/studio/polish.py ltx/$n.mp4 ltx/$n-pol.mp4 --sr anime --grain 0 --fps 24 --max $([ $n = 01-emails ] && echo 49 || echo 34) < /dev/null > /dev/null 2>&1 || echo "FAIL pol $n"
  echo "done $n"
done 3< shots.tsv
echo ALLDONE
