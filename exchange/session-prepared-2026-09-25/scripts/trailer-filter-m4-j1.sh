msg=$(cat); basis="$LB_BASIS"
has() { printf "%s\n" "$msg" | grep -q "^$1:"; }
if has Landing-Basis && has Co-Authored-By && has Claude-Session; then printf "%s\n" "$msg"; exit 0; fi
# strip any lone trailer keys already present (they will be re-emitted contiguously)
body=$(printf "%s\n" "$msg" | grep -v "^Landing-Basis:\|^Co-Authored-By:\|^Claude-Session:" | sed -e :a -e '/^\n*$/{$d;N;ba' -e '}')
lb=$(printf "%s\n" "$msg" | grep "^Landing-Basis:" | head -1); [ -n "$lb" ] || lb="Landing-Basis: $basis"
ca=$(printf "%s\n" "$msg" | grep "^Co-Authored-By:" | head -1); [ -n "$ca" ] || ca="Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
cs=$(printf "%s\n" "$msg" | grep "^Claude-Session:" | head -1); [ -n "$cs" ] || cs="Claude-Session: https://claude.ai/code/session_01TayfHYr8WPeTGUg6qGAN8N"
printf "%s\n\n%s\n%s\n%s\n" "$body" "$lb" "$ca" "$cs"
