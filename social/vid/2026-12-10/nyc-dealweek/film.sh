#!/bin/bash
# NYC deal week, zero credits: FLUX img2img from our owned NYC stills -> Jake identity -> LTX -> polish
# every heavy step is its own process (15 GB box: a batch process grew until the container restarted)
cd "$(dirname "$0")"
PY=~/.venvs/jv/bin/python; S=/home/user/MA/social/studio
while IFS=$'\t' read -r n motion <&3; do
  if [ ! -f stills/$n.raw.png ]; then
    row=$(grep -P "^stills/$n.raw.png\t" stills.tsv)
    prompt=$(echo "$row" | cut -f2); init=$(echo "$row" | cut -f3); st=$(echo "$row" | cut -f4)
    $PY $S/flux_stills.py stills/$n.raw.png --prompt "$prompt" --init "$init" --strength "$st" < /dev/null > stills/$n.log 2>&1 || echo "FAIL flux $n"
  fi
  if [ ! -f stills/$n.png ]; then
    (cd ~/.cache/talk/JoyVASA && $PY $S/jake_face.py $OLDPWD/stills/$n.raw.png $OLDPWD/stills/$n.png --strength 0.35 < /dev/null 2>/dev/null | tail -1) || echo "FAIL face $n"
  fi
  [ -f ltx/$n.mp4 ] || $PY $S/ltx_i2v.py stills/$n.png ltx/$n.mp4 --prompt "Pixar 3D animated feature film shot in New York. $motion. Smooth natural motion, consistent character, cinematic." < /dev/null > ltx/$n.log 2>&1 || echo "FAIL ltx $n"
  [ -f ltx/$n-pol.mp4 ] || $PY $S/polish.py ltx/$n.mp4 ltx/$n-pol.mp4 --sr anime --grain 0 --fps 24 --max 33 < /dev/null > /dev/null 2>&1 || echo "FAIL pol $n"
  echo "done $n"
done 3< shots.tsv
echo ALLDONE
