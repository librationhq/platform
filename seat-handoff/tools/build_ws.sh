#!/bin/bash
# build_ws.sh <workspace-dir> <head-sha> <charge-rev-sha>: agents' clone at an exact head, every non-walled blob present.
set -u
W="$1"; H="$2"; M="$3"; S=${SEAT_SCRATCH}
mkdir -p "$W/tmp" "$W/out" "$W/charge" "$W/tools" "$W/blobs" || exit 1
cd ${MAIN_CHECKOUT:?set MAIN_CHECKOUT to the read-only main checkout} || exit 1
~/agent-identity/as-app road/clone-for-agents "$W/clone" > "$W/clone.log" 2>&1 || { echo "clone failed"; tail -3 "$W/clone.log"; exit 1; }
cd "$W/clone" || exit 1; [ "$(git rev-parse --show-toplevel)" = "$W/clone" ] || exit 1
export GIT_NO_LAZY_FETCH=1
git remote set-url --push origin no-push-agents-clone
~/agent-identity/as-app git fetch -q origin "$H" "$M" 2>&1 | grep -v 'lazy fetching disabled' | tail -1
walled='^(sheets/|exchange/founder-lane/|exchange/sealed-lane/|crucible/ANSWERS|\.env)|DOSSIER|/\.env'
git ls-tree -r "$H" > "$W/out/head-tree.txt"
added=0; bad=0
while read -r fmode ftype fsha fp; do
  [ "$ftype" = blob ] || continue
  if echo "$fp" | grep -qE "$walled"; then continue; fi
  git cat-file -e "$fsha" 2>/dev/null && continue
  ~/agent-identity/as-app gh api "repos/librationhq/platform/git/blobs/$fsha" --jq .content 2>/dev/null | /opt/homebrew/bin/python3.12 -I -c 'import sys,base64; sys.stdout.buffer.write(base64.b64decode(sys.stdin.read()))' > "$W/blobs/$fsha"
  if [ "$(git hash-object "$W/blobs/$fsha")" = "$fsha" ]; then git hash-object -w "$W/blobs/$fsha" >/dev/null; added=$((added+1)); else bad=$((bad+1)); echo "MISMATCH $fp"; fi
done < "$W/out/head-tree.txt"
echo "blobs added $added mismatched $bad"
git checkout -q -f --detach "$H" 2>&1 | tail -1
echo "HEAD $(git rev-parse HEAD) tree $(git rev-parse HEAD^{tree}) dirty $(git status --porcelain --untracked-files=no | wc -l | tr -d ' ')"
present=0; while read -r fmode ftype fsha fp; do echo "$fp" | grep -qE "$walled" || continue; git cat-file -e "$fsha" 2>/dev/null && present=$((present+1)); done < "$W/out/head-tree.txt"; echo "walled present: $present"
for f in REVIEW.md road/attack_status.py road/attack_identity.toml AGENTS.md 3_Engineering.md road/expected_failures.py; do mkdir -p "$W/charge/$(dirname $f)"; git cat-file blob "${M}:$f" > "$W/charge/$f"; done
echo "REVIEW $(git rev-parse "${M}:REVIEW.md" | cut -c1-8)"
cp "$S/tools/mkbranch.py" "$W/tools/"
