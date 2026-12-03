#!/bin/bash
# prep_ws.sh <name> <full head sha> <slot> [main sha]
# Builds a reviewer workspace under the scratchpad, fully provisioned before dispatch:
#   clone/ (agents' clone at the head, no walled object), charge/ from main, inputs/, guard v5 (slot only),
#   nodebin/node on the guarded PATH, work/ = hash-checked copy of the head composed with main,
#   work/.git = own index (alternates to the clone; walled entries skip-worktree), work/web/node_modules offline (read-only).
# Prints one summary line per step. Never prints tokens or the environment.
set -u
S="${SEAT_SCRATCH:?set SEAT_SCRATCH to your scratch folder}"
R=librationhq/platform
name=$1; H=$2; slot=$3; MC=${4:-}
W=$S/$name; N="${NPM_OFFLINE:-$S/npm-offline}"
walled='^(sheets/|exchange/founder-lane/|exchange/sealed-lane/|crucible/ANSWERS|\.env)|DOSSIER|/\.env'
[ -n "$MC" ] || MC=$(~/agent-identity/as-app gh api repos/$R/branches/main --jq .commit.sha 2>/dev/null)
[ ${#MC} = 40 ] || { echo "prep_ws: could not read main"; exit 1; }
[ -e "$W" ] && { echo "prep_ws: $name exists; refusing to overwrite"; exit 1; }
env -u GIT_NO_LAZY_FETCH bash $S/tools/mkws.sh "$name" "$H" "$MC" "$slot" 2>&1 | grep -E '^(HEAD|walled|REVIEW)' | tr '\n' ' '; echo
sed -e "s#__W__#$W#" -e "s#__SLOT__#$slot#g" -e "s#__SOCK__#$HOME/.docker/run/docker.sock#" $S/tools/guard-docker-v5.template > $W/guard/docker && chmod 755 $W/guard/docker
mkdir -p $W/nodebin && ln -sf /opt/homebrew/bin/node $W/nodebin/node && sed -i '' "s#^export PATH=$W/guard:#export PATH=$W/guard:$W/nodebin:#" $W/env.sh
export GIT_NO_LAZY_FETCH=1
cd $W/clone || exit 1
[ "$(git rev-parse --show-toplevel)" = "$W/clone" ] || exit 1
~/agent-identity/as-app git fetch -q origin $MC || { echo "prep_ws: fetch of main failed"; exit 1; }
B=$(git merge-base $MC $H)
{ git diff-tree -r --name-only $B $MC; git diff-tree -r --name-only $B $H; } | sort | uniq -d > $W/out/both.txt
fetchblob() { local s=$1; git cat-file -e $s 2>/dev/null && return 0; ~/agent-identity/as-app gh api "repos/$R/git/blobs/$s" --jq .content 2>/dev/null | /opt/homebrew/bin/python3.12 -I -c 'import sys,base64; sys.stdout.buffer.write(base64.b64decode(sys.stdin.read()))' > $W/blobs/$s; [ "$(git hash-object $W/blobs/$s)" = "$s" ] && git hash-object -w $W/blobs/$s >/dev/null; }
# The clone must be exactly at the head: fetch any missing non-walled blob by hash, finish the checkout, or stop.
git ls-tree -r "$H" | awk -F'\t' -v re="$walled" '$2 !~ re {split($1,a," "); if (a[2]=="blob") print a[3]}' > $W/out/head-blobs.txt
while read -r s; do fetchblob "$s"; done < $W/out/head-blobs.txt
if [ "$(git rev-parse HEAD)" != "$H" ] || [ -n "$(git status --porcelain --untracked-files=no)" ]; then git checkout -q -f --detach "$H" 2>/dev/null; fi
{ [ "$(git rev-parse HEAD)" = "$H" ] && [ -z "$(git status --porcelain --untracked-files=no)" ]; } || { echo "prep_ws: the clone is not cleanly at ${H:0:8}; stop"; exit 1; }
echo "clone at ${H:0:8}, clean"
while read -r fp; do echo "$fp" | grep -qE "$walled" && continue; for rev in $B $MC $H; do s=$(git rev-parse "${rev}:$fp" 2>/dev/null) || continue; fetchblob $s; done; done < $W/out/both.txt
git merge-tree --write-tree $MC $H > $W/out/merge.txt 2>&1; mt=$?
CT=$(head -1 $W/out/merge.txt); echo "CT=$CT" > $W/out/ct.txt
if [ $mt != 0 ]; then echo "prep_ws: CONFLICT composing ${H:0:8} with main ${MC:0:8}: $(sed -n 2,4p $W/out/merge.txt | tr '\n' ' ')"; exit 2; fi
git ls-tree -r $CT | awk -F'\t' -v re="$walled" '$2 !~ re' > $W/out/composed-tree.txt
awk -F'\t' '{split($1,a," "); if (a[2]=="blob") print a[3]}' $W/out/composed-tree.txt | while read -r s; do fetchblob $s; done
D=$W/work; mkdir -p $D || exit 1
awk -F'\t' '{split($1,a," "); if (a[2]=="blob") print $2}' $W/out/composed-tree.txt > $W/out/paths.txt
GIT_INDEX_FILE=$W/out/idx git read-tree $CT && GIT_INDEX_FILE=$W/out/idx git checkout-index --prefix=$D/ --stdin < $W/out/paths.txt 2>$W/out/ci.err
awk -F'\t' '{split($1,a," "); if (a[1]!="120000" && a[2]=="blob") print a[3]"\t"$2}' $W/out/composed-tree.txt > $W/out/want.tsv
cut -f1 $W/out/want.tsv > $W/out/exp.txt; cut -f2 $W/out/want.tsv | sed "s#^#$D/#" | git hash-object --stdin-paths > $W/out/got.txt
mm=$(paste -d' ' $W/out/exp.txt $W/out/got.txt | awk '$1!=$2' | wc -l | tr -d ' ')
echo "composition ${CT:0:8} on main ${MC:0:8}: $(wc -l < $W/out/exp.txt | tr -d ' ') files, mismatches $mm; both sides changed: $(wc -l < $W/out/both.txt | tr -d ' ')"
cd $D || exit 1
git init -q -b verify . && echo "$W/clone/.git/objects" > .git/objects/info/alternates && c=$(git -c user.name=v -c user.email=v@example.edu commit-tree $CT -p $MC -p $H -m "local composition (not pushed)") && git update-ref refs/heads/verify $c && git read-tree $CT
git ls-files -s | awk -v re="$walled" '{p=$4} p ~ re {print p}' > $W/out/walled-idx.txt; [ -s $W/out/walled-idx.txt ] && xargs git update-index --skip-worktree < $W/out/walled-idx.txt
echo "work/ index: HEAD $(git rev-parse --short HEAD), tracked changes $(git status --porcelain --untracked-files=no | wc -l | tr -d ' ')"
if [ -f $D/web/package-lock.json ]; then cd $D/web || exit 1
  env -i HOME=$N/home PATH=/opt/homebrew/bin:/usr/bin:/bin TMPDIR=$W/tmp NPM_CONFIG_USERCONFIG=$N/npmrc-user NPM_CONFIG_GLOBALCONFIG=$N/npmrc-global NPM_CONFIG_UPDATE_NOTIFIER=false NPM_CONFIG_PROXY=http://127.0.0.1:9/ NPM_CONFIG_HTTPS_PROXY=http://127.0.0.1:9/ npm ci --offline --ignore-scripts --no-audit --no-fund --cache $N/cache --logs-dir $W/tmp > $W/tmp/npm.log 2>&1
  echo "offline npm ci rc=$? $(grep -E '^added|npm error code' $W/tmp/npm.log | head -1)"; chmod -R a-w node_modules 2>/dev/null; fi
echo "MC=$MC" > $W/out/main.txt
echo "prep_ws: $name ready"
