*Landed copy: 1 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay in this copy; nothing else differs from the report the agent wrote.*

*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the maker's hand-back message: the harness refused the maker's own `Write` of this file, and the maker did not route around that. The scratch files beside this file are the maker's own.*

# MAKER 4662: report (returned as text because the harness refused the report file)

**Report file refused.** When I tried to Write `<scratchpad>/4662/REPORT.md`, the harness refused it with "Subagents should return findings as text, not write report files." The brief says not to route around a refusal, so I did not write it by any other means. The whole report follows.

I am maker 4662, Claude Opus 5.5. My agent definition pins xhigh effort; the founder asked for high. I ran as defined, as the brief directs.

## 1. Basis
- **W2 tip:** `git -C ".../platform-landing/Libration AI Platform" rev-parse HEAD` printed `d5ddb3f480697bb3dd35e72a67b98ec3c628c197`, which matches the pin. I re-checked it after committing and it had not moved. I never edited W2.
- **Worktree and branch:**
  - WT is `~/Work/.libration-platform-worktrees/gh-instruments-4662` on branch `claude/gh-instruments-4662`, created with the brief's exact command.
  - Output: `HEAD is now at d5ddb3f4 test: the replay-format witness's bound leaves a 2.7e-5 false-red tail`.
  - Base tree `75cc7b8e3b9ac344ede0ce6017596b6fda64df6e`.
- **Commit (local only):** `577b9b5b4aea170b0ca050c1d66e316e81bf804d`, tree `c9685d85c110cf69e395ed24fb090c5aec4225b5`, parent `d5ddb3f4…`.
  - **Pushed: nothing.** No push and no PR, as the brief requires.
- **Read first in WT:** THE_HANDOFF §3.14–§3.20, §8 and §8.8.

## 2. Files: numstat and sha256 (first 16 hex)
| file | numstat | before sha256 / lines | after sha256 / lines |
|---|---|---|---|
| ARCHITECTURE.md | 16 1 | 8791e968cc94a110 / 2025 | 445266459e35197a / 2040 |
| packages/spine/tests/test_access_matrix.py | 16 2 | e2682042f0f77f7b / 468 | e3adf2cf17f87cc9 / 482 |

- `git diff d5ddb3f4 HEAD --stat` → `2 files changed, 32 insertions(+), 3 deletions(-)`.
- `git status --porcelain` after the commit printed nothing.
- `git diff d5ddb3f4 HEAD | grep -c '⌁\|⚑'` → `0` (grep exit 1). The only marked line in ARCHITECTURE.md (line 1434 at base, a §5.9 table row) is outside the hunk.

## 3. Pre-state
- `docker info --format '{{.ServerVersion}}'` → `29.8.1`.
- Container filter for `spine-intake-test-pg-4662` printed nothing.
- `docker volume ls -q | wc -l` → `6`. Owners:
  - `892c55f8…` belongs to spine-intake-test-pg-1019.
  - `d8b0b02e…` belongs to spine-intake-test-pg-732.
  - `7e6cf19d…`, `9cd26430…`, `b68ff35d…` and `d79c49f5…` have no container.
- Port: 5501+4662 = `10163`.

## 4. Red: both modules on the untouched WT
Command: `env -C "<WT>" SPINE_TEST_WORKER=4662 python3 -B -m unittest -v packages.spine.tests.test_access_matrix packages.spine.tests.test_assignment_words` (exit 1).
- `AssertionError: 84 != 76 : the surface count moved to 84. A table or view entered or left the system. (75→76 on 2026-09-15 is 0124's …`
- `AssertionError: … canon/store drift — only in DB: ['emergency_handoff.artifact_ratified', 'emergency_handoff.artifact_revoked', 'redirect.handoff_progress']; only in canon's table: []`
- `Ran 11 tests in 31.293s` / `FAILED (failures=2)`

The other 9 tests were ok, including `test_every_GRANTED_cell_is_PINNED_with_a_reason` and `test_the_statespec_mirror_matches_the_sealed_table`.

## 5. Measured surface count
- I ran the module's own `_surfaces` query in `spine-intake-test-pg-4662`, fully migrated by the red run:
  `SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace WHERE c.relkind IN ('r','v','m','p') AND n.nspname NOT LIKE 'pg\_%' AND n.nspname <> 'information_schema'` → **84**.
- Among migrations 0124–0127, only 0124 (`spine.ai_prose`) and 0127 (the eight tables) create a table or view.
  - Command: `grep -inE 'CREATE (TABLE|VIEW|MATERIALIZED VIEW)|DROP (TABLE|VIEW)'` over `db/migrations/012[4-9]*.sql`.
  - So 76→84 is exactly 0127's eight.

## 6. The eight tables as the catalogue lists them
| surface | relkind | rls_enabled | rls_forced | has tenant_id | owner |
|---|---|---|---|---|---|
| spine.emergency_handoff_artifacts | r | t | t | t | postgres |
| spine.emergency_handoff_attempts | r | t | t | t | postgres |
| spine.emergency_handoff_heads | r | t | t | t | postgres |
| spine.emergency_handoff_outbox | r | t | t | t | postgres |
| spine.emergency_handoff_permits | r | t | t | t | postgres |
| spine.emergency_handoff_revocations | r | t | t | t | postgres |
| spine.emergency_handoff_settings | r | f | f | f | postgres |
| spine.emergency_handoffs | r | t | t | t | postgres |

**Grants:**
- `grep -c 'GRANT' db/migrations/0127_governed_emergency_handoff.sql` → `0`.
- Every non-superuser, non-`pg_` role with `has_table_privilege` on the eight: only `spine_app`, which holds SELECT, INSERT and UPDATE on each of the eight (24 rows) and never DELETE. This comes from 0116's `ALTER DEFAULT PRIVILEGES IN SCHEMA spine GRANT SELECT, INSERT, UPDATE ON TABLES TO spine_app`.

**What `test_every_GRANTED_cell_is_PINNED_with_a_reason` excludes, exactly:**
- `live = {cell for cell, ok in self.matrix.items() if ok and cell[0] != "spine_app" and not self._is_owner(cell)}`.
- So it drops every cell whose role is literally `spine_app`, and every cell whose role is the surface's `pg_class.relowner`.
- Here the owner is `postgres`, a superuser, so it is not in the role registry at all.
- It passed in both runs, so none of the eight adds a GRANTED cell for any of the pinned reader roles.

## 7. The exact hunks
**test_access_matrix.py** (`@@ -253,5 +253,19 @@`):
```
-            len(self.surfaces), 76,
+            len(self.surfaces), 84,
             f"the surface count moved to {len(self.surfaces)}. A table or "
-            "view entered or left the system. (75→76 on 2026-09-15 is 0124's "
+            "view entered or left the system. (76→84 on 2026-09-29 is 0127's "
+            "eight spine.emergency_handoff* tables — the governed fictional "
+            "emergency handoff. SEVEN are tenant-scoped, RLS-ENABLED "
+            "and RLS-FORCED: emergency_handoff_artifacts, _heads, "
+            "_revocations, emergency_handoffs, _attempts, _outbox and "
+            "_permits. ONE is GLOBAL: emergency_handoff_settings, no "
+            "tenant_id and no RLS, one provisional version-1 row of timing "
+            "constants that its own trigger keeps immutable — no tenant "
+            "rows, no person data. ALL EIGHT GRANTED TO NO MATRIX ROLE: 0127 "
+            "writes no GRANT, the owner is the migration identity, and "
+            "spine_app's S/I/U reach on them rides 0116's DEFAULT PRIVILEGES "
+            "— the ruled succession test_every_GRANTED_cell_is_PINNED drops "
+            "by name, beside every owner cell — so their absence from every "
+            "GRANTED cell is proven by that test staying green. Before: "
+            "75→76 on 2026-09-15 is 0124's "
```
"GRANTED TO NO MATRIX ROLE" together with the spine_app caveat copies the phrasing of the file's own 0120 entry.

**ARCHITECTURE.md** (`@@ -990,5 +990,20 @@`):
```
 caught the omission)* · `redirect.` deflection_sealed ·
-contact_attempted · handoff_confirmed · **`protect.`
+contact_attempted · handoff_confirmed · handoff_progress
+*(minted in 0127 — the governed fictional emergency handoff's bounded
+state and recovery, never a human acknowledgment; CARD-SCOPED, the
+episode's own card, bound by 0127's eh_event_shape_guard; actor the
+system_job emergency_handoff_worker, a named human only for the claim-
+and confirmation-linked operations owner_claimed and human_confirmed;
+the adopted governed-handoff contract 4650, its §3 literal table)* ·
+**`emergency_handoff.` artifact_ratified · artifact_revoked**
+*(new namespace, minted in 0127 — the fictional standing authority a
+named human ratifies for the governed handoff, no live activation, and
+its named reversal; CARD-FREE and TENANT-SCOPED, payload `scope` tenant,
+by the one arm 0127 adds to card_scope, which names exactly these two
+literals and no blanket namespace, and by its eh_artifact_event_shape
+check; each a declared human's act, seated in the fold's human-act
+census; the adopted governed-handoff contract 4650, its §3 literal
+table)* · **`protect.`
 obligation_discharged** *(new namespace, same D-059 act — the seal of the
```
- **Parser safety:** the citations contain no `)`, no `·` and no `` `ns.` `` token, so the parser's split and its citation strip both work.
- **Grounding for each claim:**
  - **Card-free arm:** 0127's `card_scope` gains an arm naming exactly the two artifact literals.
  - **Artifact shape:** `eh_artifact_event_shape` enforces it (CHECK over `spine.eh_artifact_shape`).
  - **Human act:** `fold.py`'s `HUMAN_ACT_LITERALS` seats both artifact literals.
  - **Progress actor:** `eh_progress_payload` defaults `_actor` to `system_job/emergency_handoff_worker`. The only human actors are `owner_claimed` (the claimant's handle) and `human_confirmed` (the actor copied from the incumbent `redirect.handoff_confirmed` fact).
  - **"Never a human acknowledgment" and "no live activation":** these come from 0127's own `event_literals` notes.

**Prose read-back (§3.15):**
- No sentence in ARCHITECTURE.md announces the table's size or namespace count. `grep -c` for count-announcing patterns (89/92/23/24 near literal, namespace or word, plus the spelled-out forms) → `0` (grep exit 1).
- The heading "The closed taxonomy (one table)" is unchanged and still true.

## 8. The test's own parser on the new table
A scratch script (`scratchpad/4662/parse_table.py`) runs the test's parsing body verbatim against the store in container 4662.
- **Edited file:** `namespaces: 24 canon: 92 db: 92`; `only in DB: []`; `only in canon: []`.
  - It reads the new cells as `emergency_handoff.artifact_ratified`, `emergency_handoff.artifact_revoked` and `redirect.handoff_progress`, beside the three incumbent `redirect.` words.
- **Base file (`git show HEAD:ARCHITECTURE.md`, before commit):** `namespaces: 23 canon: 89 db: 92`; `only in DB: ['emergency_handoff.artifact_ratified', 'emergency_handoff.artifact_revoked', 'redirect.handoff_progress']`.

## 9. Green
- Same two modules: exit 0, 11 lines `... ok`, `Ran 11 tests in 31.307s` / `OK`.
- `env -C "<WT>" SPINE_TEST_WORKER=4662 python3 -B -m unittest packages.spine.tests.test_suite_integrity`: exit 0, `Ran 6 tests in 31.119s` / `OK`.
- `env -C "<WT>" python3 -B tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.

## 10. Other literal listings: candidate drift, reported only, nothing changed
I searched with `git grep` for `deflection_sealed` and for `handoff_confirmed` across `*.md`, excluding the walls.
1. **`design/console/DESIGN.md` §11 (strongest candidate).**
   - The A35 row lists "EVENT LITERALS (80 of his 89)" and the A20 row carries `event_literals` 89; neither has 0127's three words.
   - `web/src/console/lexicon.ts` has none of the three either (grep printed nothing).
   - `test_console_lexicon.py` derives the vocabulary from migration INSERT text with `\(\s*'([a-z0-9_]+\.[a-z0-9_]+)'\s*[,)]`, which by reading matches 0127's `('emergency_handoff.artifact_ratified','emergency_handoff',…` rows.
   - So `test_the_map_is_TOTAL_over_every_registry_a_surface_reads`, `test_A35_carries_exactly_the_unmapped_words` and `test_A20_carries_the_DERIVED_counts_and_not_last_months` are likely red at d5ddb3f4. **Not established:** I did not run that module, because the brief allows only the three named modules.
   - To settle it: `env -C "<WT>" python3 -B -m unittest packages.spine.tests.test_console_lexicon`.
2. **ARCHITECTURE.md §5.7's prose shorthand list** ("Event taxonomy … `report.* · …`") has no `emergency_handoff.*`. It already lacked `page.*`. This is the same omission class D-059 names. The brief bars edits outside the table, so I left it.
3. **ARCHITECTURE.md §5.9 "System-scoped events"** names only `degrade.*`, `restore.*` and anchor/checkpoint as `card_id = NULL`. 0127's `card_scope` also admits card-free `access.*`, `appeal.*` and `page.*` literals, and now the two artifact literals. This lagged before 0127 too.
4. **`ARCHITECTURE_MAP.md`** ("The closed literals — 92") already carries all three. It is derived and `archmap --check` is green, so it is not drift.
5. **`A35_RATIFICATION.md`** is a dated 2026-08-14 ratification sheet. Its appendix also lacks 0122/0123 words. It is a historical record, not a live listing. Dated `evidence/…` maps are evidence and are never edited.

## 11. Where the brief and the bytes differ
- **The shape guard.** The brief attributes the artifact literals' shape to `eh_event_shape_guard`/`card_scope`. In 0127, `eh_event_shape_guard` governs `redirect.handoff_progress` and the governed `redirect.contact_attempted` variant. The artifact literals are held by `card_scope`'s new arm and the `eh_artifact_event_shape` CHECK. I cited what the bytes show.
- **Contract 4650 is not in the tree.** It is absent at d5ddb3f4 (`git ls-files | grep -i 'CONTRACT-4650'` printed nothing) and cited nowhere in the tree. I cited it by name and section, not by the absolute path outside the repo, so a fresh clone cannot follow that citation. The accountable hand may want the contract landed or the citation re-pointed.
- **PR-116.** I found no in-tree reference, so I did not write "PR-116" into canon or the test message. It appears only in the commit's `Landing-Basis` trailer, as the brief gives it.

## 12. What I did not do, and why
- **Trailers.** The trailer paragraph has the brief's three lines plus `Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>` as the last line, inside the same paragraph with no blank line. The harness's attribution rule requires it, and it names the true maker.
  - `git interpret-trailers --parse` returns all four.
  - `evals/check_landing.py` makes only `landing-basis` singular (`SINGULAR_TRAILERS`), so a second `co-authored-by` is lawful to it.
  - This deviates from "exactly as the brief gives them": drop the line if the hand rules otherwise.
- **Commit body wording.** I did not put the ⌁/⚑ characters in the commit body. It says "the founder's marks" instead.
- **Out of scope.** No push, no PR, no edit to any other file, no run of any other module.

## 13. What I could not verify
- Whether `test_console_lexicon` is red at d5ddb3f4 (§10.1): not run, not established.
- Whether 0127 is the migration PR-116 lands (§11): not established.

## 14. Revert
`git -C "~/Work/.libration-platform-worktrees/gh-instruments-4662" revert --no-edit 577b9b5b4aea170b0ca050c1d66e316e81bf804d`. The branch is local and unpushed, so not integrating it is also a complete revert.

## 15. Closure
- `docker rm -f -v spine-intake-test-pg-4662` → exit 0, and the name filter printed nothing afterwards.
- `docker volume ls -q | wc -l` → `6`, the same six volumes with the same owners as the pre-state. None is mine.
- Scratch files live only in `scratchpad/4662/`: red.txt, green.txt, integrity.txt, parse_table.py, ARCH_base.md, COMMIT_MSG.txt.
