#!/bin/bash
# bestof: every shot gets N stills and K animated takes; shotscore.py keeps the best, the rest are thrown away.
#   bash social/studio/bestof.sh <project_dir> <shots.tsv>
# shots.tsv: name <TAB> still prompt <TAB> init still (or empty) <TAB> strengths "0.65,0.75,0.85" <TAB> motion prompt
# Each heavy step is its own process (15 GB box). Output: stills/<name>.png, ltx/<name>.mp4, ltx/<name>-pol.mp4,
# scores in <name>.scores.json. Takes: ~20 min of stills + ~15 min of takes per shot.
cd "$1" || exit 1
PY=~/.venvs/jv/bin/python; S=/home/user/MA/social/studio; JV=~/.cache/talk/JoyVASA
mkdir -p stills ltx cand
while IFS=$'\t' read -r n prompt init strengths motion <&3; do
  [ -z "$n" ] && continue
  if [ ! -f stills/$n.png ]; then
    k=0; c=()
    for st in ${strengths//,/ }; do
      k=$((k+1)); raw=cand/$n-s$k.raw.png; out=cand/$n-s$k.png
      if [ ! -f $out ]; then
        if [ -n "$init" ]; then
          $PY $S/flux_stills.py $raw --prompt "$prompt" --init "$init" --strength $st --seed $k < /dev/null > cand/$n-s$k.log 2>&1
        else
          $PY $S/flux_stills.py $raw --prompt "$prompt" --seed $k < /dev/null > cand/$n-s$k.log 2>&1
        fi
        (cd $JV && $PY $S/jake_face.py $OLDPWD/$raw $OLDPWD/$out --strength 0.35 < /dev/null 2>/dev/null | tail -1) >> cand/$n-s$k.log
      fi
      [ -f $out ] && c+=($PWD/$out)
    done
    best=$(cd $JV && $PY $S/shotscore.py --prompt "$prompt" "${c[@]}" < /dev/null 2>/dev/null | tee $OLDPWD/$n.stills.scores | grep '^BEST' | sed 's/^BEST //' | $PY -c "import json,sys; print(json.load(sys.stdin)['file'])")
    [ -n "$best" ] && cp cand/$best stills/$n.png && echo "still $n <- $best" || echo "FAIL still $n"
  fi
  if [ ! -f ltx/$n.mp4 ]; then
    t=()
    for seed in 7 21; do
      o=cand/$n-t$seed.mp4
      [ -f $o ] || $PY $S/ltx_i2v.py stills/$n.png $o --seed $seed --prompt "Pixar 3D animated feature film shot in New York. $prompt. $motion. Smooth natural motion, consistent character, cinematic." < /dev/null > cand/$n-t$seed.log 2>&1
      [ -f $o ] && t+=($PWD/$o)
    done
    best=$(cd $JV && $PY $S/shotscore.py --video --prompt "$prompt" "${t[@]}" < /dev/null 2>/dev/null | tee $OLDPWD/$n.takes.scores | grep '^BEST' | sed 's/^BEST //' | $PY -c "import json,sys; print(json.load(sys.stdin)['file'])")
    [ -n "$best" ] && cp cand/$best ltx/$n.mp4 && echo "take $n <- $best" || echo "FAIL take $n"
  fi
  [ -f ltx/$n-pol.mp4 ] || $PY $S/polish.py ltx/$n.mp4 ltx/$n-pol.mp4 --sr anime --grain 0 --fps 24 --max 33 < /dev/null > /dev/null 2>&1 || echo "FAIL pol $n"
  echo "done $n"
done 3< "$2"
echo ALLDONE
