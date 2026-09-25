# DOOR 4515 — third re-check of the sixth records landing, fifth cut: pull request #220

*Worker 4515, Opus 5.5, records door under ruling 89. This re-check is against my second re-check of #219 (`records-6-DOOR-4515-recheck-2.md`: B1 and advisories 1–5). Written 2026-09-24 20:5x IST (clock read at 20:57:31 IST). Scratch: `scratchpad/4515/recheck/`. I opened no walled path and reproduce no person-data value.*

## 0. The range pinned

```
$ gh pr view 220 --json headRefOid,headRefName,baseRefName,state
{"baseRefName":"main","headRefName":"claude/land-records-6e-2026-09-24","headRefOid":"628ad355045dc49d12d3cabbab182eb736503b6c","state":"OPEN",...}
$ git rev-parse origin/claude/land-records-6e-2026-09-24 origin/main
628ad355045dc49d12d3cabbab182eb736503b6c
30c6f77673891b22f07625ef1249081e3739ae4a
$ git log --oneline 30c6f776..HEAD ; git merge-base HEAD 30c6f776
628ad355 record: the sixth records landing of 2026-09-24 — … (fifth cut)
30c6f77673891b22f07625ef1249081e3739ae4a
$ git diff --stat 30c6f776..HEAD | tail -1
 21 files changed, 1744 insertions(+), 55 deletions(-)
$ git diff --stat 422e4dba HEAD          (#219 → #220)
 exchange/DOCKET-2026-09-24.md 2 ++ · exchange/TESTING_DOCTRINE.md 3 +++ · exchange/digests/cost-ledger-2026-09-24.md 1 + · session/HANDOFF_LOG.md 30 +++++++-------
 4 files changed, 21 insertions(+), 15 deletions(-)
#219: CLOSED 2026-09-24T15:25:15Z
```

The PR head equals the remote branch tip. The range is one commit over current `main`. My worktree `door-4515d` was detached at `628ad355` and removed at the end.

## 1. The verdict in brief

- **SAFE.** The second re-check's B1 is cured, and so are its advisories 1, 2 and 3.
- I found no false statement of fact or content in the new text. The one new slip is a time label, "Cured at 21:1x", in the docket's 20:49 line. The dated correction it names sits in the line above, at 20:48. I rate it advisory, for the reason in A1.
- The rest holds:
  - main's copy is a byte-prefix of every appended file, and #219's copy is a byte-prefix of every one except `HANDOFF_LOG.md`, whose 26 carried late lines were regenerated;
  - every other path is byte-identical to #219's;
  - the checker passes all five checks, and my sweeps are clean;
  - "Files:" equals the 21 paths;
  - the trailer pins `2e962f5e`, where rulings 89, 98 and 99 all exist and the file equals the landed copy.
- **Advisories: 4** (A1–A4), none blocking.

## 2. The second re-check of #219, driven against #220

| item | claimed | driven | result |
|---|---|---|---|
| B1 (20:39 line, "the public remote") | dated correction pointing back | docket line 175 (20:54 IST): "that line says "the docket's 20:2x entry and the hand's report to the founder said \"the public remote\"". The docket never carried those words (its 20:09 entry on #216 does not say them, and no 20:2x entry exists); the words were the hand's, in its report to the founder at about 20:2x IST, which is outside this record. The 20:39 line corrected an error the docket does not contain." `grep -n -F 'public remote'` in the docket → lines 172 and 175 only; `git grep -c` across the range → 2, both in the docket. The evidence branch has no docket commit between 20:10 and 20:30 (see the second re-check) | **CURED** |
| A1 (19:28 entry) | pointing back | same line: ""36 finished maker/door worktrees removed" is wrong for one of the 36 — `inv-4507` belonged to investigator 4507, then running; the inventory records its removal at 13:57:08–13:57:25 UTC "by something other than me"." The quote occurs in the inventory ("…removed by something other than me") | **CURED** |
| A2 (§8.2 acting before his word) | §8.3 | `TESTING_DOCTRINE.md` §8.3 (20:54 IST): "…a test that no sabotage of its covered code reddens (§3 row 3) is recorded **UNDECIDED (catches nothing; awaits his word)** and lands in no deletion batch. Dispositions may say "nothing caught"; batches may not act on it." It is appended after §8.2; #219's copy is its byte-prefix | **CURED** |
| A3 (late-log titles; the broken line) | regenerated | 30 late lines, 30 distinct PRs. For every one, the time and short sha equal GitHub's `mergedAt` and `mergeCommit` (30/30). Titles: 16 exact, 14 cut on a word boundary with "…", 0 cut mid-word. The 20:55 note names the five duplicates and the four late additions. The docket's 20:30 entry (lines 167–168) still breaks at a newline inside a quote. That line was on neither main nor… — correction: the entry is new to main in this range, but it is the entry the 20:48 correction points back to, so it stays as written | **CURED** (titles); the line-break is a cosmetic residue |
| trailer | at 2e962f5e | `2e962f5e` (20:54) is on `origin/claude/checkpoint-continuation-20260923`. Rulings 89, 98 and 99 there → 1, 1, 1. The rulings file there equals the landed copy, and so do the docket and the doctrine | holds |
| A4, A5 of the second re-check | unchanged | door 4497's declared redaction; the numbering, #216's ref, the vault coordinates, the extractor's pipefail. All byte-identical to #219's | stand (A3, A4 below) |

The other new lines, checked:
- The 20:49 docket line quotes my re-check three times: "The docket's new 20:30 IST entry misstates investigator 4507's baseline measurements, and nothing in the docket corrects it.", "#217's B1 is cured." and "A1, A2, A3, A4, A10, A11 and A13 are cured in the bytes." Each occurs once in it.
- The same line's figures are true: step means 524.1–661.2 s, job means 538.5–678.3 s, one of four red runs a database-startup failure. So are its facts: #218 closed at 15:18:39Z; #219 created at 15:18:35Z.
- The new cost-ledger row adds up: 39,881 + 320,909 = 360,790. The row's own figures are the harness's.

## 3. Append-only, the deterministic checker, and the sweeps

```
exchange/RULINGS_2026-09-24.md: main-prefix=OK #219-prefix=OK
exchange/DOCKET-2026-09-24.md: main-prefix=OK #219-prefix=OK
evidence/NEXT_FREE.md: main-prefix=OK #219-prefix=OK
exchange/digests/cost-ledger-2026-09-24.md: main-prefix=OK #219-prefix=OK
session/HANDOFF_LOG.md: main-prefix=OK #219-prefix=FAIL   (the 26 carried late lines regenerated; none was on main; main's copy is the prefix)
exchange/CHECKER_CHANGES.md: main-prefix=OK #219-prefix=OK
exchange/TESTING_DOCTRINE.md: (new to main) #219-prefix=OK
$ git diff --quiet 422e4dba HEAD -- <rulings, evidence/, CHECKER_CHANGES, door-account.sh, both packages> → all other paths byte-identical to #219
$ python3 evals/check_landing.py --base 30c6f776 --head 628ad355045dc49d12d3cabbab182eb736503b6c
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · session/HANDOFF_LOG.md +64 -0
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · 628ad35 declares: unattended · rulings 89 98 99 · exchange/RULINGS_2026-09-24.md at 2e96
• digests: ✓ 14 claim(s) added, 14 checkable against the tree
• person-data: ✓ clean over 1744 added line(s) in 21 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
check_landing: ✓ all five checks clean
exit=0
own sweep: added lines: 1744 | pii: [] | dialling-uri: [] | secret-shaped: 0 | local/hold-close: [] | paths: 21 | sealed ∩ range: [] | deleted lines: 55 with ⌁/⚑: 0
Files: entries 21 distinct 21 | list−range [] | range−list []
```

The commit body accounts for the refusals of #217, #218 and #219, and says the docket "carries dated corrections pointing back to each". That is true: the 20:35 line points to 16:13, the 20:48 line to 20:30, and the 20:54 line to 20:39 and 19:28. The PR head's log line is last, so `START_HERE`'s `awk` prints it.

## BLOCKING

**None.**

## Advisory

- **A1. The docket's 20:49 line dates the cure it reports as "21:1x", and the cure was made at 20:48.**
  - The line reads "Cured at 21:1x by a dated correction line with the inventory's own figures". The line itself is dated 20:49.
  - The correction it names is the entry directly above, "(20:48 IST)". Its commit is `34a449ce 20:48:21`.
  - The same line's "one door plus two re-checks (~320k tokens)" counts a re-check that had been dispatched but not finished. The cost figure is the door plus one re-check (241,825 + 79,084 = 320,909).
  - **Why advisory and not blocking.** Both are labels on events whose true time and cost the adjacent dated lines and the ledger carry correctly. I treated the same class ("19:3x" for 19:27) as advisory in the first re-check. No fact, figure or content of the record is misstated.
  - A dated correction line in the seventh records landing closes it. This is the fourth time-label slip of the day that the hand's own memory note names, so the line should also say "read the clock in the writing command".
- **A2. The docket's 20:30 entry still breaks across lines 167–168 at a newline inside a quote.**
  - It is cosmetic. It stays because the 20:48 correction points back to the entry as written.
  - The 20:55 log note's "every title is cut on a word boundary" means every cut title: 16 of the 30 are carried whole.
- **A3. Door 4497's landed report is a declared, redacted copy.** This is unchanged from the re-checks.
  - The header names the hand, the one token and where the original lives.
  - The precedent is for his digest.
- **A4. Carried unchanged, byte-identical to #219.**
  - The notes' numbering.
  - #216's bytes under the closed PR's ref (repository PRIVATE; the token is a review id).
  - The vault coordinates (rulings lines 1461, 1465 and 1469).
  - The extractor's `pipefail` without `errexit`.
  - §8.1's wording "the orchestrator's ruling on G7".

## Could not verify

- What the hand's report to the founder said about the remote, which the 20:54 line places outside the record. It is not needed for this verdict: the line now says so.
- Whether `inv-4507` was counted among the 19:28 entry's 36 or was a 37th. The 20:54 line says "one of the 36"; the record does not show the count's list.
- The harness figures in the cost-ledger rows, and CI on #220. The latter is not in my mandate.

Cost: this worker only, this third re-check about 25,000 tokens (context consumed, counted from the session budget), about 12 tool uses. The four passes together come to about 400,000 tokens.

SAFE
