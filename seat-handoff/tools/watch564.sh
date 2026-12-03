#!/bin/sh
# Watch librationhq/platform #564 (every new or edited comment) and any comment in the repository that names
# the seat ("Consolidation's Claude reviewer"). One stdout line per event; empty polls print nothing. Every call
# goes through ~/agent-identity/as-app; the token is never read or printed. Run it under a 30-minute monitor and
# re-arm it with the SAME folder, so that its cursor, seen and mine files carry over.
# The folder needs: watchprs (bare PR numbers, one per line; 1277 included), mine (ids of the seat's own posts).
# Limits: it sees issue and PR comments only (not reviews, statuses or head moves: use ciwatch.sh for those), at
# most 100 per poll, and it skips every post carrying the seat's marker.
W="$1"; INTERVAL="${2:-60}"
REPO=librationhq/platform
MARK='consolidation-claude-reviewer:c8d7ddac'
touch "$W/seen" "$W/mine" "$W/watchprs"
[ -s "$W/cursor" ] || date -u +%Y-%m-%dT%H:%M:%SZ > "$W/cursor"
fails=0
GH() { "$HOME/agent-identity/as-app" gh "$@"; }
while true; do
  since=$(cat "$W/cursor"); next=$(date -u -v-90S +%Y-%m-%dT%H:%M:%SZ)
  a=$(GH api "repos/$REPO/issues/564/comments?since=$since&per_page=100" 2>/dev/null) && \
  b=$(GH api "repos/$REPO/issues/comments?since=$since&sort=updated&direction=asc&per_page=100" 2>/dev/null)
  if [ $? -ne 0 ]; then
    fails=$((fails+1)); [ $fails -eq 1 ] && echo "WATCH-ERROR: GitHub API call failed (as-app or network); retrying every ${INTERVAL}s"
    sleep "$INTERVAL"; continue
  fi
  [ $fails -gt 0 ] && echo "WATCH-RECOVERED after $fails failed polls"; fails=0
  printf '%s\n%s\n' "$a" "$b" | python3 -I -c '
import json, sys, re
W, mark = sys.argv[1], sys.argv[2]
seen = set(open(W + "/seen").read().split())
mine = set(open(W + "/mine").read().split())
out = []
for line in sys.stdin.read().split("\n"):
    line = line.strip()
    if not line: continue
    for c in json.loads(line):
        url = c["html_url"]; on564 = "/564#" in url
        watched = [w.strip() for w in open(W + "/watchprs").read().split() if w.strip().isdigit()]
        hit = bool(watched) and (re.search(r"(#|\b)(%s)\b" % "|".join(watched), c["body"]) is not None or any(("/pull/%s#" % w) in url or ("/issues/%s#" % w) in url for w in watched) or re.search(r"backstop|holding consolidation|allowance|limits are restored|weekly (quota|limit)", c["body"], re.I) is not None)
        if not on564 and not hit and not re.search(r"consolidation\S{0,2} claude reviewer|claude reviewer session|side-?kick|reviewer coordinator|dedicated (claude )?(dispatcher|reviewer|coordinator)", c["body"], re.I): continue
        # Buildout <-> Buildout Side-Kick traffic (another session) is not mine unless it names this role.
        if not on564 and (re.search(r"buildout side-?kick", c["body"], re.I) or re.match(r"\s*Buildout \(", c["body"]) or "/563#" in url or "/960#" in url) and not hit and not re.search(r"consolidation\S{0,2} claude reviewer|claude reviewer session|reviewer coordinator|claude (reviewer )?coordinator|dedicated claude|dedicated (dispatcher|reviewer|coordinator)|consolidation.{0,20}claude", c["body"], re.I): continue
        if str(c["id"]) in mine or mark in c["body"]: continue
        key = "%s@%s" % (c["id"], c["updated_at"])
        if key in seen: continue
        seen.add(key)
        kind = "NEW" if c["created_at"] == c["updated_at"] else "EDITED"
        body = " ".join(c["body"].split())[:240]
        out.append("%s %s %s %s | %s" % (kind, c["id"], c["updated_at"], url, body))
open(W + "/seen", "w").write("\n".join(sorted(seen)) + "\n")
for o in out: print(o, flush=True)
' "$W" "$MARK"
  echo "$next" > "$W/cursor"
  sleep "$INTERVAL"
done
