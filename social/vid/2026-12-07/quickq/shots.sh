#!/bin/sh
# render every still shot (local, 0 credits)
S=../../../studio/still2motion.py
r(){ python3 $S stills/$1.png shots/$2.mp4 --dur $3 --move $4 $5 >/dev/null 2>&1 && echo "ok $2" || echo "FAIL $2"; }
r s1 sh1 4.88 push "--punch-at 4.45" &
r s2 sh2 4.10 push "--punch-at 2.56" &
true &
wait
r s4 sh4 4.40 pull "" &
r s5a sh5a 1.88 pan-right "" &
r s5b sh5b 1.78 push "" &
wait
r s5c sh5c 1.88 push "" &
r s6 sh6 3.22 push "--punch-at 2.40" &
r s7a sh7a 2.56 push "" &
wait
r s8 sh8 3.12 push "--no-cutout" &
wait
