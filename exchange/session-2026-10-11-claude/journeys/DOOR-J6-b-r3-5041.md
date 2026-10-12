*Saved verbatim by the orchestrating hand from worker 5041's round-3 SubagentHandback message (DOOR-J6-b round 3, the ruling-64(b) door over J6 round 3, 685fe4f51..ba6d5cdf7 on claude/j6-held-card-4956; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:46 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5041: ruling-64(b) bypass check on J6 round 3 (`claude/j6-held-card-4956`, `685fe4f51..ba6d5cdf7`)

Worker 5041. I built none of this and worked report-only: no edit, commit, fetch, push or gate in W, H or any other repository.

## Opening (measured)

- **Clock** (`date`): opened Mon Oct 12 02:18:17 IST 2026. The session limit cut me off at about 02:30. I resumed at 05:35:23 IST and closed at 06:44:29 IST.
- **W**: HEAD was `ba6d5cdf70a42b4f3cb00725261e79af9f2055db` at the opening, at the resume and at the close. `git status --porcelain | wc -l` was 0 each time. The only ignored path is `!! web/node_modules/`, the maker's.
  - `git log --oneline 685fe4f51..ba6d5cdf7` lists 9 commits.
  - The numstat matches the maker's seven rows exactly: CHECKER_CHANGES 60/0, PROVISIONAL_SETTINGS 2/0, escalation.py 6/1, test_overlay_release 149/0, release.py 16/4, Holds.test.tsx 40/5, Holds.tsx 21/2.
  - Whole unit (`df4ffa791..ba6d5cdf7`): `11 files changed, 1802 insertions(+), 34 deletions(-)`.
- **Containers**: `docker ps -a --format '{{.Names}}' | grep -c 5041` gave 0 at the opening, at the resume, after every run and at the close.
  - `test_stale_clock` leaked `spine-intake-test-pg-5041`, my own, and I removed it with `docker rm -f -v`.
- **Export**:
  - Made with `git archive ba6d5cdf7 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!*.env' ':!.env'`. A grep for walled paths in the tar listing counted 0.
  - At the resume, all 1701 archived files were byte-equal to the export (Python `tarfile` comparison). The same comparison gave 0 differing just before I deleted it.
  - Each sabotage was restored from a pristine copy and checked with `cmp` (exit 0) before the next.
  - The export, my scripts, probes and logs are deleted (`ls` → `No such file or directory`).
- **Runtime**: Python 3.14.3 locally (`python3 --version`); CI runs 3.12 and I have no CI evidence. Node v26.0.0.
  - Every unittest run was `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5041 PYTHONPATH=<export> python3 -P <runner>`, one module or test per shell call.
  - The runner sets its working directory in Python, so no shell `cd` was used and no shell variable was named `path`.
- **Done before the interruption**: items 1, 3 and 4; item 5's grep; and from item 6 the `test_overlay_release` baseline, archmap, the person-data guard and vitest. The baseline's log was complete, with summary and exit line.
- **Done after the resume**: item 2 entirely, item 5's red/green, and item 6's four remaining modules. No run I rely on died mid-flight.
- **Disclosures**:
  1. vitest ran in my export of the tip bytes, not in W (`npm ci` exit 0 there).
  2. The four confirmations under σA, σC, σF and σH, and the σR drive (item 5), ran only the named witness. σS ran on the J6 class only, not the whole module.
  3. Round 2's probe slip did not recur: the probe module binds no foreign TestCase at module level, and its real run reported `Ran 3 tests`. I appended probe PS after that real run and ran PS separately on the real code.

## Item 1: assertion multisets, `685fe4f51` → `ba6d5cdf7`

Definitions are the addendum's own:
- **Python**: a def directly in the module or in a module-level class. `test*` is a test method; anything else is a helper. Calls are `ast.Call` named `assert…`/`fail…`, found by `ast.walk` and compared by `ast.unparse` as a Counter.
- **TSX**: door 4993's statement rule.

| | base `685fe4f51` | tip `ba6d5cdf7` |
|---|---|---|
| test methods / helpers | 24 / 22 | 27 / 23 |
| assertion calls in tests / helpers | 241 / 8 | 255 / 10 |
| TSX `expect(` statements / `it(` lines | 97 / 32 | 101 / 34 |

- **Python**: 0 defs removed. 2 changed, each losing 0 calls:
  - W-J6-3 gains `self.assertEqual((seals[0].get('cadence_from'), 'owner_last_acted_at' in seals[0]), (third.isoformat(), False))`.
  - W-J6-9 gains `self.assertIn('holds no report' if name == 'report-less' else 'another channel', refused.json()['detail'], name)`.
  - 4 defs added: `_claimed_episode` (2 calls), W-J6-11 (3), W-J6-12 (4), W-J6-13 (5).
  - Calls in tests: 1 + 1 + 3 + 4 + 5 = 14, which is 241 → 255.
  - **Nothing is removed and nothing is replaced.**
- **TSX**: 3 statements removed and 7 added (97 − 3 + 7 = 101). The 3 removals are the two re-pins:
  - **The base case "an ENGAGED overlay says the row will OFFER ITS ACT — never that it clears"**:
    - before: `expect(container.textContent) .toContain('after 2 minutes a named human may record their own ' + 'attempt here')`
    - after: `expect(container.textContent) .toContain('From 2 minutes after the report arrived, a named human ' + 'may record their own attempt here.')`
    - Its `.not.toContain('this row clears when')` is byte-unchanged.
  - **J6-H5**:
    - `.toContain('after 7 minutes a named human may record their own ' + 'attempt here')` → `.toContain('From 7 minutes after the report arrived, a named human ' + 'may record their own attempt here.')`
    - `.not.toContain('after 2 minutes')` → `.not.toContain('From 2 minutes')`.
    - This is equal strength under the new wording. The old negative could no longer see a hard-coded 2 in "From 2 minutes after…", and the positive with a served 7 still catches any literal.
  - **New statements**: J6-H6's two (the web reach sentence; `.not.toContain('reported by text')`) and J6-H7's two (`.not.toContain('undefined')`; `.toContain('The page has not confirmed the guidance.')`).
- **The round-3 addendum against my enumeration**, compared by script: Python 6 defs, identical **True**; TSX 10 lines (3 "−" and 7 "+"), identical **True**.
  - **Every replacement and removal is quoted verbatim in the addendum; nothing is missing.**
  - The counts it states (27 test methods, 23 helpers, 255 calls, 101 statements, 34 `it(` lines) are all correct.
- No other test module is touched: the numstat names only these two test files.

## Item 2: my round-2 A1, re-driven, and the next gap past each new witness

| id | form | witness | result |
|---|---|---|---|
| σA | the late-render read counts any `redirect.%` staged after the attempt | W-J6-11 | **RED**, line 1686: `Tuples differ: (True, True) != (True, False)` (`Ran 1 test in 24.191s`) |
| σC | the attempt read drops its literal and variant filters | W-J6-12 | **RED**, line 1732: `Lists differ: ['card_waiting_owner_assigned'] != ['card_waiting_owner_assigned', 'handoff_unconfirmed']` (144.935s) |
| σF | the re-open check's `t.kind` clause is dropped | W-J6-12 | **RED**, line 1732, the same difference (150.958s) |
| σH | `HANDOFF_ATTEMPTS_PER_RUNG = 1` | W-J6-13 | **RED**, line 1769: `Lists differ: ['handoff_unconfirmed'] != []` (144.452s) |
| σA2 (mine, past W-J6-11) | the late-render read's attempt side counts any `redirect.%` (`a.literal = 'redirect.contact_attempted' AND variant = human_recorded` → `a.literal LIKE 'redirect.%%'`) | W-J6-11, W-J6-5, W-J6-6 | **GREEN**: whole module `Ran 27 tests in 635.063s`, `FAILED (failures=1)`, I4b only. Probe P2 (W-J6-2's shape: manual episode, late render, no attempt) passes on the real code; under σA2: `True is not False : P2: a render with no recorded attempt read as following an attempt` |
| σK (mine, past W-J6-12) | the claimed-owner clock fires only for `contact_attempted` (`c.overlay IN ('engaged','contact_attempted')` → `= 'contact_attempted'`) | W-J6-12, W-J6-3, W-J6-8, W-J6-13 | **GREEN**: whole module `Ran 27 tests in 594.524s`, I4b only. Probe PK (claimed, silent, card still `engaged`, beat at claim + 2 min 5 s) passes on the real code; under σK: `Lists differ: [] != ['handoff_unconfirmed']` |
| σH2 (mine, past W-J6-13) | `HANDOFF_ATTEMPTS_PER_RUNG = 2` | W-J6-13, W-J6-3 | **RED**, caught by round 3's own rename assertion: W-J6-3 line 1302, `Tuples differ: ('2026-10-12T00:50:56.296053+00:00', False) != ('2026-10-12T00:50:56.325553+00:00', False)` (module `FAILED (failures=2)`, the other being I4b) |
| σS (mine, extra, past W-J6-13) | only the claimed owner's attempts count (`AND s.payload->>'by' = <owner's handle>` added to the attempt read) | W-J6-13, W-J6-8, W-J6-3 | **GREEN**: J6 class `Ran 13 tests in 503.250s` / `OK`. Probe PS (dean-rivera attempts; at +60 s a second fictional seat logs in and attempts; beat once the first attempt is past 2 min) passes on the real code (`Ran 1 test in 148.608s` / `OK`); under σS: `Lists differ: ['handoff_unconfirmed'] != []` |

What the four new witnesses now hold:
- All four of round 2's green sabotages now red, as the maker reports.
- **The three-attempt count is held from both sides**: W-J6-13 holds the second attempt, and W-J6-3's `cadence_from` equality holds the third. I had predicted σH2 green; the run refuted that.

The holes, named:
- **σK**: the case at the centre of rulings 246 and 189 is held by no shipped witness: a claimed owner stays silent while the never-rendered card is still `engaged`.
  - W-J6-12 folded round 2's probe PF into a construction whose late render moves the card to `contact_attempted` before the beat. Every other clock witness records an attempt first.
  - The real code escalates correctly (PK).
- **σA2**: on W-J6-2's card (late render, no attempt), a regression would show "The page confirmed the guidance after the attempt was recorded." where no attempt was ever recorded.
- **σS**: the hand's reading recorded in the round-3 addendum ("any named human's attempt resets the clock and counts") has no witness. All attempts in the suite are by the owner.

## Item 3: A2, A5, A6 as recorded

- **A2 is true.**
  - `git merge-base --is-ancestor df4ffa791 a2eed0dfb` exits 1, and `df4ffa791 ba6d5cdf7` exits 0.
  - `git merge-base --is-ancestor f05c1bc6b df4ffa791` exits 1 (PII-1 is not beneath EM-1).
  - `claude/em1-texted-end-build-4788` resolves to `df4ffa791`.
  - The addendum's quotation of my round-2 line is verbatim (`grep -c -F` → 1 in `DOOR-J6-b-r2-5041.md`).
  - "J6 lands only after EM-1" stays true after EM-1's re-cut. The sentence "stacked on `df4ffa791`" will need a dated line pointing back to it once J6 is re-cut.
- **A5 is true.**
  - `Holds.tsx` now renders the minutes clause only under `Number.isFinite(minutes)`, keeps "The page has not confirmed the guidance. " and appends `WEB_REACH`.
  - J6-H7 witnesses it. My sabotage σM (`Number.isFinite(minutes)` → `minutes !== null`) reds J6-H7: `expected 'emergency hold · blocks every termina…' not to contain 'undefined'` / `Tests  1 failed | 39 passed (40)`. Restored, `cmp` 0.
- **A6 is true.** W-I1's docstring gains a dated correction: "(b) and (d) here are refused because they are young, which I2 now asserts by name". It does, through round 2's `_young` and "may still do so" assertions.

## Item 4: the fenced heading-shaped lines

- `grep -c '^## '` gives **49**.
- Headings outside fences (an `awk` fence toggle) number **25**; inside fences, **24**, at register lines **486 to 637**. There are 10 fence lines.
- Round 3 adds 0 `^## ` lines (diff `^+## ` count 0); its lists use `·`.
- `grep -c '^## [0-9]'` gives **25**, because the fenced lines begin `## ADDED` and `## CHANGED`.
- `git grep CHECKER_CHANGES` over code (`*.py *.sh *.yml *.ts *.tsx *.json *.toml`) finds no parser of the register. The only hit is a docstring mention at `exchange/enacting-2026-09-24/apply_drafts.py:199`.
- **Is a reader now safe?**
  - Yes for anyone who reads the addendum (it names the trap where the numbering hand reads), who reads rendered markdown, or who counts numbered headings.
  - A bare `grep -c '^## '` still answers 49, and append-only law keeps those bytes.
  - On main, `^## ` gives 32, which includes the non-entry heading `## DL1 observed local evidence…`; numbered entries there are 31.

## Item 5: the `cadence_from` rename

- `git grep -E 'owner_last_acted_at|cadence_from' ba6d5cdf7` (walled paths excluded) finds exactly three lines, so there is **no other reader**:
  - `packages/spine/escalation.py:383`, the writer;
  - `packages/spine/tests/test_overlay_release.py:1302`, W-J6-3;
  - `exchange/CHECKER_CHANGES.md:680`, the addendum's quotation.
- The sibling keys `minutes_per_contact` and `attempts_per_rung` occur only in escalation.py, so no payload schema elsewhere names them.
- **W-J6-3**: green at the tip (it passed in the baseline module run). Red with the old key restored: line 1302, `Tuples differ: (None, True) != ('2026-10-12T00:55:20.528100+00:00', False)` (`Ran 1 test in 141.477s`). Restored, `cmp` 0.

## Item 6: modules and checks (once each, `SPINE_TEST_WORKER=5041`)

| check | result |
|---|---|
| `test_overlay_release` | `Ran 27 tests in 672.352s` / `FAILED (failures=1)`. The one failure is W-I1 (`TextedEmergencyEndsByANamedHumansOwnAttempt.test_ONLY_a_TEXTED_card_whose_hold_is_LIVE_and_in_THIS_campus_takes_a_HUMANS_ATTEMPT`), line 973, `AssertionError: 409 != 422 : I4b` — the known limit on EM-1's old base, which lacks PII-1 |
| `test_deflection_channel` | `Ran 12 tests in 23.107s` / `OK` |
| `test_stale_clock` | `Ran 21 tests in 22.618s` / `OK` (leaked my `spine-intake-test-pg-5041`, removed) |
| `test_suite_integrity` | `Ran 6 tests in 42.729s` / `OK` |
| `test_tenancy_guard` | `Ran 11 tests in 24.777s` / `OK` |
| `PYTHONDONTWRITEBYTECODE=1 python3 -P tools/archmap.py --check` (export) | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 |
| main's `non_fictional_pii` (`a2eed0dfb:packages/spine/pii.py`) over added lines | round 3: 294 lines in 7 files, per line `[]`, per file `[]`; whole unit: 1802 lines in 11 files, `[]` and `[]` |
| `npm --prefix <export>/web test` | `Test Files  11 passed (11)` / `Tests  380 passed (380)`; every Holds case named in this round is green, including J6-H5, H6 and H7 |
| containers at close | 0 |
| export | deleted |

## BLOCKING

**None.** Round 3 removes no def and no assertion call. Its three TSX removals are re-pins of the same promise, at equal strength, each quoted in the addendum. The product changes are:
- a key rename with no other reader;
- the 409 sentence, made true for other channels;
- the row's anchored wording, the web reach sentence and the finite-minutes guard;
- comments and records.

None of them loosens a check that main, EM-1 or rounds 1 and 2 had.

## Advisory

- **A1. Three bypasses of new checks pass every shipped witness, each driven and each shown real by a probe** (the real code passes all four probes). Dispatching witnesses is the orchestrator's call.
  - σK, the most important: a claimed owner silent on a still-`engaged` never-rendered card is held by nothing. W-J6-12's late render moves the card before the beat. Probe PK's shape is the missing witness.
  - σA2: a late render with no recorded attempt would read as "after the attempt was recorded". W-J6-2's card plus a holds read is the missing witness.
  - σS: the hand's ruling-189 reading (any named human's attempt resets and counts) is unwitnessed. Probe PS's second-seat shape is the missing witness.
- **A2. "From N minutes after the report arrived" names a different clock from the one that runs.** Both pass 1c and `web_unrendered` measure the card's `created_at`. The two are equal when a card is born with its report. I did not establish whether a later web report can join an older card. The wording is the design round's, under ruling 147.
- **A3. W-J6-9's new assertion passes for each card because the single 409 sentence lists all three reasons** ("it holds no report, holds one from another channel, or its page confirmed the guidance"). It pins that the sentence covers each card's reason, not that the act tells the cards apart. P3, noted so nobody reads more into it.
- **A4. Counting register entries**: count `^## [0-9]` outside fences (25 on the branch, 31 on main), never `^## ` (49 on the branch; 32 on main, which includes the `DL1` note heading).

## Could not verify

- I did not run `test_governed_handoff`, `test_journey_1_member_reports`, `test_console_panel_sentences` or `test_living_loop`; the brief did not name them. I ran no module other than `test_overlay_release` under any sabotage.
- The σA/σC/σF/σH confirmations and the σR drive ran only the named witness, and σS only the J6 class.
- I have no CI (Python 3.12) evidence; every run was local Python 3.14.3.
- I did not re-run I4b on main's base: the limit is EM-1-on-old-base by its recorded ceiling, and I observed it only on these bytes.
- Whether a product producer opens a task of another kind on a claimed emergency card is not established; W-J6-12 itself says so.
- I did not read the hand's STATE file sections the addendum cites, which are not in W. I checked only that the addendum labels them as the hand's.

SAFE
