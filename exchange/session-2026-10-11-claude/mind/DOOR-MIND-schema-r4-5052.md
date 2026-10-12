*Saved verbatim by the orchestrating hand from worker 5052's round-4 SubagentHandback message (DOOR-MIND-schema round 4, the schema door's final re-read over maker 4975's round-6 delta 52ae908b0..330faaf68; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:24 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5052, ROUND 4 (final): schema re-read of the mind unit over maker 4975's round 6, `52ae908b0..330faaf68`. Report only. I wrote nothing in W, H or any repository; nothing was fetched or pushed and no gate was run. My only edits were to the two migrations inside my own export, and I restored them and compared them byte for byte against the tip.

**Verdict: SAFE.** The new operator-pin test does what it claims:
- It is green on the shipped files.
- Your sabotage turns it red exactly as you predicted, and a one-operator sabotage also turns it red.
- Nothing escapes its rollback except a sequence number.
- If a renumbering leaves its file prefixes stale, it fails loudly.

**Opening state (06:10:51 IST, `date`)**
- W HEAD is `330faaf680743519e5c6fdb9aa6166cc204b4e86`, porcelain 0.
- 0 containers named 5052; no export of mine left over (`/private/tmp/claude-501/5052`: "No such file or directory").
- Delta is 5 commits: `0efba52f8`, `2299210ee`, `69f653b38`, `808e4e17c`, `330faaf68`. 4 files, 220 insertions, 11 deletions.
- `git diff --name-status 52ae908b0..330faaf68 -- db/` printed 0 lines. **No migration changed.**
- The export's 0129 and 0130 hash to `21efbe54801b98a0` and `0691b1a9f117e1d8`, the same as round 5.

**Export**
- `git archive 330faaf68 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` into `/private/tmp/claude-501/5052/export`. The three walled paths were named only, never opened.
- A `find` for walled names (DOSSIER, crucible/ANSWERS, .env, sheets, the two lanes) counted 0.
- The export's `test_mind_claude.py` hashes to `1500d62bc2ae0483`, as the maker states.

**Closing state (06:21:42 IST)**
- W HEAD unchanged at `330faaf68…`, porcelain 0.
- `docker ps -a --format '{{.Names}}' | grep -c 5052` gives 0.
- Export deleted.
- Scripts and logs are in `<session scratchpad>/5052/`: `r4_probe.py`, `r4_sabotage.py`, `r4_stale.py`, and `r4_*.log`.

I read the maker's round-6 report whole, as a claim.

## Item 1: the test, read whole (`test_mind_claude.py:1040-1152`)

**What it does matches your description, line for line.**
- `PINNED` (1042-1048) gives each file prefix and statement pattern.
- `statement()` (1061-1069) drops lines whose first non-blank characters are `--`, runs `re.findall(pattern, …, re.M | re.S)`, and asserts exactly one match.
- The hostile setup (1070-1090) creates `apply_shadow`, with `=`(text,text) returning false and `<>`(numeric,numeric) and `>=`(int,int) returning true. It drops the shipped trigger and both constraints, then sets `SET LOCAL search_path = apply_shadow, pg_catalog, spine`.
- The control asserts `(False, True, True)` (1108-1111).
- It re-applies the three statements, resets the path, and maps each stored `:opno` through `pg_operator`/`pg_namespace` to `pg_catalog` (1112-1132).
- It refuses a NaN SEED price and `tokens_in = -1`, each in a savepoint, with the named `CheckViolation` (1133-1151).
- Everything runs inside `self.conn.transaction()`, which raises `_Rolled`.

**I ran the real test against a worker-5052 database, with catalog snapshots before and after** (`r4_probe.py`; `Ran 1 test in 23.667s`, `OK`).

**Nothing escapes the rollback except one sequence number.**
- Trigger: identical before and after in oid, `tgenabled`, `pg_get_triggerdef` and `tgqual`: `True`, `(19073, 'A')`.
- Constraints: identical in oid, `convalidated`, `pg_get_constraintdef` and `conbin`: `True`, oids 19075 and 19074, both validated.
- Other measures, as (apply_shadow schemas, its operators, the `never`/`always` functions, witness price rows, negative-token runs, cards, price sequence last value): `(0, 0, 0, 0, 0, 0, 3)` before and `(0, 0, 0, 0, 0, 0, 4)` after.
- The one escape is `ai_model_prices_price_id_seq` advancing from 3 to 4, because the refused NaN insert drew a value. PostgreSQL sequences are not transactional, so this is harmless. I measured only that one sequence.

**The re-applied objects are the same by name and definition.** I compared them inside one rolled-back transaction of mine, applying the same statements under the same hostile path:
- `ai_model_prices_are_numbers`: definition equal `True`, stored node equal `True`, validated `true`/`true`.
- `ai_runs_tokens_are_not_negative`: same results.
- `send_policy_ceiling_moves_by_migration`: definition equal `True`, stored node equal `True`, but **`tgenabled` is `A` shipped and `O` re-applied**. The test does not re-apply 0129's `ALTER TABLE … ENABLE ALWAYS TRIGGER`. It asserts nothing about the trigger's behaviour, and the change is rolled back, so this does not weaken what it witnesses. The ALWAYS flag on the shipped database is covered by `test_schema_immutability`.

**Extraction fails loudly in every variant I tried; none passes silently.** I fed synthetic text through the same strip-and-regex:

| variant | matches | ends at the statement's own end |
|---|---|---|
| as shipped, multi-line | 1 | True |
| a full-line `--` comment inside (holding a `;`) | 1 | True (the line is stripped) |
| a trailing `--` comment holding `;` | 1 | False: cut at the comment's `;`, PostgreSQL then sees a cut-off statement |
| a `/* … */` comment holding `;` | 1 | False: cut, leaving an unterminated comment |
| the statement indented | 0 | the `len(found) == 1` assertion fails |
| the statement written twice | 2 | the `len(found) == 1` assertion fails |

- I did not execute the two cut-off variants against PostgreSQL. The text ends inside the statement (no `EXECUTE` clause; an open `/*`), so PostgreSQL would refuse it as a syntax error, not apply something else. That is reasoned, not driven.
- A comment without `;` passes through harmlessly, because PostgreSQL ignores it.

## Item 2: red reproduced, then restored

**Full sabotage.** `r4_sabotage.py full` made only the three extracted statements' operators bare in the export's 0129 and 0130; the function bodies were untouched. Running `…test_mind_claude.ClaudeCampus.test_the_OPERATOR_PIN_binds_PG_CATALOG_at_APPLY_under_a_HOSTILE_PATH` gave exit 1:
- `AssertionError: Lists differ: [('apply_shadow', '=')] != [('pg_catalog', '=')]`
- `AssertionError: Lists differ: [('apply_shadow', '>=')] != [('pg_catalog', '>=')]`
- `AssertionError: Lists differ: [('apply_shadow', '<>')] != [('pg_catalog', '<>')]`
- `AssertionError: unexpectedly None : a NaN price: admitted`
- `AssertionError: unexpectedly None : tokens_in -1: admitted`
- `Ran 1 test in 21.947s`, `FAILED (failures=5)`

**Partial sabotage, my addition.** Only the first of the NaN CHECK's six `<>` was made bare. Exit 1:
- `Lists differ: [('apply_shadow', '<>'), ('pg_catalog', '<>')] != [('pg_catalog', '<>')]`
- `a NaN price: admitted`
- `FAILED (failures=2)`

So the DISTINCT-operator comparison catches a single unpinned operator among six.

**Restore.** After each run: `git show 330faaf68:<file> > <export file>`, then `git show 330faaf68:<file> | cmp - <export file>`. Both runs printed `restored equal:` for 0129 and 0130.

**On the shipped files** the test is `OK`, both in the probe run above and inside the full module run (item 6).

## Item 3: the provisional numbers

**Literals that must move with a renumbering.** Exactly three, the `PINNED` prefixes: `"0129_"` at line 1043, and `"0130_"` at lines 1045 and 1047. Everything else the test checks keys on object names (`send_policy_ceiling_moves_by_migration`, `ai_runs_tokens_are_not_negative`, `ai_model_prices_are_numbers`), which a renumbering does not change.

**Prose that names the numbers and would go stale silently.** None of these is machine-checked except the map:
- `test_mind_claude.py` docstrings and comments at lines 281, 820, 825, 1054, 1158 and 1286.
- `spend.py:145`, plus the runtime `ValueError` text at `spend.py:161`: "(the table's owner, 0129)". That one is now shown on the console seat (see A1).
- `provider.py:70`, `console_api.py:516`, and `test_migrations.py` comments.
- `ARCHITECTURE_MAP.md:1292-1293`, which `archmap --check` regenerates and checks.
- The other grep hits (`test_send_worker.py` fictional numbers, `test_session_tool.py`/`session.py` U+0130, a hash in `stranger_sources.json`) are unrelated.

**A stale path fails loudly. Driven** (`r4_stale.py`, real database):
- A prefix naming another unit's file (`"0128_"` in place of `"0129_"`) gives `FAIL | AssertionError: 0 != 1 : 0128_the_reporter_is_asked.sql: ^CREATE TRIGGER send_policy_ceiling_moves_by_migration\b.*?;`.
- A prefix no file has (`"0199_"`) gives `ERROR | StopIteration`, raised by `next()` in `statement()`.
- If two files briefly shared `0129_` before renumbering, `next()` takes the first in sorted order. That is either the wrong file (a loud FAIL as above) or this unit's file (correct). `test_migrations_exist_and_gapless` and the `schema_migrations` primary key also fail in that state.

## Item 4: the anchors and modules

- `test_migrations.py`'s own `strip_comments` and regexes over the export: `files 130 ALWAYS 109 RLS 64`, unchanged from round 5. No file has `SECURITY DEFINER` outside comments.
- The checkers and `db/` are unchanged over the delta (empty diffstat).
- `test_migrations`: exit 0, `Ran 10 tests in 0.445s`, `OK`.
- `test_schema_immutability`: exit 0, `Ran 5 tests in 19.851s`, `OK`.
- `test_tenancy_guard`: exit 0, `Ran 11 tests in 20.665s`, `OK`.

## Item 5: my A3

**Recommendation: it stays advisory at the unit's final round.** Neither half arises from this unit's delta.

- **The first half (0047's hardener).**
  - On `main` (`a2eed0dfb`), `db/migrations/0047_the_hardening_stops_naming_its_schema.sql` is blob `05497c422d2d…`, identical at `330faaf68`.
  - It still defines `spine.harden_graph_ri()` with `FROM pg_trigger tg JOIN pg_class c ON c.oid = tg.tgrelid JOIN pg_namespace n ON n.oid = c.relnamespace … pg_attribute a …`: unqualified relations and operators, and no `SET search_path`.
  - 0035's event-trigger function calls it by its qualified name (`PERFORM spine.harden_graph_ri();`). So a later `CREATE OR REPLACE` of that body with qualified names, as HARDENER-1 is said to do, would close this half at that unit's landing without touching the call site.
  - I did not read `claude/hardener1-5081`. Whether its body also qualifies the operators and pins the path is for HARDENER-1's own door.
  - Such a landing is a `CREATE OR REPLACE FUNCTION`, which `test_migrations`' `_WEAKENING` lists, so it will need its own `ALLOWED_WEAKENINGS` entry.
- **The second half (the guards' trust in `current_user`) is unaffected by HARDENER-1.** It holds today: 0 definers, and the harness's definer check is the wall. It stays a watch item for whichever unit next adds a definer, such as STORE's unlanded 0129.

## Item 6: modules and the person-data guard

Each ran once, one module per call, with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5052 PYTHONPATH=<export> python3 -P -m unittest packages.spine.tests.<module>`:

| module | result |
|---|---|
| `test_mind_claude` | exit 0, `Ran 23 tests in 52.542s`, `OK` |
| `test_migrations` | exit 0, `Ran 10 tests in 0.445s`, `OK` |
| `test_schema_immutability` | exit 0, `Ran 5 tests in 19.851s`, `OK` |
| `test_tenancy_guard` | exit 0, `Ran 11 tests in 20.665s`, `OK` |
| `test_access_matrix` | exit 0, `Ran 6 tests in 19.550s`, `OK` |
| `test_suite_integrity` | exit 0, `Ran 6 tests in 38.979s`, `OK` |

- **`test_access_matrix` left my container behind.** Afterwards `docker ps -a` showed `spine-intake-test-pg-5052 Up 29 seconds`. The cause: `AccessMatrixTest.tearDownClass` (`test_access_matrix.py:127-128`) closes its connection and never calls `db_util.stop_db()`. The file is untouched by this unit (0 commits in `a2eed0dfb..330faaf68`). That is the same leftover the maker saw as 4975. I removed my own with `docker rm -f -v spine-intake-test-pg-5052`; the count was 0 afterwards and stayed 0 through `test_suite_integrity`.
- **Person-data guard.** I applied the repository's own guard, `packages/spine/pii.py` `non_fictional_pii`, to the lines this range adds, collected per path the way `evals/check_landing.py:793-841` does (`git diff --no-renames --text 52ae908b0 330faaf68 -- <path>`): `paths 4 added lines 220 non-fictional person-data kinds by path: none`.

## Item 7: close

Covered in the closing state above.

## BLOCKING

**None.**
- The new test is a real witness of the apply-time binding. It reds on the full sabotage and on a one-operator sabotage, and it is green on the shipped files.
- Nothing escapes its transaction beyond one sequence number.
- It fails loudly when its file prefixes go stale.
- No migration changed. The anchors hold at 109/64, and every module named is green.

## Advisory

- **A1. A renumbering would leave the console's refusal naming the wrong migration.**
  - The `ValueError` text at `spend.py:161` says "(the table's owner, 0129)". Round 6 makes the console seat carry "the refusal's own words".
  - At integration the hand should move this string together with the three `PINNED` prefixes and the prose listed in item 3. Only the prefixes and `ARCHITECTURE_MAP.md` fail loudly if forgotten.
- **A2. The test re-applies the trigger without `ENABLE ALWAYS`** (in its transaction the trigger is `tgenabled` `O`, not `A`).
  - This is harmless to what it asserts, which is the operator binding.
  - If the hand wants the test to re-create the shipped object exactly, add 0129's `ALTER TABLE … ENABLE ALWAYS TRIGGER` statement to `PINNED`. Optional.
- **A3. My A3 stays recorded-only** (item 5). HARDENER-1 bears on its first half only; the DEFINER half remains a watch item.
- **A4. `test_access_matrix` never stops its database container** (`tearDownClass` lacks `db_util.stop_db()`).
  - This predates the unit and is outside it. Every runner of that module leaves `spine-intake-test-pg-<worker>` running.
  - A one-line cure belongs to a separate item.

## Could not verify

- **The two cut-off extraction variants against PostgreSQL.** Reasoned from the text, not executed.
- **HARDENER-1's replacement body.** Not read, per the brief. Its effect on A3 is stated only from `main`'s 0047 and 0035's call site.
- **Other sequences** advanced by the test's refused inserts (for example `ai_runs`) were not measured. Only `ai_model_prices_price_id_seq` was.
- **The rest of round 6** (items 1, 3, 4, 5: the console's non-finite path, the damper fixture, the register notes) was outside this door's subject. It was exercised only as far as `test_mind_claude` and the other modules ran green.
- **Not run:** the db-apply harness (not named this round), the full oracle, CI on Python 3.12 (local 3.14.3), and the deployment's real connection or owner role.

SAFE
