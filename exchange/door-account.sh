#!/bin/bash
set -o pipefail
# Prints a door report's own account for an evidence commit: the verdict line, the BLOCKING section, the advisory count and each advisory's own first line (truncated). Never a summary from memory.
# An advisory is a line in the Advisory section that begins (after an optional list marker and bold) with A<n>; every shape the doors have used is matched. THE COUNT IS CROSS-CHECKED against the same shape anywhere in the report; a mismatch, a missing section or a count of zero prints ADVISORY COUNT UNCERTAIN and exits 1 — then the report is read by eye and the count written by hand, saying so.
trunc() { python3 -c 'import sys; n=int(sys.argv[1]); [print(l if len(l)<=n else (l[:n].rsplit(" ",1)[0] + "…")) for l in sys.stdin.read().split("\n") if l != ""]' "${1:-150}"; }
# could-not-verify items: top-level lines only (a dash bullet or a bold line at column 0), never the verdict word on the last line
cnv() { awk 'tolower($0) ~ /^#{2,3} ([0-9]+\. )?(could not|what i could|not verified)/{f=1;next} /^#{2,3} /{f=0} f' "$1" | grep -E '^(- |\*\*|[0-9]+\. )' | grep -vE '^(SAFE|REFUSED)$'; }
R="$1"; echo "verdict: $(tail -1 "$R")"; echo "blocking section:"
awk 'tolower($0) ~ /^#{2,3} ([0-9]+\. )?blocking/{f=1;next} tolower($0) ~ /^#{2,3} ([0-9]+\. )?advisor/{f=0} f' "$R" | sed -n 1,6p | trunc 200 | sed 's/^/  /'
sec() { awk 'tolower($0) ~ /^#{2,3} ([0-9]+\. )?advisor/{f=1;next} tolower($0) ~ /^#{2,3} ([0-9]+\. )?(could|what i could|not verified|cost)/{f=0} f' "$R"; }
PAT='^([-*]|[0-9]+\.)?[[:space:]]*\**A[0-9]{1,2}([.:—· ]|\*)'
insec=$(sec | grep -E "$PAT" | sed -E 's/^([-*]|[0-9]+\.)?[[:space:]]*\**(A[0-9]+).*/\2/' | sort -u | wc -l | tr -d ' ')
anywhere=$(grep -E "$PAT" "$R" | sed -E 's/^([-*]|[0-9]+\.)?[[:space:]]*\**(A[0-9]+).*/\2/' | sort -u | wc -l | tr -d ' ')
if [ -z "$(sec)" ] || [ "$insec" = 0 ] || [ "$insec" != "$anywhere" ]; then echo "ADVISORY COUNT UNCERTAIN: $insec in the Advisory section, $anywhere anywhere — read the report by eye before writing any account"; exit 1; fi
other=$(sec | grep -E '^(- |[0-9]+\. )' | grep -vE "$PAT" | wc -l | tr -d ' '); echo "advisories: $insec (A-numbered)$( [ "$other" != 0 ] && echo "; other top-level bullets in the Advisory section: $other — read them by eye" )"; sec | grep -E "$PAT" | sed -E 's/^[[:space:]]*(- |\* |[0-9]+\. )?//' | awk '{ n=$0; sub(/^\**A/,"",n); split(n,a,/[^0-9]/); if (!seen[a[1]]++) print }' | trunc | sed 's/^/  /'
n=$(cnv "$R" | wc -l | tr -d ' '); echo "could not verify: $n"; cnv "$R" | trunc | sed 's/^/  /'
