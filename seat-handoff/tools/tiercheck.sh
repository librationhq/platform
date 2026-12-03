#!/bin/bash
# tiercheck.sh <pr> ...  -- one line per pull request: state, head, files, and what main's road/tier.py says it needs.
# Reads the file list from the API, writes it to tiercheck/<pr>.tsv, and runs the tool on the hash-checked copy of main.
set -u
S="${SEAT_SCRATCH:?set SEAT_SCRATCH to your scratch folder}"
R=librationhq/platform
TREE=$S/main-search/w
cd "$TREE" || exit 1
for p in "$@"; do
  st=$("$HOME/agent-identity/as-app" gh api "repos/$R/pulls/$p" --jq '.state+" "+.head.sha[0:8]+" draft="+(.draft|tostring)' 2>/dev/null)
  if [ -z "$st" ]; then echo "#$p: not readable as a pull request"; continue; fi
  "$HOME/agent-identity/as-app" gh api "repos/$R/pulls/$p/files?per_page=100" --jq '.[]|[(if .status=="added" then "A" elif .status=="removed" then "D" else "M" end), .filename]|@tsv' > "$S/tiercheck/$p.tsv" 2>/dev/null
  echo "#$p $st: $(cut -f2 "$S/tiercheck/$p.tsv" | tr '\n' ' ' | cut -c1-300)"
  "$S/venv312/bin/python" -E -s -B road/tier.py --changes "$S/tiercheck/$p.tsv" --tree . > "$S/tiercheck/$p.json" 2>"$S/tiercheck/$p.err"
  /opt/homebrew/bin/python3.12 -I -c 'import sys, json; print("   ", json.load(open(sys.argv[1]))["line"])' "$S/tiercheck/$p.json" || echo "    tier tool failed: $(head -c 200 "$S/tiercheck/$p.err")"
done
