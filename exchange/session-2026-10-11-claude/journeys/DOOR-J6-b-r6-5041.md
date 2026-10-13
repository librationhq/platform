*Saved verbatim by the orchestrating hand from door 5041's round-6 SubagentHandback message (DOOR-J6-b round 6 under §4.8b, the ruling-64(b) and ruling-123 door over J6's round 6, `a07e56a0b..76468cbbe`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:01 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5041: ruling-64(b) and ruling-123 re-read of J6 round 6 (`claude/j6-recut-4956`, `a07e56a0b..76468cbbe`)

Worker 5041. I built none of this and worked report-only. I made no edit, commit, push or fetch in any repository and used no `gh`. I wrote only under `<scratchpad>/5041/r6/`, now deleted.

## Opening (measured)

- **Clock** (`date`): opened Tue Oct 13 17:29:42 IST 2026, closed 18:00:39 IST.
- **W** (`j6-recut-4956`): HEAD `76468cbbe2e185a98998e4fb5e5ae5aeea48f511` at the opening and at the close.
  - `git status --porcelain | wc -l` gave 0 both times; the only ignored path is `!! web/node_modules/`.
  - `git log a07e56a0b..76468cbbe` lists 4 commits: `03bd5512f`, `653872a97`, `a301cbc0b`, `76468cbbe`.
  - The numstat matches the hand's: CHECKER_CHANGES 44/0, test_overlay_release 98/3, release.py 9/3, Holds.test.tsx 7/1.
- **Export**:
  - `git archive 76468cbbe -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!*.env' ':!.env'`.
  - A grep for walled paths in the tar listing counted **0**. **No walled path was opened.**
  - Each sabotage was restored from a pristine copy and checked with `cmp` (exit 0). All 1768 archived files were byte-equal to the export before deletion.
- **Containers**: `docker ps -a --format '{{.Names}}' | grep -c 5041` gave 0 at the opening, after each run and at the close.
- **Runtime**: Python 3.14.3 locally; CI uses 3.12 and I have no CI evidence. Every run was `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5041 PYTHONPATH=<copy> python3 -P <runner>`, one module or test per call. The runner sets its working directory in Python: no `cd`, and no variable named `path`.
- **Read**: the maker's round-6 report, whole; my round-5 report; the four commits' diffs; the register's round-6 note.

## 1. My round-5 A1: the three witnesses, re-driven under their sabotages

| sabotage | witness | red from my run |
|---|---|---|
| σR2: the attempt lateral drops `AND s.created_at >= k.at` | **W-J6-17**, line 2236 | `AssertionError: Lists differ: ['handoff_unconfirmed'] != []` (`Ran 1 test in 203.199s`) |
| σV: the re-open check's subquery drops `variant = 'human_recorded'` | **W-J6-14, extended**, line 2062 | `AssertionError: Lists differ: ['handoff_unconfirmed', 'handoff_unconfirmed'] != ['handoff_unconfirmed']` (144.270s) |
| σD: the overlay row's mark condition → `(true)` | **J6-H11** | `AssertionError: expected [ <p class="exportnote"></p> ] to have a length of +0 but got 1` / `Tests  1 failed \| 43 passed (44)` |

**Each witness measures the claim my A1 named.**
- **W-J6-17**: the previous owner's three attempts do not spend the new owner's rung.
- **W-J6-14**: a render does not re-arm an answered clock.
- **J6-H11**: the incumbent rendered row carries no mark.

**Do they pass for the right reason?** I read the fixtures and drove one window check.

- **W-J6-17.** C is dean-rivera's claim; his three attempts follow at once. Every wait is on the database clock.
  - At C + 60 s he is deactivated and the second seat re-claims (R).
  - At R + 60 s the seat records one attempt. The beat comes at R + 125 s, with the seat's attempt asserted under two minutes old (FIXTURE).
  - The beat is 5 s past the re-claim's own two minutes, so the re-claim alone would fire there. On the real code the clock stays quiet only because the seat's attempt, 65 s old, restarted the rung.
  - **Window drive**: with `HANDOFF_ATTEMPTS_PER_RUNG = 0`, so that no attempt resets anything, W-J6-17 reds at line 2236: `Lists differ: ['handoff_unconfirmed'] != []` (202.587s). **It passes for the right reason, not by slack.** σR2 reds it because dean-rivera's attempts at about R − 60 s are counted and anchor nothing later than R.
  - The fixture's 60 s gap means a window error narrower than 60 s before the re-claim (say `>= k.at - 30 s`) would not be seen. That is a limit of the witness, not a defect.
- **W-J6-14, extended.**
  - The first beat runs at the claim + 125 s and opens the task. The task is answered, the late render stages its seal and a machine `contact_attempted` (the card was `engaged`), and a beat follows at once.
  - At that beat the claim is already more than 2 min old. With no answered task blocking, the clock would open a second task, which is σV's red.
  - The real code keeps one task because the answered task blocks the re-arm and the render is not a human attempt. The order is guaranteed: the render's transaction follows the task's.
- **J6-H11.** The default `contact_attempted` fixture has no attempt open, no late render and no texted report. The real condition `attemptable || renderedLate || !releasable` is false there, so 0 marks. This is the right reason.

## 2. `release.py` +9 −3

- The whole diff is one dated comment (7 lines) and the fifth sentence of the `not texted and web is None` refusal. "When a page showed a better door, that showing is the contact attempt, and no other is recorded." becomes "Once a page has shown a better door, no further attempt is recorded here."
- An AST comparison of `release.py` at `a07e56a0b` and `76468cbbe`, with every string constant blanked, prints **True**: no branch, predicate or seam moved. **Only words changed.** Nothing to judge under 64(b) beyond the witnesses' re-pins (item 3).

## 3. Nothing weakened

- **Python**, `a07e56a0b` → `76468cbbe`: test methods / helpers go from 32/24 to **33/24**; calls in tests from 296 to **309** (296 + 2 + 0 + 4 + 7).
  - 0 defs removed.
  - **W-J6-5** loses `assertIn('that showing is the contact attempt', …)` and gains three:
    - `assertIn('no further attempt is recorded here', …)`;
    - `assertNotIn('is the contact attempt', …)`;
    - the record by `staging_seq`, `['redirect.contact_attempted:human_recorded', 'redirect.deflection_sealed']`.
  - **W-J6-6** swaps one for one: `'that showing is the contact attempt'` → `'no further attempt is recorded here'`. This is **equal strength, not strictly more.** The absent phrase and the record are added to W-J6-5 only. The new phrase still tells this refusal from the other two: the young-card 409 and the state 409 contain neither phrase.
  - **W-J6-14** gains 4, losing 0.
  - **W-J6-17** is added, with 7 calls.
- **TSX** (door 4993's rule): statements go from 120 to **122**, `it(` lines stay at **38**. 0 removed and 2 added: J6-H9's `expect(kick).toBe('escalation · the handoff went unconfirmed past its clock')` and J6-H11's `queryAllByText('DRAFT, not locked')).toHaveLength(0)`.
- **The register.**
  - The round-6 note's lists against my enumeration, by script: Python identical **True** (4 defs); TSX identical **True** (2 lines).
  - The note names every change before and after, and every red per commit, including **J6-H10's own bite**: "the task row's mark suppressed whenever an overlay row shows … `Tests 1 failed | 383 passed (384)`". It also carries J6-H9's drift red, the three A1 reds, R6-1, and door 5042's quoted admission.
  - **Append-only**: round 6 is one hunk, `@@ -1254,0 +1255,44 @@`, 44/0. Over the unit (`a947eb415..76468cbbe`), CHECKER_CHANGES is 435/0 and PROVISIONAL_SETTINGS 14/0.

## 4. Ruling 123

- `git diff --name-only a07e56a0b 76468cbbe` gives the 4 files above. Intersected with the 14 bound files of `tools/stranger_sources.json`: `[]`. Over the unit `a947eb415..76468cbbe` the intersection is also `[]`.
- `git diff --quiet a947eb415 76468cbbe -- tools/stranger_sources.json` exits 0.
- `stranger.check_source()` on the indexed copy: **PASS**, 14 files bound.
- `SEALED` (12 paths, parsed from the tip's `tools/session.py`) ∩ round 6 = `[]`, and ∩ the unit = `[]`.
- My round-5 answer stands.

RULING 123: not engaged (measured)

## 5. Modules (once each, `SPINE_TEST_WORKER=5041`)

| check | result |
|---|---|
| `test_overlay_release` | the 1-min load read **8.06** at start (`{ 8.06 7.11 7.19 }`, ≤ 10), so I ran it: `Ran 33 tests in 1128.729s` / `OK`; load after `{ 13.14 12.55 10.18 }` |
| `test_human_act_actor` | `Ran 10 tests in 16.288s` / `OK` |
| `test_journey_1_member_reports` | `Ran 1 test in 19.481s` / `OK` |
| `test_console` | `Ran 54 tests in 16.632s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 38.250s` / `OK` |
| `test_stranger` (indexed copy: `git init` and `git add -A` in my scratch, 1768 = 1768 files, no commit) | `Ran 34 tests in 4.974s` / `OK` |
| web (`npm ci` exit 0, `npm test`, in my export) | `Test Files  11 passed (11)` / `Tests  384 passed (384)`; the export's `node_modules` was deleted with it |
| person-data guard (the tip's `pii.py`, byte-equal to main `659efeedd`'s) over `a07e56a0b..76468cbbe` | **158** added lines in 4 files, per line `[]`, per file `[]` |
| containers at close | 0 |

## BLOCKING

**None.**
- My round-5 gaps σR2, σV and σD are caught by W-J6-17, the extended W-J6-14 and J6-H11, each for the claim it names and for the right reason.
- `release.py` changed words only.
- Nothing is removed or narrowed: W-J6-6's swap is one for one at equal strength, and W-J6-5's adds two facts.
- The register is append-only and complete, and ruling 123 is not engaged.

## Advisory

- **A1. W-J6-6 re-pins one for one.** The brief's "W-J6-5/6 assert strictly more" holds for W-J6-5 only. W-J6-6's swap is equal in strength and is registered as such.
- **A2. W-J6-17's limit.** The old owner's attempts sit 60 s before the re-claim, so a window error narrower than 60 s (`>= k.at - 30 s`, say) would pass. The real code's `>= k.at` is exact, so this is noted, not owed.

## Could not verify

- I have no CI (Python 3.12) evidence.
- EM-1's re-cut `a947eb415` is not yet on main `659efeedd` (`--is-ancestor` exits 1). J6 still lands only after EM-1.
- The deferred mark condition for EM-1's locked sentences is the re-cut's question, not this delta's.
- The design wording (R6-1, the kicker) belongs to door 5042, and I did not judge it.
- `test_governed_handoff` and `test_fictional_register` were not in this brief and were not run.

SAFE
