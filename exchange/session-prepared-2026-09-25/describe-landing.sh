#!/bin/bash
# Prints, for a landing worktree, one line per path in its hunk against origin/main with the category MEASURED from the bytes:
#   NEW · PREFIX-EXTENSION (main's bytes are a byte-prefix) · LINES-ADDED-NONE-REMOVED · REWRITTEN (lines removed) — the landing message is built from this, never by hand.
W="$1"
REF="${2:-HEAD}"; git -C "$W" diff --name-status origin/main $( [ "$REF" = "INDEX" ] && echo --cached || echo "$REF" ) | while read -r st path; do
  case "$st" in
    A) echo "NEW  $path";;
    M) m=$(git -C "$W" show origin/main:"$path" | wc -c | tr -d ' ')
       if [ "$(git -C "$W" show origin/main:"$path" | shasum | cut -c1-12)" = "$(git -C "$W" show "$( [ "$REF" = "INDEX" ] && echo ":$path" || echo "$REF:$path" )" | head -c "$m" | shasum | cut -c1-12)" ]; then echo "PREFIX-EXTENSION  $path (+$(git -C "$W" diff --numstat origin/main $( [ "$REF" = "INDEX" ] && echo --cached || echo "$REF" ) -- "$path" | cut -f1) lines)";
       else n=$(git -C "$W" diff --numstat origin/main $( [ "$REF" = "INDEX" ] && echo --cached || echo "$REF" ) -- "$path"); a=$(echo "$n" | cut -f1); d=$(echo "$n" | cut -f2); [ "$d" = "0" ] && echo "LINES-ADDED-NONE-REMOVED  $path (+$a)" || echo "REWRITTEN  $path (+$a −$d)"; fi;;
    *) echo "$st  $path";;
  esac
done
