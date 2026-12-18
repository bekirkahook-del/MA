#!/bin/sh
# Ships everything on staging to the live site in ONE Netlify deploy (~15 credits).
# Cap (Bekir, Nov 25, 2026): max 2 deploys per ET day.
# The count comes from main itself (Deploy: merge commits + tools/bots/state/deploys.log on main),
# so it is right no matter which machine or branch runs this. The log line is committed inside the deploy.
# Works on Windows (Git Bash), Mac and Linux (Dec 18, 2026): the deploy is built with git plumbing (merge-tree +
# a temporary index + commit-tree), so nothing is checked out. A checkout broke on Windows because some repo files
# have ":" in their names, and it never touches the current checkout either. Needs git 2.38+.
# DRY=1 sh tools/deploy.sh  builds the deploy and prints what it would push, without pushing.
set -e
LOG=tools/bots/state/deploys.log; TZE=America/New_York
# ET clock via node (Dec 18, 2026): Git Bash on Windows ignores TZ=America/New_York and prints UTC, which logged two
# Dec 17 evening deploys as Dec 18 and made the cap refuse a real first deploy. `date` is only the fallback.
etnow(){ node -e 'const p=new Intl.DateTimeFormat("en-CA",{timeZone:"America/New_York",year:"numeric",month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",second:"2-digit",hourCycle:"h23"}).formatToParts(new Date()),g=t=>p.find(x=>x.type===t).value;console.log(g("year")+"-"+g("month")+"-"+g("day")+" "+g("hour")+":"+g("minute")+":"+g("second"))' 2>/dev/null || TZ=$TZE date '+%F %T'; }
G="git -c core.protectNTFS=false"   # lets the temporary index hold paths Windows can't put on disk (nothing is written to disk)
# explicit refspecs: `git fetch origin main staging` alone doesn't move origin/* on every clone
git fetch -q origin +refs/heads/main:refs/remotes/origin/main +refs/heads/staging:refs/remotes/origin/staging
MAIN=$(git rev-parse "${DEPLOY_MAIN:-origin/main}^{commit}"); STG=$(git rev-parse "${DEPLOY_STAGING:-origin/staging}^{commit}")  # overrides are for tests
TODAY=$(etnow | cut -d' ' -f1)
N_GIT=$(TZ=$TZE git log "$MAIN" --merges --grep='^Deploy:' --date=format-local:%F --format=%ad | grep -c "^$TODAY" || true)
N_LOG=$(git show "$MAIN:$LOG" 2>/dev/null | grep -c "^$TODAY" || true)
N=${N_GIT:-0}; [ "${N_LOG:-0}" -gt "$N" ] && N=$N_LOG
[ "$N" -ge 2 ] && { echo "Deploy cap hit: $N today ($TODAY ET). Changes stay queued on staging."; exit 1; }
Q=$(git rev-list --count "$MAIN..$STG")
[ "$Q" = 0 ] && { echo "Nothing queued."; exit 0; }

TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
T=$(git merge-tree --write-tree "$MAIN" "$STG" 2>"$TMP/err") || {
  if grep -q "write-tree" "$TMP/err" 2>/dev/null; then echo "Your git is too old (needs 2.38+ for merge-tree --write-tree). Update git; nothing deployed."
  else echo "main and staging conflict, nothing deployed:"; printf '%s\n' "$T" | sed -n '2,20p'; fi; exit 1; }
# Dec 13, 2026: a bot commit on staging once deleted 4,249 files (4994f75b). Never ship a mass delete.
DEL=$(git diff --diff-filter=D --name-only "$MAIN" "$T" | wc -l | tr -d ' ')
[ "$DEL" -gt 100 ] && { echo "Refusing deploy: it would delete $DEL files from the live site. Check staging."; exit 1; }
# the log line rides inside the deploy merge
STAMP=$(etnow)
git show "$T:$LOG" 2>/dev/null | awk 1 > "$TMP/log" || true; echo "$STAMP" >> "$TMP/log"
B=$(git hash-object -w --no-filters "$TMP/log")
GIT_INDEX_FILE="$TMP/index" $G read-tree "$T"
GIT_INDEX_FILE="$TMP/index" $G update-index --add --cacheinfo "100644,$B,$LOG"
T2=$(GIT_INDEX_FILE="$TMP/index" $G write-tree)
git var GIT_COMMITTER_IDENT >/dev/null 2>&1 || { export GIT_AUTHOR_NAME="M&A Prep deploy" GIT_AUTHOR_EMAIL="deploy@mnaprep.invalid" GIT_COMMITTER_NAME="M&A Prep deploy" GIT_COMMITTER_EMAIL="deploy@mnaprep.invalid"; }
C=$(printf 'Deploy: %s queued change(s)\n' "$Q" | git commit-tree "$T2" -p "$MAIN" -p "$STG")
if [ -n "$DRY" ]; then
  echo "DRY RUN: built $C = deploy of $Q change(s), $DEL deleted file(s), log line $STAMP. Not pushed."
  git diff --stat "$MAIN" "$C" | tail -1; exit 0; fi
git push -q origin "$C:refs/heads/main" || { echo "Push to main was rejected (main moved). Nothing deployed; run it again."; exit 1; }
git push -q origin "$C:refs/heads/staging" || echo "Note: staging moved during the deploy; it catches up on the next deploy."   # keep staging level with main
mkdir -p "$(dirname "$LOG")"; grep -qx "$STAMP" "$LOG" 2>/dev/null || echo "$STAMP" >> "$LOG"   # local copy for the Guard Bot
echo "Deployed ($STAMP ET, deploy $((N+1)) of 2 today). Live in ~1 min."
