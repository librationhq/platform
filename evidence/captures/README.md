# `evidence/captures/` — the landing gates, raw

## What these files are

Every landing in this campaign runs `scripts/land.sh`. Each file named
`land-capture-<landing>.txt` is the **whole stdout and stderr of one such run**,
captured with `> file 2>&1` and never edited afterwards. A `-retry`, `-2`, `-3`
suffix is a later attempt at the same landing; a `-ledger` suffix is the separate
run that landed that arc's ledger records.

Two other kinds sit beside them:

- `ci-watch-<pr>.txt` — the `gh` check-watcher's polling output for that pull
  request, one block per refresh. It is a *progress* record: the same rows repeat
  as jobs move from pending to pass.
- `ci-raw-<pr>.txt` — the check summary for that pull request, one line per check,
  `name|status|conclusion`. **The four `ci-raw` files here are byte-identical to
  one another** (sha256 `8ddb6865…`), because four consecutive landings passed the
  same nine checks. They are kept as four files because each is the receipt for a
  *different* pull request; the identity is a fact about the check set, not a copy
  error.

## How to read one

1. **Go to the verdict.** `grep -n 'RESULT:' <file>`. A run that reached a verdict
   prints `RESULT: GREEN ✅` or `RESULT: RED ❌` near the end.
2. **On green, find the pull request.** `grep -o 'pull/[0-9]*' <file>`. That is the
   PR the run opened, and the link between this capture and the merged commit.
3. **Check the binding.** `grep -n 'BINDING HOLDS' <file>`. The gate binds
   tree ≡ index twice; both must appear.
4. **Look at the length.** A healthy run in this set is 458–523 lines and took
   528–704 seconds. A run that stops at 409–411 lines and ~30 seconds did not
   finish — see the counting rule below before you call it anything.

## What a reader may conclude — and may not

**May:** that the run happened, at the time the file records, and produced exactly
the output shown. That a `RESULT: GREEN` line means the gate's own checks passed
*on that tree*. That a `pull/<n>` line means that PR was opened by that run.

**May not:** that green means merged — a green gate opens a PR; CI and the merge
come after, and the `ci-*` files are the separate record of that. That the
absence of a capture means a landing did not happen: one capture in this
campaign's history was lost when a session scratchpad was wiped, and the note
below says which. That a count in this directory is current — the set grows with
every landing.

## Counted here, with the definitions

Measured 2026-09-05 over the 50 files in this directory other than this README:

- **43** `land-capture-*.txt` files. *Definition: files matching that prefix — one
  per gate run, plus one file that is not a run (see below).*
- **42** real runs. *Definition: the 43 minus `land-capture-freeze-remainder.TRUNCATED-SNAPSHOT.txt`,
  which is a copy taken mid-run, not a run.*
- **35 GREEN, 1 RED, 6 killed.** *Definitions: a capture containing `RESULT: GREEN`;
  containing `RESULT: RED`; and the killed-gate definition reproduced verbatim
  below. 35 + 1 + 6 = 42.* The single RED is `land-capture-letter-records.txt`.
- **7** files contain no `RESULT:` line — one more than the six kills. The seventh
  is the trap the note below exists to prevent. **Read the counting rule before
  you count.**
- **34** distinct pull requests are named across these captures, from `pull/82` to
  `pull/118`.

The verbatim note below says "six of the **thirty-seven** real runs." That
denominator was correct when it was written and there are **42** real runs as of
2026-09-05; five landings have been captured since. **The six named kills are
unchanged and still correct.** The note is reproduced as written rather than
edited, because it is the source of record the campaign's checker asserts
(`exchange/check_handoff.py`, §4.4) and an evidence file amended after the fact
stops being evidence.

---

## The killed-gate definition — verbatim

The text below is reproduced **byte-for-byte** from `README-captures.md` in this
directory, sha256 `1479712c362cf422044fd1d6e20da807bb10faab91f1f3ca4432813db67ebeca`.
That file is the source of record. **If this copy and that file ever disagree,
that file wins** — re-derive this section from it.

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
