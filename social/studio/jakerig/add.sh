#!/usr/bin/env bash
# Bring a new still of Jake to life (once per still, ~1-2 min each, 0 credits, CPU):
#   bash social/studio/jakerig/add.sh new-still.jpg [more.jpg ...]
# Before: the still is in social/vid/lib/jake/, has a row in faces.json `_faces` (vstudio faces <still>) and a cut-out
# (still2motion.py --mattes <still>). After: look at the sheet, fix a wrong eye in rigs.json, run check.py, commit rigs/ + rigs.json.
set -e
here=$(cd "$(dirname "$0")" && pwd)
[ $# -gt 0 ] || { sed -n 2,6p "$0"; exit 1; }
[ -x ~/.venvs/jv/bin/python ] && [ -d ~/.cache/talk/JoyVASA ] || bash "$here/../talk/setup.sh"
python3 -c "import scipy" 2>/dev/null || python3 -m pip install -q scipy 2>/dev/null || python3 -m pip install -q --break-system-packages scipy
(cd ~/.cache/talk/JoyVASA && ~/.venvs/jv/bin/python "$here/neural.py" "$@")
python3 "$here/bake.py" "$@"
out=$(mktemp -d)/sheet.jpg
python3 "$here/sheet.py" "$out" "$@"
python3 "$here/check.py" "$@"
