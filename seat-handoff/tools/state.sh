#!/bin/bash
# usage: state.sh <pr> ... ; one block per PR, read only
R=librationhq/platform
for n in "$@"; do
  pr=$(~/agent-identity/as-app gh api repos/$R/pulls/$n 2>/dev/null)
  h=$(echo "$pr" | jq -r .head.sha); t=$(echo "$pr" | jq -r .title | cut -c1-90); up=$(echo "$pr" | jq -r .updated_at); dr=$(echo "$pr" | jq -r .draft)
  st=$(~/agent-identity/as-app gh api "repos/$R/commits/$h/statuses" --jq '[group_by(.context)[]|max_by(.created_at)|"\(.context)=\(.state)"]|join(" ")' 2>/dev/null)
  ci=$(~/agent-identity/as-app gh api "repos/$R/commits/$h/check-runs?per_page=100" --jq '[.check_runs[]]|group_by(.name)|map(max_by(.started_at))|[.[]|select(.name|test("^(road|attack|approval)$")|not)]|"ci total=\(length) pending=\([.[]|select(.status!="completed")]|length) red=\([.[]|select(.status=="completed" and .conclusion!="success" and .conclusion!="skipped" and .conclusion!="neutral")|.name]|join(","))"' 2>/dev/null)
  cm=$(~/agent-identity/as-app gh api "repos/$R/issues/$n/comments?per_page=100" 2>/dev/null)
  v=$(echo "$cm" | jq -r '[.[]|select(.body|test("^VERDICT"))|select(.body|test("consolidation-claude-judge"))]|last|if .==null then "none" else "\(.id) \(.created_at) \(.body|split("\n")[0]) \(.body|capture("consolidation-claude-judge:(?<m>[^ ]+)").m // "")" end')
  c=$(echo "$cm" | jq -r '[.[]|select(.body|test("consolidation-claude-reviewer:c8d7ddac claim"))]|last|if .==null then "none" else "\(.id) \(.created_at)" end')
  last=$(echo "$cm" | jq -r 'last|"\(.created_at) \(.body|split("\n")[0]|.[0:120])"')
  echo "## #$n $t"; echo "head $h draft=$dr updated=$up"; echo "status: ${st:-none} | $ci"; echo "seat verdict: $v"; echo "seat claim: $c"; echo "last comment: $last"; echo
done
