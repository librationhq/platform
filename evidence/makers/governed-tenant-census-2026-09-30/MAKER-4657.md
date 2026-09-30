*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay in this copy; nothing else differs from the report the agent wrote.*

*Landed copy: 6 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# MAKER 4657 — report: test_tenant_coherence census anchors moved to the measured 0127 catalogue

Model: Claude Opus 5.5 (the agent definition pins xhigh effort; the brief notes the founder asked for high; run as defined).
Written incrementally; sections appended as the work proceeds.

## 1. Tip verified

`git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" rev-parse HEAD`
→ `fa196756d50c3d80d6f5aa6672aac9fabc67a08c` (matches the brief's pin).

## 2. Worktree

`git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" worktree add "~/Work/.libration-platform-worktrees/gh-tenant-census-4657" -b claude/gh-tenant-census-4657 fa196756d50c3d80d6f5aa6672aac9fabc67a08c`
→ `Preparing worktree (new branch 'claude/gh-tenant-census-4657')` / `HEAD is now at fa196756 test: reconcile migration anchors with governed handoff schema`

WT = `~/Work/.libration-platform-worktrees/gh-tenant-census-4657`, branch `claude/gh-tenant-census-4657`.

File before: `packages/spine/tests/test_tenant_coherence.py`, 504 lines, sha256 `5a88a54f1013bb34fa33213627992f7c261ebe9953a572902199b0a482ac5b22` (16 hex: `5a88a54f1013bb34`).

Read before writing records: `exchange/THE_HANDOFF.md` §3.14–§3.18, §8, §8.8 (in WT).

## 3. Red — the untouched worktree

Pre-state: `docker info --format '{{.ServerVersion}}'` → `29.8.1`; `docker ps -a --filter name=spine-intake-test-pg-4657 --format '{{.ID}}'` → (nothing printed); `docker volume ls -q | wc -l` → `8`.

Command (one process whose cwd is WT, via `env -C`, no `cd`, no pipe on the status):
`env -C "$WT" SPINE_TEST_WORKER=4657 python3 -B -m unittest -v packages.spine.tests.test_tenant_coherence packages.spine.tests.test_rls_probe > "$S/run1-red.txt" 2>&1; echo "exit=$?"` → `exit=1`

The two AssertionError first lines (verbatim up to the opening parenthesis of the movement record; full lines in the scratch capture `4657/run1-red.txt`, lines 37 and 54):
- `AssertionError: 440 != 348 : the internal RI trigger count moved to 440 (336 → 348 on 2026-09-15: ...`  (test_EVERY_TENANT_SCOPED_TABLES_RI_SURVIVES_REPLICA_MODE)
- `AssertionError: 50 != 35 : the governed foreign-key count moved to 50 (33 → 35 on 2026-09-15: ...`  (test_the_TENANCY_LAW_is_NOT_VACUOUS)

Summary lines: `Ran 11 tests in 42.804s` / `FAILED (failures=2)`. The other nine tests: `ok` (four in test_tenant_coherence, five in test_rls_probe). After the run the container filter printed nothing (test_rls_probe's tearDownClass runs `docker rm -f -v`).

## 4. Independent measurement — 0126 against 0127, the tests' own SQL

**A discrepancy in the brief, disclosed.** The brief names "port 11158 = 5501+4657". `python3 -c 'print(5501+4657)'` → `10158`, and `packages/spine/tests/db_util.py` derives `PORT = 5501 + WORKER`; every run of mine used 10158 through `db_util`. The container name `spine-intake-test-pg-4657` is as briefed. My scratch script first asserted 11158 (copied from the brief) and refused before starting any container; it was corrected to assert `5501 + 4657`.

Script: `4657/delta_0127.py` (scratch). It sets nothing by hand: with `SPINE_TEST_WORKER=4657` it asserts `db_util.CONTAINER == "spine-intake-test-pg-4657"`, extracts the two census queries **from the untouched test file by `ast`** (the `execute` argument of `test_the_TENANCY_LAW_is_NOT_VACUOUS` and of `test_EVERY_TENANT_SCOPED_TABLES_RI_SURVIVES_REPLICA_MODE`, never retyped), applies migrations 0001–0126 via `db_util.start_db()` (with `db_util.MIGRATIONS` truncated before 0127), measures, applies `0127_governed_emergency_handoff.sql` by `docker exec … psql -v ON_ERROR_STOP=1`, measures again, diffs every FK in the non-system schemas, and ends with `db_util.stop_db()` (`docker rm -f -v`).

Command: `env -C "$WT" SPINE_TEST_WORKER=4657 python3 -B "$S/delta_0127.py" > "$S/delta.txt" 2>&1; echo "exit=$?"` → `exit=0`. Verbatim:
```
applied through: 0126_stored_terminal_holds.sql
AT 0126: governed = 35 ; internal RI triggers = 348
applied: 0127_governed_emergency_handoff.sql
AT 0127: governed = 50 ; internal RI triggers = 440
FKs removed by 0127: 0 []
FKs added by 0127: 24
sum census contribution of added FKs: 92
sum governed of added FKs: 15
census triggers gone: 0
census triggers new: 92
non-'A' in 0127 census: []
{"governed": [35, 50], "triggers": [348, 440]}
```
So: at 0126 the two measured counts equal the file's current pins (35, 348) — 0127 is the only mover; 0127 removes no FK and no census trigger; every one of the 92 new census triggers is `tgenabled = 'A'`; the 92 new triggers equal the sum over the 24 new FKs (no non-FK internal trigger entered the census).

Per-FK contribution rule (measured, per constraint, from `pg_trigger.tgconstraint`): every FK carries 2 internal triggers on the referencing table and 2 on the referenced table; the census counts those on tables having a `tenant_id` column. Into a tenant-scoped table: +4. Into `spine.emergency_handoff_settings` (catalog: no `tenant_id`, `ref tenant-scoped=False`): +2, referencing side only. The self-reference (`emergency_handoff_artifacts` → itself) has all 4 triggers on the one table and counts +4 once.

### The 24 FKs 0127 adds (from `delta.txt`; the `REFERENCES` clauses at 0127 lines 94, 111, 115–118, 121, 124, 127, 137–139, 142, 170–172, 181, 204, 209, 225, 230, 240, 244, 1825 — 24 lines, `grep -n 'REFERENCES' db/migrations/0127_governed_emergency_handoff.sql`)

| # | referencing table (columns) | referenced table (columns) | referenced tenant-scoped? | census | governed |
|---|---|---|---|---|---|
| 1 | emergency_handoff_artifacts (tenant_id) | spine.tenants (tenant_id) | yes (registry) | +4 | no |
| 2 | emergency_handoff_artifacts (settings_version) | emergency_handoff_settings (version) | **no (GLOBAL)** | +2 | no |
| 3 | emergency_handoff_artifacts (tenant_id, replaces_artifact_id) | emergency_handoff_artifacts (tenant_id, artifact_id) | yes | +4 | yes |
| 4 | emergency_handoff_artifacts (tenant_id, ratifier_operator_id) | operators (tenant_id, operator_id) | yes | +4 | yes |
| 5 | emergency_handoff_artifacts (tenant_id, owner_operator_id) | operators (tenant_id, operator_id) | yes | +4 | yes |
| 6 | emergency_handoff_artifacts (tenant_id, graph_release_ref) | graph_releases (tenant_id, release_id) | yes | +4 | yes |
| 7 | emergency_handoff_heads (tenant_id) | spine.tenants (tenant_id) | yes (registry) | +4 | no |
| 8 | emergency_handoff_heads (tenant_id, artifact_id) | emergency_handoff_artifacts (tenant_id, artifact_id) | yes | +4 | yes |
| 9 | emergency_handoff_revocations (tenant_id) | spine.tenants (tenant_id) | yes (registry) | +4 | no |
| 10 | emergency_handoff_revocations (tenant_id, artifact_id) | emergency_handoff_artifacts (tenant_id, artifact_id) | yes | +4 | yes |
| 11 | emergency_handoff_revocations (tenant_id, replacement_artifact_id) | emergency_handoff_artifacts (tenant_id, artifact_id) | yes | +4 | yes |
| 12 | emergency_handoff_revocations (tenant_id, revoker_operator_id) | operators (tenant_id, operator_id) | yes | +4 | yes |
| 13 | emergency_handoffs (tenant_id) | spine.tenants (tenant_id) | yes (registry) | +4 | no |
| 14 | emergency_handoffs (tenant_id, card_id) | cards (tenant_id, card_id) | yes | +4 | yes |
| 15 | emergency_handoffs (tenant_id, artifact_id) | emergency_handoff_artifacts (tenant_id, artifact_id) | yes | +4 | yes |
| 16 | emergency_handoffs (tenant_id, owner_operator_id) | operators (tenant_id, operator_id) | yes | +4 | yes |
| 17 | emergency_handoffs (tenant_id, page_id) — `eh_episode_page_fkey`, by ALTER at line 1825 | pages (tenant_id, page_id) | yes | +4 | yes |
| 18 | emergency_handoff_attempts (tenant_id) | spine.tenants (tenant_id) | yes (registry) | +4 | no |
| 19 | emergency_handoff_attempts (tenant_id, episode_id) | emergency_handoffs (tenant_id, episode_id) | yes | +4 | yes |
| 20 | emergency_handoff_outbox (tenant_id) | spine.tenants (tenant_id) | yes (registry) | +4 | no |
| 21 | emergency_handoff_outbox (tenant_id, attempt_id) | emergency_handoff_attempts (tenant_id, attempt_id) | yes | +4 | yes |
| 22 | emergency_handoff_permits (tenant_id) | spine.tenants (tenant_id) | yes (registry) | +4 | no |
| 23 | emergency_handoff_permits (settings_version) | emergency_handoff_settings (version) | **no (GLOBAL)** | +2 | no |
| 24 | emergency_handoff_permits (tenant_id, attempt_id) | emergency_handoff_attempts (tenant_id, attempt_id) | yes | +4 | yes |

All tables are in schema `spine`. Arithmetic: 22 FKs into tenant-scoped tables (7 into `spine.tenants` + 15 composite) × 4 = 88; 2 FKs into the global settings table × 2 = 4; 88 + 4 = 92; 348 + 92 = 440. Governed (the test's predicate: FK into a tenant-scoped table other than `spine.tenants`): the 15 composite rows; 35 + 15 = 50. The orchestrator's arithmetic in the brief is **confirmed** by this measurement, not copied from it.

## 5. The edit — exactly two integers and two movement records

`git -C "$WT" diff -U0 | grep '^@@'` →
```
@@ -285,2 +285,18 @@ class TenantCoherenceTest(unittest.TestCase):
@@ -365 +381 @@ class TenantCoherenceTest(unittest.TestCase):
@@ -367 +383,13 @@ class TenantCoherenceTest(unittest.TestCase):
```
The exact hunks (`git -C "$WT" diff`):
```diff
@@ -282,8 +282,24 @@ class TenantCoherenceTest(unittest.TestCase):
         # Pinned exactly, like the access matrix's totals: a lawful
         # migration moves this number and says so in the same commit.
         self.assertEqual(
-            governed, 35,
-            f"the governed foreign-key count moved to {governed} (33 → 35 "
+            governed, 50,
+            f"the governed foreign-key count moved to {governed} (35 → 50 "
+            "on 2026-09-29: 0127's governed emergency handoff added FIFTEEN "
+            "tenancy-carrying edges, every one composite (tenant_id, …) per "
+            "the law: emergency_handoff_artifacts→itself (replaces), "
+            "→operators twice (ratifier, owner) and →graph_releases; "
+            "emergency_handoff_heads→artifacts; emergency_handoff_revocations"
+            "→artifacts twice (artifact, replacement) and →operators "
+            "(revoker); emergency_handoffs→cards, →artifacts, →operators "
+            "(owner) and →pages (`eh_episode_page_fkey`); "
+            "emergency_handoff_attempts→emergency_handoffs; "
+            "emergency_handoff_outbox→attempts; emergency_handoff_permits"
+            "→attempts. Its other nine FKs are not counted here: seven "
+            "tenant_id→tenants edges, one per new tenant-scoped table (the "
+            "registry is the law's one exception), and two settings_version "
+            "edges into the GLOBAL spine.emergency_handoff_settings, which "
+            "has no tenant_id (0103's reason: an edge INTO a table with no "
+            "tenant_id is not a tenancy-carrying edge). Before: 33 → 35 "
             "on 2026-09-15: 0124's `spine.ai_prose` added TWO tenancy-carrying "
@@ -362,9 +378,21 @@ class TenantCoherenceTest(unittest.TestCase):
         self.assertEqual(
-            len(triggers), 348,
+            len(triggers), 440,
             f"the internal RI trigger count moved to {len(triggers)} "
-            "(336 → 348 on 2026-09-15: 0124's `spine.ai_prose` added THREE "
+            "(348 → 440 on 2026-09-29: 0127's governed emergency handoff "
+            "added TWENTY-FOUR FKs from its seven new tenant-scoped tables. "
+            "Twenty-two reach tenant-scoped tables, ×4 each = +88 — seven "
+            "tenant_id→tenants, one per table (emergency_handoff_artifacts, "
+            "_heads, _revocations, emergency_handoffs, _attempts, _outbox, "
+            "_permits), and the fifteen composite (tenant_id, …) edges that "
+            "move the governed-edge pin 35 → 50 — each RI ENABLE ALWAYS like "
+            "all. Two — artifacts' and permits' settings_version→"
+            "spine.emergency_handoff_settings(version) — add +2 each = +4, "
+            "and not +4 each, for 0103's reason: the settings table is GLOBAL "
+            "with no tenant_id, so only the REFERENCING side's two RI triggers "
+            "are in this census. 88 + 4 = 92. Before: "
+            "336 → 348 on 2026-09-15: 0124's `spine.ai_prose` added THREE "
             "FKs ×4 — tenant_id→tenants, the composite (tenant_id, card_id)"
```
(Unchanged context lines are trimmed in this copy — the trailing context of both hunks and the two leading comment lines of the second; every `-` and `+` line is shown. The full diff: `git -C "$WT" show 15f810a4355de3bca0f00bd31ee60158e22a5b17`.)

**What changed in pre-existing lines, and only this:** the two pinned integers (`35` → `50`, `348` → `440`); the governed f-string line's `(33 → 35 ` became `(35 → 50 ` — the words `33 → 35` survive unchanged at the end of the new entry's last line (`Before: 33 → 35 `), continuing into the untouched `on 2026-09-15: …` line; the RI record's first literal lost only its opening parenthesis — `"(336 → 348 on 2026-09-15: …` became `"336 → 348 on 2026-09-15: …`, with `(` moved to the head of the new entry. Every older word of both movement records is byte-identical and in its old order; the new entry is prepended (newest first, the file's own order) and joined by `Before: `, the file's own joiner. No SQL, no derivation, no predicate, no regex, no skip, no negative test and no other assertion is touched.

**Read-back (§3.15), joined.** Both assertion messages were rendered whole by evaluating the edited message expressions with `ast` (joined lines, as a failure prints them) and re-read from the top: the governed message reads `… moved to 50 (35 → 50 on 2026-09-29: 0127's … Before: 33 → 35 on 2026-09-15: 0124's …`; the RI message reads `… moved to 440 (348 → 440 on 2026-09-29: 0127's … 88 + 4 = 92. Before: 336 → 348 on 2026-09-15: 0124's …`. The sentences that *announce* each population: the governed docstring ("the schema carries this many governed edges today") and the comment ("It asserted 12 while the schema carried 31") carry no current figure; the RI comment ("the old `>= 20` sat BELOW the 30 …") is history; the RI closing sentence ("A migration that adds a foreign key to a tenant-scoped table moves this") remains true of 0127. None needed to change. Other files restating the pins: `git -C "$WT" grep -n -E '\b348\b|governed.{0,40}\b35\b|RI trigger count' -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!.env'` outside this file prints only `fix_plan.md:72–99` and `session/HANDOFF_LOG.md:1303–1329`, both append-only records quoting an earlier landing's `HEAD~1`/`HEAD` grep — history, not a restatement of the live pin, and outside my scope.

Line widths: the file already carries lines over 79 characters (e.g. its pre-existing lines 303, 306, 310, 322–324); of my added lines one is 80 characters (line 393), the same as the file's pre-existing line 303.

## 6. Green

- `env -C "$WT" SPINE_TEST_WORKER=4657 python3 -B -m unittest -v packages.spine.tests.test_tenant_coherence packages.spine.tests.test_rls_probe > "$S/run2-green.txt" 2>&1; echo "exit=$?"` → `exit=0`; all 11 per-test lines `... ok` (six in test_tenant_coherence, five in test_rls_probe); `Ran 11 tests in 34.076s` / `OK`.
- `env -C "$WT" python3 -B -m unittest packages.spine.tests.test_suite_integrity > "$S/run3-integrity.txt" 2>&1; echo "exit=$?"` → `exit=0`; `Ran 6 tests in 33.776s` / `OK`.
- `env -C "$WT" python3 tools/archmap.py --check > "$S/run4-archmap.txt" 2>&1; echo "exit=$?"` → **`exit=1`**, verbatim:
  ```
  archmap: ARCHITECTURE_MAP.md differs from regeneration at line 15
    committed: **96 modules · 455 public symbols**
    generated: **97 modules · 474 public symbols**
  regenerate: python3 tools/archmap.py > ARCHITECTURE_MAP.md
  ```
  **This RED is pre-existing at the pinned tip and is not caused by this change.** Two grounds: (a) `tools/archmap.py` `_modules()` excludes every path under `packages/spine/tests/` from the module/public-symbol census (`if not _rel(p).startswith(TESTS + "/")`), and my only change is inside that directory and adds or removes no file; (b) driven: `git -C "$WT" archive -o "$S/tip-export.tar" fa196756d50c3d80d6f5aa6672aac9fabc67a08c -- tools packages db evals ARCHITECTURE_MAP.md ARCHITECTURE.md`, extracted to `4657/tip-export/`, then `env -C "$S/tip-export" python3 tools/archmap.py --check; echo "archmap-at-tip-exit=$?"` → the identical four lines and `archmap-at-tip-exit=1`. Regenerating `ARCHITECTURE_MAP.md` is outside this brief's scope ceiling (one test file only); I did not do it. The orchestrator must dispatch it (or confirm another lane owns it): `git -C "$WT" log -3 --format='%h %ad %s' --date=short -- ARCHITECTURE_MAP.md` shows its last touches were `73e5c477`, `0a292067`, `3c791d7f`, all 2026-09-29.

## 7. Resource closure

- `docker ps -a --filter name=spine-intake-test-pg-4657 --format '{{.ID}}'` → (nothing printed), after the red run, after the delta script, after the green run, and at close.
- `docker volume ls -q | wc -l` → `8` at start, `8` at close. (Other makers run in parallel on this Docker daemon, so equality of the machine-wide count is consistent with, not proof of, my own closure; the per-container proof is that every container I caused was removed by `db_util`'s `docker rm -f -v`, which removes the anonymous PGDATA volume with it.)
- Containers I caused: `spine-intake-test-pg-4657` only, five lifetimes (red run: one per module = 2; delta script: 1; green run: one per module = 2 — each `start_db()` first runs `docker rm -f -v` on the same name). No other container was touched; no `pkill`.
- `test_suite_integrity` was run without `SPINE_TEST_WORKER`; it starts no container (`grep -n 'start_db\|db_util\|SPINE_TEST_WORKER\|docker\|subprocess' packages/spine/tests/test_suite_integrity.py` shows only its AST check for `start_db` calls, lines 297–351), so no worker-0 container was created.

## 8. Commit (local only — no push, no pull request)

- Branch `claude/gh-tenant-census-4657` in WT; parent `fa196756d50c3d80d6f5aa6672aac9fabc67a08c`.
- Commit `15f810a4355de3bca0f00bd31ee60158e22a5b17`; tree `bfe5695a6f35effe2b906358eab6ea0aba52202b`.
- Subject: `test: move the tenant-coherence census anchors to the measured 0127 catalogue` (message file: scratch `4657/COMMIT_MSG.txt`).
- `git -C "$WT" show --numstat HEAD` → `32	4	packages/spine/tests/test_tenant_coherence.py` (the one file changed; 504 → 532 lines).
- sha256 of the file: before (`git show fa196756:…`) `5a88a54f1013bb34fa33213627992f7c261ebe9953a572902199b0a482ac5b22` (16 hex `5a88a54f1013bb34`); after (`git show HEAD:…`) `c645baabf36a9e06324624255c673953d71ed301a11b9cf621121530a93141d1` (16 hex `c645baabf36a9e06`).
- `git -C "$WT" interpret-trailers --parse < COMMIT_MSG.txt` → four trailers, one paragraph, no blank line inside:
  ```
  Landing-Basis: founder 2026-09-29 · PR111 path-13 census reconciliation under live continuation
  Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
  Co-Authored-By: Claude Fable 5.1 <[an address-shaped token the person-data guard refuses, redacted]>
  Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>
  ```
- `git -C "$WT" status --short` → clean. `git -C "$WT" rev-parse --abbrev-ref --symbolic-full-name @{u}` → `fatal: no upstream configured for branch 'claude/gh-tenant-census-4657'` (never pushed).
- W2 unmoved and unedited: `git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" rev-parse HEAD` → `fa196756d50c3d80d6f5aa6672aac9fabc67a08c` at close.

**Revert:** `git -C "~/Work/.libration-platform-worktrees/gh-tenant-census-4657" revert --no-edit 15f810a4355de3bca0f00bd31ee60158e22a5b17` (append-only). Since nothing was pushed, the orchestrator may instead simply not take the branch.

## 9. Deviations from the brief, each disclosed

1. **Port.** The brief's "port 11158 = 5501+4657" is wrong arithmetic: `5501 + 4657 = 10158` (`python3 -c 'print(5501+4657)'`), which is what `db_util.PORT` derives and what every run used. Container name as briefed.
2. **One trailer line added.** The brief says "trailers exactly as the brief gives them"; the harness's standing attribution instruction for this session says to end commit messages with `Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>`. I kept the brief's three trailer lines verbatim, contiguous and in its order, and appended that one attribution line as the last line of the same paragraph (it is also true: the maker is Opus 5.5). `git interpret-trailers --parse` reads all four in one block; `evals/check_landing.py` check 3 asks for a session trailer and the attribution trailer, both present. If the orchestrator wants the brief's three lines only, the commit can be re-cut locally (it was never pushed).
3. **`tools/archmap.py --check` is not green** — pre-existing at `fa196756` (§6), outside this unit's scope ceiling, not regenerated. Needs a separate dispatch.
4. **Effort.** The brief says the founder asked for high and the definition pins xhigh; I ran as defined. I cannot observe my own effort setting, so this is stated as the brief states it, not as a measurement.

## 10. What I did not do, and why

- Did not regenerate `ARCHITECTURE_MAP.md` (scope ceiling: one test file only).
- Did not run `packages.spine.tests.test_tenancy_guard`: this change adds or edits no SQL statement (only two integer literals and message-string literals).
- Did not run the full oracle, `scripts/land.sh`, the freeze, the stamp, or any other module: forbidden or not asked.
- Did not push, open a pull request, or touch any other worktree, container, or the checkouts of makers 4652/4653.
- Did not edit `fix_plan.md` / `session/HANDOFF_LOG.md`, whose lines 72–99 / 1303–1329 quote an earlier landing's pin captures (append-only history, not a live restatement).
- Did not read the root discovery capture at `…/incumbent-census-fa196756-20260929/`; I re-measured instead, and my figures agree with the brief's quotation of it (440 != 348; 50 != 35; Ran 11 / FAILED (failures=2)).

## 11. What I could not verify

- CI behaviour of the edited file (not run; forbidden to me). Locally, the two modules pass on Python 3.14.3 (`python3 --version`); CI installs 3.12 — not the same oracle.
- That the machine-wide Docker volume count's equality (8 → 8) proves my closure: other makers share the daemon, so it is consistent with, not proof of, closure. The per-container evidence is that every container I caused was removed by `docker rm -f -v` and the name filter printed nothing.
- That no other lane (4652/4653, working on 0127) changes 0127's FK set before this lands: the anchors are correct for 0127 **as it stands at fa196756**. If 0127 or a later migration changes, these pins move again — by design of the pin.

## 12. Scratch files (all under `…/scratchpad/4657/`)

`REPORT.md` (this), `run1-red.txt`, `delta_0127.py`, `delta.txt`, `run2-green.txt`, `run3-integrity.txt`, `run4-archmap.txt`, `tip-export.tar` + `tip-export/` (archive of fa196756's `tools packages db evals ARCHITECTURE_MAP.md ARCHITECTURE.md` for the archmap control), `COMMIT_MSG.txt`.
