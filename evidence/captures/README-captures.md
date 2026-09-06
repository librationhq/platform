# The landing captures — what they are and how to read one

Each file is the whole stdout+stderr of one `scripts/land.sh` run, captured with
`> file 2>&1`. A run that reached a verdict carries a `RESULT: GREEN` (or RED)
line and, on green, a `pull/<n>` line naming the pull request it opened.

**A KILLED GATE is defined as: a capture with no `RESULT:` line at all.** Six of
the thirty-seven real runs recorded here were killed, every one of them on its
FIRST attempt, every one clean on the retry:

| killed capture | its retry | PR the retry opened |
|---|---|---|
| `land-capture-arc2-ledger.txt` | `land-capture-arc2-ledger-retry.txt` | 85 |
| `land-capture-arc3-ledger.txt` | `land-capture-arc3-ledger-retry.txt` | 87 |
| `land-capture-arc5-ledger.txt` | `land-capture-arc5-ledger-retry.txt` | 93 |
| `land-capture-arc5b.txt` | `land-capture-arc5b-retry.txt` | 94 |
| `land-capture-freeze-hardening-2.txt` | `land-capture-freeze-hardening-3.txt` | 106 |
| `land-capture-manifest-rows-3.txt` | `land-capture-manifest-rows-4.txt` | 110 |

Every kill stops in the same place: 409–411 lines, the last line the web build's
`✓ built in …ms`, 28–31 seconds in, no verdict, files left STAGED, no branch and
no PR. Healthy runs are 458–468 lines and 528–704 seconds. **The cause has never
been measured.** A heartbeat instrument in `scripts/land.sh` is docketed and
unbuilt.

**NOT A KILL — read this before counting.** `land-capture-freeze-remainder.TRUNCATED-SNAPSHOT.txt`
is 411 lines with no `RESULT:` line and it is NOT a killed run. It is a copy
taken while that gate was still running, 88 seconds in, during the parking of
2026-09-03. That run finished GREEN in 640 seconds and opened PR #114, which
merged as `ec5fb3d`. Its completed capture (460 lines, `RESULT: GREEN` at line
435, `BINDING HOLDS` at lines 9 and 436, `pull/114` at line 448, index tree
`8c565e16df5eb805db799a99cedff25fb0a5151b` equal to `e997f7f^{tree}`) was lost
when the session scratchpad was wiped; those facts survive only because the
records door of PR #114 read the file and quoted them, in
`../doors/freeze-remainder-records-door-114.md` §6.

Counting rule, learned the hard way: a capture with no verdict is a kill ONLY if
no PR of that landing exists. Check the PR before you count the kill.
