*Saved verbatim by the orchestrating hand from door 5102's round-2 SubagentHandback message (DOOR-STAGING1-b round 2 under §4.8b over STAGING-1's round 3); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 12:20 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5102, round 2 under §4.8b: the ruling-64(b) bypass door over STAGING-1's round 3, `b394962ed..63f3b176b` on `claude/staging1-5100` (six commits). Report only. I edited, committed, pushed and fetched nothing, ran no `gh`, spawned no agent, and did not touch H. I am Claude Opus 5.5.

**Verdict: SAFE.** B1 is cured. Nothing is blocking. One further sabotage of my own, a case-folded comparison (D11), still passes every witness; I record it as advisory, with the reason below.

## State
- **Clock** (local machine clock, IST, read with `date`): opened Tue Oct 13 07:31:38 IST 2026, closed 07:51:23 IST.
- **W** (`/Users/deepankerseth/Work/.libration-platform-worktrees/staging1-5100`): HEAD `63f3b176b026e0228d75595cbef6a4a76a805369`, porcelain 0, at opening and at close.
- **Containers:** only `spine-intake-test-pg-5102` and `spine-scratch-pg-5102`. Each removed itself; `docker ps -a | grep -c 5102` gave `0` at close.
- **Exports:**
  - The tip `63f3b176b`, the previous tip `b394962ed`, a sabotage tree and an indexed copy were made with `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`. All three walled directories were absent, and the `find` for `*DOSSIER*`, `crucible/ANSWERS*` and `.env` gave `0`.
  - All exports are now deleted. Captures and scripts remain in `<scratchpad>/5102/r2/out/` and `r2/tools/`.
- **No walled path was opened.**

## Mandate 1: is B1 cured?

**Yes.** Every sabotage below was run on a scratch copy of 0129 that differs only by the diff shown in its capture, against the cured `test_staging_kept`, with worker 5102.

| sabotage | result |
|---|---|
| D1 `- 'literal'` (my round-1 sabotage) | `FAILED (failures=2)`: `(role='spine_app', flip_with='literal')` and `(role='owner', flip_with='literal')`, `AssertionError: Error not raised : ADMITTED: UPDATE spine.event_staging SET folded = true, literal = 'notice.approved' WHERE tenant_id = %s AND staging_id = %s` |
| D1 `- 'payload'` | `FAILED (failures=6)`: `flip_with='payload body'`, `flip_with='payload _actor'` and the respelling leg, for both roles |
| D1 `- 'card_id'` | `FAILED (failures=2)`, `ADMITTED: … SET folded = true, card_id = gen_random_uuid() …` |
| D1 `- 'created_at'` | `FAILED (failures=2)`, `ADMITTED: … SET folded = true, created_at = '2020-01-01T00:00:00Z' …` |
| D1 `- 'staging_seq'` | `FAILED (failures=2)`, `ADMITTED: … SET folded = true, staging_seq = staging_seq + 1 …` |
| D1 `- 'staging_id'` | `FAILED (failures=2)`, `ADMITTED: … SET folded = true, staging_id = gen_random_uuid() …` |
| D1 `- 'tenant_id'` | `FAILED (failures=2)`: `(role='spine_app', flip_with='tenant_id')` `AssertionError: '42501' != '23514'` and `(role='owner', flip_with='tenant_id')` `AssertionError: '23503' != '23514'` |
| D7: the re-flip admitted (`IF NEW.folded`) | `FAILED (failures=2)`, `ADMITTED: UPDATE spine.event_staging SET folded = true …`, both roles |
| D8: any no-op admitted | `FAILED (failures=2)`, the same re-flip line (the re-flip is itself a no-op) |
| D8b: only false → false no-ops admitted (`NOT OLD.folded AND NOT NEW.folded AND to_jsonb(OLD)::text = to_jsonb(NEW)::text`) | `FAILED (failures=2)`, `ADMITTED: UPDATE spine.event_staging SET folded = folded …`, both roles |
| **D11 (mine): a case-folded comparison**, `lower((to_jsonb(OLD) - 'folded')::text) = lower((to_jsonb(NEW) - 'folded')::text)` | **`Ran 6 tests in 25.101s` / `OK`: not caught.** See A1. |

- **The `tenant_id` question: a true refusal, not a gap in the witness's claim.** `_refused` asserts both SQLSTATE `23514` and `diag.constraint_name == "staging_rows_are_kept"`. When the sabotaged comparison lets the relabel through 0129 and row security (spine_app) or the foreign key (owner) refuses it instead, the witness goes red on the code. It demands 0129's own refusal.
- **The D8 question: yes, a sabotage admitting only false → false no-ops is caught**, by the `folded = folded` leg (D8b above). The maker's D8 never reaches that leg; D8b does.
- **The harness with the new probe over the D1 (`literal`) copy:** exit `1`, `✗ expected refusal but succeeded (as spine_app):`, after 129 applied lines.
  - My wrapper (`r2/tools/harnesswho.py`) prints the tail of the failing SQL. It names the new probe exactly: `FAILING-SQL-TAIL: … UPDATE spine.event_staging SET folded = true, literal = 'notice.approved' WHERE tenant_id = '00000000-0000-4000-8000-000000000001' AND staging_id = (SELECT … 'n-harness-0129'); ROLLBACK; | kw: {'user': 'spine_app', 'expect_fail': True, 'named': 'staging_rows_are_kept'}`.
  - The maker's inference that it "can only be the new probe" is now measured.

## Mandate 2: the product SQL did not move
- **0129:** of the 37 changed lines, 0 are non-comment lines. The text from `BEGIN;` to the end of the file (1226 bytes) is raw byte-equal. Comment-stripped, ignoring blank lines, the two files have 29 = 29 lines and are equal.
- **The new harness probe:** one `psql` per role inside the role loop, `stage + "UPDATE spine.event_staging SET folded = true, literal = 'notice.approved' WHERE {mine}; ROLLBACK;"` with `expect_fail=True, named="staging_rows_are_kept"`. It sits before the flip-admitted assertion. The print line is widened; nothing else in the harness changed.
- **`test_migrations.py` +3 −2:** comment lines only, in the 0129 authorization block, and the probe it cites carries no new name. AST: 34 → 34 assertions, identical in full text, so the anchor `108` and the allowance `"0129": []` are unchanged. `test_every_CITED_probe_name_is_a_LIVE_probe_name` is green.

## Mandate 3: my round-1 A2 and A3
- **A2, done.** The round-3 note's revert line is literal: "the commit that appends this note, then `863156d65 … 2f90f0999`". Those 17 shas equal `git log --format=%h a2eed0dfb..63f3b176b` after its first line, and the first line is `63f3b176b`, the note's own commit. 18 in all.
- **A3, done.** The dated comment sits at `test_criteria_expand.py`, directly beneath the 2026-08-21 message. AST: 96 → 96 assertions, identical in full text; 27 → 27 tests.

## Mandate 4: rulings 64(b)/89 over round 3

**Static, by AST over `b394962ed` → `63f3b176b`:**
- `test_staging_kept`: `assert*` 15 → 15, identical in full text; `_refused(` call sites 11 → 14; tests 6 → 6; `REWRITES` 7 → 8 (adds `tenant_id`); the `_refused` helper is unchanged.
- `test_migrations`: 34 → 34.
- `test_criteria_expand`: 96 → 96.

**Dynamic.** `r2/tools/countrun.py` counts each passed `_refused` by test and subTest role. One run of each version, both green:

| test | before | after |
|---|---|---|
| flip test, per role | 2 | 12 |
| rewrite test, per role (total) | 14 (28) | 16 (32) |
| 0127 test, spine_app | 7 | 8 |
| 0127 test, owner (8 rewrites + DELETE + TRUNCATE) | 9 | 10 |
| DELETE test | 2 + 1 | 2 + 1 |
| TRUNCATE test | 2 + 1 | 2 + 1 |
| total | 54 | 80 |

- No leg was removed or narrowed.
- Every change is registered in entry 32's round-3 note with its before and after, and the register is append-only: `exchange/CHECKER_CHANGES.md` is `61 0` over the whole unit, and 0 lines are removed in round 3.

**RULING 123:** the round-3 diff's 6 files ∩ the 14 bound files = `[]`, and the whole unit's 14 files ∩ the 14 bound files = `[]`. `tools/stranger_sources.json` is unchanged (`git diff --quiet` exit 0). `check_source: PASS 14 files`. No re-binding.

## Mandate 5: runs (worker 5102, each module once, on the tip export or the indexed copy)

| check | result |
|---|---|
| `test_staging_kept` (instrumented run, above) | `Ran 6 tests in 26.299s` / `OK` |
| `test_schema_immutability` | `Ran 6 tests in 28.799s` / `OK` |
| `test_migrations` | `Ran 10 tests in 0.483s` / `OK` |
| `test_migration_release` | `Ran 18 tests in 61.018s` / `OK` |
| `test_criteria_expand` | `Ran 27 tests in 58.244s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 50.750s` / `OK` |
| `test_fictional_register` (indexed copy; 1757 files = the tip's tree outside the walls) | `Ran 13 tests in 14.739s` / `OK` |
| `test_stranger` (indexed copy) | `Ran 34 tests in 7.606s` / `OK` |
| apply harness (`python3 -I -B`, `CONTAINER='spine-scratch-pg-5102'`) | exit 0, 129 applied, `• applied 0129_a_staged_event_is_kept.sql · sha reconciled 0064027da8f7…`, the 0129 line ending "…the un-flip and the flip carrying a rewritten literal likewise…", `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL` |
| person-data guard (`packages/spine/pii.py` `non_fictional_pii` over every added line of `b394962ed..63f3b176b`) | `paths=6 added_lines=115 hits=0`; controls: a look-alike domain `['email']`, a fictional pair `[]` |

## BLOCKING

**None.**

## Advisory

- **A1. A case-folded comparison (D11) is not caught by the witness.**
  - With `lower(...)` around both sides of the comparison, `test_staging_kept` stays `Ran 6 tests in 25.101s` / `OK`.
  - Measured live with `r2/tools/caseprobe.py`: under D11, the flip carrying a case-only rewrite of a payload string is `ADMITTED rowcount=1` for both roles (`_actor.ref` → `"DOOR-5102"`, `notice_id` → `"N-DOOR"`). A case-only literal change is refused by `event_staging_literal_fkey` (23503). A real payload change is refused by `staging_rows_are_kept`.
  - At the pristine tip, all 8 cases are `REFUSED 23514 constraint=staging_rows_are_kept`.
  - By reading, not run: the harness and `test_schema_immutability` would also pass under D11, because their rewrites are substantive changes.
  - **Why it does not block:**
    - the witness now measures every claim it states: a substantive rewrite of every column beside the flip for both roles, jsonb's numeric respelling, the re-flip and the no-op;
    - D11 brings in a text normalisation that is not among the failure modes the witness states, and no one would write it by accident;
    - what it opens is a case-only rewrite of payload text on a row that the flip has already hidden, and the hide is a named ceiling.
  - Cure, if wanted: one more line beside the flip, e.g. `folded = true, payload = jsonb_set(payload, '{notice_id}', '"N-KEPT"')`.
- **A2. The combined tree is still the later lander's debt** (my round-1 A4, door 5101's A5). The round-3 note records it accurately: the three `"0129"` keys and AC-10's `KNOWN_WIDENINGS` tuple re-keyed with their comment blocks; the anchor at 112 with all three; register number 32; the trigger-order hazard with `resend_seal_no_truncate`.

## Could not verify
- The combined tree with HARDENER-1 and AC-10. Not built, not run.
- The full oracle and CI (Python 3.12). Not run; that is the never-line. My runs used this machine's `python3`, whose version I did not capture, and the floating `pgvector/pgvector:pg18` image.
- Not re-run by me in round 2, because they were not on the list: `test_rls_probe`, the six cleanup modules, `test_governed_handoff`, `test_tenancy_guard`, journeys 1–5 and `test_living_loop`. Round 3 does not touch those modules, and 0129's SQL is unchanged.
- D11 against the harness and `test_schema_immutability`: by reading only.

SAFE
