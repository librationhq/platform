*Saved verbatim by the orchestrating hand from door 5102's round-3 SubagentHandback message (DOOR-STAGING1-b round 3 over STAGING-1's round 4, 63f3b176b..bbdc90fe2); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 12:46 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5102, round 3: the ruling-64(b) bypass door over STAGING-1's round 4, `63f3b176b..bbdc90fe2` on `claude/staging1-5100` (four commits). Report only. I edited, committed, pushed and fetched nothing, ran no `gh`, spawned no agent, and did not touch H. I am Claude Opus 5.5.

**Verdict: SAFE.** The new line catches my D11, a case-only change is a true change on the gate's PostgreSQL, the SQL is unchanged, and nothing is blocking.

## State
- **Clock** (local machine clock, IST, read with `date`): opened Tue Oct 13 12:38:44 IST 2026, closed 12:44:36 IST.
- **W** (`/Users/deepankerseth/Work/.libration-platform-worktrees/staging1-5100`): HEAD `bbdc90fe2186ecf6d37d313c7f45f1a8954429cc`, porcelain 0, at opening and at close.
- **Round 4's numstat:**
  - `0129_a_staged_event_is_kept.sql` +14 −8;
  - `exchange/CHECKER_CHANGES.md` +21 −0;
  - `test_staging_kept.py` +13 −3.
  - `git diff --quiet 63f3b176b..bbdc90fe2 -- db/apply_harness.py packages/spine/tests/test_migrations.py packages/spine/tests/test_schema_immutability.py tools/stranger_sources.json` gave exit 0: unchanged.
- **Containers:** only `spine-intake-test-pg-5102`, removed by each run's `stop_db`. `docker ps -a | grep -c 5102` gave `0` at close.
- **Exports:**
  - `bbdc90fe2`, `63f3b176b`, a sabotage copy and an indexed copy were made with `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`. All three walled directories were absent, and the `find` for `*DOSSIER*`, `crucible/ANSWERS*` and `.env` gave `0`.
  - All exports are now deleted. Captures remain in `<scratchpad>/5102/r3/out/` and `r3/tools/`.
- **No walled path was opened.**

## (1) The new line, and D11 re-driven
- **The line** (`7fc76897c`): `cased = self._stage(cur)`, then `self._refused(cur, self._update("folded = true, payload = jsonb_set(payload, '{notice_id}', '\"N-KEPT\"')"), (T1, cased))`.
  - It sits inside the flip test's per-role subTest, after the respelling leg.
  - `_stage`'s default payload stages `"notice_id": "n-kept"`.
  - It uses the helper's default `name=KEPT, state="23514"`, so the refusal must come from `staging_rows_are_kept`.
- **D11 on a scratch copy of 0129**, `lower((to_jsonb(OLD) - 'folded')::text) = lower((to_jsonb(NEW) - 'folded')::text)`, run against the round-4 witness: exit 1, `FAILED (failures=2)`:
  - `(role='spine_app')` `AssertionError: Error not raised : ADMITTED: UPDATE spine.event_staging SET folded = true, payload = jsonb_set(payload, '{notice_id}', '"N-KEPT"') WHERE tenant_id = %s AND staging_id = %s`;
  - `(role='owner')`, the same line.
  - The earlier legs in that subTest (the un-flip, the re-flip, the no-op, the respelling) are still refused under D11, so the new leg is reached.
  - Under the round-3 witness, D11 was `Ran 6 tests in 25.101s` / `OK` (my round-2 capture).
- **Green at the tip:** `Ran 6 tests in 22.683s` / `OK`.
- **Is a case-only change a true change, or could a collation make it equal?** Measured in the gate's image with `r3/tools/collation.py`, image `pgvector/pgvector:pg18`, `server_version 18.6 (Debian 18.6-1.pgdg12+2)`:
  - the database is libc `en_US.utf8`, and its default collation reports `collisdeterministic = True`;
  - `'"n-kept"'::jsonb = '"N-KEPT"'::jsonb` is `False`; the whole payload under jsonb `=` is `False`; the text of the jsonb under text `=` is `False`;
  - jsonb takes no collation: `'"a"'::jsonb COLLATE "C"` gives `ERROR 42804: collations are not supported by type jsonb`;
  - a nondeterministic ICU collation (`und-u-ks-level2`, `deterministic = false`) does make **text** `'n-kept' = 'N-KEPT' COLLATE door5102_ci` `True`, but it cannot be applied to jsonb (42804);
  - a database created with that ICU locale as its default still reports its default collation `collisdeterministic = True`, and there text `=`, jsonb `=` and text-of-jsonb `=` are all `False`. A database default cannot be nondeterministic.
  - **So:** under jsonb's own `=`, under the database default, and under 0129's text comparison, a case-only change is a true change on the gate's engine, and no collation can make the line pass vacuously.
  - The only way to fold case is an explicit nondeterministic `COLLATE` written into 0129's text comparison. That is a visible edit of the D11 class, which this line would catch; I judge that by reading and did not run it.

## (2) Rulings 64(b)/89 over round 4
- **`test_staging_kept`, by AST, `63f3b176b` → `bbdc90fe2`:**
  - `assert*` 15 → 15, identical in full text;
  - `_refused(` call sites 14 → 15, with none removed; the one added is the `"N-KEPT"` line;
  - tests 6 → 6.
- **Refusals counted per test and role** by `r3/tools/countrun.py`, in one green run:
  - flip test 12 → **13** per role;
  - rewrite test 16 per role, unchanged;
  - 0127 test 8 (spine_app) and 10 (owner), unchanged;
  - DELETE test 2 + 1 and TRUNCATE test 2 + 1, unchanged;
  - total 80 → 82.
- **Register:** `exchange/CHECKER_CHANGES.md` is `82 0` over the whole unit, and 0 lines are removed in round 4.
  - The round-4 note gives the line's before and after (`_refused(` 14 → 15; `assert*` unchanged) and the D11 red: "the witness without the line: `Ran 6 tests in 19.195s` `OK`; with it: … `FAILED (failures=2)` … 'ADMITTED: UPDATE spine.event_staging SET folded = true, payload = jsonb_set(payload, '{notice_id}', …'".
  - Its literal revert line ("the commit that appends this note, then `7fc76897c … 2f90f0999`", 21 shas) equals `git log --format=%h a2eed0dfb..bbdc90fe2` after its first entry, which is `bbdc90fe2` itself: 22 commits in all.
- **Nothing is weakened, unregistered or skipped.**

## (3) The SQL is unchanged
- From `BEGIN;` to the end of 0129, the two versions are byte-equal (1226 bytes).
- Comment-stripped, ignoring blank lines: 29 = 29 lines, equal.
- `git diff -U0` shows 22 changed lines (+14 −8), and 0 of them are non-comment, non-blank lines.
- **A correction to my round-2 report:** it said "of the 37 changed lines, 0 are non-comment". My filter dropped removed lines that begin `---`. Round 3's true count is 51 changed lines (+37 −14), still 0 non-comment. The conclusion stands; it rested also on the byte-equal check from `BEGIN;` and the stripped comparison.

## (4) Ruling 123
**RULING 123:** round 4's 3 changed files ∩ the 14 bound files = `[]`, and the whole unit's 14 files ∩ the 14 bound files = `[]`. `tools/stranger_sources.json` is unchanged. `check_source: PASS 14 files`. No re-binding.

## (5) Runs (worker 5102, each module once)

| check | result |
|---|---|
| `test_staging_kept` | `Ran 6 tests in 22.683s` / `OK` |
| `test_schema_immutability` | `Ran 6 tests in 21.968s` / `OK` |
| `test_migrations` | `Ran 10 tests in 0.450s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 40.041s` / `OK` |
| `test_stranger` (indexed copy, 1757 files) | `Ran 34 tests in 6.161s` / `OK` |
| person-data guard (`non_fictional_pii` over every added line of `63f3b176b..bbdc90fe2`) | `paths=3 added_lines=48 hits=0`; controls: a look-alike domain `['email']`, a fictional pair `[]` |

## BLOCKING

**None.**

## Advisory

- **A1. Main has taken a 0129, so this unit's renumber is no longer hypothetical.**
  - The commit `659efeedd` exists in the object store: `2026-10-13 12:20:50 +0530 land: the RI hardener names its catalogs and pins its search_path — HARDENER-1 (rulings 64 89 235) (#327)`. It descends from `a2eed0dfb` and carries `db/migrations/0129_the_hardener_names_its_catalogs.sql`.
  - I did not resolve `main`'s ref, because I fetched nothing. That 659efeedd is on main rests on its subject line and the maker's note.
  - What the landing owes, as round 4's note says: STAGING-1 becomes 0130 at least. Its `"0129": []` key moves with its comment block. The anchor is re-measured: by my round-1 figures, 107 with HARDENER-1, plus STAGING-1's 2, gives 109.
  - A merge that skipped the re-key would be loud, not silent. Two `0129_*` files red L3, and two `"0129"` keys red L6 for whichever file loses its allowance.

## Could not verify
- `main`'s current ref (no fetch); see A1.
- The combined tree with AC-10. Not built.
- The full oracle and CI (Python 3.12). Not run; that is the never-line.
- The apply harness: not run in round 4. Its file and 0129's SQL are unchanged since my round-2 GREEN.
- D11 against the harness and `test_schema_immutability`: by reading only. Neither drives a case-only change.

SAFE
