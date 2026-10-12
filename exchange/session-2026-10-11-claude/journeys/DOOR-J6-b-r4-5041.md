*Saved verbatim by the orchestrating hand from door 5041's round-4 SubagentHandback message (DOOR-J6-b round 4: the ruling-64(b) bypass door over J6's re-cut `claude/j6-recut-4956`, `a947eb415..7cd8223d3`, round 4 `dee1fc7f0..7cd8223d3`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:52 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5041: ruling-64(b) bypass re-read of J6 round 4 on the re-cut (`claude/j6-recut-4956`; unit `a947eb415..7cd8223d3`; round 4 `dee1fc7f0..7cd8223d3`)

Worker 5041. I built none of this and worked report-only. I made no edit, commit, push or fetch in any repository, used no `gh`, and wrote only under `<scratchpad>/5041/r4/`, which is now deleted.

## Opening (measured)

- **Clock** (`date`): opened Mon Oct 12 12:34:23 IST 2026, closed 13:48:50 IST.
- **W** (`j6-recut-4956`): HEAD `7cd8223d31d79b4d75ba474e6c866327b8369ed1` at the opening and at the close.
  - `git status --porcelain | wc -l` gave 0 both times.
  - The only ignored path is `!! web/node_modules/`. It was present at the opening and is the maker's.
- **Ancestry and commits**:
  - `git merge-base --is-ancestor a947eb415 7cd8223d3` exits 0.
  - `git log a947eb415..7cd8223d3` lists 36 commits; `dee1fc7f0..7cd8223d3` lists 12.
  - The old worktree is still at `ba6d5cdf7`.
- **Numstat** matches the maker's files table, both columns:
  - Round 4: CHECKER_CHANGES 57/0, PROVISIONAL_SETTINGS 2/0, test_overlay_release 104/0, release.py 23/11, Holds.test.tsx 53/7, Holds.tsx 35/6.
  - Unit: ARCHITECTURE_MAP 2/1, CHECKER_CHANGES 328/0, PROVISIONAL_SETTINGS 14/0, console_api 8/1, holds.py 39/2, escalation.py 78/1, test_overlay_release 937/0, handoff.py 41/4, release.py 102/8, Holds.test.tsx 203/5, Holds.tsx 109/14.
- **Export**:
  - `git archive 7cd8223d3 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!*.env' ':!.env'`.
  - A grep for walled paths in the tar listing counted **0**. **No walled path was opened**; the walls were only named.
  - Every sabotage was restored from a pristine copy and checked with `cmp` (exit 0).
  - Before deletion, all 1768 archived files were byte-equal to the export.
- **Containers**: `docker ps -a --format '{{.Names}}' | grep -c 5041` gave 0 at the opening, after each run and at the close.
- **Runtime**: Python 3.14.3 locally; CI uses 3.12 and I have no CI evidence. Node v26.0.0.
  - Every run was `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5041 PYTHONPATH=<copy> python3 -P <runner>`, one module or test per shell call.
  - The runner sets its working directory in Python, so no shell `cd` was used. No shell variable was named `path`.
- **Read**: the maker's round-4 report; my own round 3; 5040's and 5042's round 3 (their findings sections); the round-4 diffs of every touched file; the register's round-3 addendum and round-4 note; `intake/intake.py`'s card transaction; `lexicon.ts`; the claim path (`triage/handoff.py::claim_handoff`, 0127's owner trigger).
- **Disclosures**:
  1. My first real-code probe run errored 4 of 5 probes with `AttributeError: 'DoorProbeR4_5041' object has no attribute '_claim'`. I had left out a borrowed helper. I added it, and the re-run gave `Ran 5 tests in 509.654s` / `OK`.
  2. For the "indexed copy", I made a second extract of the same archive in my scratch, then ran `git init` and `git add -A` there: 1768 files indexed, equal to the archive's 1768. No commit was made, and the copy is deleted.
  3. The re-drives of σK, σA2 and σS ran only the named witness.

## 1. My round-3 A1: σK, σA2, σS against the tip's code

The three sabotages are applied exactly as I built them in round 3. The target files are byte-equal between `ba6d5cdf7` and `7cd8223d3`: `git diff --stat` over escalation.py, holds.py and handoff.py prints nothing.

| sabotage | shipped witness that catches it | red (verbatim) |
|---|---|---|
| σK: clock keyed on `c.overlay = 'contact_attempted'` alone | **W-J6-14**, line 1999 | `AssertionError: Lists differ: [] != ['handoff_unconfirmed']` (`Ran 1 test in 143.826s`) |
| σA2: late-render read's attempt side `LIKE 'redirect.%%'` | **W-J6-2** (its new holds read), line 1424 | `AssertionError: True is not False : a render with no recorded attempt read as following one` (17.557s) |
| σS: attempt read keeps only the claimed owner's attempts | **W-J6-15**, line 2050 | `AssertionError: Lists differ: ['handoff_unconfirmed'] != []` (137.229s) |

**All three bypasses are closed.** No probe still passes every shipped witness.

**Reading the three witnesses as a bypass door:**
- W-J6-14's only setup assertion (`overlay == 'engaged'`) is a precondition, not the leg.
- An "always fire" shortcut is refused by W-J6-1, -8, -13 and -15, which assert `[]` while someone is acting.
- A hard-coded `rendered_after_attempt = False` is refused by W-J6-5.
- W-J6-15's closing by-list (`['dean-rivera', 'fictional-second-seat']`) confirms that the second attempt really came from the second seat.
- None of the three maker sabotages is too narrow: each is the one I drove green in round 3.

**One sabotage of my own per witness, not in the maker's list.** Each probe passes on the real code (`Ran 5 tests in 509.654s` / `OK`).

| id | form | past witness | result |
|---|---|---|---|
| σM | the claim lateral reads the **first** claim, not the newest (`max(s.created_at)` → `min(…)`) | W-J6-14 | **GREEN**: whole `test_overlay_release` `Ran 31 tests in 800.532s` / `OK`. Probe PM: dean-rivera claims; at +60 s he is deactivated and a second fictional seat re-claims; beat once the first claim is past 2 min 5 s and the second is under 2 min. Under σM, line 114: `Lists differ: ['handoff_unconfirmed'] != []` |
| σS2 | the re-open check counts only the owner's attempts | W-J6-15 | **GREEN**: whole module `Ran 31 tests in 809.555s` / `OK`. Probe PS2: three owner attempts, the clock fires, the task is answered, then the second seat records an attempt and a beat runs. Under σS2, line 137: `Lists differ: ['handoff_unconfirmed'] != ['handoff_unconfirmed', 'handoff_unconfirmed']` |
| σT | Holds.tsx `{releasable && renderedLate` → `{releasable && (renderedLate \|\| !attemptOpen)` | W-J6-2's read, at the console layer | **GREEN**: vitest Holds `Tests  41 passed (41)`. Restored, `cmp` 0 |

What each green means:
- **σM**: a re-claim is reachable. The claim refuses only when the old owner is still active (`claim_handoff`: `already_owned`), and 0127 stages a new `owner_claimed` fact. The code's own sentence "a re-claim restarts the rung" therefore has no witness: a regression would escalate a new owner on the previous owner's clock.
- **σS2**: the hand's reading ("any named human's attempt resets the clock and counts") is now held for the reset (W-J6-15) but not for the re-arm after an answer.
- **σT**: under σT, every ordinary rendered card at `contact_attempted` with no attempt would read "The page showed a better door after the attempt was recorded." The incumbent rendered-row sentence ("the deflection was rendered — a named human confirms …") has no positive pin in Holds.test.tsx; a grep finds only the `.not.toContain` lines 610 and 674. Yet 12 base cases render it through the default fixture.

## 2. My round-3 A2: "after this case opened"

- **It is the clock that runs.**
  - Both pass 1c and `web_unrendered` measure `spine.cards.created_at`.
  - In the lexicon, "Case opened" is the `report.received` event (`lexicon.ts:292`: `'event:report.received': 'Case opened', // L426`).
  - `intake/intake.py` inserts the card, inserts the report and stages `report.received` inside one `conn.transaction()` (lines 145–177). Both timestamps default to `now()`, so they are the same moment.
- **The old phrasings are gone from every live sentence.** `git grep -E "report arrived|card was created|after the report|received_at"` over the touched code and witnesses finds them only inside struck-through comments: `Holds.tsx:495`, `Holds.test.tsx:351` and `:729`, `release.py:258`.
  - The remaining `received_at` hits are other surfaces' own clocks (`console/queue.py`, `Storm.tsx`, quarantine, `console_api.py`'s received_at law), not J6 sentences.
  - Live: the 409 reads "… from {X} UTC, 2 minutes after this case opened.", and S1 reads "From N minutes after this case opened, …".
- **No witness pins a sentence that names another clock.**
  - W-J6-1 asserts `'minutes after this case opened'`, plus `opens + " UTC"` computed from `cards.created_at + 2 minutes`, which is the code's own clock.
  - One fixture-only caveat: `_age` backdates `cards.created_at` but not the `report.received` staging time, so inside the witnesses the Ledger's "Case opened" and the card's clock differ. In the product they cannot.

## 3. My round-3 A4: the register's counts

My commands on the tip's register, all matching the maker:
- `grep -c '^## '` gives **60**.
- An `awk` fence toggle gives **24** lines inside fences, at **891–1042**, and **36** headings outside fences.
- `^## [0-9]` outside fences gives **35**, and plain `grep -c '^## [0-9]'` also gives 35.
- The one non-numbered heading outside fences is line 705, `## DL1 observed local evidence…`. The 32-family headings sit at 729, 760 and 785 (`32a`, `32b`, `32c`) and 865 (`32 (provisional)`).

## 4. Rulings 64, 64(b) and 89 over round 4

- **Python** (`test_overlay_release.py`, same definitions as before), `dee1fc7f0` → `7cd8223d3`:
  - Test methods / helpers go from 29/23 to **31/24**. Calls in tests go from 269 to **283**; calls in helpers stay 10.
  - **0 defs removed. 3 changed, each losing 0 calls:**
    - W-J6-1 gains `assertIn('minutes after this case opened', …)` and `assertLessEqual(self._longest_sentence(…), 20)`.
    - W-J6-2 gains `assertIs(self._holds(card).get('rendered_after_attempt'), False, …)`.
    - W-J6-9 gains `assertLessEqual(self._longest_sentence(…), 20, name)`.
  - **3 defs added**: `_longest_sentence` (0 calls), W-J6-14 (3) and W-J6-15 (7).
  - Calls in tests: 2 + 1 + 1 + 3 + 7 = 14, which is 269 → 283.
- **TSX** (`Holds.test.tsx`, door 4993's rule): statements 105 → **110**, `it(` lines 34 → **35**. 6 statements removed and 11 added (105 − 6 + 11 = 110).
  - **Each removal is a re-pin of the same `.toContain` onto the new sentence**, before → after:
    - base case "an ENGAGED overlay says why there is no act…": `'The page has not confirmed the guidance'` → `'The page has not confirmed it showed a better door.'`
    - base case "…OFFER ITS ACT…": `'From 2 minutes after the report arrived, a named human ' + 'may record their own attempt here.'` → `'From 2 minutes after this case opened, …'`
    - the J6-H1 block: `'The page has not confirmed the guidance'` → the new sentence
    - J6-H3: `'The page confirmed the guidance after the attempt was ' + 'recorded.'` → `'The page showed a better door after the attempt was ' + 'recorded.'`
    - J6-H5: `'From 7 minutes after the report arrived…'` → `'From 7 minutes after this case opened…'`
    - J6-H7: `'The page has not confirmed the guidance.'` → `'The page has not confirmed it showed a better door.'`
  - The two prefix pins become full sentences, which is equal or stronger. The base cases' `.not.toContain` and `.signhold` lines are byte-unchanged.
  - **Added**: J6-H2's and J6-H8's `queryAllByText('DRAFT, not locked')).toHaveLength(1)`, J6-H6's third sentence, and J6-H8's two kickers.
- **Register**: I compared the round-4 note's two fenced lists with my enumeration by script. Python 6 defs, identical **True**; TSX 17 lines, identical **True**.
  - Every red is listed per commit ("Round 4's work, each its own commit, red first").
  - **Append-only**: over `a947eb415..7cd8223d3`, CHECKER_CHANGES is 328/0 and PROVISIONAL_SETTINGS 14/0, so 0 removed lines. Round 4's register change is one append hunk, `@@ -1134,0 +1135,57 @@`.
- **Nothing is removed or weakened.**

## 5. Ruling 123

`git diff --name-only a947eb415 7cd8223d3` names 11 files. `tools/stranger_sources.json` at the tip binds 14 files, the json itself is not among the 11, and the intersection is empty. `stranger.check_source()` on the indexed copy was accepted (14 files bound), and `test_stranger` ran 34 tests / `OK`.

RULING 123: not engaged (measured)

## 6. The re-cut as a checker-change question

- **`git range-diff a947eb415..dee1fc7f0 df4ffa791..ba6d5cdf7`**: 23 pairs are marked `!`, and one commit is unpaired (`5c3c09ba6 <` / `> 4d211a9fa`, the register commit).
  - The `!` markers come from each pick's `(cherry picked from commit …)` line and from context lines on EM-1's re-cut base.
- **By script I compared each pick's added and removed lines with its original's, file by file.**
  - Every pick carries its `-x` line (24 of 24).
  - **Every test file's lines are identical to the original's** (`True`).
  - Only two files differ, and they are the two conflicts:
    - `96955d38b`, `console_api.py`: the 7 added docstring lines are identical; only the closing-quote line differs. An AST comparison of `console_api.py` at `a947eb415` and at the tip, with docstrings stripped, prints **True**, so no code moved.
    - `5c3c09ba6`, `PROVISIONAL_SETTINGS.md`: the file after the pick is byte-identical to the original's after its own commit (`cmp` exit 0). The base already carried main's 193 lines (sha256 `04714312aae1a99a`).
- **Neither resolution changes any check's bytes or teeth.**

## 7. Modules and checks (once each, `SPINE_TEST_WORKER=5041`)

| check | result |
|---|---|
| `test_overlay_release` | `Ran 31 tests in 806.274s` / `OK` (I4b passes on this base, which carries PII-1) |
| `test_governed_handoff` | `Ran 91 tests in 658.926s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 39.815s` / `OK` |
| `test_fictional_register` (indexed copy) | `Ran 13 tests in 13.379s` / `OK` |
| `test_stranger` (indexed copy) | `Ran 34 tests in 5.591s` / `OK` |
| web (`npm ci` exit 0, `npm test`, in my export) | `Test Files  11 passed (11)` / `Tests  381 passed (381)`; the export's `node_modules` was deleted with the export |
| person-data guard (tip's `pii.py`, byte-equal to main's: `git diff --quiet a2eed0dfb 7cd8223d3 -- packages/spine/pii.py` exits 0) | round 4: **274** added lines in 6 files, per line `[]`, per file `[]`; unit: **1861** lines in 11 files, `[]` and `[]` |
| containers at close | 0 |

## BLOCKING

**None.** All three of round 3's bypasses (σK, σA2, σS) are caught by shipped witnesses (W-J6-14, W-J6-2, W-J6-15). Round 4 removes no def and no assertion call, and its six TSX removals are same-promise re-pins recorded verbatim. The register is append-only, ruling 123 is not engaged, and the re-cut's two conflict resolutions move no check.

## Advisory

- **A1. Three new gaps past the new witnesses, each driven green with a probe; the real code is correct on each.** Dispatching witnesses is the orchestrator's call.
  - σM (re-claim): "a re-claim restarts the rung" is unwitnessed. Probe PM's shape is the witness.
  - σS2 (re-arm after an answer): a second seat's new attempt is not held to re-arm the clock. Probe PS2's shape is the witness.
  - σT (console): the late-render sentence's branch is held only positively (J6-H3). Nothing pins the ordinary rendered row's own sentence at `contact_attempted`, so a widened branch would tell every rendered card "after the attempt was recorded". A positive pin of the incumbent sentence on the default fixture closes it.
- **A2. A fixture caveat, not a defect.** J6's witnesses backdate `cards.created_at` and leave `report.received` alone, so in test data "this case opened" (the Ledger's event) and the measured clock differ. In the product they are one transaction.

## Could not verify

- I did not run modules outside the brief under any sabotage. σM and σS2 were checked against `test_overlay_release` only: `handoff_unconfirmed` is named only there, and grep is weak evidence of absence.
- I have no CI (Python 3.12) evidence.
- The design questions (S3's wording, the kicker, the ⚑ line's neighbourhood in `TaskRow`) belong to doors 5042 and 5040; I did not judge them.
- I did not read the hand's STATE file, which is not in W.

SAFE
