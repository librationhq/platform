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
2. **On green, find the pull request.** `grep -oE 'pull/[0-9]+' <file>`. **Not
   `[0-9]*`** — that matches zero digits, and every GREEN capture carries git's own
   `pull/new/<branch>` line, so the zero-digit form returns a bare `pull/` from 35 of
   the 43 files here and reports **36** distinct pull requests over the 43 where
   there are 35. It is worse than a wrong number: 36 is the right answer over the
   *other* population counted below, so the error hides behind a figure that looks
   correct. `briefs/README.md` states the same rule for worker ids. That is the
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

*A LATER LANDING HAS ADDED 3 FILE(S) HERE — two gate captures from the evidence
landing's own fifth and sixth attempts, and a note explaining the first killed
gate this campaign can name a cause for. **Every count in this file is a set
measured on 2026-09-05, not a description of the directory today.** Count the
directory if you want today's answer; the counts here are right about the day
they name. Every disclosure is also an insertion, and so is every landing.*

**This directory holds 99 files: this README, and 98 others** — 51 when the migration landed, and every count in the rest of this paragraph is over that day's 50; the section at the end of this file, re-derived by each landing that adds here, counts what came after. Of those 50, **43
are `land-capture-*.txt`** — the gate runs — and the other seven are not runs:
`README-captures.md`, the four `ci-raw-*.txt` and the two `ci-watch-*.txt`.
**Every count below is over the 43 unless its own definition says otherwise**,
and the two populations give different answers, which is the whole reason this
paragraph exists. Measured 2026-09-05.

- **43** `land-capture-*.txt` files. *Definition: files matching that prefix — one
  per gate run, plus one file that is not a run (see below).*
- **42** real runs. *Definition: the 43 minus `land-capture-freeze-remainder.TRUNCATED-SNAPSHOT.txt`,
  which is a copy taken mid-run, not a run.*
- **35 GREEN, 1 RED, 6 killed.** *Definitions, over the 43: a capture containing
  `RESULT: GREEN`; containing `RESULT: RED`; and the killed-gate definition
  reproduced verbatim below. 35 + 1 + 6 = 42.* The single RED is
  `land-capture-letter-records.txt`. **Over all 50 the GREEN count is 36**, because
  `README-captures.md` quotes the string while discussing it.
- **7 of the 43** contain no `RESULT:` line — one more than the six kills. The
  seventh is the trap the note below exists to prevent. **Over all 50 it is 13**,
  because none of the six `ci-*` files is a gate run and the note is prose.
  **Read the counting rule before you count.**
- **35** distinct pull requests are named across the 43. *Definition: distinct
  `pull/N` strings over the 43 `land-capture-*.txt` files here —
  `grep -ohE 'pull/[0-9]+' land-capture-*.txt | sort -u | wc -l`.* They run
  `pull/82` to `pull/118`, which is 37 numbers in range less the two never
  named here, `pull/95` and `pull/114`. Eight of the 43 name no pull request at
  all — the one RED and the seven with no `RESULT:` line — so 35 is also the
  number of GREEN captures, each of which names exactly one. **Over all 50 it is
  36**, because `README-captures.md` names `pull/114`.

*Three of the five bullets above differ between the two populations, and until
the records door of this landing's first pull request they were stated under a
header that declared the population to be the 50 files in this directory. Two of
the three were true of the 43 and wrong only against the header. The third, the
pull-request count, was **34**, which is true of neither population and was
simply wrong; that is the one the door refused. The door found two of the three —
the no-verdict bullet, 7 over the 43 and 13 over the 50, and that the
pull-request count also differs between the populations — and driving the rest
found the last, 35 GREEN being 36 over the 50. Both
populations are now stated for every count where they differ, because the fix for
a number true of one population offered against another is to name both, not to
pick one.*

The verbatim note below says "six of the **thirty-seven** real runs." That
denominator was correct when it was written and there are **42** real runs as of
2026-09-05; five landings have been captured since. **The six named kills are
unchanged and still correct.** The same is true of the line range: the note says
healthy runs are **458-468** lines, which was right when it was written; measured
over the GREEN runs here it is now **458-523**, which is the figure §"How to read
one" carries — **not** the counted section, which gives no line range at all; an
earlier draft of this sentence sent the reader there. A records door caught that
this paragraph named the stale denominator and not the stale range, and a second
caught the pointer. **The note's third figure, 528-704 seconds, is left standing
and cannot be re-derived from these files:** no capture records a wall-clock total
for its run. What they do print times suites, not landings: all 43 carry vitest's
own `Duration` line, and one — the RED — also carries the shard runner's
`wall <n>s`. Those seconds come from the
sessions that ran them, and nothing here can confirm or refute them. The note is reproduced as written
rather than edited, because it is the source of record the campaign's checker asserts
(`exchange/check_handoff.py`, §4.4) and an evidence file amended after the fact
stops being evidence.

---

## The killed-gate definition — verbatim

The text below is reproduced **byte-for-byte** from `README-captures.md` in this
directory, sha256 `1479712c362cf422044fd1d6e20da807bb10faab91f1f3ca4432813db67ebeca`.
That file is the source of record. **If this copy and that file ever disagree,
that file wins** — re-derive this section from it.

**This is an excerpt, and it begins mid-sentence.** Its first line is source line 5,
complete and verbatim. The head of that sentence sits entirely on line 4, and
reads *"A run that
reached a verdict carries a `RESULT: GREEN` (or RED)"* — given here as a lead-in, and
deliberately **outside** the byte-for-byte block below, which is unchanged. Without it a
reader arrives at a dangling clause with no antecedent. A fifth records door caught the
orphan; PR #119 was refused for the same seam in a different one of these seven files.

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

---

## The rule above is wrong on this landing — the correction

**Everything above this line is reproduced from the source of record and is not
amended**: an evidence file amended after the fact stops being evidence. This
section is the correction, stated beside it.

The published rule keys on **the landing** — *a kill ONLY if no PR of that
landing exists*. That was exact while a landing meant one pull request. **The
migration that created this directory took five**: #119, #120, #121, #122 and
#123, all closed unmerged. Keyed on the landing, the rule mis-classifies that
migration's own killed capture — it was written at 22:51 with three of those
pull requests already open, so the rule as published says it is not a kill.
It is one.

**The rule's intent was always the run.** Read it that way:

> A capture with no `RESULT:` line is a **killed gate** only if **that run**
> opened no pull request — and only if it is not a lawful refusal.

**There are three species, not two.** The third was not known when the rule was
written:

| species | verdict line | how it ends | opened a PR |
|---|---|---|---|
| **verdict** | `== RESULT: GREEN ✅ ==` or `== RESULT: RED ❌ ==` | the verdict | GREEN only |
| **kill** | none | stops mid-work, wherever it was | no |
| **lawful refusal** | none | a `land: ✗ REFUSED — <reason>` block | no |

A **lawful refusal is not a kill.** It stops on purpose, having done no work the
tree keeps, and says why. A kill simply stops — this migration's killed capture
ends on `✓ built in 97ms` with nothing after it. Counting a refusal as a kill
overstates the gate's failures; counting it as a real run understates them.

Across the **51** `land-capture-*.txt` files this campaign has taken — the 43
counted above plus the 8 of the migration that created this directory, which
land with the landing that follows — **exactly one is a lawful refusal**: at 00:24 on 2026-09-06 the control declined to push onto a branch
whose pull request had already been reviewed as something else. That capture
lands with the landing that follows this one.

*Found by a fifth records door, 2026-09-06, against the migration that created
this directory. The banner in `fix_plan.md` carries the same correction.*

## Added after the migration — re-derived by the landing that added them

*Written by the window script of the landing that last added a capture here, measured 2026-09-11. Every number in this section is over the `land-capture-*.txt` files that are NOT among the 43 the migration moved — the moved set read from `manifest.tsv`, subtracted from the directory — and is re-derived, never typed. It is CUMULATIVE: this table names every capture taken since the migration, not only the ones the newest landing carried. An earlier version of this generator subtracted the tracked tree instead of the moved set; the two agree only on a landing that carries the whole backlog at once, and on any later one it silently dropped every row a previous landing had added. Two captures were already missing under that rule and are restored here. The paragraphs above this section are the migration's record and are not edited.*

**44 added captures: 32 GREEN, 7 RED, 5 with no `RESULT:` line.** A RED here is a gate that refused and committed nothing; the run that followed it is the next file of the same name with a higher number. The captures README's killed-gate rule applies to the third kind unchanged: check the pull request before counting a kill.

| capture | verdict | pull request(s) named |
|---|---|---|
| `land-capture-arch-10.txt` | GREEN | #130 |
| `land-capture-arch-11.txt` | GREEN | #131 |
| `land-capture-arch-12.txt` | GREEN | #132 |
| `land-capture-arch-13.txt` | GREEN | #133 |
| `land-capture-arch-14.txt` | GREEN | #134 |
| `land-capture-arch-15.txt` | GREEN | #135 |
| `land-capture-arch-16.txt` | GREEN | #136 |
| `land-capture-arch-2.txt` | no RESULT line | — |
| `land-capture-arch-3.txt` | RED | — |
| `land-capture-arch-4.txt` | GREEN | #125 |
| `land-capture-arch-5.txt` | GREEN | #126 |
| `land-capture-arch-6.txt` | GREEN | #127 |
| `land-capture-arch-7.txt` | GREEN | #128 |
| `land-capture-arch-8.txt` | RED | — |
| `land-capture-arch-9.txt` | GREEN | #129 |
| `land-capture-arch.txt` | RED | — |
| `land-capture-ceremony-2.txt` | GREEN | #142 |
| `land-capture-ceremony.txt` | RED | — |
| `land-capture-cure.txt` | GREEN | #147 |
| `land-capture-cursor.txt` | GREEN | #138 |
| `land-capture-door.txt` | GREEN | #140 |
| `land-capture-evidence-10.txt` | GREEN | #124 |
| `land-capture-evidence-2.txt` | GREEN | #119 |
| `land-capture-evidence-3.txt` | GREEN | #120 |
| `land-capture-evidence-4.txt` | GREEN | #121 |
| `land-capture-evidence-5.KILLED-LOW-MEMORY.txt` | no RESULT line | — |
| `land-capture-evidence-5.txt` | no RESULT line | — |
| `land-capture-evidence-6.txt` | GREEN | #122 |
| `land-capture-evidence-7.txt` | no RESULT line | — |
| `land-capture-evidence-8.txt` | GREEN | #123 |
| `land-capture-evidence-9.txt` | no RESULT line | — |
| `land-capture-evidence.txt` | RED | — |
| `land-capture-evidence2.txt` | GREEN | #149 |
| `land-capture-evidence3.txt` | GREEN | #150 |
| `land-capture-evidence4.txt` | GREEN | #151 |
| `land-capture-evidence5.txt` | GREEN | #152 |
| `land-capture-manifest.txt` | GREEN | #144 |
| `land-capture-manifest2.txt` | GREEN | #148 |
| `land-capture-model.txt` | GREEN | #143 |
| `land-capture-proof.txt` | GREEN | #145 |
| `land-capture-ruling.txt` | GREEN | #146 |
| `land-capture-vault-2.txt` | RED | — |
| `land-capture-vault-3.txt` | GREEN | #141 |
| `land-capture-vault.txt` | RED | — |

**3 replay record(s), not gate runs:** `replay-vault-shard1-concurrent.txt`, `replay-vault-shard1-solo.txt`, `replay-vault-shard2-concurrent.txt`. Each is the full stdout of the spine statespec suite re-run outside the gate — a shard alone, or both shards concurrently under separate worker ids — to test whether a gate's RED reproduced; the `Ran N tests` and `OK`/`FAILED` lines at their ends are the measurement. They carry no `RESULT:` line and are not counted above.
