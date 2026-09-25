# RECORDS DOOR 4484: the fourth records landing of 2026-09-24 (PR 200)

**Checker:** worker 4484, Claude Opus 5.5. I built none of this, spawned no agents and changed no tracked file. This report is the only output.

**Ruling 89:** for a records-only landing, only five things block:
- a hold-close or person-data leak;
- a sealed or never-open path touched;
- a record rewritten rather than appended (a disclosed in-place fill of a `(usage pending)` placeholder in the cost ledger does not count);
- a digest claim false against the tree;
- a founder's mark on a removed line.

Everything else is advisory. I write the two marks as their bytes (`e2 8c 81`, `e2 9a 91`) so this report does not trip a mark scanner itself (see A6).

## Range pinned

- After `git fetch origin` in the launch worktree `claude-continuation-20260923`:
  - `origin/main` = `1dbe9ab893f93df3f0d1a82ee3f89bd0199f9198`
  - `origin/claude/land-records-4-2026-09-24` = `200c0e94d575d856942e96af8794731baf673c79` (committed 14:53:49 +0530)
- `git rev-list --count origin/main..<tip>` returned `1`. The single parent is `1dbe9ab8`, and `git merge-base --is-ancestor origin/main <tip>` returned rc 0.
- `gh pr view claude/land-records-4-2026-09-24` returned #200: OPEN, base `main`, headRefOid `200c0e94…` (the bytes I reviewed), MERGEABLE.
- CI at my read (`gh pr view 200 --json statusCheckRollup`):
  - SUCCESS: the deterministic checker, vitest and the CI door.
  - IN_PROGRESS: shards 1 to 6.
- **Worktree.** I created `git worktree add --detach …/scratchpad/door4484/wt origin/claude/land-records-4-2026-09-24`. Its porcelain was 0 lines before I removed it. After `git worktree remove`, `git worktree list | grep -c door4484` returned `0`, and the launch worktree's porcelain was 0 lines.

## 1 · Shape: PASS

`git diff --name-status origin/main..HEAD` with `--numstat`:

| Path | Status | Lines |
|---|---|---|
| `evidence/NEXT_FREE.md` | M | +20/−0 |
| `evidence/doors/records-3-2026-09-24/DOOR-4473.md` | A | +264/−0 |
| `exchange/DOCKET-2026-09-24.md` | M | +13/−0 |
| `exchange/PRESUMED_RULINGS.md` | M | +8/−0 |
| `exchange/digests/cost-ledger-2026-09-24.md` | M | +9/−0 |

- The population is 5, exactly the brief's five. `gh pr view 200 --json files` lists the same five with the same counts.
- `git diff --summary` shows one `create mode 100644` (DOOR-4473.md) and no delete, rename or mode change.
- **Walls.** The regex `(^|/)sheets/|^exchange/founder-lane/|^exchange/sealed-lane/|DOSSIER|^crucible/ANSWERS|(^|/)\.env` over the five names finds 0 hits.
- **Sealed set.** I took it from the checker's single definition in `tools/session.py` (`SEALED` 12 paths, `NEVER_OPEN` 4, `NEVER_OPEN_SUBSTR` 2) and applied `evals/check_landing.py:544-551`'s own membership test. Sealed hits: `[]`. Never-open hits: `[]`.

## 2 · Append-only: PASS

**Byte-prefix proofs.** For each file I ran `diff <(git show origin/main:<f>) <(head -c N <f>)`, which returned 0 lines each time. I also checked that sha256 of main's copy equals sha256 of the first N bytes of the landed copy:

| Record | Main bytes | Landed bytes | Shared sha256 |
|---|---|---|---|
| `PRESUMED_RULINGS.md` | 21359 | 23137 | `4cebbf966a03…` |
| `DOCKET-2026-09-24.md` | 37914 | 49971 | `c362e59cfb19…` |
| `NEXT_FREE.md` | 7977 | 9924 | `e6ea4a80dddd…` |
| `cost-ledger-2026-09-24.md` | 7986 | 9564 | `a699f522502f…` |

- Main's last byte is `0x0a` in all four. All five landed files end in `0x0a`, contain zero CR and zero NUL bytes, and decode as UTF-8.
- **Removed lines.** `git diff origin/main..HEAD | grep '^-' | grep -v '^---'` returns 0. The only five `-` lines in the diff are the `---` file headers.
- **Cost ledger.** It has no `-` line to list. The change is a pure append of 9 rows after main's row 4469 (`:62-70`: 4470, 4472, 4471, 4473, 4477, 4476, 4475, 4478, 4474). No in-place fill took place (see A1).
- **Founder's marks on removed lines:** 0, because there are no removed lines. The pattern works: `git grep -l -F` for both byte sequences over main finds 134 files (walled lanes excluded by pathspec; count only).

## 3 · The PR-10 note against the rulings: PASS

**Placement and numbering.**
- The note sits at `PRESUMED_RULINGS.md:342-348`: heading `:342`, (i) `:344`, (ii) `:346`, (iii) `:348`. It follows PR-10's last field (`:335-340`).
- It adds no heading. The `## PR-` headings are still PR-1 (`:11`) to PR-10 (`:306`), one each, and PR-10 is still PR-10.
- No prior text of PR-10 is changed or deleted. The byte-prefix proof in §2 covers all 340 lines of main's copy, including PR-10 at `:306-340`.

**Facts, checked against the bytes:**
- **SR-7 on main** (`RULINGS_2026-09-24.md:976-981`) reads: "on a collision the hand files the fork and takes the conservative reading; after 72 hours from the digest that names it, and only where a revert restores the prior state, nothing reaches a person, no anchor moves and no never-line item is touched, the hand proceeds under its first recommendation as a PRESUMED RULING in the ledger and says so in the digest". The note's (i) keeps the meaning. A5 covers the wording.
- **"The reopen edge landed (pull request 194, 13:11 IST)": TRUE.**
  - `gh pr view 194` shows MERGED at `2026-09-24T07:41:14Z`, which is 13:11:14 IST.
  - Main's `DOCKET-2026-09-24.md:63` reads "(13:11 IST) Landing 194 (U11f + door 4463; the presumed reopen edge PR-1) merged by rebase".
- **"BEFORE any digest named the fork": TRUE.**
  - Main's `exchange/digests/` holds one digest, `2026-09-24.md` (32 lines). It was added once, in `c96283f3` at 08:59:27 IST, and never changed.
  - It has no hit for `impact.expanded|impact_expanded|reopen|PR-10|confess|protect|U11f|SR-7`. Its one "collision" line (`:28`) is ruling 96's Gate A.
  - PR-10's own `:335` starts the clock at the 2026-09-25 09:00 IST digest.
- **"its reversal is not a bare revert": TRUE.** PR-10 `:328` says so, and so does DOOR-4463 `:376-379` (A3).
- **Ruling 33 as the basis: the citations match.**
  - `exchange/STANDING_AUTHORITY.md:107-111`: "33 · THE PRESUMED RULING — RULED 2026-09-13 … acts under a written assumption and records it in `exchange/PRESUMED_RULINGS.md` … It has force until he overturns it. The hand never blocks on him."
  - `RULINGS_2026-09-15.md:158`: "Ruling 33: never block on him."
  - `RULINGS_2026-09-24.md:952-953`: "ruling 33 already says the hand never blocks on you, and the presumed-rulings ledger exists". `:976` adds "ruling 33 of 2026-09-13".
  - So the note's "ruling 33 (2026-09-13: the hand never blocks on the founder) with this ledger as its record — a written assumption the founder may overturn" matches. See A2 on ruling 33's own limit.
- The note's engineering-judgment clause repeats PR-10's own reasoning (`:323-326`).

**Door 4463's alternative, in the door's own words.**
- DOOR-4463 on main:
  - `:71`: "The edge could ride that seal … That needs no new seal, no `fold.py` seat, no pin move and no rehearsal-chain change."
  - `:381`: "the smaller alternative of riding the mint's own `impact.assessed`".
  - `:394`: "The smaller alternative was to ride the mint's own `impact.assessed`, with no new seal."
- The note's (ii) says the alternative "KEEPS the reopen edge and changes only the word sealed: the confession rides the mint's own `impact.assessed` instead of sealing `impact.expanded` (DOOR-4463 :71, :381, :394)".
  - The three line citations are right.
  - "rides the mint's own `impact.assessed`" is the door's own phrase.
  - The edge is kept, which is `:71`'s point.
  - A3 covers the closing line.
- **"'The completed track stays complete' names the broken state door 4450 drove": TRUE.** DOOR-4450 `:272-277` drives `('protect_complete', ['served','unserved'], …)`, with I1 and I6 violated.
- **"(S4a)": TRUE.** DOOR-4463 `:143` and `:255`: with the completed-track refusal standing, a missing reopen refuses the confession outright.
- **(iii)** contradicts no record. A4 covers what it leaves unsaid.

## 4 · Nothing of his, nothing hold-close, no person-data: PASS

I swept all 314 added lines (from `git diff -U0`, keyed by new-file line). By class and location only:

- **Addresses:** one, at `DOCKET-2026-09-24.md:73`, at `@example.edu` (allowed). The other nine `@` are quoted diff-hunk markers and one prose `@` in `DOOR-4473.md` (`:58`, `:59`, `:60`, `:62`, `:80`).
- **Phone numbers:** 0 (NANP with separators and E.164).
- **Key and token shapes:** 0. I checked for an AWS id, a private-key block, GitHub, Slack, Stripe, `sk-`/`sk-ant-`, a Twilio SID, a JWT and a credential assignment.
- **URLs, SSN shapes, card shapes:** 0.
- **Hex of 32 characters or more:** 2, at `DOOR-4473.md:17-18`. Both are commit ids: `git cat-file -t` says commit for each, one is an ancestor of main, and the other has the same patch-id as main's `d4f8ecca`.
- **Names:**
  - One capitalised pair, a model name (`DOOR-4473.md:3`).
  - One person-like token (`DOOR-4473.md:84`), a fixture constant on main (`packages/spine/tests/test_living_loop.py:123`).
  - No founder name or handle in any added line, in the commit message or in the PR body. The commit message's only address is the attribution trailer's `@anthropic.com`, and the PR body has none.
- **Control, bidi and zero-width characters:** 0.
- **Hold-close and the vault:**
  - 22 added lines mention the vault, hold-close or a walled lane. All are in `DOOR-4473.md` (`:6` to `:255`), and each names a path, an anchor or a wall. None quotes or paraphrases vault content.
  - `DOCKET:72` and `DOCKET:79` name scratchpad paths only.
  - The PR-10 note quotes only main's own records.
  - This door read no vault path.
- **Transcription is faithful.** `DOOR-4473.md` is byte-identical to the door's original report (`scratchpad/doors/records-3-DOOR-4473.md`): 21168 bytes each, sha256 `06f67cc2d45b…` for both, `cmp` rc 0.

## 5 · Digest claims: PASS (0 claims)

- `grep -E '(^|[^0-9a-f])[0-9a-f]{64}  [^ ]'` over the added lines returns 0. Any 64-hex run returns 0. `[0-9a-f]{64}[[:space:]]+\S` returns 0.
- For information, the range's one hash prefix holds against main. It is `DOOR-4473.md:100`, main's `1_Vision.md` sha256. `git show origin/main:1_Vision.md | shasum -a 256` begins `19c6fc0a82a0`, and so does `evals/check_pins.py:14`. I hashed the file without reading it.

## 6 · Commit = PR: PASS

- I took the commit body after the subject and dropped `Co-Authored-By` and `Claude-Session`. I took `gh pr view 200 --json body` and dropped the review line and the attribution footer. With blank lines removed, `diff` returned rc 0 (the paragraph and the Landing-Basis line each).
- The PR title matches the commit subject (`diff` rc 0).
- The review line names this door: "the records door, worker 4484 (Opus 5.5), reviews this range; its report is transcribed into the next records landing."
- **Landing-Basis `exchange/RULINGS_2026-09-24.md at c96283f3`.** `c96283f3` is a commit and an ancestor of main. Its copy of the file (86881 bytes) is a byte-prefix of main's. Ruling 89 is at `:989`, and ruling 33 is cited at `:952` and `:976`.
- **The body's other claims hold:**
  - "the docket through 14:5x IST": the last entry is 14:53.
  - "NEXT_FREE through 4484": 4473 to 4484 are contiguous, and the next free id is 4485.
  - The docket's merge times match gh:
    - 197 at `08:39:26Z` (14:09 IST);
    - 198 at `08:52:13Z` (14:22 IST);
    - 199 at `09:21:01Z` (14:51 IST; the entry is labelled 14:52, after the event, not ahead of it).
- One body claim is false: the in-place fill (A1).

## BLOCKING findings

**None.**

## Advisory

1. **A1: the commit and PR body misdescribe the ledger change.**
   - The body says: "rows that carried '(usage pending)' when the third landing copied it now carry their usage — an in-place fill of a placeholder, disclosed here."
   - The range has no in-place fill. It removes 0 lines, main's ledger is a byte-prefix, and all 9 rows are appended.
   - No committed ledger on any ref ever held that placeholder:
     - `git log --all -S'usage pending'` is empty;
     - `grep -c pending` returns 0 for main's `d4f8ecca` and `c96283f3` copies, the third landing's tip `6e3f7724`, and every records and continuation ref.
   - The error is harmless over-disclosure: it confesses a rewrite that did not happen. But a record should describe its own change. The next records landing's body should say "rows 4470–4478 appended".
2. **A2: for the orchestrator to reconcile. The new basis rests on a classification the note asserts but does not test.**
   - Ruling 33 is the rule for "what the hand does in neither set" (`STANDING_AUTHORITY.md:105`). It carries its own limit: "If the reversal cost would cross the Set Two line, it is not a presumed ruling — it is his" (`:111-113`).
   - Set Two's ruling 20 says the hand never "rules a fork, or acts where a finding collides with a ruling" (`:84`).
   - The note itself calls the question "the fork" (`:344`, "BEFORE any digest named the fork"). PR-10 `:337-338` carries canon's "beyond the rules" reading of `impact.expanded` for his eye.
   - If the question was a fork, or a collision with canon, ruling 33 does not reach it. Only SR-7 does, and the note shows SR-7's conditions unmet.
   - The note settles the classification by the hand's own engineering judgment, the one PR-10 already made (`:323-326`).
   - **Recommendation:** the 2026-09-25 digest should state the classification (engineering, neither set) and the Set-Two test (PR-10 `:332-333`: "no real data exists under the presumption"). He can then overturn the classification, not just the label.
   - Not blocking: this is records-only, and the note corrects in the right direction.
3. **A3: (ii)'s closing line loosens the door's words.**
   - The door's alternative needs "no new seal" (`:71`, `:394`); the edge rides the seal the mint already stages.
   - "keep the edge, seal `impact.assessed`, no new seal word" can read as the edge sealing an `impact.assessed` of its own. It also drops `:71`'s "no `fold.py` seat, no pin move and no rehearsal-chain change".
   - The digest should carry `:394`'s sentence verbatim.
4. **A4: (iii) re-labels the 72 hours but does not say the window never bound him.**
   - PR-10 `:335-336` still reads "Say so within 72 hours … (the clock runs to 2026-09-28 09:00 IST)".
   - Under ruling 33 an entry "has force until he overturns it" (`STANDING_AUTHORITY.md:111`; the ledger's header, `PRESUMED_RULINGS.md:6-7`). His word has no deadline.
   - The digest should say so, and say that the 72 hours bound only the hand's promptness.
5. **A5: "SR-7 reads:" (`:344`) introduces a paraphrase, not a quotation.**
   - "CONSERVATIVE" is capitalised; main has "conservative".
   - "only" is inserted before "after 72 hours".
   - The tail "in the ledger and says so in the digest; the never-line is never crossed by silence" is dropped.
   - The quoted "under SR-7 …" lower-cases `:315`'s "Under".
   - The meaning is kept. This is cosmetic.
6. **A6: `DOOR-4473.md` carries both mark glyphs in prose, at `:10`, `:54` and `:243`.**
   - These are ruling 89's list, the door's own mark check, and its A9.
   - A byte scanner for founder's marks will count the file as marked. That is harmless while the report is never edited.
7. **A7: ledger rows 4475 (`:68`) and 4474 (`:70`) are lower bounds.** Each carries "(+ the pre-drop run)" and "after resume", disclosed in the row. Any day total summed from the ledger should say it is a lower bound.
8. **A8: outside this range, for information.**
   - Door 4442 ("the door on the second records landing", `NEXT_FREE.md:32`) has no report on main. `git grep -w 4442` over `evidence/` and `exchange/` finds only NEXT_FREE and the cost ledger, and this range does not add one.
   - I did not establish which PR it judged. PR 181 on `claude/records-2-2026-09-24` is CLOSED and unmerged. Whether a transcription is owed is the orchestrator's call.

## Could not verify

- **The 2026-09-25 digest** "says this plainly": it does not exist yet.
- **CI:** shards 1 to 6 were IN_PROGRESS at my read.
- **The ledger's figures** (tokens, tool uses, wall time): I could not check them against the harness's task notifications, which I cannot see.
- **DOOR-4473:** I verified that it is byte-identical to its original, and I verified its facts where they overlap this mandate (PR 194's time, DOOR-4463's lines, S4a, DOOR-4450, the `1_Vision.md` prefix). I did not re-run its other checks.
- **Docket entries from 13:43 to 14:52:** I checked only the three merge times. The unit facts rest on maker and door reports that are not on main.
- **Walls, not opened:**
  - `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env` and the vault.
  - The tree-wide searches (the mark count, and `git grep` for ruling 33, the fixture token and 4442) excluded the three lanes by pathspec and printed names or counts only.
- **Not run:** the full oracle, `land.sh`, `boot.sh`, `test_fictional_register.py`, `check_landing.py`.

## Cost

- **Agents:** one, this door (Opus 5.5). No sub-agents.
- **Worktrees:** one scratch worktree, removed.
- **Network:** `git fetch origin` and `gh pr view` only (200, 194, 197, 198, 199, and the `claude/records-2-2026-09-24` head).
- **Tokens:** about 0.16 M by the context counter.

SAFE
