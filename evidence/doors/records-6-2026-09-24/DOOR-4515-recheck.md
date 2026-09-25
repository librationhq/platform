# DOOR 4515 — re-check of the sixth records landing's re-cut, pull request #218

*Worker 4515, Opus 5.5, records door under ruling 89. This re-check is against my refusal of #217 (`records-6-DOOR-4515.md`, B1 and advisories 1–13), with my context intact. Written 2026-09-24 20:4x IST (clock read at 20:45:32 IST). Scratch: `scratchpad/4515/recheck/`. I opened no walled path, and no value of any person-data hit is reproduced here.*

## 0. The range pinned

```
$ gh pr view 218 --json headRefOid,headRefName,baseRefName,state
{"baseRefName":"main","headRefName":"claude/land-records-6c-2026-09-24","headRefOid":"e1272aa393513ed3d840fc2eee351e94915a1d9d","state":"OPEN",...}
$ git rev-parse origin/claude/land-records-6c-2026-09-24 origin/main
e1272aa393513ed3d840fc2eee351e94915a1d9d
30c6f77673891b22f07625ef1249081e3739ae4a
$ git log --oneline 30c6f776..HEAD ; git merge-base HEAD 30c6f776
e1272aa3 record: the sixth records landing of 2026-09-24 — … (re-cut of #217)
30c6f77673891b22f07625ef1249081e3739ae4a
$ git diff --stat 30c6f776..HEAD | tail -1
 21 files changed, 1717 insertions(+), 55 deletions(-)
$ git diff --stat 605ea87c HEAD | tail -1          (#217's head → #218's head)
 10 files changed, 353 insertions(+), 8 deletions(-)
#217: CLOSED 2026-09-24T15:07:59Z
```

The PR head equals the remote branch tip. The range is one commit over current `main`. My worktree `door-4515b` was detached at `e1272aa3` and removed at the end.

## 1. The verdict in brief

- **#217's B1 is cured.** The docket's 20:35 IST line points back to the 16:13 entry and gives door 4493's true count: eight, A1–A8.
- **A1, A2, A3, A4, A10, A11 and A13 are cured in the bytes. A7 is cured, and A8 is partly cured.** Each was driven below.
- **REFUSED, on one new false statement of record (B1).** The docket's new 20:30 IST entry misstates investigator 4507's baseline measurements in two ways:
  - It gives the per-shard means as "611–678 s". The inventory's per-shard means are 524.1–661.2 s for the step and 538.5–678.3 s for the job. Four of the six shards fall below 611 s on either measure.
  - It attributes all four red-shard runs to "the template race, since cured by T-1". The inventory records three template-race runs on shard 6 and one database-startup failure on shard 2, which T-1 does not touch.

  The doctrine's §8.1, in this same range, states both facts correctly. The docket line is uncorrected. The cure is one appended, dated correction line.
- Everything else holds:
  - main's copy is a byte-prefix of all six appended files; for five of them #217's copy is a byte-prefix too;
  - the rulings, `CHECKER_CHANGES.md` and both enactment door reports are byte-identical to #217's;
  - the deterministic checker passes all five checks;
  - my person-data, secret, sealed-set and marks sweeps are all clean.
- **Advisories: 8** (A1–A8), none blocking. The commit body's "worker ids through 4514" is now stale: the landed ledger runs through 4521 (A3).

## 2. The refusal and the advisories of #217, driven against #218

| item | claimed cure | driven | result |
|---|---|---|---|
| B1 (docket 16:13, door 4493 "advisories: 0") | dated correction line pointing back | docket 20:35 line: "…**Correction, pointing back:** the docket's 16:13 IST entry for door 4493 (U11e-c) is wrong where it says "advisories: 0"; door 4493's Advisory section carries eight, A1–A8…". My re-count: 8 A-headings (A1–A8). The quotes of my report in that line occur once each in it (`grep -c -F` = 1 ×3). | **CURED** (see A2 below on its 4470/4481 clause) |
| A1 (trailer pin) | pin at 3767d1e3 | `git cat-file -t 3767d1e3` → commit (20:37, on `origin/claude/checkpoint-continuation-20260923`); rulings 89/98/99 at 3767d1e3 → 1/1/1; rulings file at 3767d1e3 == landed | **CURED** |
| A2 (extractor) | own A-number per line; python truncation; pipefail | DOOR-4492 → `advisories: 17 (A-numbered)`, 17 listed, stderr 0 bytes, output valid UTF-8. Over all 46 door reports in the scratchpad plus DOOR-4502/4497 as landed: in every case with a count, the extractor's count = the number listed = my own count; it prints `ADVISORY COUNT UNCERTAIN` and exits 1 on 4436, 4439, 4481 and 4447 (fail-safe); a synthetic report with an invalid byte → UNCERTAIN, exit 1 | **CURED** (A8 below) |
| A3 (README vs script) | dated note | `enacting-2026-09-24/README.md` ends with "*Note, 2026-09-24 20:36 IST (records door 4515, A3): … the caution stays as written, superseded by the measurement.*"; #217's copy is a byte-prefix (12,813 bytes) | **CURED** |
| A4 (applier) | checks both before writing; git rc; top level; no raise | clean tree at top level: placed ×2, "mirror test: OK OK", exit 0 (then discarded with `git checkout`, 0 dirty paths); dirty → "REFUSED: dirty tree", exit 2; from `exchange/` → "REFUSED: run this from the worktree's top level", exit 2; plain non-git copy → same refusal, copies untouched; with a stub `git` on PATH in scratch copies (nothing committed anywhere): anchor removed from CLAUDE.md → "REFUSED: CLAUDE.md: the anchor occurs 0×", **AGENTS.md untouched**; second application → "REFUSED: AGENTS.md: the pointer is already present", files unchanged | **CURED** |
| A5 (doctrine ambiguities) | not changed; to his digest | the bytes are unchanged apart from §8.1 | stands (A5 below) |
| A6 (note numbering) | not changed | rulings file byte-identical to #217's | stands (A7 below) |
| A7 (ledgers) | 4507 spent late; 4495 row; 4507 and 4512 rows | NEXT_FREE: "**Correction, 2026-09-24 20:36 IST (records door 4515, A7):** worker id **4507** … was spent at 18:57 IST and never recorded here"; the ledger appends 4512, 4507, 4515 and "4495 (corrected row…) \| … \| 336,493 \| 117 \| 32.3 min"; 4513 absent (disclosed as still building) | **CURED** |
| A8 (late log) | #184–#215 logged late | 26 late lines. Each has its IST time and short sha equal to GitHub's `mergedAt` and `mergeCommit` (26/26 OK), a title prefix matching the PR's title, and the tag "logged late (records door 4515, A8)" | **PARTLY CURED** (A1 below) |
| A9 (#216's bytes) | not changed | — | stands (A7 below) |
| A10 (door 4497's report) | redacted copy, disclosed | `diff` against the scratchpad original, digits masked: a 2-line header added ("*Header added by the hand … 1 token(s) matching the repository's phone pattern were replaced by the hand with a bracketed note … Nothing else was changed; the original stays in the hand's scratchpad. The door's own words follow.*"), line 103 changed only at the token; every other line byte-identical; last line `SAFE`; the checker is clean on it | **CURED** (A6 below) |
| A11 (quotes) | acknowledged | docket 20:36 line names the three fragments exactly as my report did | **CURED** |
| A12 (vault coordinates) | not changed | — | stands (A7 below) |
| A13 (first-person draft) | dated note | `enacting-testing-doctrine-2026-09-24/README.md` ends with "*Note, 2026-09-24 20:36 IST (records door 4515, A13): `COMMIT-MESSAGE-DRAFT.txt` is the hand's proposal of his words in his first person, for him to adopt or rewrite…*" | **CURED** |

## 3. Append-only, the deterministic checker, and the sweeps

```
exchange/RULINGS_2026-09-24.md: main-prefix(94052)=OK  #217-prefix(116281)=OK  landed=116281
exchange/DOCKET-2026-09-24.md: main-prefix(64665)=OK  #217-prefix(111235)=OK  landed=118281
evidence/NEXT_FREE.md: main-prefix(11736)=OK  #217-prefix(14816)=OK  landed=15563
exchange/digests/cost-ledger-2026-09-24.md: main-prefix(11899)=OK  #217-prefix(15071)=OK  landed=15757
session/HANDOFF_LOG.md: main-prefix(98242)=OK  #217-prefix(98747)=FAIL  landed=105407
exchange/CHECKER_CHANGES.md: main-prefix(3302)=OK  #217-prefix(5632)=OK  landed=5632
exchange/TESTING_DOCTRINE.md: #217 copy is a byte-prefix (6532 bytes)
```

- `HANDOFF_LOG.md` is not an append of #217's copy. The late lines precede this landing's reworded line. That is lawful: main's copy is the prefix, and #217 never landed.
- `git diff --quiet 605ea87c HEAD` over the rulings file, `CHECKER_CHANGES.md`, `DOOR-4492.md`, `DOOR-4502.md` and the unchanged package files exits 0: they are byte-identical to #217's.

```
$ python3 evals/check_landing.py --base 30c6f776 --head e1272aa393513ed3d840fc2eee351e94915a1d9d
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · session/HANDOFF_LOG.md +54 -0
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · e1272aa declares: unattended · rulings 89 98 99 · exchange/RULINGS_2026-09-24.md at 3767
• digests: ✓ 14 claim(s) added, 14 checkable against the tree
• person-data: ✓ clean over 1717 added line(s) in 21 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
check_landing: ✓ all five checks clean
exit=0
```

My own sweeps, over 1,717 added lines:
- `pii.non_fictional_pii` hits `[]`; dialling-URI `[]`;
- secret shapes 0; local paths and hold-close names `[]`;
- `SEALED` ∩ range `[]`; walled paths `[]`;
- 55 deleted lines, 0 of them carrying ⌁ or ⚑;
- trailers: Landing-Basis, Co-Authored-By and Claude-Session, all parsed.

"Files:" lists 22 entries, 21 distinct, equal to the range's 21 paths (see A4).

#216's account is unchanged and still true: check 5 prints `✗ evidence/doors/records-5-2026-09-24/DOOR-4497.md: phone`.

The new docket lines, checked:
- 20:09, #215: merged 14:35:59Z; `520c95e4` + `30c6f776`; the CI door APPROVED at 14:33:19Z.
- 20:09, door 4512's account: four quotes, each `grep -c` = 1; advisories 6 = the report's; A1, A3 and A6 summarized faithfully; last line `SAFE`.
- 20:10, #217: 20 files, +1372 −55.
- 20:30, investigator 4507's quote: 11 fragments, each found verbatim in `testing-inventory-INV-4507.md` (1,088 lines, read-only).
- 20:35, 20:36 and NEXT_FREE's 4516–4521 (six wave-1 ids) all agree.

The doctrine's §8.1 figures equal the inventory's §5 table:
- step means 611.6 / 661.2 / 524.1 / 543.5 / 548.1 / 569.0 s; step maxima 663 / 733 / 606 / 645 / 615 / 696 s;
- the window ends at run 35997344679;
- "three on shard 6 … one on shard 2".

## BLOCKING

**B1. The docket's new 20:30 IST entry misstates investigator 4507's baseline measurements, and nothing in the docket corrects it.**
- **Where.** `exchange/DOCKET-2026-09-24.md:167–168`, added by this range. It reads: "…the per-shard "Run the oracle" step duration and the job duration over the ten most recent completed runs (means 611–678 s per shard; max 758 s) — and the flake rate by the letter is 0/10 … with 4/10 runs carrying a red shard (the template race, since cured by T-1)."
- **What the inventory says** (§5a table, lines 746–753 of `testing-inventory-INV-4507.md`):
  - per-shard "Run the oracle" step means are 611.6, 661.2, 524.1, 543.5, 548.1 and 569.0 s;
  - job means are 626.4, 678.3, 538.5, 558.1, 565.1 and 584.0 s;
  - so shards 3–6 are below 611 s on both measures. "Max 758 s" is the job maximum (shard 2) and is right.
- **What the inventory says about the red shards** (§5a lines 760–763; §5b line 776):
  - runs 35995678552, 35989883287 and 35980692700 failed on shard 6 with the session-template race;
  - run 35977783731 failed on shard 2 in `test_migration_release` with "psql … FATAL: the database system is not yet accepting connections".
  - That is a database-startup failure T-1 does not cure. The docket's parenthetical attributes all four red runs to a cause since cured, which is the reading the inventory warns against ("Why that 0 is not evidence of stability (said plainly)").
- **The same range states both facts correctly** in `exchange/TESTING_DOCTRINE.md` §8.1. The docket line stays false and has no pointer.
- **Why it blocks.** These are the baseline measures ruling 99 asks to be reported by definition. Under ruling 89, a false statement of record blocks. It is the same class as #217's B1: a figure in the day's record that the source it cites contradicts.
- **The cure (the orchestrator dispatches it; I commission nothing).**
  - Re-cut with one more appended, dated docket line that points back to the 20:30 entry. It should give the inventory's own figures: step means 524.1–661.2 s, max 733 s; job means 538.5–678.3 s, max 758 s; the red runs as three template-race on shard 6 and one database-startup on shard 2.
  - The 20:30 entry itself stays as written.
  - The same re-cut can fix the stale NEXT_FREE gloss (A3) at no extra cost.

## Advisory

- **A1. The late log is partial, and five landings are now logged twice.**
  - GitHub lists 34 pull requests merged on 2026-09-24 IST. #179, #180, #182 and #183 (merged 06:03, 09:09, 09:29 and 09:45 IST) have neither an on-time nor a late entry: `grep -c` of their merge shas in the log is 0.
  - #174–#177 are covered by the 03:19, 03:48 and 04:14 landing entries, and #174 merged before them.
  - #210, #211, #213, #214 and #215 already had on-time entries (18:41, 18:58, 19:24, 19:37, 19:51). Each now also has a "logged late" line.
  - Several late lines cut the PR title mid-word with no ellipsis (for example "(U2e; do —").
  - The docket (20:36) states the range as "#184–#215" honestly. The 17:42 undertaking ("the day's earlier landings are logged late") is therefore still open for four landings.
- **A2. The 20:35 correction's clause about doors 4470 and 4481 points at accounts the docket does not carry.**
  - It says "the same class of error stood in the 16:13-era accounts of doors 4470 (ten) and 4481 (five), corrected in the L2 bodies (#211) and here".
  - The docket's own entries for those doors (13:43 and 15:20 IST) carry no count at all.
  - The zeros stood in #207's commit and PR bodies (opened 17:42 IST), as its 18:05 entry records.
  - The counts are true; the pointer is imprecise.
- **A3. The commit body's gloss "evidence/NEXT_FREE.md (worker ids through 4514)" is stale.**
  - It was carried over from #217. The landed file now records 4515 and 4516–4521, with the next free id 4522.
  - By the CI door's precedent for an incomplete "Files:" gloss (#211, advisory), this is advisory. Fix it in the re-cut that B1 requires anyway.
- **A4. The "Files:" list names `exchange/TESTING_DOCTRINE.md` twice.**
  - The second entry is "(with §8.1)". There are 22 entries, 21 distinct, and the distinct set equals the range exactly.
- **A5. The doctrine's ambiguities from the first report stand and are now concrete.**
  - The inventory's E* by the letter of §2 is 171 tests, 106 of them refusals at the console boundary. The widened E* (the first report's fifth advisory) therefore decides most of the end-to-end set.
  - Row 3's deletion without a named end-to-end test, and the undetermined choice between FOLD and DELETE, still go to his digest, as the hand says.
  - §8.1 also calls an orchestrator decision "the orchestrator's ruling on G7". In a record where "ruling N" is his word, "decision" would keep the two apart.
- **A6. Door 4497's landed report is a declared, redacted copy, which is a new practice for the digest.**
  - The header declares the hand, the one token changed and where the original lives, and I verified "Nothing else was changed" line by line.
  - The redacted token is a review id, which stays re-derivable from the command the line itself cites (`gh api repos/librationhq/platform/pulls/203/reviews`).
  - It is the first door report under `evidence/doors/` whose bytes the hand altered. Naming the precedent to him (redaction under a declared header, never a silent edit) keeps "never edit evidence" legible: the scratchpad original is the evidence, and this is a declared copy.
- **A7. Three of the first report's advisories are carried unchanged, by the coordinator's account, and I confirmed them in the bytes.**
  - The notes' numbering (the rulings file is byte-identical to #217's).
  - #216's bytes under the closed PR's ref (repository PRIVATE; the token is a review id).
  - The vault coordinates at rulings lines 1461, 1465 and 1469, for his awareness.
- **A8. Smaller points in the new text.**
  - The extractor's `set -o pipefail` governs only each pipeline's status; with no `set -e`, a failure in the advisory-list pipeline would not change the exit status. In the one failure I could provoke (an invalid byte), it fails safe anyway: UNCERTAIN, exit 1.
  - The docket's 20:30 entry breaks across two lines: line 168 begins `" Its §5:` because of a newline inside a quote.
  - The same entry dates the worktree sweep "19:3x IST". The inventory timestamps the removal at 13:57:08–13:57:25 UTC (19:27 IST), and the docket's own 19:28 entry ("36 finished maker/door worktrees removed … each clean") gets no pointer back.

## Could not verify

- The hand's account of #216's pipe (`check_landing … | tail`) and that its local worktree was removed. I established only that the checker refuses #216's range and that the branch is gone.
- The CI jobs behind the inventory's baseline, beyond checking the doctrine and the docket against the inventory's own tables. I did not re-query the jobs API.
- That worker 4507 was spent at 18:57 IST, and the harness figures in the new cost-ledger rows. My first report estimated its own cost at about 235,000 tokens and 85 tool uses; the ledger's harness figures for that pass are 241,825 and 107.
- CI on #218. It is not in my mandate.

Cost: this worker only, the re-check about 90,000 tokens (context consumed, counted from the session budget), about 40 tool uses. With the first pass, about 330,000 tokens in all.

REFUSED
