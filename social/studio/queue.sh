#!/bin/bash
# queue.sh: run director.py over projects one after another, detached from any tool time limit.
#   setsid nohup bash social/studio/queue.sh <projdir> [<projdir> ...] >/dev/null 2>&1 &
for d in "$@"; do
  cd "$d" || continue
  echo "START $d $(date +%T)" >> director.log
  python3 /home/user/MA/social/studio/director.py shots.json >> director.log 2>&1
  echo "END $d $(date +%T)" >> director.log
done
echo "QUEUE_DONE $(date +%T)" >> /tmp/claude-0/s/485894341781/scratchpad/queue.log
