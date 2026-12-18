#!/bin/sh
# Ships everything on staging to the live site in ONE Netlify deploy (~15 credits).
# Cap (Bekir, Nov 25, 2026): max 2 deploys per ET day.
# The count comes from main itself (Deploy: merge commits + tools/bots/state/deploys.log on main),
# so it is right no matter which machine or branch runs this. The log line is committed inside the deploy.
set -e
LOG=tools/bots/state/deploys.log; TZE=America/New_York
# ET clock via node (Dec 18, 2026): Git Bash on Windows ignores TZ=America/New_York and prints UTC, which logged two
# Dec 17 evening deploys as Dec 18 and made the cap refuse a real first deploy. `date` is only the fallback.
etnow(){ node -e 'const p=new Intl.DateTimeFormat("en-CA",{timeZone:"America/New_York",year:"numeric",month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",second:"2-digit",hourCycle:"h23"}).formatToParts(new Date()),g=t=>p.find(x=>x.type===t).value;console.log(g("year")+"-"+g("month")+"-"+g("day")+" "+g("hour")+":"+g("minute")+":"+g("second"))' 2>/dev/null || TZ=$TZE date '+%F %T'; }
TODAY=$(etnow | cut -d' ' -f1)
git fetch -q origin main staging
N_GIT=$(TZ=$TZE git log origin/main --merges --grep='^Deploy:' --date=format-local:%F --format=%ad | grep -c "^$TODAY" || true)
N_LOG=$(git show "origin/main:$LOG" 2>/dev/null | grep -c "^$TODAY" || true)
N=${N_GIT:-0}; [ "${N_LOG:-0}" -gt "$N" ] && N=$N_LOG
[ "$N" -ge 2 ] && { echo "Deploy cap hit: $N today ($TODAY ET). Changes stay queued on staging."; exit 1; }
Q=$(git rev-list --count origin/main..origin/staging)
[ "$Q" = 0 ] && { echo "Nothing queued."; exit 0; }
# Build the deploy in a throwaway worktree so the current checkout is never touched.
W=$(mktemp -d); git worktree add -q --detach "$W" origin/main
trap 'git worktree remove --force "$W" 2>/dev/null || true' EXIT
STAMP=$(etnow)
( cd "$W"
  git merge -q --no-ff --no-edit origin/staging -m "Deploy: $Q queued change(s)"
  # Dec 13, 2026: a bot commit on staging once deleted 4,249 files (4994f75b). Never ship a mass delete.
  DEL=$(git diff --diff-filter=D --name-only origin/main HEAD | wc -l)
  [ "$DEL" -gt 100 ] && { echo "Refusing deploy: it would delete $DEL files from the live site. Check staging."; exit 1; }
  mkdir -p "$(dirname "$LOG")"; echo "$STAMP" >> "$LOG"
  git add "$LOG"; git commit -q --amend --no-edit   # log line rides inside the deploy merge
  git push -q origin HEAD:main
  git push -q origin HEAD:staging )                 # keep staging level with main
mkdir -p "$(dirname "$LOG")"; grep -qx "$STAMP" "$LOG" 2>/dev/null || echo "$STAMP" >> "$LOG"   # local copy for the Guard Bot
echo "Deployed ($STAMP ET, deploy $((N+1)) of 2 today). Live in ~1 min."
