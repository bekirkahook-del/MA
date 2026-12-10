#!/bin/bash
# free generative clips for the NYC reel: LTX-Video 2B distilled on CPU (~10 min each with refine)
cd "$(dirname "$0")"
while IFS=$'\t' read -r name prompt; do
  [ -f "$name.mp4" ] && continue
  ~/.venvs/jv/bin/python /home/user/MA/social/studio/ltx_i2v.py ../$name.png $name.mp4 --prompt "$prompt" > $name.log 2>&1 && echo "done $name" || echo "FAIL $name"
done < prompts.tsv
echo ALLDONE
