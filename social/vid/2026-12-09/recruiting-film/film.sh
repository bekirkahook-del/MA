#!/bin/bash
# film-grade, zero-credit: FLUX stills -> Jake identity pass -> LTX animation -> polish
cd "$(dirname "$0")"
PY=~/.venvs/jv/bin/python; S=/home/user/MA/social/studio
while IFS=$'\t' read -r n still motion <&3; do
  if [ ! -f stills/$n.png ]; then
    $PY $S/flux_stills.py stills/$n.raw.png --prompt "$still" < /dev/null > stills/$n.log 2>&1 && \
    (cd ~/.cache/talk/JoyVASA && $PY $S/jake_face.py $OLDPWD/stills/$n.raw.png $OLDPWD/stills/$n.png < /dev/null >> $OLDPWD/stills/$n.log 2>&1) || echo "FAIL still $n"
    tail -1 stills/$n.log
  fi
  [ -f ltx/$n.mp4 ] || $PY $S/ltx_i2v.py stills/$n.png ltx/$n.mp4 --prompt "Pixar 3D animated feature film shot. $still. $motion. Smooth natural motion, consistent character, cinematic." $([ $n = 01-emails ] && echo "--frames 49") < /dev/null > ltx/$n.log 2>&1 || echo "FAIL ltx $n"
  [ -f ltx/$n-pol.mp4 ] || $PY $S/polish.py ltx/$n.mp4 ltx/$n-pol.mp4 --sr anime --grain 0 --fps 24 --max $([ $n = 01-emails ] && echo 49 || echo 33) < /dev/null > /dev/null 2>&1 || echo "FAIL pol $n"
  echo "done $n"
done 3< ${SHOTS:-shots.tsv}
echo ALLDONE
