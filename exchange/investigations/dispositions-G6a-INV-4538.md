*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# DISPOSITIONS — G6a (the SQL laws in `db/migrations/0001…0062`), ruling 99's fan-out, wave 2 (INV-4538)

> **FINAL — written whole with the Write tool at 2026-09-25 ~13:30Z (19:00 IST).** Earlier copies: version 0 (at σ 18) was a Bash here-document because the Write tool was disabled in the session at the time; versions 1–2 were header edits at σ 125 and at the end of the batches. The rewrite the brief asks for "every 100 σ" did not happen at σ 200: the session was cut twice by the harness's usage limit (HTTP 429, at about 10:10 IST and 15:2x IST) while the σ batch ran on in the background. Nothing was lost — each σ's record was on disk — and nothing was re-run because of the cuts.

*Investigator 4538 (report-only; Claude Opus 5.5). I made nothing that lands and committed nothing. Every σ was applied in my own detached worktree and reverted before the next (`git status --porcelain` was asserted empty before and after each σ by the driver, `clean_after: true` in all 327 records, and was empty with untracked files included at the end). I spawned no agents. No σ touched a sealed path (`db/migrations/*` and `db/apply_harness.py` are not in `tools/session.py:108-121`'s `SEALED`). At the end my container `spine-intake-test-pg-4538` was gone (`docker ps -a` → 0 matches). I did not remove the worktree, because the brief names only the container for removal.*

**Where the evidence is.** Everything below the scratchpad root `…/scratchpad/4538/` (`…` = `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7`), 163 MB: `sigma/` holds the 327 σ diffs plus `index.json` and `list.txt`. `runs/<σ>/` holds per σ: `record.json`, `<module>.json` (per-test status) with `.log`, `schema.sql`/`roles.sql`/`schema.diff`, `db_apply.log` where db-apply ran, and `estar/_estar.json` where the full E\* ran. `analysis.json`, `cats.json` and `rows.json` are the folded ledger; the tools are `enum_laws.py`, `make_sigma.py`, `make_supp.py`, `sigma_run.py`, `run_module.py`, `snapshot_shim.py`, `estar_full.py`, `plain_check.py`, `sweep.py`, `drive.py`, `db_apply_mine.py`, `analyze.py` and `rows.py`. **The scratchpad is volatile: a reboot cleared it once today.** If a door needs a verdict's evidence, copying `…/scratchpad/4538/` somewhere durable is the orchestrator's decision to make.

## 0. The tree and the group

- **Tree:** `origin/main` = **`d68cc7ad0fe37dcbac4ced9c6538e7af70cb1bc8`** (committed 2026-09-25 04:17:30 +0530). I read it with `git -C "~/Work/Libration AI Platform" fetch -q origin` (exit 0) then `git rev-parse origin/main` at 2026-09-25T02:31:56Z. The worktree was `~/Work/.libration-platform-worktrees/inv-4538`, detached at that sha and still at it at the end. `SPINE_TEST_WORKER=4538`.
- **Nothing in the group moved since the inventory's tree.** `git diff --stat cc207fd5..HEAD -- db/ <the eight G6 modules>` prints nothing.
- **The group:** 8 modules and **74 tests** (the loader's count, `unittest.defaultTestLoader.loadTestsFromName("packages.spine.tests.<m>").countTestCases()`): `test_access_matrix` 6, `test_appeal_permanence` 9, `test_graph_release` 24, `test_memberships` 13, `test_schema_immutability` 5, `test_tenant_coherence` 6, `test_send_classes` 1, `test_migrations` 10. My half is the 62 files `0001`–`0062`.
- **The laws of my half: 265.** Definition: an occurrence of one of the brief's five shapes in SQL *code* — outside comments, quoted strings and dollar-quoted bodies — found by a character-classifying scanner (`enum_laws.py`). By shape: `CHECK (` 113 · `CREATE POLICY` 47 · `FORCE ROW LEVEL SECURITY` 47 · `GRANT` 34 · `CREATE TRIGGER` 24. None occurs inside a dollar-quoted body in this half. Reconciled with the brief's line grep over the same 62 files: `CHECK (` 116 lines = 113 in code + 3 in comments; `GRANT` 45 = 34 + 11; `FORCE` 49 = 47 + 2; POLICY 47 = 47; TRIGGER 24 = 24. Files `0056`–`0062` carry none of the five shapes.
- **E\*** is the doctrine's named set: **172** tests in 25 modules (§8.7). The id list I used is another investigator's file, `…/scratchpad/4518/estar.json` (sha256 `96079ae8a5b88e894c54416e5e438829264298e4f4e4261ec710819fd9549665`, 172 ids). I checked it against the inventory's §3b before use. Its per-module counts are equal on 24 of 25 modules; the 25th, `test_living_loop`, has 4 against the inventory's 3, which is exactly §8.7's admitted test, and that test is present. Every E\* name §3b carries is in the file, and there are no duplicates. **E\*-core** (the brief's term) = `test_walk_join`, `test_full_loop_rehearsal`, `test_living_loop`. 5 of their 21 tests are E\*.
- **Walls kept.** I opened no walled path. Every search was scoped to `db/`, `packages/`, `evals/`, `tools/` or the scratchpad, or carried `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`. I edited no sealed file and used fictional data only.

## 1. The method, the baseline, the calibration

**σ, main set — one per law, in (file, offset) order, ids `G6a-001`…`G6a-265`, each diff checked to be exactly one hunk (265 of 265):**
- **POLICY:** `USING (<expr>)` → `USING (true)`. Every policy in this half is `USING (tenant_id = spine.current_tenant())` with no `WITH CHECK`, so this one edit opens both read and write.
- **FORCE:** the `ALTER TABLE … FORCE ROW LEVEL SECURITY;` line is deleted.
- **TRIGGER:** `WHEN (false) ` is inserted before `EXECUTE FUNCTION`. The trigger keeps its name and its `ENABLE ALWAYS` flag and never fires; this is the .sql sweep's own shape (`test_schema_immutability.py:20-21`).
- **CHECK:** the constraint's expression is replaced by `(true)`.
- **GRANT:** widened. `SELECT (cols) ON t` and `SELECT ON t` become `ALL ON t`; `USAGE ON SCHEMA` becomes `ALL ON SCHEMA`; `CREATE ON SCHEMA console` becomes `CREATE ON SCHEMA console, spine`; a role membership `GRANT r TO CURRENT_USER` becomes `… WITH ADMIN OPTION`.

4 CHECK σ (`046`, `072`, `096`, `111`) did not apply. Their `(true)` renamed an inline column check that a later migration drops by name, so migrations `0078`/`0031`/`0070`/`0122` failed with "constraint … does not exist". They were re-cut as `046r`/`072r`/`096r`/`111r`, which keep the column reference (`(col IS NOT DISTINCT FROM col)`), and re-run.

**σ, supplementary set S (58 runs).** These follow the doctrine's §3 step 2, "at least one σ per assertion class T makes". I cut one σ for each G6 test whose asserted law lives in `0001`–`0062` but that no main-set σ reached, and I also applied the REPLICA2 shape (`ENABLE ALWAYS TRIGGER x` → `ENABLE TRIGGER x`) to each of the 24 literal `ENABLE ALWAYS` statements in the half. Ids are `G6a-S01`…`S56`, `S02b` and `S54b`, all generated from HEAD bytes. The ids and their outcomes are named in §2. Two S σ are not migrations: `S54`/`S54b` edit `db/apply_harness.py`, because G6 owns `db/` (inventory §6a) and no other group's brief names that file.

**Per σ (`sigma_run.py`):**
1. Remove my container, then `git apply` the diff (asserted: 1 file, 1 hunk).
2. Run a REAL migrate of all 124 files, then compare `pg_dump --schema-only` and `pg_dumpall --roles-only` byte for byte with the clean tree's. **Inert** = both are identical; it is schema-level only, so a σ that changes seeded data can be inert and still bite.
3. **Phase A:** `test_migrations` + the 7 G6 DB modules.
4. **Phase C:** E\*-core, on every σ.
5. **Phase B**, only when no G6 test reddened:
   - the five static readers of migration text (`test_console_lexicon`, `test_notice_page`, `test_damper`, `test_capability_ledger`, `test_tenancy_guard`);
   - when the σ is not inert, every module the table→module map names for the law's table;
   - then **db-apply**, the oracle row `db/apply_harness.py`, run unchanged in my own container through `db_apply_mine.py`. The file hard-codes the shared name `spine-scratch-pg`, so the wrapper sets `CONTAINER = "spine-intake-test-pg-4538"` before `main()`.
6. `git checkout -- .`, then remove the container.

Phase B had a 300 s cap and **never reached it** (0 σ skipped a module). A test is **red** when it is FAIL or ERROR with its class fixture standing. A class whose `setUpClass` fails is **fixture-red** (rule 8) and is kept apart; there were 0 of these on any G6 class.

**The run line** for every module run is `SPINE_TEST_WORKER=4538 INV_SNAP=1 PYTHONDONTWRITEBYTECODE=1 python3 …/scratchpad/4538/run_module.py <module> …/scratchpad/4538/runs/<σ>/<module>.json`, from the worktree root, one process per module. The full E\* runs use the same line under `runs/<σ>/estar/`, summed in `runs/<σ>/estar/_estar.json` (`estar_full.py`).

**The table→module map (`table_map.json`)** is the cheap map the brief names. For each law's table it lists the test modules whose source contains the qualified name (`re.search(r"<schema>\.<table>\b")` over the 125 `test*.py`). It is a grep of test text, so it cannot see a table that a test reaches only through product code: it is a floor on relevance, used only to choose phase B's modules. **Not run, by rule:** `test_landing_control` and `test_crucible_boot`, which execute copies of `scripts/land.sh` and `crucible/boot.sh` (the never-line).

**THE SNAPSHOT SHIM — a disclosed deviation from the brief's run line, calibrated.**
- *Why:* a G6 DB module spends ~15 s building its container and applying 124 migrations, against under 2 s of tests.
- *What it does:* `run_module.py` imports `snapshot_shim.py` when `INV_SNAP=1`. Then `db_util.start_db()` re-creates the `postgres` database from a template `snap`, taken right after a REAL migrate — but **only if** `snap` is stamped with the sha256 of the migration files on disk now *and* with the cluster's role, membership and role-setting signature now. Otherwise it does the real `start_db()` and stamps again. `stop_db()` is a no-op, because the driver removes the container per σ. Every σ starts from an absent container, so its first migrate is always real.
- *Calibrated on the clean tree:* the 8 G6 modules + E\*-core are green plain (`drive.py`, the brief's own line; 02:36:39Z→02:39:30Z, 171 s) and green under the shim (38 s). All **90** modules the map or E\* can name are green under the shim (`sweep.py`, 282 s of module wall). db-apply is GREEN in my container (48 s).
- *Calibrated under sabotage:* for **10 σ** across all five kinds and across red and green outcomes (`005`, `007`, `035`, `069`, `078`, `182`, `192`, `197`, `244`, `258`), the 8 G6 modules were re-run **plain** and every test's status compared with the shim run. **80 of 80 module runs were identical** (`runs/<σ>/plain/_compare.json`).

**The closing sanity rail, after the last σ (13:21:19Z→13:24:53Z):** the 8 G6 modules + E\*-core re-run plain on the clean tree are all green: 10/10, 1/1, 6/6, 9/9, 24/24, 13/13, 5/5, 6/6, 1/1, 19/19, 1/1 (`runs/final2/`). db-apply is GREEN, and the worktree is clean with untracked files included.

**The per-σ cost, measured on the first ten σ (the brief):** `G6a-001`…`010` ran 02:55:53Z→03:15:06Z = 1,153 s, **115 s per σ**, projecting ≈ 8.5 h for the half, inside the brief's ~10 h. So the module set was not narrowed. Measured over the whole main set, 265 σ summed 24,770 s (**93.5 s/σ**):
- 47 s when a G6 test catches the σ (112 σ);
- 139 s when none does (phase B + db-apply; 131 σ);
- 67 s when the σ is inert (18 σ).

## 2. Dispositions

### 2.1 The σ ledger, counted

**Main set, 265 σ (five shapes), by who reddened** (`cats.json`; each σ is counted once, in the first class that applies, in this order):

| shape | σ | a G6 test red | only other groups' tests red | no unittest red, db-apply RED | nothing red, db-apply GREEN | schema-inert | did not apply |
|---|---:|---:|---:|---:|---:|---:|---:|
| FORCE | 47 | 47 | 0 | 0 | 0 | 0 | 0 |
| POLICY | 47 | 0 | 2 | 44 | 0 | 1 | 0 |
| TRIGGER | 24 | 21 | 3 | 0 | 0 | 0 | 0 |
| GRANT | 34 | 21 | 0 | 0 | 8 | 5 | 0 |
| CHECK | 113 | 23 | 32 | 9 | 33 | 12 | 4 |
| **total** | **265** | **112** | **37** | **53** | **41** | **18** | **4** |

The 4 re-cuts are all schema-inert, and each reddened one G6 test (`test_a_vocabulary_WIDENING_DECLARES_THE_WORDS_IT_ADDED`).

**Supplementary set, 58 runs:**
- **53** reddened a G6 test.
- **3 did not apply** — `S26`, `S28`, `S29` de-harden the RI loops of `0035`/`0046`/`0047`, and the event trigger `graph_ri_stays_always` then recursed on its own `ALTER TABLE` at migrate time, so the corpus refuses those σ at apply.
- **2 reddened nothing:**
  - `S36`: `graph_nodes`' release FK no longer pins the ontology. The node-type FK still refuses the same row. db-apply GREEN.
  - `S54`: the renamed harness probe name is cited unquoted, which the CITED test does not read; superseded by `S54b`.
- `S02` was re-run as `S02b`, with an identical outcome — see "Disclosed slips".

**E\* on σ.**
- E\*-core ran on every applied σ. **It reddened on 2 σ only:**
  - `G6a-244`: `0050:100`, the memberships relation `CHECK → (true)`. 5 E\* tests and 2 other E\*-core tests went red, through the criteria parser refusing the catalog shape, `packages/spine/criteria/people.py:316`.
  - `S51`: an ontology edge type loses its `expands` law.
- The **full named E\*** (172 tests, 25 modules) ran on **43 σ**: one decisive σ per reddened test plus `S56`, chosen where E\*-core was green. **172/172 green on 42 of them.** On `S51`, 44 E\* tests went red and `test_third_party_verifier`'s class fixture errored (163 of 172 ran).
- 4 decisive σ did not get the full E\*, and the reason is argued rather than measured:
  - `046r`/`072r`/`096r`/`111r`, `165`, `S25`, `S47` are schema-and-roles-identical after the full apply and change no data. The only E\* module that reads migration *text* is `test_notice_page`, which reads `0003` only (`test_notice_page.py:104-110`), and none of these touch `0003`.
  - `S54b` edits only `db/apply_harness.py`, which no E\* module or product code runs; the E\* modules mention it only in comments (`git grep`).
- `G6a-097` (`0006:124`, the delivery honesty ceiling) reddened the E\* test `test_notice_page::…test_the_page_RENDERS_the_triad_and_RECORDS_a_fetch_never_a_read` in phase B, with no G6 test red. This σ does not decide any G6 test; I record it for the shared ledger.

### 2.2 The verdict table, per module

Verdicts follow the doctrine's §3 with §8.2, ruling 110 and PR-17.
- **KEEP (§5)** = the test is carved. Each carve is confirmed or rejected by my reading, below, and the table's own reading is given beside it.
- **KEEP** = some σ reddens T by T's own assertion, and the full named E\* on that σ is 172/172 green (or cannot change on it, as argued in 2.1).
- **FOLD/DELETE** = every σ that reddens T also reddens a named E.
- **DELETE (nothing caught)** = no σ reddens T (ruling 110).
- **UNDECIDED** = T's law lives in `0063+` (4539's half), so no σ of mine can dispose it.

| module | tests | KEEP (§5) | KEEP | FOLD/DELETE (E named) | DELETE (nothing caught) | UNDECIDED (G6b's half) |
|---|---:|---:|---:|---:|---:|---:|
| `test_access_matrix` | 6 | 6 | 0 | 0 | 0 | 0 |
| `test_appeal_permanence` | 9 | 1 | 0 | 0 | 0 | 8 |
| `test_graph_release` | 24 | 13 | 8 | 1\* | 2\* | 0 |
| `test_memberships` | 13 | 6 | 7 | 0 | 0 | 0 |
| `test_schema_immutability` | 5 | 5 | 0 | 0 | 0 | 0 |
| `test_tenant_coherence` | 6 | 6 | 0 | 0 | 0 | 0 |
| `test_send_classes` | 1 | 0 | 0 | 0 | 0 | 1 |
| `test_migrations` | 10 | 2 | 8 | 0 | 0 | 0 |
| **total** | **74** | **39** | **23** | **1** | **2** | **9** |

\* These 3 rest on my rejection of the inventory's module-wide carve for `test_graph_release`. If the orchestrator keeps the carve for them, they are KEEP (§5) and G6a removes nothing (§4 R1, §5).

**Of the 74 tests, 55 are reddened by some σ of mine; 19 are not.** The 19 are:
- 9 whose law is in `0063+` — the appeal guard `0112`, the send classes `0085`, the runtime role `0116`, the per-person records `0069`/`0070`;
- 4 PR-17 controls;
- 4 alibied by overlapping laws of this half;
- 2 carved hardening tests reached by no one-hunk σ.

The per-test entries follow.

**The carve-out, confirmed and rejected.** The inventory's §4d named 57 G6 tests at first sight:
- 54 by rule M: the whole of `test_access_matrix`, `test_graph_release`, `test_memberships`, `test_schema_immutability` and `test_tenant_coherence`;
- 3 by rule N: `test_appeal_permanence::T4` (proof/tamper, "rewrit"), `test_migrations::test_rls_law_every_table` (tenancy, "_rls_"), and `test_migrations::test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING` (non-disclosure, "enumerat", which is a keyword accident).

**Confirmed: 39.**
- All 6 of access_matrix: the AC-16 floor's only generated matrix, a privilege boundary.
- All 5 of schema_immutability: immutable-at-rest refusals.
- All 6 of tenant_coherence: a cross-tenant attach is refused.
- 13 of graph_release: the class gate, privilege, immutability and replica-bypass guards.
- 6 of memberships: the anti-locating privacy boundary and belief immutability.
- T4.
- `test_rls_law_every_table`: the RLS law.
- The ENUMERATED test, on a different reason from the keyword: it is L6's spelling guard against an unreviewed replica-mode weakening, i.e. a security refusal of a migration.

**Rejected as not a security refusal or privacy boundary: 18.** All then take the table.
- graph_release 11: the data-validity and fixture tests.
- memberships 7: the bitemporal and data-integrity tests.

Most of them end KEEP by the table anyway.

**PR-17 controls:** `test_access_matrix::test_the_matrix_is_NOT_VACUOUS`, `test_tenant_coherence::test_the_governed_set_is_NOT_VACUOUS` and `test_schema_immutability::test_the_PROBE_ACTUALLY_EXERCISES_THE_LAW_AND_NOT_A_DEAD_SESSION` are each the can-it-fail control of a carved guard. No σ reddens them, and they are KEEP as the guard's own teeth.

### 2.3 Per-test entries

Each row gives: the test's lines in `packages/spine/tests/<module>.py`; C(T), the law the test asserts and where it lives; **red on**, meaning the σ that reddened the test and how many; the **decisive σ**; the full-E\* result on it, with its record at `runs/<σ>/estar/_estar.json`; and the verdict. Every σ ran every G6 module, so "σ run with its module" is all 327 records, 320 of them applied.

#### test_access_matrix — all 6 KEEP (§5): AC-16 floor, privilege boundary

| test (lines) | C(T) — the law | red on | decisive σ → full E\* | disposition |
|---|---|---|---|---|
| `test_NO_application_role_may_WRITE_anywhere` (366-391) | no reader role holds a write privilege: the GRANTs of `0015`–`0048` | 21 GRANT σ | `G6a-151` (`0015:139`, `console.queue` SELECT → ALL) → 172/172 green | **KEEP (§5)**; the table would say KEEP (only witness of 151 and 20 others) |
| `test_every_GRANTED_cell_is_PINNED_with_a_reason` (210-239) | the exact granted cell set | 22 (21 GRANT + `S33`) | `G6a-151` → green; `S33` → green | **KEEP (§5)**; table: KEEP |
| `test_the_ROUTING_READER_cannot_reach_the_BASE_TABLES_it_reads_through` (435-454) | the routing reader holds nothing on `spine.graph_*` (`0031:161-200`) | 1: `S33` (`0031:199`, reader granted `spine.graph_nodes`) | `S33` → green | **KEEP (§5)**; table: KEEP |
| `test_the_TOTALS_are_pinned_so_an_UNGRANTED_surface_still_MOVES_one` (241-357) | surface count 76, role count 5 | 1: `S44` (`0050:142`, a view over memberships) | `S44` → green | **KEEP (§5)**; table: KEEP |
| `test_the_RUNTIME_role_holds_exactly_its_RULE` (393-433) | `spine_app`'s rule — `0116`, G6b's half | none | — | **KEEP (§5)**; table: UNDECIDED (G6b) |
| `test_the_matrix_is_NOT_VACUOUS` (193-208) | the matrix is the full product | none | — | **KEEP (§5, PR-17: certifies the matrix)** |

#### test_appeal_permanence — the law is `0112` (G6b's half); nothing in `0001`–`0062` reaches it

The 0004 appeal CHECKs `G6a-067`/`068`/`069` left all 9 green. Their only witnesses were `test_policy_floors` (for `068`/`069`) and nothing at all (for `067`).

| test (lines) | disposition |
|---|---|
| `test_T4_the_appellants_words_cannot_be_rewritten` (110-116) | **KEEP (§5)** — inventory rule N, confirmed (an immutable-at-rest refusal) |
| `T1` (76-83), `T2` (85-91), `T3` (94-107), `T5` (119-128), `T6` (131-147), `T7` (151-163), `T8` (165-172), `T9` (174-183) | **UNDECIDED** — no σ in `0001`–`0062` reaches `spine.an_appeal_is_not_removed()` (`0112`), so the verdict needs 4539's ledger for `0112`. Carve question for the orchestrator (§4 R3): T1–T3 and T7–T9 are removal refusals of the human appeal, the same class as the carved `test_schema_immutability`; T6 is the guard's can-it-fail control (PR-17); T5 is its lawful-path control. |

#### test_graph_release — module carve: 13 confirmed, 11 rejected

| test (lines) | C(T) | red on | decisive σ → full E\* | disposition |
|---|---|---|---|---|
| `test_the_class_gate_is_a_PRIVILEGE_not_a_filter` (103-133) | reader denied, owner granted, on the base tables (`0031`) | `S33` | `S33` → green | **KEEP (§5)**; table: KEEP |
| `test_a_QUARANTINED_node_is_INVISIBLE_through_the_routing_view` (135-151) | `graph.nodes` withholds `hypothesis` (`0031:178`) | `S30` | `S30` → green | **KEEP (§5)**; table: KEEP |
| `test_an_edge_with_a_QUARANTINED_ENDPOINT_is_invisible_BOTH_WAYS` (153-208) | `graph.edges` both-endpoint predicate (`0033:60`) | `S31` (source check dropped) | `S31` → green | **KEEP (§5)**; table: KEEP |
| `test_the_view_is_DEFINER_and_BARRIER_after_apply` (492-532) | view reloptions (`0031:195`) | `S32` (barrier dropped) | `S32` → green | **KEEP (§5)**; table: KEEP |
| `test_NEITHER_role_can_carry_SUPERUSER_or_BYPASSRLS` (534-548) | `CREATE ROLE … NOBYPASSRLS` (`0031:160`) | `S34` | `S34` → green | **KEEP (§5)**; table: KEEP |
| `test_a_DERIVED_FACT_cannot_exist_without_a_RATIFIED_RULE` (353-396) | `0036:101` CHECK + the rule FK | `G6a-192` | 192 → green | **KEEP (§5)**; table: KEEP |
| `test_v1_ratifies_NO_derivation_rule_so_the_class_is_CLOSED` (398-410) | `derivation_rules` is empty (`0036:68`) | `S52` (a rule seeded) | `S52` → green | **KEEP (§5)**; table: KEEP |
| `test_a_ratified_release_is_IMMUTABLE_at_rest` (604-615) | node/edge insert-only triggers (`0031:146,151`) | `175`, `176` | both → green | **KEEP (§5)**; table: KEEP |
| `test_the_insert_only_triggers_are_ENABLE_ALWAYS` (617-654) | the three graph ALWAYS flags | `S17`, `S18`, `S19` | `S17` → green | **KEEP (§5)**; table: KEEP |
| `test_the_type_gate_holds_even_under_REPLICA_mode` (210-242) | node-type FK + its ALWAYS RI | `S35` | `S35` → green | **KEEP (§5)**; table: KEEP |
| `test_a_FOREIGN_KEY_ADDED_LATER_is_hardened_AUTOMATICALLY` (306-351) | the event trigger `graph_ri_stays_always` (`0035:107`) | `S27` | `S27` → green | **KEEP (§5)**; table: KEEP |
| `test_the_internal_RI_TRIGGERS_are_ALL_still_ALWAYS` (244-289) | graph RI all `A` | **none** — three layers harden them (`0034`'s DO loop, `0046`/`0047`'s `SELECT harden_graph_ri()`, the event trigger). `S25` is inert; `S26`/`S28`/`S29` do not apply. | — | **KEEP (§5)**; table: nothing caught by a one-hunk σ |
| `test_the_hardening_is_IDEMPOTENT_and_re_establishable` (291-304) | `harden_graph_ri()` callable twice, graph RI all `A` | **none** (same three layers) | — | **KEEP (§5)**; table: nothing caught |
| `test_a_CONJECTURE_must_carry_ALL_THREE_companions` (434-470) | `0036:104` + `0037:41` CHECKs | `193`, `196` | 193 → green | carve rejected → **KEEP** (only witness of 193 and 196) |
| `test_a_confidence_outside_ZERO_TO_ONE_is_REFUSED` (472-490) | `0037:43` | `197` | 197 → green | rejected → **KEEP** |
| `test_a_RATIFIED_RELEASE_cannot_carry_PROSE_in_an_ID_POSITION` (684-741) | `0045:73` node_id alphabet | `212` | 212 → green | rejected → **KEEP** |
| `test_a_node_of_an_UNRATIFIED_type_cannot_be_INSERTED` (552-564) | node-type FK (`0031:90`) | `S35` | `S35` → green | rejected → **KEEP** |
| `test_an_edge_of_an_UNRATIFIED_type_cannot_be_INSERTED` (566-576) | edge-type FK (`0031:123`) | `S37` | `S37` → green | rejected → **KEEP** |
| `test_an_edge_cannot_DANGLE_off_a_node_that_is_not_in_this_release` (578-586) | edge→dst FK (`0031:126`) | `S38` | `S38` → green | rejected → **KEEP** |
| `test_the_SEEDED_campus_release_is_not_EMPTY` (656-682) | `0032`'s seed inserts rows | `S56` (edge seed matches no tenant). `176` also reddened it, but only because a sibling's DELETE succeeded under 176 and emptied the edges — collateral, not T's own signal (§4 R6). | `S56` → green | rejected → **KEEP** |
| `test_the_seed_has_a_class_that_routes_NOWHERE` (743-761) | `asset-hvac-cedar` has no `route_to` (`0032:128`) | `S50` | `S50` → green | rejected → **KEEP** |
| `test_routings_edge_set_is_DERIVABLE_from_the_ratified_ontology` (765-821) | every ontology edge type carries an `expands` law (`0005:163-173`) | `S51` only | **`S51` → 44 E\* red + `test_third_party_verifier` fixture error** | rejected → **FOLD/DELETE, E named** — e.g. `test_full_loop_rehearsal::…ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE`, `test_living_loop::…ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` and 42 more (`runs/G6a-S51/estar/_estar.json`). T's named partition message has no equal in E, so FOLD if that message is wanted and DELETE if not. |
| `test_a_CONJECTURE_must_say_how_it_was_PRODUCED` (412-432) | a bare hypothesis is refused | **none** — alibied: `0036:104` and `0037:41` each refuse the bare row alone, and each companion is witnessed alone by `…ALL_THREE` | — | rejected → **DELETE (nothing caught)**, §4 R1 |
| `test_a_release_cannot_MIX_two_ontologies` (588-600) | the release FK pins the ontology (`0031:90`) | **none** — `S36` (pin removed) is alibied by the node-type FK, and nothing reddens | — | rejected → **DELETE (nothing caught)**, flagged §4 R1: after deletion `S36`'s law has no witness in any combination |

#### test_memberships — module carve: 6 confirmed, 7 rejected; every one of the 13 is reached by a σ with E\* green

| test (lines) | C(T) | red on | decisive σ → full E\* | disposition |
|---|---|---|---|---|
| `test_NO_RELATION_ANYWHERE_DEPENDS_ON_THIS_TABLE_AT_ANY_DEPTH` (182-225) | no view over memberships | `S44` | green | **KEEP (§5)** privacy; table: KEEP |
| `test_NO_ROLE_A_DEPLOYMENT_CREATES_READS_THIS_TABLE_AT_ALL` (247-289) | no reader column grant | `S45` | green | **KEEP (§5)**; table: KEEP |
| `test_EVERY_COLUMN_ON_THIS_TABLE_IS_RULED_ON_WHATEVER_ITS_TYPE` (291-321) | the column set | `S43` (a `meeting_at` column) | green | **KEEP (§5)**; table: KEEP |
| `test_THE_RELATION_IS_A_CLOSED_SET` (146-157) | `0050:100` | `244` (**E\*-core red**: 5 E\* + 2), `S55` (widened by `'meeting'`) | `S55` → green | **KEEP (§5)**; table: KEEP — only witness of `S55`. On 244 it is redundant with E. |
| `test_THE_ALPHABET_LAW_BINDS_ALL_THREE_NAME_COLUMNS` (342-350) | `0050:103,105,107` | `245`, `246`, `247` | 245 → green | **KEEP (§5)** (person-content kept out of refs); table: KEEP |
| `test_A_BELIEF_IS_SUPERSEDED_NEVER_REWRITTEN_OR_DELETED` (365-385) | `0051:128` trigger | `258` | green | **KEEP (§5)** (belief history immutable); table: KEEP |
| `test_A_MEMBERSHIP_CARRIES_ITS_SOURCE_AND_ITS_AS_OF` (90-100) | NOT NULLs (`0050`) | `S41` | green | rejected → **KEEP** |
| `test_A_VALIDITY_WINDOW_RUNS_FORWARD` (102-111) | `0050:111` | `248` | green | rejected → **KEEP** |
| `test_A_SOURCE_CANNOT_CLAIM_FRESHNESS_FROM_THE_FUTURE` (113-129) | `0050:115` | `249` | green | rejected → **KEEP** |
| `test_A_SOURCE_CANNOT_CLAIM_FRESHNESS_FROM_THE_FUTURE_FOR_REAL` (387-398) | `0051:128` trigger's `as_of > now()` | `258` | green | rejected → **KEEP** |
| `test_THE_WORLD_CLOCKS_ARE_REAL_WORLD_CLOCKS` (131-144) | `0050:118` (and `:120`) | `250` | green | rejected → **KEEP**. Note: `251` (`valid_to` clock) reddened nothing (§3). |
| `test_EACH_ASSERTION_CLOCK_IS_WITNESSED_ALONE` (324-340) | `0050:123,125` | `252`, `253` | 252 → green | rejected → **KEEP** |
| `test_A_RE_RUN_BATCH_DOES_NOT_DOUBLE_COUNT_A_PERSON` (352-363) | `0051:71` UNIQUE | `S42` | green | rejected → **KEEP** |

#### test_schema_immutability — all 5 KEEP (§5)

| test (lines) | red on | decisive σ → full E\* | disposition |
|---|---|---|---|
| `test_EVERY_INSERT_ONLY_TABLE_REFUSES_UPDATE_DELETE_AND_TRUNCATE` (270-323) | 20: every `WHEN (false)` on an insert-only table — `0002:145`, `0005` ×6, `0006` ×5, `0007` ×4, `0031` ×3, `0036:86` | `007` → green | **KEEP (§5)**; table: KEEP |
| `test_the_INSERT_ONLY_REFUSAL_SURVIVES_REPLICA_MODE` (339-376) | 40: those 20 + the 20 REPLICA2 downgrades on the same tables | `007` → green | **KEEP (§5)**; table: KEEP |
| `test_EVERY_TRIGGER_IN_THE_CORPUS_IS_ENABLE_ALWAYS` (378-444) | 24: every REPLICA2 downgrade `S01`–`S24` | `S17`, `S21` → green | **KEEP (§5)**; table: KEEP (sole G6-suite witness of `S21`–`S24`, with the ENUMERATED anchor) |
| `test_the_PER_PERSON_RECORDS_ARE_NEVER_DELETED_OR_TRUNCATED` (446-508) | none (law in `0069`/`0070`, G6b's half) | — | **KEEP (§5)** |
| `test_the_PROBE_ACTUALLY_EXERCISES_THE_LAW_AND_NOT_A_DEAD_SESSION` (325-337) | none | — | **KEEP (§5, PR-17: certifies the class probes)** |

#### test_tenant_coherence — all 6 KEEP (§5)

| test (lines) | red on | decisive σ → full E\* | disposition |
|---|---|---|---|
| `test_EVERY_FK_INTO_A_TENANT_SCOPED_TABLE_CARRIES_TENANCY` (154-247) | `S39` (`0041:48` composite FK → single column) | green | **KEEP (§5)**; table: KEEP |
| `test_the_CARD_EDGE_COROLLARY_holds_through_the_MAPPING` (108-152) | `S39` | green | **KEEP (§5)**; table: KEEP |
| `test_the_law_REFUSES_a_cross_tenant_attach_LIVE` (442-500) | `S39` | green | **KEEP (§5)**; table: KEEP |
| `test_EVERY_TENANT_SCOPED_TABLES_RI_SURVIVES_REPLICA_MODE` (314-440) | `S27`, `S35`, `S37`, `S38`, `S39`, `S40` | `S27` → green | **KEEP (§5)**; table: KEEP |
| `test_the_TENANCY_LAW_is_NOT_VACUOUS` (249-312) | `S38`, `S40` (pinned governed-edge count 35 moves) | `S40` → green | **KEEP (§5)**. It is more than a control: it is a G6 witness of `S40` (audiences' card FK dropped), with the RI count test. |
| `test_the_governed_set_is_NOT_VACUOUS` (96-106) | none | — | **KEEP (§5, PR-17: certifies the coherence law)** |

#### test_send_classes

| test (lines) | disposition |
|---|---|
| `test_exactly_the_ruled_six_with_honest_seeding` (21-31) | **UNDECIDED** — `spine.send_classes` is `0085` (G6b's half); no σ of mine reaches it, and it is not carved. |

#### test_migrations — 2 KEEP (§5), 8 KEEP

| test (lines) | C(T) | red on | decisive σ → full E\* | disposition |
|---|---|---|---|---|
| `test_rls_law_every_table` (1821-1840) | L1/L2 text lint | 47: every FORCE σ | `001` → green | **KEEP (§5)**. Table: KEEP — the **only unittest witness of all 47 FORCE drops**. db-apply §3 also asserts `relforcerowsecurity`, but it never ran on these σ because a G6 test was already red. |
| `test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING` (1581-1686) | the L6 spelling + the two anchors (62 / 56) | 25: `S01`–`S24` + `S25` | `S17`, `S21` → green; `S25` inert (argued) | **KEEP (§5, as L6's spelling guard; the "enumerat" keyword reason rejected)**; table: KEEP |
| `test_no_silent_weakening_after_migration_zero` (1546-1579) | L6 | `S46` (`ALTER POLICY … USING (true)` in `0031`), `S45` (an added GRANT in `0050`) | both → green | **KEEP** (only witness of `S46`; db-apply not run there). Carve recommended, §4 R2. |
| `test_fictional_only_seeds` (1879-1891) | L4/L5 | `S49` (`0032:81`, `@example.com`) | green | **KEEP**. Carve recommended (person-data law), §4 R2. |
| `test_counting_tripwire_no_invisible_shapes` (1520-1544) | F-3 | `S47` (`CREATE TABLE IF NOT EXISTS`) | inert (argued) | **KEEP** (sole witness) |
| `test_every_CITED_probe_name_is_a_LIVE_probe_name` (1474-1518) | a quoted `named=` cited in `ALLOWED_WEAKENINGS` is live | `S54b` | harness-only (argued) | **KEEP** (sole unittest witness; db-apply not run) |
| `test_migrations_exist_and_gapless` (1459-1463) | L3 numbering | `S53` (`0062`→`0125` rename) | green | **KEEP** |
| `test_each_migration_records_itself` (1465-1472) | L3 self-record | `S48`, `S53` | both → green | **KEEP** |
| `test_tuple_checks_match_the_model` (1842-1877) | `0003`'s CHECK lists = the statespec enums | 8: `025`, `026`, `027`, `028`, `029`, `031`, `036`, `040` | `025` → green | **KEEP** |
| `test_a_vocabulary_WIDENING_DECLARES_THE_WORDS_IT_ADDED` (1688-1819) | `KNOWN_WIDENINGS` | 5: `046r`, `072r`, `096r`, `111r`, `165` (all inert) | argued | **KEEP** |

## 3. Unwitnessed laws — main-set σ that no unittest reddened

"No unittest red" means none of the modules run went red. Those modules were: the 8 G6 modules; E\*-core; the 5 static text readers; and every module the table→module map names for the law's table, with none skipped. On these σ the E\* modules that ran numbered 3–21 per σ (mean 6.6 for db-apply-red, 4.8 for db-apply-green); the full E\* was not run on them.

**3a. Unwitnessed by everything measured, db-apply GREEN too — 41 laws.** Each entry is `σ · file:line · law`.
- **Six vocabularies already disclosed as unrefereed** (`test_schema_immutability.py:86-106`), and still unrefereed:
  - `003` · `0002:115` · `events.actor_type`
  - `012` · `0002:197` · `outbox.state`
  - `048` · `0004:76` · `reports.shield_level`
  - `051` · `0004:100` · `report_media.scan_state`
  - `062` · `0004:180` · `pipeline_claims.epistemic`
  - `067` · `0004:218` · `appeals.state`
- **Other CHECKs:**
  - `013` · `0002:205` · the claimed outbox row carries its claimant/lease/epoch
  - `073`/`074`/`075`/`076`/`077` · `0005:35/81/125/195/242` · the release-table vocabularies (taxonomy family, vocab kind, ontology kind, verification default_class, params kind)
  - `086` · `0006:53` · `approval_tokens.kind`
  - `090` · `0006:75` · `workorder_projections.state`
  - `114`/`115` · `0007:52/53` · `impact_deltas.kind`/`direction`
  - `119` · `0007:79` · `endpoint_suppressions.reason`
  - `132` · `0007:184` · `retention_clocks.state`
  - `202` · `0040:64` · `work_orders.state`
  - `210` · `0044:92` · a manual entry carries `their_ref`
  - `235`/`236` · `0049:116/118` · the `assignee_ref`/`assigned_by` alphabet
  - `241` · `0049:137` · the `updated_at` clock
  - `251` · `0050:120` · the memberships `valid_to` clock
  - `256`/`257` · `0051:82/86` · the `superseded_at` clock and order
  - `262` · `0054:55` · the declared `revoked_at` clock
- **The graph class vocabulary on nodes, and every edge-side companion — flagged:**
  - `168` · `0031:87` · the `graph_nodes.epistemic_class` vocabulary. Relaxed, it admits a fourth class word, and `graph.nodes` filters only `<> 'hypothesis'` (`0031:178`), so a node of an unknown class would be served to routing. That is a class-gate hole no test sees.
  - `171` · `0031:117` · `graph_edges.epistemic_class`
  - `194`/`195` · `0036:116/119` · the edge derived-fact and companion rules
  - `198`/`199` · `0037:47/49` · edge expiry and confidence range. The witnesses insert nodes only.
- **GRANT widenings (8):**
  - `148` · `0015:86`, `152` · `0017:54`, `179` · `0031:165`, `180` · `0031:166` · schema `USAGE` → `ALL`, which gives the reader/owner roles `CREATE` on `spine`/`console`/`graph`. `has_table_privilege` cannot see schema privileges (`test_access_matrix.py:34-43` states its table scope).
  - `153` · `0017:55` · the console owner gains `CREATE` on `spine`.
  - `147` · `0015:83`, `177` · `0031:161`, `178` · `0031:162` · role membership `WITH ADMIN OPTION` to the migrating superuser. This has no effect a superuser did not already have; it is recorded, not ranked.

**3b. Witnessed by the oracle row db-apply alone (no unittest) — 53 laws.**
- **44 of the 47 `tenant_isolation` policies** opened to `USING (true)`. No G6 module can see them, because all connect as the superuser `postgres`, which bypasses RLS — `test_memberships.py:159-178` says so. Only db-apply §3b's policy-expression assertion refuses them. The 44 are the policies on:
  - `0001:50` tenants;
  - `0002:133/168/183/213/225/238/255/269` events, event_staging, staging_quarantine, outbox, chain_state, card_merkle, checkpoints, anchor_supersessions;
  - `0003:83/105/130/145` cards, audiences, notices, escalation_tasks;
  - `0004:86/109/125/141/169/187/207/232` reports, report_media, report_meta, intake_overflow, ai_runs, pipeline_claims, routing_records, appeals;
  - `0006:34/68/87/104/130/149/167` approvals, approval_tokens, workorder_projections, workorder_create_leases, delivery_projections, impact_snapshots, declared_dependencies;
  - `0007:70/86/99/116/132/147/172/190/210/225` impact_deltas, endpoint_suppressions, restore_reach_tasks, assertion_ratifications, coherence_tasks, witness_acks, dek_registry, retention_clocks, retention_pauses, legal_holds;
  - `0011:93` content_keys;
  - `0031:68/99/133` graph_releases, graph_nodes, graph_edges;
  - `0036:83` derivation_rules;
  - `0040:95` work_orders.
- **Of the other 3 policies:**
  - `113` (`0007:44`, assignment_states) is caught by `test_assignment::…A_SWEEP_THAT_CANNOT_SEE_ITS_TENANT…`.
  - `255` (`0050:130`, memberships) is caught by `test_tenancy_guard::…THE_HOLE_IS_REAL_FOR_A_ROLE_THAT_IS_NOT_A_SUPERUSER`.
  - `228` (`0048:119`) is inert.
- **9 CHECKs:**
  - `030` · `0003:66` · prior_terminal discipline (I7)
  - `032` · `0003:73` · resolved requires verified (I3)
  - `033` · `0003:77` · closed_unverified honest (I4)
  - `037` · `0003:98` · discharge is sealed
  - `087` · `0006:62` · addition_policy iff policy
  - `104` · `0006:173` · an active notice carries its expiry
  - `105` · `0006:179` · declared `target_kind`
  - `116` · `0007:63` · a removal or expansion needs ratification
  - `135` · `0007:197` · the retention pause cause
- **The FORCE drops:** db-apply §3 also asserts FORCE (`db/apply_harness.py:257-260`). It was not run on the 47 FORCE σ because `test_rls_law_every_table` was already red, so FORCE has two witnesses by construction but only the lint's was measured.

**3c. Witnessed only by other groups' modules — 37 laws.** These are relevant to their owners: on these σ those tests are the only red among the modules run.
- **work_orders** `0042:45/53`, `0045:67/83/91/98/123`, `0046:117/121`, `0047:124` → `test_workorder` (10 laws).
- **assignment_states** `0049:98/102/109/112/125/128/131/134/143/146` → `test_assignment` (10 laws); `0007:44` policy → `test_assignment`.
- **declared_dependencies** `0054:49/51/53/59/88` and `0055:96` → `test_criteria_declared` (6 laws).
- `0004:59` → `test_console_approve` + `test_notify_compose`.
- `0004:72` → `test_damper`'s tier totality.
- `0004:134` and `0013:56` → `test_damper::test_claim_order_matches_the_law`.
- `0004:149` → `test_understand`'s step totality.
- `0004:220/225` → `test_policy_floors` (floor 3).
- `0006:112` → `test_console_lexicon`.
- `0006:124` → `test_console_notices`, `test_notice_page` (an **E\*** test) and `test_send_worker`.
- `0050:130` policy → `test_tenancy_guard`.

**3d. Schema-inert — superseded later in the corpus, so the law is not live at HEAD — 18 σ.**
- `004` · `0002:125` and `024` · `0003:29`: `card_scope`, re-stated by `0120`.
- `149`/`150` · `0015:92/97`: reader column grants, revoked by `0017:70-71`.
- `158` · `0018:131`.
- `203` · `0040:74`: replaced by `0042`.
- `208` · `0043:54` and `209` · `0044:73`: re-stated by `0045`.
- `220`–`226`, `228`, `229`, `230` · `0048`: the table and view, dropped by `0049`.
- The 4 re-cuts are inert as well: their vocabularies are re-stated by `0078`/`0031`/`0070`/`0122`.

**3e. Laws of the half that no one-hunk σ can reach — overlapping guards (defence in depth), not a gap in the product:**
- The graph RI `ALWAYS` hardening has three layers (`0034`; `0046`/`0047`'s explicit `SELECT spine.harden_graph_ri()`; the event trigger `0035:107`). `S25` is inert, and `S26`/`S28`/`S29` do not apply because the event trigger recursed.
- A bare hypothesis is refused by both `0036:104` and `0037:41`.
- The release FK's ontology pin (`0031:90`, `S36`) is shadowed by the node-type FK.

## 4. UNDECIDED, and the readings only the orchestrator can make

**UNDECIDED by the table — 9 tests.** These are `test_appeal_permanence` T1–T3 and T5–T9, and `test_send_classes::test_exactly_the_ruled_six_with_honest_seeding`. Their laws are `0112` and `0085`, which are 4539's half. Merging with 4539's σ ledger decides them. T4 is KEEP (§5) regardless.

**Readings, each with my recommendation:**
- **R1. My rejection of 11 of `test_graph_release`'s module-wide carve.** These are the data-validity and fixture tests; §2.3 lists them. Rejecting changes three verdicts:
  - `…CONJECTURE_must_say_how…` → DELETE (nothing caught). Its three companions are each witnessed alone by `…ALL_THREE`.
  - `…release_cannot_MIX_two_ontologies` → DELETE (nothing caught). **Deleting it leaves `S36`'s law (the ontology pin) with no witness even in combination**; I recommend keeping it.
  - `…routings_edge_set_is_DERIVABLE…` → FOLD/DELETE, E named.

  If §8.4's reading ("validation at a trust boundary" is a security refusal) is taken to cover a ratified graph release, all 11 are carved and G6a removes nothing. **First recommendation:** keep the carve for the type-system refusals (node/edge type, dangle, MIX) under §8.4, and reject it only for the three non-refusals (the seed guards and the derivability partition). The outcome would then be: `say_how` DELETE (nothing caught); `DERIVABLE` FOLD; everything else KEEP.
- **R2. Carve additions that §5's rule seems to call for.**
  - `test_migrations::test_no_silent_weakening_after_migration_zero` refuses an unreviewed weakening of RLS or immutability: a security refusal.
  - `test_migrations::test_fictional_only_seeds` is the person-data law at the migration boundary, a sibling of the person-data scanner.

  Both are KEEP by the table already, so an addition only protects them from a future re-disposition.
- **R3. `test_appeal_permanence`.** T1–T3 and T7–T9 are removal refusals of the human appeal — the same class as the carved `test_schema_immutability` (E5.3 floor 3). T6 is the guard's can-it-fail control (PR-17). T5 is its lawful-path control. I recommend a carve for all 9, by a dated append. Until then they are UNDECIDED pending 4539.
- **R4. PR-17 is applied to three tests:** `test_access_matrix::…NOT_VACUOUS`, `test_tenant_coherence::…governed_set_is_NOT_VACUOUS` and `test_schema_immutability::…PROBE_ACTUALLY_EXERCISES…`. `test_tenant_coherence::…TENANCY_LAW_is_NOT_VACUOUS` is *not* only a control: it pins the exact edge count and is a real witness of `S40`.
- **R5. db-apply is an oracle row, not a test, and not in E\*.** 53 laws, including 44 of 47 RLS policies, are witnessed by it alone. That does not change any G6 test's verdict. It is a finding: **no unittest anywhere catches a tenant policy opened to `USING (true)` on those 44 tables.** A per-table live probe as a non-superuser role would be the unittest witness. That is a maker's unit, not mine.
- **R6. Collateral red.** In a class sharing one autocommit connection, a σ that lets one test's destructive probe succeed can redden a sibling: `G6a-176` let `…IMMUTABLE_at_rest`'s `DELETE FROM spine.graph_edges` through, which emptied the seed that `…SEEDED_campus_release_is_not_EMPTY` counts. I treated that like fixture-red (rule 8) — not signal for the sibling — and cut `S56` to measure the sibling on its own law.
- **R7. The snapshot shim** replaces the brief's plain run line. It was calibrated identical on 80 of 80 module runs (§1). If the orchestrator wants the plain line for verdicts, the decisive σ can be re-run with `plain_check.py`, at 8 modules × ~16 s each.

## 5. What a batch would remove

**Under R1 as I read it — 3 tests, all in `test_graph_release`:**
- **DELETE, "nothing caught"** — `test_a_CONJECTURE_must_say_how_it_was_PRODUCED` (412-432).
- **DELETE, "nothing caught"** — `test_a_release_cannot_MIX_two_ontologies` (588-600). **Recommended NOT to delete** (§4 R1).
- **FOLD or DELETE, E named** — `test_routings_edge_set_is_DERIVABLE_from_the_ratified_ontology` (765-821). E = the 44 named E\* tests red on `S51` (`runs/G6a-S51/estar/_estar.json`), for example `test_full_loop_rehearsal::FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` and `test_living_loop::LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS`.

**Under the first recommendation of R1:** 1 DELETE (`say_how`) and 1 FOLD (`DERIVABLE`).

**Under the inventory's carve kept whole:** nothing.

No module disappears, so no sealed edit is needed. Runtime removed: under a second of in-test time, and no container build (`test_graph_release` keeps 21 or more tests).

## Could not measure

- **The full E\* on every reddening σ.** It ran on one decisive σ per test (43 σ). A test's other σ carry E\*-core only. For KEEP one clean σ suffices; FOLD/DELETE was decided only where the decisive σ's full E\* went red (`S51`, the test's only σ).
- **The full E\* on the 131 σ no G6 test caught.** Only E\*-core and the map's E\* modules ran on them (3–21 of the 25 modules). The shared ledger for other groups' tests is therefore partial on E\*.
- **db-apply on σ a G6 test caught.** It was not run on those σ. The 47 FORCE σ and `S54b` would presumably also redden it, but that is not measured.
- **The 9 tests whose laws lie in `0063+`.** They need 4539's ledger.
- **The table→module map** is a grep of test text for qualified table names. A module reaching a table only through product code is invisible to it, though the phase-B module count shows that the map was generous.
- **"Inert"** is judged on schema and roles, not data. The data σ (`S48`–`S52`, `S56`) show inert on the dump yet bite.
- **One run per σ per module.** Flakiness under σ is not measured.
- **Local conditions.** Python 3.14.3 (CI uses 3.12). Other workers' containers ran beside mine (4518, 4523, 4539, 4541 were seen).

## Disclosed slips (the errors-ledger habit)

1. **I edited the worktree while a σ ran.** To cut `S55` I edited `0050` in the worktree for about 1 s at 10:43:5xZ, while the batch had `S02` applied. `S02`'s schema dump shows only its own change. I re-ran it as `S02b`, which was identical, and the ledger uses `S02b`. `S55`'s diff was then regenerated from HEAD bytes without touching the tree. This is §3.10's "no tree edits while a landing is in flight", paid again in a scratch worktree.
2. **Two early analysis scripts** compared E\* ids without their `packages.spine.tests.` prefix. I fixed this before any verdict was written.
3. **zsh does not word-split** an unquoted `$ORDER`. The first full-E\* launch failed at once with no σ applied, and I relaunched it through `xargs`.
4. **The first closing-baseline run** gave `drive.py` a relative output path under a `cwd` of the worktree. The tests ran green (every log reads `OK`), but the JSON could not be written. Nothing was written into the worktree. I re-ran it with an absolute path (`runs/final2`) and it was green.
5. **The σ-200 rewrite of this report was missed.** See the header.

## Cost

- **Container time** (my worker only, serial), measured from the records:
  - baseline and calibration, about 1 h (02:36Z→03:47Z);
  - the main set's 255 σ after the first ten, 03:47:49Z→10:10:26Z;
  - the re-cuts, 220 s;
  - the supplementary set, 3,529 s summed plus 47 s;
  - the full E\* on 43 σ, 11:43:45Z→13:17Z (about 125–180 s per σ);
  - the closing rail, 214 s plus 60 s.

  In all about **10.8 h of wall clock**, 02:36Z→13:26Z, including about 27 min idle between the batches.
- **Module runs:** 6,831 per-test JSON records, from `find`-style globs over `runs/` — 5,676 main, S, baseline and sweep records under `runs/*/`, plus 1,075 full-E\* records and 80 plain-calibration records.
- **Tokens:** about **0.53 M** by the context counter, from 15.0 M at the start to 14.46 M now. The counter continued across the two harness cuts.
- **No agents spawned.**
- **Deliberately not done:** the full E\* on every σ (≈ 11 h more), and db-apply on σ a unittest already caught.
