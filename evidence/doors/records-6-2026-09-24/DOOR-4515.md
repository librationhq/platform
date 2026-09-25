# DOOR 4515 — records door on pull request #217, the sixth records landing of 2026-09-24 (re-cut of #216)

*Worker 4515, Opus 5.5, records door under ruling 89. I made none of what I check. Written 2026-09-24 20:2x IST (clock read at 20:27:37 IST). Scratch: `scratchpad/4515/`. I opened no walled path; every search excluded them; no value of any person-data hit is reproduced here.*

## 0. The range pinned

```
$ gh pr view 217 --json headRefOid,headRefName,baseRefName,state
{"baseRefName":"main","headRefName":"claude/land-records-6b-2026-09-24","headRefOid":"605ea87c51fa859f1417204f6b0482e74aed6b87","state":"OPEN",...}
$ git rev-parse origin/claude/land-records-6b-2026-09-24 origin/main 30c6f776
605ea87c51fa859f1417204f6b0482e74aed6b87
30c6f77673891b22f07625ef1249081e3739ae4a
30c6f77673891b22f07625ef1249081e3739ae4a
$ git log --oneline 30c6f776..HEAD ; git merge-base HEAD 30c6f776
605ea87c record: the sixth records landing of 2026-09-24 — ruling 99 and the testing doctrine; ...
30c6f77673891b22f07625ef1249081e3739ae4a
$ git diff --stat 30c6f776..HEAD | tail -1
 20 files changed, 1372 insertions(+), 55 deletions(-)
```

The remote branch tip equals the PR head (`605ea87c`); one commit, parent = current `main` `30c6f776`; 20 files, +1372 −55, as the brief says. Worktree `door-4515` at `605ea87c` (detached; no branch created); removed at the end.

## 1. The verdict in brief

- **REFUSED, on one false statement of record (B1).** The docket's 16:13 IST entry, added by this range, gives door 4493's account "from its own text" with `advisories: 0`. The report has **8** (A1–A8). No later line in the docket points back to correct it. This is the same false zero the CI records door refused #207 for. The cure is one appended, dated correction line in the docket, on a re-cut. No rewrite is needed.
- **Everything else holds.**
  - All five appended files and `session/HANDOFF_LOG.md` hold main's copy as an exact byte-prefix.
  - `CHECKER_CHANGES.md` is main's copy plus §2 and its note.
  - The enacting package equals the committed package the enactment ran from (`169164bd`), plus `vault-mirror.py` at `e93661dd`. All three cures are named in the docket.
  - Ruling 99's stated sha256 matches the quoted block rebuilt without `> ` (with the trailing newline).
  - The doctrine's §4 is byte-equal to his three rules.
  - The pointer applier places one identical paragraph in both halves, and the mirror test passes on the result. It refuses a dirty tree and a second application. The dry run was discarded.
  - The deterministic checker passes all five checks. My own person-data scan found no hit on 1,372 added lines.
  - The "Files:" list equals the 20 touched paths. The account of #216 matches GitHub.
- **Advisories: 13** (A1–A13), none blocking. The most material:
  - A2: the landed extractor miscounts door 4492 (18 against 17) and silently truncates its list on macOS awk.
  - A3: the package README's caution contradicts `vault-mirror.py`'s measured claim.
  - A5: the doctrine leaves FOLD vs DELETE undetermined, and its row 3 deletes without naming an end-to-end test.
  - A1: the Landing-Basis trailer pins ruling 98 and ruling 99 "at c96283f3", where neither exists.

## 2. Item 1 — append-only, by bytes (COVERED)

```
$ for f in <the six>; do N=$(wc -c < main_copy); head -c $N $f | cmp - main_copy && echo "..."; done
exchange/RULINGS_2026-09-24.md: first 94052 bytes of landed == main (cmp exit 0)
exchange/DOCKET-2026-09-24.md: first 64665 bytes of landed == main (cmp exit 0)
evidence/NEXT_FREE.md: first 11736 bytes of landed == main (cmp exit 0)
exchange/digests/cost-ledger-2026-09-24.md: first 11899 bytes of landed == main (cmp exit 0)
session/HANDOFF_LOG.md: first 98242 bytes of landed == main (cmp exit 0)
exchange/CHECKER_CHANGES.md: first 3302 bytes of landed == main (cmp exit 0)
$ git diff --numstat 30c6f776..HEAD -- <the six>
30 0 evidence/NEXT_FREE.md · 11 0 exchange/CHECKER_CHANGES.md · 62 0 exchange/DOCKET-2026-09-24.md · 76 0 exchange/RULINGS_2026-09-24.md · 21 0 exchange/digests/cost-ledger-2026-09-24.md · 2 0 session/HANDOFF_LOG.md
```

*(BSD `cmp -n N` printed "EOF on <main copy>" for each: the main copy ended first, which is itself the prefix relation. The `head -c N | cmp` form above is the exact test and exits 0.)*

`exchange/CHECKER_CHANGES.md`: main's whole copy (3,302 bytes) is the prefix. What follows (`tail -c +3303`) is exactly the heading `## 2 · 2026-09-24 — the founder's enacting commit moved three instruments …`, six bullets (What changed / Why / The doors / Disclosed widening / Revert / Digest) and one italic note on T-1. `grep -n '^#'` gives the headings at lines 1, 5 and 15 only. I checked §2's facts against the tree:

```
$ git diff f2bdb7b7 bd1f50a9 -- evals/check_pins.py tools/session.py | grep '^[-+](CANON|VISION|CONTRACT|FLOORS)'   (trimmed)
-VISION_SHA256 = "19c6fc0a…  +VISION_SHA256 = "512407f882187748…
-CONTRACT_SHA256 = "da40bbda… +CONTRACT_SHA256 = "58bcff0f366c56d8…
-FLOORS_SHA256 = "7b3892ba…   +FLOORS_SHA256 = "a82123745586a55f…
-CANON_SECTION22_SHA256 = "631793ab… +CANON_SECTION22_SHA256 = "ae2e290f…
-VISION_SHA_PREFIX = "19c6fc0a82a088af"  +VISION_SHA_PREFIX = "512407f882187748"
workflow block before 8212386c, after 694d3454a53a1b88; #205 merged 2026-09-24T11:53:24Z, mergeCommit bd1f50a9, author=committer=his identity
```

`exchange/enacting-2026-09-24/*` (not append-only by nature):

```
$ git diff --stat 30c6f776..HEAD -- exchange/enacting-2026-09-24/
 COMMIT-MESSAGE-DRAFT.txt 19 +++--  README.md 7 +-  VISION-DECLARATION-DRAFT.md 6 +-  apply_drafts.py 89 ++++++++++++++--------
 apply_section22.py 9 ++-  reseat_pins.py 14 +++-  vault-mirror.py 17 +++--   7 files changed, 106 insertions(+), 55 deletions(-)
$ git diff --stat 169164bd HEAD -- exchange/enacting-2026-09-24/
 exchange/enacting-2026-09-24/vault-mirror.py | 17 +++++++++--------
$ git diff --name-only 30c6f776 169164bd -- exchange/enacting-2026-09-24/   → the other six files (6 files changed, 97 insertions(+), 47 deletions(-))
$ for f in <all seven>; do git diff --quiet e93661dd HEAD -- …/$f && echo same; done   → all seven: same
```

What changed, per file:
- **The six files other than `vault-mirror.py`.** These are `169164bd` (16:33 IST, "the enacting package cured for the CI door's grounds (preparer 4498) + door…").
  - The changes: the ruling-98 admission at each "by his hand" site; "63–98"; the full entry list; the ARCHITECTURE sentence reconciled with D-135.
  - `reseat_pins.py` also gains one new `sub()` that extends the `CONTRACT_SHA256` comment ladder (door 4492 A5).
  - `README.md` also gains the "Before the vault command" note (see A3).
- **`vault-mirror.py`.** This is `e93661dd` (18:11 IST): the admission in the covenant row and the hook comment, and the docstring's measured automation claim.

Named in the docket:
- line 102 (16:08, preparer 4498 dispatched for F-3.1/F-8.1/F-8.2/F-3.2/F-3.4);
- line 110 (16:33, 4498's hand-back: "six package files changed"; "The hand folded in door 4492's A5 … reseat_pins.py now extends the ladder");
- line 134 (18:13, "`vault-mirror.py` (edited first for the admission in the covenant row and the hook comment, e93661dd) ran").

**No silent change.**

## 3. Item 2 — the rulings file (COVERED)

Relative to main: the byte-prefix above shows that nothing was deleted or altered. Main's copy ends at the fifth note (line 1419 of 1419). The range appends 76 lines.

```
$ grep -n -oE '^\*[A-Z][a-z-]+ dated note under ruling 98, [0-9:]+ IST' exchange/RULINGS_2026-09-24.md   (+ the unnumbered first note at 1411, "Dated note under ruling 98, 15:26 IST")
1413 Second 15:37 · 1415 Third 15:44 · 1417 Fourth 15:48 · 1419 Fifth 16:07 · 1421 Sixth 16:23 · 1423 Seventh 16:36 · 1425 Eighth 16:45 · 1427 Ninth 16:50
1429 Tenth 16:54 · 1431 Eleventh 16:56 · 1433 Twelfth 17:13 · 1435 Thirteenth 17:24 · 1437 Twelfth 17:55 · 1439 Fourteenth 18:00 · 1441 Fifteenth 18:08
1461 Sixteenth 18:37 · 1463 Seventeenth 18:40 · 1465 Eighteenth 18:40 · 1467 Nineteenth 18:43 · 1469 Twentieth 18:43
1471 ## 99 · THE BLESSING TO COMPLETION AND THE TESTING DOCTRINE — given 2026-09-24, 18:54 IST, …
```

The notes run in time order. Each is dated 2026-09-24 under ruling 98 and carries an IST time.

**The repeated twelfth note.** The 17:55 note is labelled "Twelfth". The 18:00 note says so plainly: "the note above labelled 'Twelfth dated note … 17:55 IST' is the fourteenth by position and repeats the twelfth (17:13 IST) … Nothing in the 17:55 note is new". It gives the cause (the founder restored the conversation) and points to the same repetition in the docket at 17:55, which is there (docket line 130, corrected at 131).
- I compared the two notes. The 17:55 note has the same words ("I will run it myself."), the same vault-acts scope, ruling 68 untouched, and the same classifier answer. Its extra clause ("the hand never runs `vault-mirror.py` and writes nothing in the vault") restates the 17:13 note's meaning.
- **The record is honest.** One numbering nit remains (A6).

Ruling 99's digest:

```
$ sed -n '1473,1493p' exchange/RULINGS_2026-09-24.md | sed -E 's/^> ?//' | shasum -a 256
2d503190e8ffac5b6493ffcb0843b07f585b8ca05127e445c423ae000fb806d3  -
stated in the heading (line 1471): 2d503190e8ffac5b6493ffcb0843b07f585b8ca05127e445c423ae000fb806d3
python variants: join('\n') no trailing newline → 292d740f…; with trailing '\n' → 2d503190… MATCH; CRLF → e78213a7…
block: 21 quoted lines (1473–1493), 6 of them exactly "> "
```

The stated digest matches the quoted block exactly when rebuilt with `> ` stripped and one trailing newline. That establishes that the digest and the block agree. It does not establish that the block is his words whole (see Could not verify).

Other facts checked in the new notes:
- The ninth and thirteenth notes:
  - `03c90be2` has parent `f2bdb7b7`, author and committer his identity, and date 16:49:34+0530.
  - `bd1f50a9^{tree}` = `03c90be2^{tree}` = `e4a7db3f…`.
  - 13 files, +318 −24.
- The tenth note: #205 was created 11:22:27Z and #203 closed 11:24:10Z.
- The thirteenth note: #205 merged 11:53:24Z.

All true.

## 4. Item 3 — the docket (COVERED; one statement shown false → B1)

The sample: ten entries drawn with `random.seed(4515)` from the 126 timestamped entries (lines 36–163). The draw: lines 47, 48, 50, 54, 79, 83, 122, 126, 136, 157.

| line | entry | check | result |
|---|---|---|---|
| 47 | 11:50 U11f maker 4456 (4cf9788f) | `git log -1 4cf9788f` → `11:30+0530 protect: the track's remaining laws …` | sha true; explorer counts not re-run |
| 48 | 11:55 #189 merged; #190 opened | #189 merged 06:25:05Z (11:55:05 IST); #190 created 06:25:22Z | true |
| 50 | 12:07 #190 merged; #191 opened | merged 06:36:51Z; #191 created 06:37:06Z | true |
| 54 | 12:21 U11e on N1c's tip 11a5981f | `11a5981f 12:00+0530 worker: every token the beat stores is verified…` | true |
| 79 | 14:52 #199 merged; P-1 f0f6d09a | merged 09:21:01Z; `f0f6d09a 14:19+0530 proof: the export is ordered…` | true |
| 83 | 15:09 #200 merged; #201 opened; STANDING_AUTHORITY.md:111-113 | merged 09:39:31Z; #201 created 09:39:48Z; at 99d5b0ad lines 111–113 read "…If the reversal cost would cross the Set Two line, it is not a presumed ruling — it is his…" | true |
| 122 | 17:14 door 4501 account | see the diff below | true (verbatim, bold markers dropped) |
| 126 | 17:27 096edf1d on claude/p1b-cli-row-continue-4503, base a20742df | `096edf1d parent=a20742df`; `git branch -r --contains` → `origin/claude/p1b-cli-row-continue-4503` | true |
| 136 | 18:20 #208 CI door APPROVED at 12:49:18Z; quotes | review `APPROVED 2026-09-24T12:49:18Z`; "BLOCKING: none stands." (1 hit); "could not verify: 6" (hits); last non-empty line `RECORDS SAFE` | true |
| 157 | 19:38 #212 green and approved, then conflicting; the only conflict HANDOFF_LOG; re-cut #214 from 6a4ff229 | #212 review APPROVED 14:05:35Z, checks SUCCESS:11, closed 14:08:01Z; #213 merged 14:06:21Z; `comm -12` of the paths #212 and #213 touch → `session/HANDOFF_LOG.md` only; #214 base 6a4ff229 | true |

Beyond the sample, I checked every merge and sha in the new entries against GitHub and `git log`, and all hold:
- #203 closed 11:24:10Z; #204 merged 10:53:52Z (`f2bdb7b7`); #205 merged 11:53:24Z (`bd1f50a9`); #206 merged 12:09:58Z (`cc207fd5`).
- #207 CHANGES_REQUESTED 12:23:59Z, closed 12:35:07Z; #209 CHANGES_REQUESTED 13:10:19Z.
- #210 merged 13:27:40Z (`d54b97b9` = `0433c112` + `d54b97b9`); #211 merged 13:52:40Z (`bd48f85c`: bfba1658, e7cfdbb1, c90e464b, eada77ab).
- #213 merged (`6a4ff229`: 2aaba405, d8626a32, bb6514bb, 68b3618b); #214 merged 14:20:43Z (`b20f6ade`: 439629ed, 1c88aba2, bb25b022, 0f058e7b, 9c33c7a1, 307260cf, b0d79e73); #215 created 14:21:44Z from b20f6ade.
- The quoted CI-door sentences for #205, #207, #209, #211, #213 and #214 each occur once in the review bodies (`grep -c -F` = 1). Each review's last non-empty line is `RECORDS SAFE`, except the two refusals.

**The one false statement (B1).** Docket line 105:

```
- (16:13 IST) Door 4493 (U11e-c) — from its own text: verdict: SAFE blocking section: **None.** I found no false `resolved`, … The unit closes door 4481's A1 on today's verifier advisories: 0
$ awk '/^## Advisory/{f=1;next} /^## /{f=0} f' u11ec-verified-seal-DOOR-4493.md | grep -n -E '^(- |[0-9]+\. )?\*\*A[0-9]+'
2:**A1. The surfacing rule is "pending at the seal", but the words say "sealed".**
9:**A2. …  15:**A3. …  17:**A4. …  22:**A5. …  26:**A6. After P-1 lands:**  30:**A7. …  36:**A8. Carried from door 4481, still open:**
$ git show 30c6f776:exchange/DOCKET-2026-09-24.md | grep -c ''   → 101   (line 105 is added by this range)
```

I also checked every other door count in the new entries against the reports, and each is true:
- advisories: 4494 5, 4495 6, 4500 4, 4501 8, 4502 19, 4504 10, 4506 9, 4510 A1–A7, 4514 7; 4483-recheck 2 + 2 other bullets;
- could-not-verify: 4504 5, 4510 5;
- verdict: 4497 `SAFE`.

**The three copied accounts, diffed against the reports.** For each quoted fragment I ran `grep -c -F`:
- **Door 4492** (docket line 109, against `DOOR-4492.md` in this range):
  - "The bypass question: NO." 1; "Blocking findings: none." 1; "CI on this PR is RED, and that is not settled by this report." 1; "This SAFE lifts nothing." 1.
  - "A re-made commit is new bytes and needs its own door. Sections 2–9 can be reused against it." **0**. Without the final period: 1. The report continues "…reused against it: the evidence and the commands are all here." The quote closes on a period where the source has a colon (A11).
  - "A17 names … A1–A4 …, and A5, A6, A8, A12" matches A17's text.
- **Door 4502** (line 123, against `DOOR-4502.md`):
  - "**Bypass question (rulings 64 and 89): NO.**", "**Blocking findings: none.**", "**CI state at 11:45:42Z: GREEN.**", the replay sentence, the pin sentence, the four-grounds sentence, the "This SAFE is the one review's answer…" sentence and the blocking "**None.** I found no behaviour or security defect in `03c90be2`." each occur once.
  - "Advisories remain (18, below)" **0**. The source (line 29) is "**Advisories remain** (18, below)": bold markers dropped (A11).
  - The count: 19 listed (`grep -c -E '^- \*\*A[0-9]+\.'` = 19). True.
- **Door 4501** (line 122, against `p2b-imprint-equality-DOOR-4501.md`, read-only):
  - All eight A-headings quoted occur once; "B1 (door 4494 A1) is closed on both surfaces." 1; "It gives no forger any capability" 1; "I rule it advisory (A1)." 1.
  - "Path one is byte-identical to the parent. Its algorithm laxity is real" 0 as one string. The source (line 43) is "**Path one is byte-identical to the parent.** Its algorithm laxity is real": bold markers dropped.
  - Advisories 8 = the report's 8 A-bullets.

`DOOR-4492.md` and `DOOR-4502.md` in the range are byte-equal to the scratchpad copies (`cmp` exit 0). sha256: `7e3477a0…` and `af49997f…`. Each ends `SAFE`.

## 5. Item 4 — the doctrine (COVERED)

I read all 69 lines of `exchange/TESTING_DOCTRINE.md`.

**§4 against ruling 99.** I compared the three sub-bullets of ruling 99's item 5 (quote stripped) with doctrine lines 41–43 (`> - ` stripped):

```
3 3
True 'Enumerate the ways a thing can fail before writing it; then '
True 'End-to-end tests are the primary verdict on whether a featur'
True 'A test that exercises a part in isolation exists only as the'
```

They are byte-equal.

**§1 and §3: can two readers re-derive the same disposition?**
- §1 defines SIGNAL as S1 ∧ S2: some σ reddens T, and E* stays green on that σ.
- §3's table is exhaustive and exclusive over the recorded evidence:
  - KEEP = ∃σ: T red ∧ E* green;
  - REDUNDANT = S1 ∧ ¬S2;
  - DELETE = ¬S1 or C(T) gone;
  - a carve-out overrides.
- So two readers holding **the same recorded σ set and run lines** reach the same KEEP / not-KEEP verdict.
- They can still differ in three places (A5):
  - (a) row 2 offers "FOLD … — or DELETE, naming E" with no rule for choosing;
  - (b) the σ set is the investigator's: "at least one per assertion class", and "assertion class" is undefined. So the verdict can be re-derived from the evidence, not from the definition alone;
  - (c) §6's flake rate counts only failures that were re-run.

**Does anything bend a law?**
- The carve-outs (§5) carry the founder's item 3 list and add file names.
- Deletions are checker changes (§6), matching item 4: two doors per batch, a register entry, a revert, a digest line, the oracle green, runtime and flake rate by definition. §6 also adds a stricter clause ("no batch lands while a previous batch's revert is in question").
- I found no bend of a law. Two readings of his words should be named to him rather than left implicit (A5):
  - Row 3 deletes a test "asserting nothing" without naming an end-to-end test. Ruling 99 item 2 says "for every deletion, the name of the end-to-end test that catches what it caught". The doctrine reads this as vacuous when T catches nothing.
  - §2 counts "a stored record read back through its own reader, or a refusal returned at the boundary" as end-to-end artifacts. That is broader than his model (the stranger-verified export), and a larger E* makes more tests REDUNDANT.

Carve-out files exist: `packages/spine/tests/test_fictional_register.py`, `test_section22_seal.py`, `test_door_files.py`, `evals/check_pins.py`, `evals/run_evals.py`.

## 6. Item 5 — the pointer package (COVERED; dry run discarded)

```
$ git diff --quiet 30c6f776 HEAD -- AGENTS.md CLAUDE.md && echo identical   → AGENTS.md/CLAUDE.md identical to main 30c6f776
AGENTS.md grep -c '**The constitution binds first.**': 1 ; regex findall count: 1 ; next line after the paragraph: '## WHICH ROLE YOU HOLD'
CLAUDE.md grep -c '**The constitution binds first.**': 1 ; regex findall count: 1 ; next line after the paragraph: '## WHICH ROLE YOU HOLD'
$ git rev-parse --abbrev-ref HEAD → HEAD (detached; no branch created)
--- run 1 (clean tree)
placed in AGENTS.md
placed in CLAUDE.md
mirror test: OK
OK
exit=0
 M AGENTS.md
 M CLAUDE.md          (git diff --stat: AGENTS.md 2 ++, CLAUDE.md 2 ++)
--- run 2 (tree now dirty)
REFUSED: dirty tree; commit or set aside first
exit=2
--- mirror test directly on the applied tree
Ran 9 tests in 0.003s
OK
--- AGENTS/CLAUDE hunks identical? → hunks identical
$ git checkout -- AGENTS.md CLAUDE.md ; git status --porcelain | wc -l → 0 ; worktree clean at HEAD
```

**A second application**, tested in a plain scratch copy (`scratchpad/4515/pointer-sim/`, not a git repo, nothing committed anywhere):

```
--- run 1 in a plain (non-git) copy → placed in AGENTS.md / placed in CLAUDE.md / mirror test: FAILED (module absent there) / exit=1
--- run 2 (pointer present) → REFUSED: AGENTS.md: the pointer is already present / exit=2 / files unchanged by run 2
```

In a second scratch copy with the anchor removed from `CLAUDE.md`:

```
placed in AGENTS.md
REFUSED: CLAUDE.md: the anchor occurs 0× (expected 1)
exit=2
AGENTS.md WAS MODIFIED before the refusal on CLAUDE.md
```

The applier:
- places one paragraph (a single line) after the anchor, identically in both halves;
- refuses a dirty tree and a second application;
- runs `packages.spine.tests.test_door_files` and exits with its status.

It is not atomic across the two files, and its dirty check ignores git's exit status (A4). Both are recoverable by `git checkout -- .`, since the clean-tree precondition holds inside a worktree. `check_pins.py` pins neither file (`grep -n 'AGENTS.md\|CLAUDE.md' evals/check_pins.py` finds nothing), which is consistent with the README.

## 7. Item 6 — the extractor (COVERED; its counts are wrong on one report → A2)

My enumeration:
- Scope: from the `## [n.] Advisory` heading to the next `##` heading.
- An A-numbered heading is a line matching `^(- |\d+\. )?\*\*A\d+`.
- "Other" means other top-level `- ` or `N. ` bullets.
- Could-not-verify items are top-level lines under `## [n.] Could not verify`.

| report | extractor | mine | awk errors |
|---|---|---|---|
| DOOR-4492.md (this range) | `advisories: 18 (A-numbered)`, lists A1–A8 only, `could not verify: 5` | **17** (A1–A17), 0 other, 5 | `awk: towc: multibyte conversion failure … input record number 9`; exit 0 |
| DOOR-4502.md (this range) | `advisories: 19 (A-numbered)`, cnv 5 | 19, 0 other, 5 | 0 |
| p2b-…-DOOR-4501.md (scratchpad) | 8, cnv 5 | 8, 0, 5 | 0 |
| p1b-…-DOOR-4504.md (scratchpad) | 10, cnv 5 | 10, 0, 5 | 0 |
| p1-…-DOOR-4483-recheck.md (scratchpad) | `2 (A-numbered); other top-level bullets …: 2`, cnv 2 | 2 + 2 other, 2 | 0 |

Why it prints 18 for 4492:

```
$ … | grep -E "$PAT" | grep -oE 'A[0-9]+' | sort -u   → A1 … A17 plus A256
```

`A256` comes from `CONTRACT_SHA256` in A5's heading. The "anywhere" cross-check counts the same token, so the mismatch guard never fires.

Why the list stops at A8: `/usr/bin/awk` (version 20200816) cuts by bytes. A9's heading is 182 bytes, and byte 151 is a UTF-8 continuation byte, so the 150-byte cut splits a character. `sub()` then fails, awk exits, and the remaining nine headings are never printed. The output file holds an invalid UTF-8 byte, and the script exits 0.

Across seven more reports (4494, 4493, 4495, 4500, 4506, 4510, 4514), the extractor's A-count equals mine and awk raised no errors.

**Person-data.** I piped the extractor's output for six reports straight into `pii.non_fictional_pii`, including door 4497's, which the guard refuses. Values were never displayed.

```
records-5-DOOR-4497.md output lines: 23 person-data hits in extractor output (line, class): []
DOOR-4492.md 26 [] · DOOR-4502.md 31 [] · …4501 20 [] · …4504 21 [] · …4483-recheck 8 []
```

In these, it printed nothing a person-data guard would refuse. Door 4497's hit (line 103, class `phone`, a bare ten-digit run) sits outside the sections the extractor prints. The extractor has no filter of its own, though (A2).

## 8. Item 7 — the deterministic checker, person-data, sealed set, trailers, marks (COVERED)

```
$ python3 evals/check_landing.py --base 30c6f776 --head 605ea87c51fa859f1417204f6b0482e74aed6b87
check_landing: base 30c6f776  head 605ea87c51fa  1 commit(s)  20 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md +2 -0
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · 605ea87 declares: unattended · rulings 89 98 99 · exchange/RULINGS_2026-09-24.md at c962
• digests: ✓ 14 claim(s) added, 14 checkable against the tree
  · 694d3454a53a1b88  .github/workflows/ai-code-gates.yml ✓ … · 512407f882187748  1_Vision.md ✓ · 58bcff0f366c56d8  CAMPAIGN_CONTRACT.md ✓ · a82123745586a55f  exchange/MERGED_FLOORS_PROPOSAL.md ✓ · 93b66c7a197db67f  evals/check_pins.py ✓
• person-data: ✓ clean over 1372 added line(s) in 20 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
exit=0
```

My own sweeps:
- **Person-data:** I ran `pii.non_fictional_pii` on each added line, plus a `DIALLING_URI` sweep.

  ```
  added lines scanned: 1372
  non_fictional_pii hits: []
  dialling-uri shapes: []
  ```

- **Secret shapes:** AWS key, GitHub token, `sk-`, private-key header, Slack, Bearer, `password=`: 0 hits.
- **Local paths:** absolute local paths (`/Users/`, `/private/tmp/`, `/home/`) on added lines: none.
- **Sealed set.** I read `SEALED` from `tools/session.py` by AST: 12 entries. Its intersection with the 20 paths is `[]`. Walled paths touched: `[]`. `CLAUDE.md`, `1_Vision.md` and `CAMPAIGN_CONTRACT.md` are also untouched.
- **Hold-close:** on added lines, `2_Internal|5_Axis|2_Business|3_Data_Governance` never occur. `founder-lane`, `sealed-lane`, `DOSSIER`, `ANSWERS` and `.env` occur only as names of walls in the two door reports (DOOR-4492:365, DOOR-4502:394), never as content.
- **Trailers** (`git interpret-trailers --parse`):

  ```
  Landing-Basis: unattended · rulings 89 98 99 · exchange/RULINGS_2026-09-24.md at c96283f3 (records only)
  Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
  Claude-Session: https://claude.ai/code/session_01Az16BvjZgmM8v6eUn1D1Bc
  ```

  Three trailers, parsed.
- **Marks:** 55 deleted lines, and 0 of them carry ⌁ or ⚑.

## 9. Item 8 — the commit body against the tree and GitHub (COVERED)

```
Files: list entries: 20  distinct: 20  range paths: 20
in list not in range: []
in range not in list: []
$ gh pr view 216 --json state,closedAt,createdAt,mergedAt,headRefName,headRefOid,comments
{"closedAt":"2026-09-24T14:37:59Z","createdAt":"2026-09-24T14:36:50Z","mergedAt":null,"state":"CLOSED","headRefName":"claude/land-records-6-2026-09-24","headRefOid":"0272bb18…",
 "comments":[{"body":"Closed: the local deterministic checker refused this range on check 5 (a phone-number shape on an added line of evidence/doors/records-5-2026-09-24/DOOR-4497.md); the hand's command chain pushed and opened it despite the refusal (a pipe swallowed the exit status). Re-cut without that file follows. …"}]}
$ git ls-remote --heads origin claude/land-records-6-2026-09-24   → (empty; exit 0)
$ gh pr view 216 --json files   → 21 files, including evidence/doors/records-5-2026-09-24/DOOR-4497.md +253 -0
$ python3 evals/check_landing.py --base 30c6f776 --head 0272bb18…   (the object is in the local store)
• person-data: ✗ REFUSED — the guard found person-data in 1 file(s). THE VALUES ARE NOT PRINTED, here or anywhere.
check_landing: ✗ REFUSED — check(s) 5      exit=1
$ git diff --stat 0272bb18 605ea87c → DOOR-4497.md 253 deletions; session/HANDOFF_LOG.md 2 +-
```

The body's account of #216 matches GitHub:
- #216 carried door 4497's report and is closed and not merged;
- its branch is deleted;
- the checker refuses its range on check 5;
- #217 differs from #216 only by dropping that file and rewording the log line.

The PR 217 body is the commit body plus the review line and the footer. The other body statements I checked are true:
- "worker ids through 4514";
- "ruling 98's notes 1–20" (by label, A6);
- "DOOR-4492.md and DOOR-4502.md … SAFE, bypass NO";
- "The branch copy of `exchange/PRESUMED_RULINGS.md` is not carried": it is not among the 20 paths.

## BLOCKING

**B1. The docket, as landed, states a false count as copied from a door's own text: door 4493 "advisories: 0".**
- **The statement.** `exchange/DOCKET-2026-09-24.md:105`, added by this range, reads "(16:13 IST) Door 4493 (U11e-c) — from its own text: … advisories: 0".
- **What the report says.** Door 4493's report carries **8** advisories. Its `## Advisory` section has A1 through A8 at section lines 2, 9, 15, 17, 22, 26, 30 and 36. The CI records door said the same on #207: "DOOR-4493.md **8** (A1–A8)".
- **No correction points back.** Nothing in the docket points back to line 105:
  - The 18:05 entry records the CI door's count for #207's bodies, not a correction of the docket's own entry.
  - The 16:33 lesson (line 111) tells the reader that the extractor's zero for 4492 "was caught before the docket carried it" and that "Door 4495's account above was extracted correctly". It is silent on 4493's zero, two entries above, which the docket did carry.
- **Why it blocks.** This is the false statement of record ruling 89 names. It is the same false zero the CI records door refused #207 for.
- **The cure (the orchestrator dispatches it; I commission nothing):**
  - Re-cut with the docket's append ending in one dated correction line that names line 105's "advisories: 0" as false and gives the report's own count (8, A1–A8). The line may also note that the 16:33 lesson missed it.
  - Line 105 itself stays; the docket is append-only.
  - Everything else in the range may be carried unchanged.

## Advisory

- **A1. The Landing-Basis trailer pins rulings 98 and 99 "at c96283f3", where neither exists.**
  - `git show c96283f3:exchange/RULINGS_2026-09-24.md | grep -c "^## 98 "` → 0, and `"^## 99 "` → 0. Ruling 89 → 1.
  - Ruling 98 entered main at `f2bdb7b7` (#204); ruling 99 enters with this range.
  - The day's convention ("ruling 89 · … at c96283f3") was extended by adding numbers without moving the pin.
  - Suggested form: cite the file at the landing's own head, or name each ruling's commit.
- **A2. `exchange/door-account.sh` miscounts and truncates without failing, which is the class that cost three refusals today.**
  - On `DOOR-4492.md` it prints `advisories: 18 (A-numbered)` against 17. `grep -oE 'A[0-9]+'` matches `A256` inside `CONTRACT_SHA256`, and the "anywhere" cross-check counts the same token, so the stated guarantee ("a mismatch … exits 1") does not hold.
  - Its `trunc` awk (macOS `/usr/bin/awk` 20200816) cuts by bytes. When the cut splits a UTF-8 character (A9: byte 151 is a continuation byte), awk dies with `towc: multibyte conversion failure`. The rest of the list is lost, the output holds an invalid UTF-8 byte, and the exit status is 0.
  - It has no person-data filter of its own. None of six reports leaked through it, but check 5 on the landing is the only net.
  - Suggested cures: anchor the A-number to the heading (`^[-*]?\s*\**A([0-9]+)` captured once per line); cut by characters (`LC_ALL=en_US.UTF-8` with a UTF-8-aware awk, or `python3`); `set -o pipefail`.
- **A3. The package's README contradicts the script beside it.**
  - `exchange/enacting-2026-09-24/README.md`'s new "Before the vault command" note (from `169164bd`, 16:33) says the vault "may auto-commit and push … (the hand's memory …; it read no vault path to confirm)".
  - `vault-mirror.py` in the same range (from `e93661dd`, 18:11) says "Measured 2026-09-24 18:1x IST … nothing commits or pushes on a write".
  - The README's caution was true when written and has been stale since the measurement.
  - The vault acts are complete, so no one is misled into acting. A dated note under the README in the next records landing would reconcile the two.
- **A4. `apply_pointer.py` is not atomic, and its dirty check is weaker than it reads.**
  - It writes `AGENTS.md` before it validates `CLAUDE.md`. Shown in a scratch copy: "placed in AGENTS.md / REFUSED: CLAUDE.md: the anchor occurs 0×". `vault-mirror.py`'s check-everything-then-write shape is the model.
  - `git status --porcelain` is trusted on stdout alone, so outside a git repository the dirty check passes vacuously.
  - It assumes the working directory is the top level.
  - `(r.stderr or r.stdout).strip().splitlines()[-1]` raises IndexError if both are empty.
  - All are recoverable by `git checkout -- .` inside a clean worktree.
- **A5. The doctrine's method has ambiguities, and two of his words are read without saying so; name both readings to him.**
  - Row 2 offers "FOLD … — or DELETE, naming E" with no rule for choosing, so two readers can differ.
  - The σ set decides every disposition. "At least one per assertion class" leaves "assertion class" undefined, so the verdict can be re-derived from the recorded evidence, not from the definition alone.
  - Row 3 (DELETE: "asserts nothing about the product") names no end-to-end test. Ruling 99 item 2 says "for every deletion, the name of the end-to-end test that catches what it caught". The doctrine reads that as vacuous.
  - §2 admits "a stored record read back through its own reader, or a refusal returned at the boundary" as end-to-end artifacts. His model is "the export a stranger can verify with our published verifier". A wider E* makes more tests REDUNDANT.
  - §5's file parentheticals may be read as exhaustive: `test_pii.py`, `test_check_landing.py` and `test_suite_integrity.py` are not named.
  - §6's flake rate counts only failed shards that were re-run; a failure that was never re-run is in neither class.
- **A6. Ruling 98's notes number 21 by position but are labelled through "Twentieth".**
  - The 18:00 note, labelled "Fourteenth", calls the 17:55 note "the fourteenth by position" and is itself fifteenth by position.
  - "Twenty notes" in the body and the log counts labels. The disclosure is honest; only the numbering lags.
- **A7. The worker-id and cost ledgers have gaps.**
  - `evidence/NEXT_FREE.md`'s 18:45 entry says "Next free id … 4507". The 19:11 entry spends **4508** and moves to 4509. 4507 is never recorded spent, while docket line 145 (18:57) names "The inventory investigator (4507)" as dispatched next.
  - `cost-ledger-2026-09-24.md` has no rows for 4507, 4512 or 4513.
  - Row 4495's columns are shifted: "336,493 tokens · 117 tool uses · 32 min | | |".
- **A8. An undertaking in the docket is not discharged or deferred on the record.**
  - Docket line 128 (17:42) says "the day's earlier landings are logged late in the sixth records landing".
  - `session/HANDOFF_LOG.md` gains only this landing's own line. Today's entries jump from 04:14 IST to 18:41 IST, so the landings in between (#205 and #206 among them) stay unlogged.
  - Neither the body nor the docket says this is deferred.
- **A9. The #216 incident is not in the docket, and #216's bytes persist on GitHub.**
  - The docket ends at 20:03 IST. #216 was created at 20:06:50 IST and closed at 20:07:59 IST. The commit body carries the account; the next records landing should docket it and its lesson (the pipe that hid the checker's exit status).
  - #216's head `0272bb18` still carries `DOOR-4497.md` behind the pull request's ref on GitHub. The repository is PRIVATE.
  - The flagged string, by shape only, is a bare ten-digit run inside a `gh api …/reviews` citation (a review id). It is a false positive, so no person-data exposure is established.
- **A10. Door 4497's report (the fifth records landing's door) is now preserved only in the volatile scratchpad under `/private/tmp`.**
  - The docket's "account" (line 107) is a one-line summary, not a copy from its text.
  - A lawful way to keep it is owed: for example, a fictional-register exemption row as a checker change with its two doors, or his decision. The guard stays the law.
- **A11. Three quoted fragments in the copied accounts are not verbatim.**
  - Door 4492's quote ends "…reused against it." where the source continues "…reused against it: the evidence and the commands are all here." One character inside the quotation marks changed.
  - Door 4502's "Advisories remain (18, below)" and door 4501's "Path one is byte-identical to the parent. Its algorithm laxity is real" drop the source's bold markers.
  - The words are otherwise the reports' own.
- **A12. Vault coordinates enter the tree for the first time.** For the founder's awareness.
  - Rulings line 1469 carries the vault's GitHub remote URL. The owner's handle is already on main; the full URL is not.
  - Lines 1461 and 1465 record a vault file's sha256 (the adopted declaration, `97c68dcd…`) and quote the vault hook's output line.
  - `CLAUDE.md` and `crucible/BOOK_0_MANIFEST.md` §3 say the vault is "never copied, never hashed into this repo, never quoted".
  - Against that: the vault commit sha is by his own word (fifteenth note: "the vault commit sha in ruling 98's notes"); main already quotes the ceremony line (`DECISIONS.md:3258`, `:4185`); no hold-close path's content is carried.
  - Recorded as a question of reading, not a breach.
- **A13. The pointer's message draft speaks in his first person ("Given in session on 2026-09-24 in my own words").**
  - His fifteenth note's "Draft nothing as mine" was scoped to the declaration and that sitting, and the enacting package set the precedent for drafting his message.
  - The README should say it is for his adoption word by word, as the enacting package's message was.

## Could not verify

- That ruling 99's and the fifteenth note's quoted texts are his words whole. Only the internal agreement between ruling 99's stated digest and its quoted block is established. I have no session transcript.
- The vault facts in notes 16–20 and the docket's 18:13 entry: the measurement, vault commit `15246b26`, the push `76bc44d..15246b2`, the hook output. No vault path was given or read.
- That the three rules and the signal rule were added to every agent definition (`~/.claude/agents/…`), per docket line 145. This is outside the repository and not read.
- That the founder restored the conversation (the fourteenth note), and the local refusal of #216 before its push. I established only that `check_landing` refuses #216's range now (check 5, exit 1) and the PR comment's account.
- The docket's non-GitHub measurements (explorer counts, test counts, maker runs, "check_landing clean" on other ranges). They were not re-run.
- CI on #217, and the "cut script" the body cites. Neither is in my mandate or my range.

*Scratch left in `scratchpad/4515/`:*
- main's copies used for the prefix checks;
- the review bodies of #205–#214;
- the extractor outputs, including `acct-DOOR-4492.md.txt` with the invalid byte;
- `pointer-dryrun.diff`;
- two plain scratch copies of the mirrored pair (`pointer-sim/`, `pointer-sim2/`), carrying the pointer. They are not in any repository and committed nowhere.

*Worktree `door-4515` removed after writing, clean.*

Cost: this worker only, about 235,000 tokens (context consumed, counted from the session budget), about 85 tool uses.

REFUSED
