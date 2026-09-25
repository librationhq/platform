#!/bin/bash
# Prints a door report's own account for an evidence commit: the verdict line, the BLOCKING section, the advisory count and each advisory's own first line (truncated). Never a summary from memory.
# An advisory is a line in the Advisory section that begins (after an optional list marker and bold) with A<n>; every shape the doors have used is matched. THE COUNT IS CROSS-CHECKED against the same shape anywhere in the report; a mismatch, a missing section or a count of zero prints ADVISORY COUNT UNCERTAIN and exits 1 — then the report is read by eye and the count written by hand, saying so.
R="$1"; echo "verdict: $(tail -1 "$R")"; echo "blocking section:"
awk 'tolower($0) ~ /^#{2,3} ([0-9]+\. )?blocking/{f=1;next} tolower($0) ~ /^#{2,3} ([0-9]+\. )?advisor/{f=0} f' "$R" | sed -n 1,6p | sed 's/^/  /' | cut -c1-200
sec() { awk 'tolower($0) ~ /^#{2,3} ([0-9]+\. )?advisor/{f=1;next} tolower($0) ~ /^#{2,3} ([0-9]+\. )?(could|what i could|not verified|cost)/{f=0} f' "$R"; }
PAT='^([-*]|[0-9]+\.)?[[:space:]]*\**A[0-9]{1,2}([.:—· ]|\*)'
insec=$(sec | grep -E "$PAT" | grep -oE 'A-?[0-9]+' | sort -u | wc -l | tr -d ' ')
anywhere=$(grep -E "$PAT" "$R" | grep -oE 'A-?[0-9]+' | sort -u | wc -l | tr -d ' ')
if [ -z "$(sec)" ] || [ "$insec" = 0 ] || [ "$insec" != "$anywhere" ]; then echo "ADVISORY COUNT UNCERTAIN: $insec in the Advisory section, $anywhere anywhere — read the report by eye before writing any account"; exit 1; fi
echo "advisories: $insec"; sec | grep -E "$PAT" | sed -E 's/^[[:space:]]*([-*]|[0-9]+\.)?[[:space:]]*//' | cut -c1-150 | sed 's/^/  /'
