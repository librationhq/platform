*Saved verbatim by the orchestrating hand from door 5108's round-2 SubagentHandback message (DOOR-REG1-b round 2, the ruling-64(b) bypass door over REG-1's delta `e3fc04f14..74ecb4351`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:57 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5108, round 2: the ruling 64(b) bypass door over REG-1's delta `e3fc04f14..74ecb4351`

**Verdict: SAFE.** My A2 is cured and the cure bites: the shipped trigger narrowed to `BEFORE INSERT` now turns both UPDATE cases red. Nothing is blocking. One correction to your message: the record does not name my round-1 A3 (see A4 below).

I am Claude Opus 5.5. I built none of this. Report-only: nothing edited, committed, pushed or fetched; no `gh`; nothing written in H or in the unit's worktree. My files are under `<scratchpad>/5108/r2/` (captures in `r2/out/`); the drivers are in `<scratchpad>/5108/scripts/` (`run_mod.py`, `db_apply_5108.py`, `r2_reader_drive.py`). The walls were named and never opened. The export was `git archive 74ecb4351 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`; the indexed copy holds 1765 paths, the same count as round 1.

**The unit, start and close** (times from `date`, IST):

| | Time | HEAD | Porcelain | Containers named 5108 |
|---|---|---|---|---|
| Start | 12:46:49 | `74ecb435176f8aa53003e145de0ccd39d2defff3` | 0 | none |
| Close | 12:55:40 | same | 0 | none (`grep` exit 1) |

- The round-2 numstat matches your message: registry +1 −1, 0129 +16 −0, CHECKER_CHANGES +21 −0, roles.py +24 −2, test_operator_roles +45 −2.
- These files are unchanged in round 2 (`git diff --quiet e3fc04f14..74ecb4351` exit 0): `test_migrations.py`, `test_tenant_coherence.py`, `test_access_matrix.py`, `db/apply_harness.py`, `ARCHITECTURE_MAP.md`, `tools/stranger_sources.json`.

## The charge, item by item

**1. My A2: the UPDATE half of failure mode 6.**
- **Sabotage G** (trigger narrowed to `BEFORE INSERT`), re-driven at the round-2 tip in my own copy: `FAIL … (update='role') AssertionError: CheckViolation not raised`, then `FAIL … (update='campus') AssertionError: CheckViolation not raised`, `Ran 7 tests in 18.335s`, `FAILED (failures=2)`. No `UniqueViolation` this time.
- **Each case is independent.** I added a sabotage of my own, G2 (`BEFORE INSERT OR UPDATE OF role`). Only the campus case went red: `(update='campus') CheckViolation not raised`, `FAILED (failures=1)`. So the role case and the tenant_id-move case each catch a different sabotage on their own.
- **Shared state across cases is only fixtures, never another case's result:**
  - the approver row the outer transaction inserts (the role case's starting row);
  - T1's seeded `shield_officer` (the campus case's starting row);
  - REAL's `reg1-seat` operator.
- **Can the savepoint hide a real admission? No.** `assertRaises` is entered first and the `transaction(force_rollback=True)` savepoint second. If a statement is admitted, the savepoint rolls back on a clean exit and no exception reaches `assertRaises`, which then reports "not raised". The admission is still detected; only its effect is undone. G and G2 both show this.
- **Two edges, each failing safe (red):**
  - The outer transaction is also force-rolled-back, so nothing commits. A refusal that fired only at COMMIT (a deferred constraint trigger) would never run, and the test would read "not raised", which is red.
  - A campus UPDATE that matched zero rows fires no trigger and also reads "not raised", which is red.
- Both UPDATE cases null the zone (role case) or keep it NULL. The `assertIn("fictional enclosure")` check means a refusal by `operator_roles_shield_is_campus_wide`, which raises the same `CheckViolation` class, could not stand in for the enclosure's.

**2. Failure mode 7: an unknown role.**
- `_known(role)` is called first in both `holds` and `holders`. It is exact membership in `_ROLES`.
- **Sabotage K** (mine: `holders` no longer calls `_known`): `FAILED (failures=3)`, with `ValueError not raised` for `janitor`, `Approver` and `approvers`. So the `holders` half is witnessed on its own, not just through `holds`.
- **Live drive** (`r2/out/reader-typo-drive.txt`): `role=None`, `' approver'`, `b'approver'` and `'on-call'` all raise `ValueError`.
- `_ROLES` equals 0129's CHECK today: `CHECK ((role = ANY (ARRAY['approver'…,'shield_officer'…,'shield_backup'…,'on_call'…])))` against `('approver','shield_officer','shield_backup','on_call')`.
- **What a consumer can still get as `False` or `[]` from a typo:**
  - A handle typo (`'dean-rivero'`) gives `False`. That is the legitimate case.
  - A zone typo still reads quietly; see A2 below.

**3. 0129's +16 lines.**
- From `\nBEGIN;\n` to the end, the r1 and r2 files are byte-identical (`True`).
- With `strip_comments` applied, the SQL is identical once whitespace is normalised (`True`). The raw stripped text differs only by 16 newlines (154 against 170).
- The diff has 0 added or removed lines that are not `--` comments.
- The file's sha changes from `e86a04136fd82678` to `081322d154a5dd56`. The harness reconciles `081322d154a5…` at apply time.

**4. The changed checker and the record.**
- `test_operator_roles.py`, by AST: assertion calls 26 → 30, test methods 6 → 7. The r1 multiset is contained in r2's. The additions are `{'assertRaises': 3, 'assertIn': 1}`.
- Its two deleted lines are the docstring line `     is not fictional.` and `as caught, self.conn.transaction():`. Neither is an assertion.
- roles.py's two deleted lines are docstring lines.
- `CHECKER_CHANGES.md` is +21 −0, append-only. The note under entry 32 carries:
  - before and after for each change (26 → 30, 6 → 7);
  - every red verbatim, including the first G run's `UniqueViolation` and its cure;
  - the revert lines.
- The note's quotation of my round-1 verdict (BLOCKING "**None.**", the RULING 123 line, "SAFE") matches my report text.
- Its citations hold:
  - `0116_the_role_that_rls_binds.sql:50` reads `GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA spine TO spine_app;`.
  - "Two existing tests" flip the flag: `test_governed_handoff_races.py:1667` and `test_verification.py:1674`.

**5. Ruling 123 and the sealed set.**
- Round 2: 5 changed files; their intersection with the 14 bound files is `[]`, and with the 12 SEALED files is `[]`.
- Whole unit (`e397136c5..74ecb4351`): 10 changed files; both intersections `[]`.
- `check_source` on the indexed copy: `PASS: 14 files bound; reviewed_base ac26388c7d8173a6d0942dbbfb351a58ace913b3`.

**6. Runs at the tip.** One module per shell call, `SPINE_TEST_WORKER=5108`, Python 3.14.3, from the indexed copy:

| Module | Result |
|---|---|
| test_operator_roles | `Ran 7 tests in 18.075s` OK |
| test_migrations | `Ran 10 tests in 0.436s` OK |
| test_tenant_coherence | `Ran 6 tests in 18.746s` OK |
| test_access_matrix | `Ran 6 tests in 22.196s` OK |
| test_schema_immutability | `Ran 5 tests in 25.682s` OK |
| test_rls_probe | `Ran 5 tests in 23.286s` OK |
| test_suite_integrity | `Ran 6 tests in 42.432s` OK |
| test_stranger | `Ran 34 tests in 5.635s` OK |

- **Apply harness**, run once, container `spine-scratch-pg-5108`: exit 0. It printed `• applied 0129_… · sha reconciled 081322d154a5…`, the 0129 probe line, and `db-apply: GREEN`.
- **Person-data guard** over the round-2 added lines: 5 paths, 107 added lines, 0 hits (checked both per path and per line).

## BLOCKING

**None.**

## Advisory

- **A1. The flag flip is now disclosed correctly, and it is still open on purpose.**
  - 0129's header, the witness docstring and the register note all now say the application role can create a shield seat on a non-synthetic campus. That matches what I measured in round 1.
  - The cure is docketed as FOLD-ROLE-1, a precondition for AC-16's consumer and for any real campus. This unit builds no guard.
  - I re-measured nothing here: the SQL is unchanged from `BEGIN;` (item 3).
- **A2. A zone typo still reads quietly.**
  - `holders(approver, zone='zone-nrth')` returns `['dean-rivera']`, against `['dean-rivera', 'ops-lead']` for `zone-north`.
  - `holds(ops-lead, approver, zone='zone-nrth')` returns `False`.
  - The answer is narrower, never wider, so it fails closed: a zoned approver is refused, and shield roles carry no zone.
  - roles.py's docstring now leaves zone resolution to the hand at AC-2's round. That is the place to decide whether a zone should be checked against the graph.
- **A3. Nothing asserts that `_ROLES` matches the CHECK.**
  - They agree today (both printed in item 2).
  - If `_ROLES` ever gained a word the CHECK lacks, that word would read as nobody holding it. Drift the other way (a fifth role in the CHECK only) fails closed.
  - Worth one assertion against `pg_get_constraintdef` when a fifth role is proposed. Not needed now.
- **A4. The record does not name my round-1 A3.**
  - Your message says round 2 "names your A1/A3/A4 in the record". My A1 and A4 are named; my A3 (a superuser's `DISABLE TRIGGER` defeats the enclosure; the app role cannot) is not, by id or by substance. A grep for `DISABLE` and for "5108's A3" across the round-2 delta finds nothing. The note's "door 5107's A3" is the other door's.
  - FOLD-ROLE-1 rides "ruling 262's closures", and ruling 262 refuses DISABLE TRIGGER to non-superusers only. So the superuser case stays a deployment fact.
  - The unit claims nothing false here. A banner or landing text should not say A3 is named.

## Could not verify

- CI (Python 3.12 on Linux) was not run.
- Not re-run by me this round: `test_migration_release` (it hashes the corpus, and 0129's sha changed between rounds), `test_tenancy_guard`, `test_fictional_register`, the journeys, `test_living_loop` and `tools/archmap.py --check`. None was in my list; the maker's results for them are its claim, not my measurement.
- The re-key to 0130 over main's own 0129 (`659efeedd`) and the anchor re-count over the merged corpus have not happened. They are the landing's to do and its doors' to check.
- Cost is not measured. Wall clock was 12:46:49 to 12:55:40 IST.

RULING 123: `git diff --name-only e3fc04f14..74ecb4351` (5 files) and `e397136c5..74ecb4351` (10 files) each ∩ the 14 files in `tools/stranger_sources.json` = `[]`; `check_source` PASS on the indexed round-2 tip; no re-binding; SEALED ∩ diff = `[]`.

SAFE
