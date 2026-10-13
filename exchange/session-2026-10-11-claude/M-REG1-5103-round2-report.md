*Saved verbatim by the orchestrating hand from maker 5103's round-2 SubagentHandback message (M-REG-1 round 2 on claude/reg1-5103, e3fc04f14..74ecb4351); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 12:46 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5103: REG-1 round 2, on `claude/reg1-5103` from `e3fc04f14`. I am Claude Opus 5.5; the commits carry the hand's trailers as briefed. Nothing pushed, no `gh`, nothing fetched.

**Bottom line:** all five of your items are done. New tip `74ecb435176f8aa53003e145de0ccd39d2defff3`, six commits on top of `e3fc04f14`. Every run you listed is green at that tip. No guard was built for the flag flip, as you asked.

**State**
- Start, 12:28:39 IST: W at `e3fc04f14`, porcelain 0, no container named 5103. I read both door reports whole.
- Close, 12:44:46 IST: W at `74ecb4351`, porcelain 0, no container named 5103. The `docker rm -f -v spine-intake-test-pg-5103` at close printed nothing; the container was already gone.
- My branch stays on `e397136c5`. Main now carries its own 0129: `659efeedd` landed `0129_the_hardener_names_its_catalogs.sql`. So REG-1's migration re-keys to 0130 at landing, and the anchors are re-counted then. I re-counted nothing over the merged corpus.

**Commits (round 2, oldest first)**
1. `9c436f12a` (9): witnesses. Failure mode 6 gains the UPDATE half (5108's A2): an approver row on the non-fictional campus UPDATEd to `shield_officer`, and a fictional campus's shield seat moved onto it by an UPDATE of `tenant_id`. Each is refused by "fictional enclosure". New failure mode 7 (5107's A4): `holds` and `holders` raise `ValueError` on a role outside the four.
2. `8d3d08c08` (9b): each enclosure case now runs in a savepoint that always rolls back. Under sabotage G, the role case's success had been released into the outer transaction, so the campus case died on a unique key instead of reporting "not raised".
3. `10374e00c` (10): the reader refuses a role outside `_ROLES`, which carries the same four words as 0129's CHECK.
4. `1c4c8dfb0` (11): 5107 A1 and 5108 A1, dated 2026-10-13, written in 0129's header and in the witness docstring. In plain words: the application role can create a shield seat on a non-synthetic campus by flipping the flag, and the enclosure fires on a write of a grant only. The cure is a precondition for AC-16's consumer and for any real campus: a trigger on `spine.tenants`, or revoking spine_app's UPDATE on that column, allowing for the two existing tests that set the flag to false. It is named as FOLD-ROLE-1 with ruling 262's closures. The header also says that "It refuses everyone, the founder included" holds only for a grant written while the campus reads non-synthetic. Separately, 5107 A2 goes into `roles.py`'s docstring: how a card's zone is resolved is the hand's choice at AC-2's round. This commit changes comments and docstrings only.
5. `f7c189294` (12): 5107 A5. Registry line 30 now reads "will never be resolved by one of them, once AC-16's consumer reads this table", and says both shield seats are ordinary sign-in seats until then. Section 1's table is unchanged.
6. `74ecb4351` (13): the round-2 note under entry 32, append-only. It carries:
   - both verdicts quoted, with their saved paths;
   - the dated A1 line;
   - the seat clash: AC-16's `0129_the_shield_officer_and_the_named_backup.sql:109,112` seeds the same handles, REG-1 is canonical, and AC-16 drops its seed at its re-cut;
   - `exchange/RULINGS_2026-10-13.md` absent at both `e397136c5` and `659efeedd` (`git cat-file -e` exit 128 at both); it lands with or before this unit;
   - main's own 0129 and the re-key;
   - the note for AC-2's cure-5 brief, and the line-30 change;
   - every red, the assertion counts, the doors owed and the revert lines.

**Reds and greens, verbatim**
- Red at `9c436f12a`: `AssertionError: ValueError not raised`, once each for `role='janitor'`, `role='Approver'` and `role='approvers'`; `Ran 7 tests in 17.033s` / `FAILED (failures=3)`. The UPDATE cases passed against the shipped trigger.
- Sabotage G (trigger narrowed to `BEFORE INSERT`), run on `9c436f12a`:
  - the role case: `AssertionError: CheckViolation not raised`;
  - the campus case errored: `psycopg.errors.UniqueViolation: duplicate key value violates unique constraint "operator_roles_one_grant_each"`;
  - result: `FAILED (failures=4, errors=1)`.
- Sabotage G re-run on `8d3d08c08`: both UPDATE cases give `AssertionError: CheckViolation not raised`; `Ran 7 tests in 20.304s` / `FAILED (failures=5)` (including the three role reds). Restored with `git checkout --`; porcelain 0 after.
- Green at `10374e00c`: `Ran 7 tests in 20.799s` / `OK`.

**Runs at the tip `74ecb4351`**, one per shell call, `SPINE_TEST_WORKER=5103`; every exit was 0:
| Module or check | Result |
|---|---|
| test_operator_roles | `Ran 7 tests in 19.865s` OK |
| test_rls_probe | `Ran 5 tests in 23.502s` OK |
| test_tenancy_guard | `Ran 11 tests in 21.710s` OK |
| test_migrations | `Ran 10 tests in 0.427s` OK |
| test_migration_release | `Ran 18 tests in 41.674s` OK, `current corpus 129 hashes and repeat verified` |
| test_schema_immutability | `Ran 5 tests in 18.809s` OK |
| test_tenant_coherence | `Ran 6 tests in 23.573s` OK |
| test_access_matrix | `Ran 6 tests in 23.250s` OK |
| test_suite_integrity | `Ran 6 tests in 41.696s` OK |
| test_fictional_register | `Ran 13 tests in 13.494s` OK |
| test_stranger | `Ran 34 tests in 5.605s` OK |
| journeys 1 to 5 | each `Ran 1 test` OK: 28.138s, 27.718s, 30.414s, 30.640s, 22.540s |
| test_living_loop | `Ran 20 tests in 40.782s` OK |
| apply harness | through the scratch wrapper, container `spine-scratch-pg-5103`: `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`, with the 0129 probe line |
| `tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`; the map does not move in round 2 |
| person-data guard over `e3fc04f14..HEAD` | one diff per path, 5 paths, 107 added lines, `pii []` on each |
| ruling 123 | `e3fc04f14..HEAD`: 14 bound, 5 changed, intersection `[]`. `e397136c5..HEAD`: 14 bound, 10 changed, intersection `[]` |

**Changed assertions, before and after**
- `test_operator_roles.py`: assertion calls by AST 26 → 30; test methods 6 → 7.
- Its two deleted lines are failure mode 6's docstring line "is not fictional." (now extended) and the INSERT loop's `as caught, self.conn.transaction():` (now `force_rollback=True`). No assertion was removed or narrowed.
- No other checker moved in round 2: the three anchor modules, `db/apply_harness.py` and `ARCHITECTURE_MAP.md` are unchanged.

**Numstat, round 2 (`e3fc04f14..HEAD`), sha256 first 16 at the tip**
| File | Lines | sha256/16 |
|---|---|---|
| db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md | +1 −1 | 80a4f93e7ada41a6 |
| db/migrations/0129_the_campus_seats_its_roles.sql | +16 −0 | 081322d154a5dd56 |
| exchange/CHECKER_CHANGES.md | +21 −0 | 8317af90d1c3fbbf |
| packages/spine/roles.py | +24 −2 | b183ccd78b78f252 |
| packages/spine/tests/test_operator_roles.py | +45 −2 | 6e33c8ad07c8cfbb |

**Numstat, whole branch (`e397136c5..HEAD`)**
| File | Lines | sha256/16 |
|---|---|---|
| ARCHITECTURE_MAP.md | +13 −4 | dde8291ca3470c0f |
| db/apply_harness.py | +46 −0 | 20e82e1f543cfe7d |
| db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md | +48 −0 | 80a4f93e7ada41a6 |
| db/migrations/0129_the_campus_seats_its_roles.sql | +170 −0 | 081322d154a5dd56 |
| exchange/CHECKER_CHANGES.md | +35 −0 | 8317af90d1c3fbbf |
| packages/spine/roles.py | +84 −0 | b183ccd78b78f252 |
| packages/spine/tests/test_access_matrix.py | +8 −2 | c19620fc717b1ccc |
| packages/spine/tests/test_migrations.py | +18 −2 | b58e0126da4a6f2a |
| packages/spine/tests/test_operator_roles.py | +277 −0 | 6e33c8ad07c8cfbb |
| packages/spine/tests/test_tenant_coherence.py | +14 −4 | 029a5679c1d2f769 |

**Not done, and why**
- No guard against the flag flip, per your item 1.
- No re-key and no anchor re-count over `659efeedd`, per your note that the branch stays on `e397136c5` until the landing.
- My first sabotage-G run hit the unique key rather than reporting "not raised"; `8d3d08c08` cures that. Both runs are quoted above and in the note.

**Revert, newest first** (the register entries stay, append-only):
- Round 2 alone: `git revert --no-edit f7c189294 1c4c8dfb0 10374e00c 8d3d08c08 9c436f12a`
- The whole unit: `git revert --no-edit f7c189294 1c4c8dfb0 10374e00c 8d3d08c08 9c436f12a 88ba336bb 78498f4f7 cc41a83e9 117a14602 3997ebd8b ec7c36e9a 062acffb0 36ede0d39`

**Doors owed:** both on the delta `e3fc04f14..74ecb4351`, fresh, neither the maker. One ordinary; one charged only with the bypass question (rulings 64(b) and 89).

The run captures are in `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5103/`, named `r2-*` and `r2tip-*`.
