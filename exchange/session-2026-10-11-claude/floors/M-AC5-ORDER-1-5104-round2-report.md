*Saved verbatim by the orchestrating hand from maker 5104's round-2 SubagentHandback message (AC5-ORDER-1 round 2 on claude/ac5-order1-5104, f49fc4b61..fe9cb3744); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 17:50 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

## MAKER 5104 · AC5-ORDER-1, round 2: the hand-back

All five round-2 items are committed on `claude/ac5-order1-5104` and every run you named is green at the new tip `fe9cb3744`. As before, I'm Claude Opus 5.5; the commit trailers name Fable 5.1 because the brief asks for that, and each commit body says so. Nothing pushed, no `gh`, no fetch, no agent, nothing written under H.

### State
- **Start (17:38:20 IST, `date`):** W HEAD `f49fc4b61258fcd78c3206c4db2308d93cc00f56`, porcelain 0, containers named 5104: 0.
- I read both door reports whole: `exchange/session-2026-10-11-claude/floors/DOOR-AC5ORDER-a-5111.md` (SAFE) and `…/DOOR-AC5ORDER-b-5112.md` (SAFE).
- **Close (17:48:49 IST):** W HEAD `fe9cb3744882cf12b08bc26e23cbe02bcfcfafbf`, porcelain 0, containers named 5104: 0.
- The re-key was not done, as you said.

### Commits (`f49fc4b61..fe9cb3744`, oldest first)
1. **`145397cc4` — F3** in `test_lep_landing_floor` (both doors' A1).
   - An LEP card comes in through the real `submit_report`. Its healthy conclusion is staged in `_seal_pipeline`'s payload shape (`understand.pipeline_completed`), and it never lands.
   - It must sort behind an earlier ordinary card in `triage_order` and in `console.queue`, with `floored` false in both readers.
   - F3 is added to the module's list of failure modes. The module goes from 2 tests to 3.
2. **`2394123a0` — the duplicate-key guard** in `test_migrations` (5112's A2). This is a checker change.
   - New method `test_ALLOWED_WEAKENINGS_names_each_migration_ONCE`. It walks the `ALLOWED_WEAKENINGS` literal with `ast`, confirms it read the keys the module bound, and refuses any key named twice.
   - Before → after:
     - `TestMigrationCorpus` goes from 10 methods to 11; no other method's AST changed (checked by AST comparison).
     - The module gains `import ast`.
     - `ALLOWED_WEAKENINGS` keeps its 64 keys.
3. **`c5c47d5fc` — a note by 0129's arm** (5112's A4): six SQL comment lines, no SQL change.
   - They tell whoever adds a second producer of `understand.card_landed` that the arm keys on the literal, never on `cause`.
   - Today the only producer is `pipeline._land_the_card`, whose cause is the constant `card_deadline` (`pipeline.py:1503`, `:1512`). `statespec/model.py:694` lists the literal in the closed table but produces nothing.
4. **`2db041aaa` — 0129's exception stated in two docstrings** (5111's A2). Docstrings only; the AST of both files is otherwise unchanged.
   - `order.py:51` gains one dated paragraph: a landed LEP card counts as degraded and floors to the LEP lane; a non-degraded LEP card that never landed is still not hoisted.
   - `test_triage.py:154`, in `test_a_NON_degraded_queue_is_NOT_reordered`, gains one sentence. No assertion moves.
5. **`fe9cb3744` — the round-2 note** under the unit's register entry, appended (the entry and the first note are not edited). It carries:
   - both verdicts quoted, with their saved paths;
   - one commit per item;
   - the register line for the guard (before → after; it weakens nothing and adds one refusal; F3 is added coverage and is not entered);
   - every red below;
   - the re-key sites;
   - the doors owed;
   - the revert order.

### Every red, verbatim
- **F3 under S3.** S3 widens the arm's literal to `IN ('understand.card_landed', 'understand.pipeline_completed')`. I applied it to the copy of 0129 in a scratch export (`git archive HEAD -- db packages`), not to W. Run at 17:40:08:
  - `AssertionError: 5 not less than 1 : a never-landed LEP card was hoisted: its healthy pass beat the card clock, and ruling 264 floors a LANDING — `order.py`: "a non-degraded LEP card is NOT hoisted"`
  - `Ran 3 tests in 18.670s` / `FAILED (failures=1)`
  - Door 5112's probe saw `1 not less than 0 : a never-landed LEP card was hoisted`. My message has the same shape; only the indices differ, because this module's F1 and F2 cards share the queue.
  - At W (17:39:37): `Ran 3 tests in 18.177s` / `OK`.
- **The duplicate key, without the guard first.** A second `"0129"` planted at the head of the dict in a scratch export (17:41:00): `Ran 10 tests in 0.438s` / `OK`. That is the gap.
- **The duplicate key, with the guard** (17:41:24): `AssertionError: Lists differ: ['0129'] != []`, `Ran 11 tests in 0.444s` / `FAILED (failures=1)`. Unplanted at W (17:41:17): `Ran 11 tests in 0.473s` / `OK`.

### Runs at the tip `fe9cb3744`
One per shell call, `SPINE_TEST_WORKER=5104`; load averages were about 8–9.

| Run | Time | Result |
|---|---|---|
| `test_lep_landing_floor` | 17:44:01 | `Ran 3 tests in 19.190s` / `OK` |
| `test_triage` | 17:44:21 | `Ran 19 tests in 19.129s` / `OK` |
| `test_migrations` | 17:44:41 | `Ran 11 tests in 0.454s` / `OK` |
| `test_migration_release` | 17:44:42 | `Ran 18 tests in 49.140s` / `OK` |
| `test_console` | 17:45:31 | `Ran 54 tests in 29.959s` / `OK` |
| `test_schema_immutability` | 17:46:02 | `Ran 5 tests in 24.147s` / `OK` |
| `test_suite_integrity` | 17:46:27 | `Ran 6 tests in 42.932s` / `OK` |
| `test_fictional_register` | 17:47:10 | `Ran 13 tests in 13.411s` / `OK` |
| apply harness | 17:47:24 | exit 0 (details below) |
| `tools/archmap.py --check` | — | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 |
| person-data guard, `f49fc4b61..HEAD` | — | `✓ clean over 108 added line(s) in 6 file(s)`, exit 0 |
| person-data guard, `e397136c5..HEAD` | — | `✓ clean over 482 added line(s) in 7 file(s)`, exit 0 |
| ruling 123 | — | changed 7 ∩ bound 14 = `[]` |

- **`test_migrations` is 11, not the 10 you listed,** because of the guard.
- **Apply harness:** run with `python3 -I -B`, container re-pointed to `spine-scratch-pg-5104`. It printed 129 `• applied` lines, including `• applied 0129_a_card_landed_for_low_confidence_language_keeps_its_floor.sql · sha reconciled 48b00eb1f0dc…` and the 0113 probe line, then `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.
- **Person-data guard:** `check_landing.check_person_data` with `pii.py` and the register's exemption. Each count matches the numstat sum: 6+23+41+29+3+6 = 108, and 4+137+40+251+41+3+6 = 482.
- **Ruling 123:** `order.py` and `test_triage.py` are neither bound nor sealed.

### Numstat, with lines and sha256/16 of each file at HEAD
Round 2 (`f49fc4b61..HEAD`):
- `db/migrations/0129_…` +6 −0
- `exchange/CHECKER_CHANGES.md` +23 −0
- `packages/spine/tests/test_lep_landing_floor.py` +41 −4
- `packages/spine/tests/test_migrations.py` +29 −0
- `packages/spine/tests/test_triage.py` +3 −1
- `packages/spine/triage/order.py` +6 −0

Whole unit (`e397136c5..HEAD`):

| File | +/− | Lines | sha256/16 |
|---|---|---|---|
| `ARCHITECTURE_MAP.md` | +4 −2 | 1620 | `e4f226eca17fc6ea` |
| `db/migrations/0129_a_card_landed_for_low_confidence_language_keeps_its_floor.sql` | +137 −0 | 137 | `48b00eb1f0dcff02` |
| `exchange/CHECKER_CHANGES.md` | +40 −0 | 765 | `e7354c3f542f213c` |
| `packages/spine/tests/test_lep_landing_floor.py` | +251 −0 | 251 | `30ab943c3073f09a` |
| `packages/spine/tests/test_migrations.py` | +41 −0 | 2009 | `5d4fd21b6e5a75aa` |
| `packages/spine/tests/test_triage.py` | +3 −1 | 489 | `5944cde311db1997` |
| `packages/spine/triage/order.py` | +6 −0 | 149 | `b9d36db8f9bcdb81` |

### The re-key: every site it must move (the note lists these)
Your seven, plus two that this round added:
1. The file name, which header line 1 repeats.
2. The `"0129"` key at `test_migrations.py:189`, with its comment block `:178-188` (which names 0129 at `:178` and `:188`). The new guard now refuses a key the re-key leaves behind next to main's.
3. The self-record at 0129:135.
4. The header's provisional paragraph, 0129:4-10.
5. `ARCHITECTURE_MAP.md`'s row `:1292` and its count `**129 migrations**` at `:1160`.
6. The register prose: `:727`, `:729`, `:731`, `:732`, `:736`, `:742`, and the round-2 note.
7. The `COMMENT ON VIEW` text `'Since 0129 (ruling 264), …'`, now at 0129:130. It was `:124` at `f49fc4b61`; `c5c47d5fc` moved it. It is installed in the catalog, so it is runtime text.
8. `order.py:51` (new this round).
9. `test_triage.py:154` (new this round).

After the re-key, `test_migrations`, `archmap --check` and the apply harness need re-running on the re-keyed bytes.

### Not done, and why
- The re-key itself: your instruction.
- No literal-set tripwire in `test_triage`. 5112 rated it optional, and F3 already turns S3 red.
- No `apply_harness` probe: 5112's A3 says to take F3 or a probe, not both.
- F3's red was shown on a scratch export, not by editing W.

### Doors owed
One ordinary door and one ruling-64(b) door, both fresh. They read this round together with the re-key round. For the 64(b) door: the guard is the one checker change this round.

### Revert, newest first
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac5-order1-5104 revert --no-edit fe9cb3744 2db041aaa c5c47d5fc 2394123a0 145397cc4 f49fc4b61 5dcc1577b 616c01aec a30fe8773 167851103 839806dd0`

No reversal has been run.

### Tip
`claude/ac5-order1-5104` at `fe9cb3744882cf12b08bc26e23cbe02bcfcfafbf`, local only. Origin still holds `f49fc4b61`.

Captures for this round are in `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5104/` (files `r2-*` and `r2tip-*`).

