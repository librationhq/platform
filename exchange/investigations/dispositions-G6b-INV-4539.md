*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# DISPOSITIONS — G6b (the SQL laws of `db/migrations/0063…0124`), ruling 99's fan-out, wave 2 (INV-4539)

> **FINAL COPY, written 2026-09-25 21:10 IST (15:40Z) with the Write tool; it replaces interim copies 1 (~11:58 IST, σ 1–107, written by a shell here-document while the Write tool was disabled) and 2 (~17:15 IST, σ 1–254).** The run was cut twice by the harness's usage limit (HTTP 429: ~10:10 IST and ~15:2x IST). After the first cut the σ driver was still running. After the second it was dead with σ 228 applied to `0106`; I reverted that file (`git checkout -- db/migrations/0106_the_signed_words_cannot_move.sql`), found `git status --porcelain` empty, removed my container and restarted the driver at σ 228 (10:37:29Z). σ 228 was measured again from the start, so no result spans the break.

*Investigator 4539 (report-only; Claude Opus 5.5). Worktree `~/Work/.libration-platform-worktrees/inv-4539`, detached at `d68cc7ad0fe37dcbac4ced9c6538e7af70cb1bc8`. `SPINE_TEST_WORKER=4539`, container `spine-intake-test-pg-4539` (removed after every module run; 0 containers named `*4539` at the end, `docker ps -a | grep -c 4539` → 0). I spawned no agents, committed nothing and edited no sealed path. Each σ was one edit to one file in my worktree, measured, then reverted with `git checkout -- <file>`. The driver asserted `git status --porcelain` empty before and after every σ, and it is empty at the end. I opened no walled path. Every search ran over `packages/`, `db/` or the scratchpad.*

**Headline (each number is defined in its section).** I built and ran **327 σ** over my half (323 one-hunk σ from the catalogue plus 4 added afterwards), plus 1 file-level σ. **272 σ are live** and **55 are dead**. "Dead" means a later migration supersedes the law: I measured this, and all 55 built a database byte-equal to the clean one. **99 σ reddened at least one G6 test, and on none of them did any named E\* test go red.** E\*-core ran green on 47 of the 99. It was skipped on the other 52 for two stated reasons, one covering 44 σ and one covering 8 (§0.6). **29 of G6's 74 tests are reddened by some G6b σ, and the file-level σ adds `test_migrations_exist_and_gapless`, making 30.** By §3's table every one of these 30 is **KEEP**, as the only witness of that σ. **5 more are KEEP as PR-17 can-it-fail controls.** The **remaining 39 tests** guard laws that live only in G6a's half (0001–0062), so no σ of mine can reach them. Their disposition is G6a's (investigator 4538). Of the 39, my carve-out reading keeps 15 by §5; the other 24 wait on G6a's ledger. **G6b's half gives a deletion batch nothing to remove (§5).** **93 live laws reddened nothing**, even after a wider ring of modules (§3). The unwitnessed laws that carry the most weight are:
- all 11 RLS policy expressions in my half;
- `spine_app NOBYPASSRLS`;
- the whole SQL visible-line class (0107/0109);
- the supersession and born-present guards on `member_contacts` and `channel_suppressions`;
- `stale_blocks_terminals`;
- 12 of the 18 widened `0116` grants.

## 0. The tree and the group

**0.1 The tree.** I ran `git -C "~/Work/Libration AI Platform" fetch -q origin` and then `git rev-parse origin/main`, which gave `d68cc7ad…` at ~02:30Z. I built the worktree with `worktree add --detach … origin/main`, and `HEAD` there is still `d68cc7ad`. At that tree `ls db/migrations | tail` showed **0124 as the newest file; 0125 had not landed.**
- *After my pin:* at 15:39Z `origin/main` is `96a6c051…`, and `0125_the_return_reads_a_notices_seals_by_its_id.sql` has landed (commit `897792fb`).
- Its only DDL is `CREATE INDEX events_by_notice`. That is a plain, non-unique index, so it enforces no law and no σ of this method would apply to it.
- `git diff --stat d68cc7ad origin/main -- db/ <the eight G6 modules>` lists only that one file (+35 lines). Nothing G6 measures has moved since my pin.

**0.2 The group.** G6's eight modules have **74 tests**, counted with `unittest.defaultTestLoader.loadTestsFromName` per module: access_matrix 6, appeal_permanence 9, graph_release 24, memberships 13, schema_immutability 5, tenant_coherence 6, send_classes 1, migrations 10. G6 is split by migration number. **I own σ over `0063…0124` only.** Every test's verdict below is the G6b half; §4 U1 gives the rule that unites it with G6a's half.

**0.3 My half.** 62 files and 7,731 lines (`wc -l 006[3-9]*.sql 00[7-9]*.sql 01*.sql`). I counted the inventory's five patterns over these files, comment lines included, with `cat … | grep -c -E …`: `CREATE POLICY` 10, `CREATE TRIGGER` 34, `CHECK (` 76, `GRANT` 21, `FORCE ROW LEVEL SECURITY` 9. The catalogue below is wider than those five patterns. It adds refusal branches in trigger functions, unique indexes and constraints, foreign keys, ENABLE ALWAYS, ENABLE RLS, seeded ratified values, view withholding arms and three text laws of the lint.

**0.4 The σ catalogue.** It is built by `scratchpad/4539/catalog.py` (the scratchpad is volatile). The script locates each law in a comment-blanked copy of the file, which keeps every byte offset, and records one offset edit per σ. Every σ is **one hunk**: before any run I checked `git diff --no-index` of the edited copy against the original, and all 323 catalogue σ plus the three one-hunk extras showed exactly one `@@`. The driver checked the one-hunk rule again on the real file for every σ. There are 327 σ in all. Class rules, with counts:

| class | the edit | total (live) |
|---|---|---:|
| CHECK | the whole `CHECK (…)` → `CHECK (true)`. Twelve were re-run in a name- or census-preserving form after the first form failed to build (0.5) | 74 (63) |
| TRIGGER | `EXECUTE FUNCTION` → `WHEN (false) EXECUTE FUNCTION`, or an existing `WHEN (…)` → `WHEN (false)` | 34 (33) |
| ALWAYS | `ENABLE ALWAYS TRIGGER` → `ENABLE TRIGGER` | 34 (33) |
| RAISE | one `RAISE EXCEPTION` → `RAISE NOTICE` in a trigger function. Three variants: where a NOTICE would still fall through wrongly, the branch returns instead (0112 #1, #2), or the guarding `IF` is made always-true (0089 edge list). 38 of these sit in function bodies that a later migration replaces | 67 (29) |
| SEED | a ratified or seeded value moved (e.g. `{"cap": 150}` → `1500`) | 19 (19) |
| GRANT | a grant widened (+CREATE, +DELETE, +INSERT, →ALL, or +`spine_console_reader`) | 18 (18) |
| VIEW | one withholding, floor or belt arm of a view removed | 14 (14) |
| FK | a tenant FK dropped, or a composite FK made single-column | 12 (12) |
| POLICY | `USING (…)` or `WITH CHECK (…)` → `(true)` | 12 (11) |
| UNIQUE / UNIQUE-C | `CREATE UNIQUE INDEX` → `CREATE INDEX`, or `UNIQUE (…)` → `CHECK (true)` | 9 (9) / 7 (6) |
| RLS / FORCE | `ENABLE ROW LEVEL SECURITY` → `DISABLE`, or the `FORCE` statement removed | 9 (8) / 9 (8) |
| TEXT | a text law of the lint (L3 self-record, F-3 shape, L6 spelling, a cited `named=` probe in `db/apply_harness.py:1749`, L4 fictional domain) | 5 (5) |
| FN | the `is_visible_text` body (0109) | 2 (2) |
| ROLE | `spine_app NOBYPASSRLS` → `BYPASSRLS` | 1 (1) |
| SURFACE | a new console view with no pin and no reason (0124) | 1 (1) |
| **total** | | **327 (272)** |

The four σ added after the catalogue:
- **σ 324** (the harness spelling) reaches `test_every_CITED_probe_name_is_a_LIVE_probe_name`.
- **σ 325** plants `example.com` in 0111's `COMMENT` literal. That is an RFC-2606 reserved domain, but it is not the house register.
- **σ 326** makes the 0112 guard **over-refuse**. It is the only σ that can reach `test_T5_the_lawful_path_stays_open`, because every other σ relaxes a law.
- **σ 327** adds an unpinned surface for the matrix's TOTALS change-detector.

**E1 is file-level.** It renames `0124_…` to `0126_…` (`mv`, then `mv` back), so it is not a one-hunk content edit. It is recorded apart as the only σ that reaches `test_migrations_exist_and_gapless`.

**0.5 How dead laws, apply errors and the name confound were handled.**

*Dead laws are measured, not assumed.* For every σ the driver first builds the database exactly as `db_util.start_db()` does (`packages/spine/tests/db_util.py:52-78`). It then dumps `pg_dump -s`, `pg_dumpall -r` (password lines dropped) and the seeded rows of `send_policy`, `send_classes`, `notice_templates`, `ai_model_routing`, `ai_model_prices` and `schema_migrations`, and compares all of it with the clean tree's dump. Two clean builds were byte-equal (7,575 lines each), so the dump is deterministic. **All 55 dead σ built a byte-equal database, and all 272 live σ built a different one.**

*Apply errors, and what they reveal.* **12 first attempts failed to build.**
- σ 177 and σ 294: a column `CHECK (true)` references no column, so PostgreSQL names it `<table>_check`. A later `DROP CONSTRAINT <table>_<col>_check` then fails (0094, 0121).
- σ 230–239: relaxing any one of 0107's ten visible-line CHECKs to `CHECK (true)` makes 0109's `DO $scan$` census (`0109:159-163`, `IF scanned < 10 THEN RAISE`) refuse the whole build.

That census is a real witness of those ten laws, but it lives in a migration and not in a test. Its refusal makes every DB-backed test error in `setUpClass`, which rule 8 treats as fixture-red and not as signal. The first attempts are kept in `ledger_first/`. All 12 were re-run in a form that still builds: `CHECK (<col> IS NULL OR true)` and `CHECK ((<expr>) OR true)`. The ledger below shows the re-runs.

*A confound, disclosed.* Every other column `CHECK (true)` also changes the auto-generated constraint name. I checked the one inline-CHECK σ that reddened a test, σ 116 (`test_freeze.py:206-241`). Its insert succeeds outright under the σ, so the red comes from the missing refusal, not from the name.

**0.6 Which modules ran on each σ (the "screen").** The inventory's formula runs G6's 8 modules plus E\*-core on every σ. Calibrating it on σ 1–10: those ten σ took **2,563 s**, about 256 s each. At that rate 323 σ would take about 23 h, more than the brief's ~10 h. **I therefore narrowed the per-σ module set by a map, as the brief allows:**
- **G6 modules by class.** `test_migrations` always; `test_schema_immutability` for TRIGGER/ALWAYS/RAISE; `test_tenant_coherence` and `test_graph_release` for FK; `test_access_matrix`, `test_memberships` and `test_graph_release` for GRANT/ROLE/SURFACE; plus the module named by the law's table (appeals, send_classes, graph_nodes).
- **A cheap static table→module map** (`tmap.py`, `tmap2.py`). This greps the 125 test modules' own text; it is not a trace, because SQL is untraced.
  - *Tier 1:* every module that names the law itself (its constraint, trigger, function or index name, or its refusal's own words), uncapped.
  - *Tier 2:* up to 6 modules in all, chosen from those that name the law's table and the error class that law raises, or the written column or key.
  - *POLICY, FORCE and RLS* map only to modules that switch role and name the table.
- **E\*-core** (`test_living_loop`, `test_walk_join`, `test_full_loop_rehearsal`) ran when a G6 test reddened, or when nothing reddened, before a law was recorded as unwitnessed. It was **skipped with the reason recorded** in two cases:
  1. **The rebuilt database is byte-equal to the clean one** (8 G6-red σ: dead σ 23, 24, 30, 177, 294 and text-law σ 244, 287, 324). A DB-backed test cannot see a byte-equal database, and E\*-core reads no migration text.
  2. **The σ changes only `tgenabled`, or RLS/FORCE/policy state on a table that no non-superuser path reads** (44 G6-red σ). Nothing outside the tests sets `session_replication_role` or reads `tgenabled`: `git grep -n "session_replication_role\|tgenabled\|pg_trigger" -- packages/spine ':!packages/spine/tests'` finds only comment lines. The three E\*-core modules contain none of `session_replication_role`, `tgenabled`, `SET ROLE` or `spine_app` (`grep -c` → 0, 0, 0). The product connects as the superuser `postgres`, who bypasses RLS whether or not FORCE is set. Its only role switch is to `spine_console_reader`, whose definer views read `spine.ai_prose` and none of my half's other RLS tables. So every ai_prose RLS, FORCE and policy σ (311–313) ran E\*-core.
- **The ring, for live σ that reddened nothing.** Before calling a law unwitnessed, I ran every not-yet-run module whose own text does DML (`INSERT INTO`, `UPDATE`, `DELETE FROM` or `TRUNCATE spine.<table>`) on the law's table.
  - *Narrowed, stated:* for relaxing CHECK, RAISE, TRIGGER and FN σ, the module must also name a psycopg error class. A relaxation can only turn a test red if the test provokes the refusal.
  - UNIQUE σ keep the whole DML ring, because product code can rely on an index (`ON CONFLICT`).
  - SEED σ get no ring: every module naming the seeded key had already run, since tier 1 is uncapped (checked: 0 un-run modules name any seeded key).
  - POLICY, FORCE, RLS, ALWAYS, GRANT, ROLE and TEXT get no ring (argued in §3).
- **One map miss, measured afterwards.** On σ 266 (`GRANT spine_app TO CURRENT_USER, spine_console_reader`) I later ran `test_console_escalations` and `test_console_ledger`. Both assert reader denials, and neither was in the map because neither names `spine_app`. Both went red: `Escalations.test_spine_console_reader_is_DENIED_on_the_task_tables` (`test_console_escalations.py:360`) and `ConsoleLedgerTest.test_the_console_READER_ROLE_is_REFUSED_on_the_chain_tables`. **Neither is a named E\* test.** The named E\* tests in those modules are the three listed per module in inventory §3b. So σ 266's verdicts stand.

**0.7 How a run is recorded.** Every module run used the brief's line, `SPINE_TEST_WORKER=4539 python3 -m unittest -v packages.spine.tests.<m>`, from the worktree root, one process per module, with the container removed before and after (`scratchpad/4539/runmod.py`).
- *"Red"* means a test named in unittest's own `FAIL:` or `ERROR:` summary headers.
- *"Fixture-red"* means a `setUpClass`/`tearDownClass` header. Per rule 8 it is never counted as signal. It happened three times (σ 151–153, `test_freeze.FreezeEpisodes` tearDownClass), never in a G6 module.
- *Where the evidence is:* diffs in `scratchpad/4539/sigma/<id>.diff`; run records in `scratchpad/4539/ledger/<id>/<module>.json` and `.log`; one record per σ in `ledger/<id>.json`. **The scratchpad is volatile.** Appendix A therefore carries every σ's file:line, class and red set in this file.

**0.8 The inventory's carve-out rule applied to G6 (§4b).** I recomputed it here, since the first report's per-test list is lost. It carves 57 of the 74 tests: 54 by rule M (tenant_coherence 6, access_matrix 6, graph_release 24, memberships 13, schema_immutability 5) and 3 by rule N (`test_T4_the_appellants_words_cannot_be_rewritten` as tamper; `test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING` as "non-disclosure"; `test_rls_law_every_table` as tenancy/RLS). The per-test readings are in §2; the summary is in §4 U2.

## 1. The baseline

| when | set | modules | tests | red | fixture errors | summed wall (s) |
|---|---|---:|---:|---:|---:|---:|
| before the first σ (02:37–02:40Z) | G6 | 8 | 74 | 0 | 0 | 111.1 |
| | E\*-core | 3 | 21 | 0 | 0 | 60.3 |
| before the first σ (02:51–03:17Z) | the map's modules | 63 | 1,491 | 0 | 0 | 1,535.7 |
| after the last σ (15:30–15:33Z) | G6 + E\*-core | 11 | 95 | 0 | 0 | 178.4 |

Each row is one module per process with the brief's run line. The records are in `scratchpad/4539/baseline/` and `after/`. `git status --porcelain` in the worktree prints nothing at the end.

## 2. Dispositions

**2.1 How a verdict is reached.** I follow doctrine §3, with §8.2 (FOLD vs DELETE), ruling 110 (§8.5: nothing caught means DELETE, with "nothing caught" named) and PR-17 (§8.6).
- A G6 test T is **red on σ** when it FAILs or ERRORs in its own module's run with σ applied, while its class fixture stands.
- **E\* on σ** means the named E\* tests that went red on σ. The named set is the inventory's 171 plus the one admitted by §8.7. I counted two sources: the E\*-core members (5 named E\* tests), and any red test in one of the 25 E\*-holding modules that ran on σ, read by hand. No such red occurred on any G6-red σ.
- **KEEP:** some σ reddens T and no named E\* reddens on it.
- **KEEP (§5):** carved. **KEEP (PR-17):** a can-it-fail control of a guard that is kept.
- **G6a's:** no σ in `0063…0124` can reach T's law.

**2.2 The σ ledger, counted (Appendix A lists every row).**
- **σ run: 327** = 323 catalogue + 4 extras. **Live 272, dead 55. Plus E1** (file-level) and **12 first attempts that failed to build** (0.5).
- **Live σ reddening at least one test: 179. Live σ reddening nothing, even after the ring: 93 (§3).**
- **Dead σ:** 55 of 55 built a byte-equal database. 5 of them reddened a text-law test, all in `test_migrations`: σ 23, 24 and 30 (RLS/FORCE/ALWAYS spellings on the later-dropped `spine.deliveries`) and σ 177 and 294 (a vocabulary's first statement removed, which erases the later widening from the walk).
- **σ reddening at least one G6 test: 99** (94 live, 5 dead). On all 99, no named E\* went red. E\*-core ran on 47 and was green on every one. It was skipped on 52 by the argument in 0.6 (44 + 8).
- **σ reddening only non-G6 tests: 85.** Named E\* went red on three of them, each reddening no G6 test:
  - σ 3: global freeze seeded frozen. 7 E\*-core tests, including all 5 named E\* tests there.
  - σ 190: `outbox_one_dispatch_per_notice` non-unique. `test_the_RAIL_REFUSES_A_SECOND_ARM_AT_THE_SCHEMA`.
  - σ 260: `escalation_one_open_per_kind` non-unique. 13 `test_living_loop` tests, including the loop-ends journey.

**2.3 Verdict table per module (G6b half).**

| module | tests | KEEP (sole G6b witness) | KEEP (PR-17 control) | no G6b σ reaches it → G6a's (of which KEEP by §5, my reading) | FOLD | DELETE |
|---|---:|---:|---:|---:|---:|---:|
| test_access_matrix | 6 | 4 | 1 | 1 (1) | 0 | 0 |
| test_appeal_permanence | 9 | 8 | 1 | 0 | 0 | 0 |
| test_graph_release | 24 | 0 | 0 | 24 (11) | 0 | 0 |
| test_memberships | 13 | 1 | 0 | 12 (2) | 0 | 0 |
| test_schema_immutability | 5 | 4 | 1 | 0 | 0 | 0 |
| test_tenant_coherence | 6 | 3 | 2 | 1 (1) | 0 | 0 |
| test_send_classes | 1 | 1 | 0 | 0 | 0 | 0 |
| test_migrations | 10 | 9 | 0 | 1 (0) | 0 | 0 |
| **total** | **74** | **30** | **5** | **39 (15)** | **0** | **0** |

The sums check: 30 + 5 + 39 = 74. The 30 are the 29 tests reddened in the ledger, plus `test_migrations_exist_and_gapless` via E1.

**2.4 Per-test entries.** Each entry gives the law and where it is, the σ that redden the test (with E\* on those σ), the carve-out reading and the verdict. "E\* none" means no named E\* test was red on any listed σ. E\*-core status per σ is in Appendix A (`E` = ran green, `s` = skipped with the 0.6 reason).

*test_access_matrix* (`packages/spine/tests/test_access_matrix.py`). Inventory carve: M plus F (AC-16, the only generated matrix). **Carve confirmed for all 6.**
- `test_NO_application_role_may_WRITE_anywhere` (:366). No reader role writes. Red on σ **266** (0116:43, the reader made a member of `spine_app`); E\* none. **KEEP**, sole witness in the G6 set on 266.
- `test_every_GRANTED_cell_is_PINNED_with_a_reason` (:210). The granted set, both directions. Red on σ 266; E\* none. **KEEP.**
- `test_the_RUNTIME_role_holds_exactly_its_RULE` (:393). `spine_app`'s reach per 0116. Red on σ **271, 272, 273, 277** (+DELETE on spine, +INSERT on console, +INSERT on graph, default privileges +DELETE); E\* none. **KEEP.** It did **not** redden on the other 12 grant widenings: CREATE on the schemas, intake_meta → ALL, sequences, functions, console/graph defaults (§3).
- `test_the_TOTALS_are_pinned_so_an_UNGRANTED_surface_still_MOVES_one` (:241). The 76-surface and 5-role pins. Red on σ **327** (a new console view); E\* none. **KEEP.**
- `test_the_ROUTING_READER_cannot_reach_the_BASE_TABLES_it_reads_through` (:435). The graph class gate (0031/0033). No G6b σ reaches it. **G6a's, KEEP (§5)** (privilege boundary).
- `test_the_matrix_is_NOT_VACUOUS` (:193). **KEEP (PR-17)**, as the can-it-fail control of the matrix above.

*test_appeal_permanence* (`test_appeal_permanence.py`). 0112 `an_appeal_is_not_removed` (`0112:36-98`). Inventory carve: T4 only, by name.
- **My reading:** T1–T4 and T7–T9 are one refusal class, "none can remove the human appeal". That is E5.3 floor 3, which is **not** an AC floor of `exchange/MERGED_FLOORS_PROPOSAL.md`. The question is moot: every one is KEEP by the table.
- `test_T1_an_opened_appeal_cannot_be_deleted` (:76). Red on σ **246** (0112:46, DELETE returns OLD) and **249** (trigger `WHEN (false)`); E\*-core green on both. **KEEP.**
- `test_T2_an_answered_appeal_cannot_be_deleted` (:85). Red on σ 246, 249 and **326** (over-refusal); E\* none. **KEEP.**
- `test_T3_an_answered_appeal_cannot_be_unanswered` (:94). Red on σ **247** (0112:60), 249 and 326; E\* none. **KEEP.**
- `test_T4_the_appellants_words_cannot_be_rewritten` (:110). Red on σ **248** (0112:75) and 249; E\* none. **KEEP** (and carved).
- `test_T5_the_lawful_path_stays_open` (:119). Red on σ **326** only, the over-refusal σ; E\*-core green. **KEEP.**
- `test_T6_without_the_trigger_the_attack_succeeds` (:131). No σ reddens it; it drops the trigger inside its own transaction. **KEEP (PR-17):** it certifies that T1's refusal comes from the trigger.
- `test_T7_replica_mode_does_not_walk_through` (:151). Red on σ 246, 249 and **250** (ENABLE ALWAYS dropped); E\* none. **KEEP.**
- `test_T8_truncate_does_not_remove_the_appeals` (:165). Red on σ **245** (0112:40, TRUNCATE returns) and **251** (the truncate trigger `WHEN (false)`); E\* none. **KEEP.**
- `test_T9_an_appeal_cannot_be_rekeyed` (:174). Red on σ 248 and 249; E\* none. **KEEP.**

*test_graph_release* (`test_graph_release.py`, 24 tests). Every law it tests lives in 0031–0053 (G6a's half). My only graph σ, 243 (0111's node-id person-shape CHECK), reddened `test_prompts` ×2 and no graph_release test; the test at :684 probes spaces and length, which 0045's CHECK owns. **All 24 are G6a's.** My carve reading of the inventory's module-wide M carve:
- **Confirmed, 11:**
  - class gate and privilege: :103, :135, :153, :492, :534;
  - immutable at rest: :604, :617;
  - the superuser replica-mode bypass family (the class schema_immutability carries): :210, :244, :291, :306.
- **Not carved by §5's letter, 13:** :353, :398, :412, :434, :472, :552, :566, :578, :588, :656, :684, :743, :765. These are type-system and integrity laws plus seed-vacuity controls, which fall under no security refusal, privacy boundary or AC-floor leg. Their verdict rests on G6a's ledger.

*test_memberships* (`test_memberships.py`, 13). The mirror's laws are in 0050/0051 (G6a's half).
- `test_NO_ROLE_A_DEPLOYMENT_CREATES_READS_THIS_TABLE_AT_ALL` (:247) is red on σ **266** (a reader role becomes a member of `spine_app` and inherits SELECT on the mirror); E\* none. **KEEP** (also carved, as a privacy boundary).
- **Carve confirmed:** :182 (`NO_RELATION…`) and :291 (`EVERY_COLUMN…`), both privacy boundaries. **G6a's, KEEP (§5).**
- **Not carved by the letter, 10:** :90, :102, :113, :131, :146, :324, :342, :352, :365, :387. These are integrity and freshness laws of the mirror. **G6a's.**

*test_schema_immutability* (`test_schema_immutability.py`). **Carve confirmed for all 5** (immutable-at-rest refusals, plus one PR-17 control).
- `test_EVERY_INSERT_ONLY_TABLE_REFUSES_UPDATE_DELETE_AND_TRUNCATE` (:270). Red on σ **203, 212, 220** (the insert-only triggers of `notice_templates`, `ai_model_routing`, `ai_model_prices` → `WHEN (false)`); E\* none. **KEEP.**
- `test_the_INSERT_ONLY_REFUSAL_SURVIVES_REPLICA_MODE` (:339). Red on σ 203, **204**, 212, **213**, 220, **221**; E\* none. **KEEP.**
- `test_EVERY_TRIGGER_IN_THE_CORPUS_IS_ENABLE_ALWAYS` (:378). Red on **33 ALWAYS σ**: 10, 12, 19, 32, 34, 37, 39, 45, 55, 73, 99, 101, 106, 110, 125, 127, 129, 136, 138, 140, 142, 144, 146, 148, 150, 152, 154, 204, 213, 221, 229, 250, 252. E\* none (E\*-core ran green on σ 10; the other 32 were skipped by 0.6 reason 2). **KEEP**: the only runtime catalog witness of those 33 flags (`test_migrations`' anchor sees only the spelling).
- `test_the_PER_PERSON_RECORDS_ARE_NEVER_DELETED_OR_TRUNCATED` (:446). Red on σ **18, 31, 33, 38** (the no-delete and no-truncate triggers on `member_contacts` and `delivery_projections`); E\*-core green on all 4. **KEEP.**
- `test_the_PROBE_ACTUALLY_EXERCISES_THE_LAW_AND_NOT_A_DEAD_SESSION` (:325). **KEEP (PR-17)**, as the control of the three class probes above.

*test_tenant_coherence* (`test_tenant_coherence.py`). **Carve confirmed for all 6** (tenancy boundary, including 2 PR-17 controls).
- `test_EVERY_FK_INTO_A_TENANT_SCOPED_TABLE_CARRIES_TENANCY` (:154). Red on σ **178, 297, 309, 310** (composite FKs made single-column); E\*-core green. **KEEP.**
- `test_EVERY_TENANT_SCOPED_TABLES_RI_SURVIVES_REPLICA_MODE` (:314). The 348-trigger pin. Red on σ **4, 13, 93, 180, 205, 288, 293, 308** (FKs dropped); E\*-core green. **KEEP.**
- `test_the_CARD_EDGE_COROLLARY_holds_through_the_MAPPING` (:108). Red on σ **297, 309**; E\*-core green. **KEEP.**
- `test_the_law_REFUSES_a_cross_tenant_attach_LIVE` (:442). Its law is `work_orders` (0040/0041). **G6a's, KEEP (§5).**
- `test_the_governed_set_is_NOT_VACUOUS` (:96) and `test_the_TENANCY_LAW_is_NOT_VACUOUS` (:249). **KEEP (PR-17).**

*test_send_classes* (`test_send_classes.py:21`). Not in the carve list.
- `test_exactly_the_ruled_six_with_honest_seeding`. Red on σ **157** (a class claims ratification it does not have) and **158** (`community_notice` renamed); E\*-core green on both. **KEEP**: the only witness of 0085's six names and their honest `ratified_by`.

*test_migrations* (`test_migrations.py`). Text laws.
- `test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING` (:1581). The 62/56 anchors. Red on **43 σ**: every ALWAYS and ENABLE-RLS σ. E\* none. **KEEP.**
  - *Carve reading:* the inventory's N rule caught it through the "non-disclosure" regex `enumerat` (the word ENUMERATED), which is a false positive. It is a lint anchor, not a non-disclosure witness. **Carve rejected; KEEP by the table regardless.**
- `test_rls_law_every_table` (:1821). L1/L2. Red on **18 σ**: every ENABLE-RLS and FORCE σ, dead ones included. E\* none. **KEEP**, and the carve is confirmed. **It is the only unit test in the suite that any FORCE σ reddened** (§3).
- `test_no_silent_weakening_after_migration_zero` (:1546). L6. Red on σ 5, 15, 23, 95, 118, 185, 290, 298, 311 (`DISABLE ROW LEVEL SECURITY` is an enumerated spelling) and **244** (a replacing spelling); E\* none. **KEEP.**
- `test_a_vocabulary_WIDENING_DECLARES_THE_WORDS_IT_ADDED` (:1688). Red on σ 26, 90, 177, 188, 194, 294, 303, 306; E\* none. **KEEP.**
- `test_counting_tripwire_no_invisible_shapes` (:1520). Red on σ **287** (`CREATE TABLE IF NOT EXISTS`); E\* none. **KEEP.**
- `test_each_migration_records_itself` (:1465). Red on σ **323** (0124 records '0125') and E1; E\* none. **KEEP.**
- `test_every_CITED_probe_name_is_a_LIVE_probe_name` (:1474). Red on σ **324** (the harness spells the probe `"never pushed forward"`). The DB was byte-equal, so no DB test can change. **KEEP.**
- `test_fictional_only_seeds` (:1879). L4/L5. Red on σ **325**; E\*-core green. **KEEP.** *Carve reading:* this is a person-data guard over migration text. §8.2 reads `test_pii` and its kin as carved by the definition, so **I propose it for the carve-out.** The question is moot for the verdict.
- `test_migrations_exist_and_gapless` (:1459). L3 numbering. Red only on the file-level E1: 0124 renamed 0126; the DB was byte-equal and `test_each_migration_records_itself` and `test_no_silent_weakening_after_migration_zero` also went red. E\* cannot change. **KEEP**, if a file-level σ is accepted (§4 U3).
- `test_tuple_checks_match_the_model` (:1842). 0003's CHECK lists against `statespec`. **G6a's.**

## 3. Unwitnessed laws (93 live σ that reddened nothing)

Each σ below ran its screen, E\*-core and its ring, all green. Reasoned additions: POLICY σ observed as superuser see nothing, and the apply harness is the only thing that reads them (§Could not measure). Listed by law with file:line:
- **RLS policy expressions, 11:** 0067:48, 0069:39, 0081:45, 0083:138/139/157 (USING and WITH CHECK, twice), 0092:74, 0120:96, 0120:137, 0124:113. Every DB test connects as `postgres` (superuser, BYPASSRLS), and no product path switches to `spine_app`. A policy relaxed to `true` is visible only to `db/apply_harness.py` §3b, which asserts every policy's expression; that harness was not run here.
- **`spine_app NOBYPASSRLS`** (0116:38). `test_access_matrix` checks table privileges, and `test_graph_release.py:534` checks only the owner and reader roles. **No unit test reads `spine_app.rolbypassrls`.**
- **Grant widenings, 12 of 18:** 0116:45–48 (+CREATE on the four schemas), 0116:60 and :78 (intake_meta → ALL, which adds TRUNCATE/REFERENCES/TRIGGER), 0116:62 and :70 (sequences +UPDATE), 0116:63 and :72 (EXECUTE on spine functions to the console reader), 0116:73 and :75 (console/graph default +INSERT on future tables; no table is created after 0116 in those schemas at this tree). The matrix sees only table S/I/U/D.
- **The SQL visible-line class, 12:** the ten 0107 CHECKs (0107:184–250, re-run form), `is_visible_text` returning `true` (0109:95) and 0109's bidi widening reverted (0109:99). Screens included `test_reason_visible`, `test_freeze`, `test_notice_templates` and the E\*-core, with rings of up to 8 modules. The Python guard (`reasons.py::has_visible_character`) and the console edge refuse first, so no test drives an invisible value into the store. The only in-repo witness is 0109's own apply-time census (0.5).
- **`member_contacts` guards, 9:** channel CHECK (0069:27), supersede-only trigger and its three refusals (0070:123, 0071:74/79/83), born-present trigger and its three refusals (0072:89, 0073:106/111/115). The no-delete and no-truncate guards are witnessed (σ 18, 38).
- **`channel_suppressions` guards, 10:** channel CHECK (0081:34), no-delete and no-truncate triggers (0081:58, :65), supersede-only and its three refusals (0081:90/95/100/110), born-present and its two refusals (0081:119/124/132). Only the one-live-row index (σ 111) is witnessed, by the ring's `test_channel_suppressions.test_only_one_live_row_per_endpoint`.
- **`send_freeze_episodes` CHECKs, 4:** scope, scope↔tenant, action, reason (0083:115/117/118/127). Only `actor_ref` is witnessed (σ 116). **`tenant_send_freeze` CHECKs, 2:** thrown_by and reason (0083:187/190).
- **`delivery_moves_are_lawful` refusals, 3:** the accept moment fills once (0089:111), fetches counted forward only (0089:123), a deferral never pushed back (0089:128). The other refusals of that function are witnessed.
- **Uniques, 4:** `delivery_one_row_per_person_channel` (0070:52, ring 16 modules), `delivery_page_token_unique` (0073:42, ring 13), `operators_one_handle_per_tenant` (0092:58, ring 7), `one_route_per_step_and_rank_per_authority` (0105:106).
- **Other CHECKs, 18:**
  - `notices.urgency` (0075:65), `operators_handle_is_a_name` (0092:60);
  - send_classes shape and length (0085:27/28);
  - notice_templates urgency_key and authority (0103:234/252);
  - ai_model_routing rank and authority (0105:89/97), ai_model_prices ×4 (0105:126/130/131/132);
  - `escalation_resolution_is_named` (0115:57);
  - **`stale_blocks_terminals` (0115:73)**, which ran against 10 screen modules, E\*-core and a 25-module ring;
  - `estimated_rows_carry_tokens` (0117:28), `oncall_contacts.channel='seam'` (0120:89), `page_ack_is_named` (0120:119), `assignment_states_acknowledged_by_is_a_name` (0122:89).
- **Seeded ratified values, 6:** `fallback_cascade_window` 15 (0075:152), `page_fetch_suppression` 10 (0076:94), the live `quiet_hours` 22:00–07:00 (0082:11), `approval_escalation` 30/240 (0115:145), `campus_window` weekdays (0119:97), `oncall_page_ack` 30 (0120:223). The ruled values are pinned elsewhere only in `db/apply_harness.py`, per `test_migrations.py`'s own authorization comments.
- **View, 1:** `console.card_evidence`'s `security_barrier = true` (0124:212). The other seven card_evidence arms are witnessed by `test_console`, `test_api` and `test_understand`.

The class of each list above sums to the 93 counted in 2.2 (36 CHECK, 14 RAISE, 12 GRANT, 11 POLICY, 6 TRIGGER, 6 SEED, 3 UNIQUE-C, 2 FN, 1 UNIQUE, 1 ROLE, 1 VIEW), from `python3` over `ledger/G6b-*.json`. **The 55 dead laws are not unwitnessed; they are superseded.** Each built a byte-equal database, the byte-equal dump being the measurement.

## 4. UNDECIDED, and the readings only the orchestrator can make

- **U1 — Uniting G6a and G6b.** A test's final verdict is KEEP if either half finds a σ for which it is the only witness. It is FOLD/DELETE only if every σ in both halves that reddens it also reddens a named E\*. It is DELETE with "nothing caught" only if no σ in either half reddens it and it is not carved and not a PR-17 control. **G6b contributes to the 39 G6a-owned tests only that nothing in `0063…0124` reddens them**, which is expected, because their laws are elsewhere. On my reading, 24 of the 39 are neither carved nor controls: graph_release 13, memberships 10 and `test_tuple_checks_match_the_model`. Their fate is G6a's ledger.
- **U2 — Carve readings (the inventory's 57).**
  - **Confirmed, 33:** tenant_coherence 6, access_matrix 6, schema_immutability 5, graph_release 11, memberships 3, appeal T4, migrations rls_law.
  - **Rejected by §5's letter, 24:** graph_release 13 and memberships 10, which came from the module-wide rule M; and `test_ENABLE_REPLICA_TRIGGER…`, a regex false positive.
  - **Proposed addition, 1:** `test_fictional_only_seeds`.
  - Only the graph and memberships rejections could change an outcome, and only through G6a's ledger.
- **U3 — File-level σ.** E1 (renaming 0124) is the only σ that reaches `test_migrations_exist_and_gapless`, and it is not a one-hunk content edit. If you do not accept it, that test has no σ in my half.
- **U4 — The E\*-core skip argument** (0.6; 52 of the 99 G6-red σ). It is an argument from `grep` and the role model, not a run. Running E\*-core on those 52 would cost about 52 × 61 s ≈ 53 min.
- **U5 — The altered re-run form.** 12 σ were re-run in a name- or census-preserving form, and the column-CHECK name change is a confound (0.5).
- **U6 — The unwitnessed laws of §3 are findings, not dispositions.** The weightiest, on my reading: RLS policies and `spine_app` BYPASSRLS (the tenancy isolation that 0116 exists for), witnessed only by the apply harness. Also the supersession and born-present guards on the two opt-out and contact stores, where a silently un-said STOP is the harm the 0081 header names. Also `stale_blocks_terminals` and the visible-line SQL class. Whether each needs a unit witness, or whether the db-apply row is enough, is a ruling (the testing doctrine's first rule).

## 5. What a batch would remove

**Nothing from G6b.** Every G6 test that some σ in `0063…0124` reaches is the only witness of at least one σ (30 tests). The 5 PR-17 controls live with the guards they certify. The 39 other tests are G6a's to dispose, and 15 of them are carved by my reading anyway. **No test here is FOLD, and no test here is DELETE**, with an E named or with "nothing caught".

## Could not measure

- **Full E\* on each G6-red σ.** I ran E\*-core, plus any E\*-holding module that was in the screen (0.6). A named E\* test in another module that could see an FK, GRANT or RLS σ was not run. I argued it for the GRANT σ (no E\*-holding module names `spine_app`) and for σ 266 (measured afterwards: the two E\*-holding modules that assert reader denials went red only on tests that are not E\*). For the 12 FK σ it is not established.
- **`db/apply_harness.py`, the db-apply row.** I did not run it. It is part of the oracle (the never-line), and its container name is the shared `spine-scratch-pg` (`db/apply_harness.py:107`), so running it could touch another worker's container. It is the in-repo witness that §3 names for policies, `spine_app`, grants and seeded values. Whether it actually refuses each of those σ is **not established**.
- **SQL is untraced.** The table→module map is static text, a grep of each module's own source. A module that reaches a table only through product code, without naming it or an error class, can be missed. One such miss was found and measured (σ 266). Others are not ruled out.
- **The ring is narrowed** (0.6). A relaxation σ is run in a DML module only if that module names a psycopg error class.
- **Token cost** of this run: not measured by me.

## Cost

- **Module runs:** 1,876 in the σ ledger (screen, E\*-core and ring). Add 2 on σ 266, 1 on E1 and 85 in the baselines; the 12 failed first attempts ran no module.
- **Summed per-σ wall:** 11.98 h, which includes the database build and dump per σ and the ring. **Baselines:** 1,707 s before, 178 s after.
- **Clock:** 02:30Z to 15:40Z (13.2 h), across two usage-limit cuts. The first cut cost no measurement. The second left the driver dead for an unmeasured stretch before the 10:37Z restart.
- **Calibration:** σ 1–10 with the full G6 set plus E\*-core took 2,563 s, about 256 s per σ. After narrowing, the mean was about 132 s per σ (11.98 h over 327 σ, ring included).
- **Nothing was delegated. No agents were spawned.**

## Appendix A — the σ ledger (one line per σ; `scratchpad/4539/ledger/*.json` holds the full records, with every run line)

Format: `σ file:line CLASS state law [screen-modules, E\*-core flag, +ring] :: G6 tests red || other modules red (×count; * marks E\*-core; F marks fixture-red, rule 8)`.
- state: `L` live, `D` dead (byte-equal database).
- E\*-core flag: `E` ran green, `s` skipped with the 0.6 reason, `-` not run because only non-G6 tests went red.
- Abbreviations: `mig.` test_migrations, `imm.` test_schema_immutability, `coh.` test_tenant_coherence, `mat.` test_access_matrix, `mem.` test_memberships.
- The edit for each σ follows its class rule (0.4). Exact diffs: `scratchpad/4539/sigma/<id>.diff`.
- σ 324 is `db/apply_harness.py:1749`, shown as `appl:1749`.

```
1 0064:26 UNIQUE L approval_tokens_one_live_per_kind [9E] :: - || notify_token×1
2 0067:32 SEED L send_policy blast_radius_cap 150 [11E] :: - || send_policy×2
3 0067:34 SEED L send_policy global_send_freeze seeded unfrozen [14E] :: - || epoch_hold×4, policy_floors×2, living_loop*×5, walk_join*×1, full_loop_rehearsal*×1
4 0067:38 FK L tenant_send_freeze.tenant_id -> spine.tenants [8E] :: coh.RI_REPLICA(348 pin) || -
5 0067:45 RLS L ENABLE RLS spine.tenant_send_freeze [8E] :: mig.REPLICA_anchor, mig.L6, mig.rls_law || -
6 0067:46 FORCE L FORCE RLS spine.tenant_send_freeze [8E] :: mig.rls_law || -
7 0067:48 POLICY L tenant_isolation ON spine.tenant_send_freeze USING [8E+0r] :: - || -
8 0068:22 CHECK D send_policy_value_is_typed@0068 [8-] :: - || -
9 0068:45 TRIGGER L send_policy_bump [14E] :: - || send_policy×1, spend×2
10 0068:46 ALWAYS L ENABLE ALWAYS send_policy_bump [13E] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
11 0068:49 TRIGGER L tenant_send_freeze_bump [8-] :: - || send_policy×1
12 0068:50 ALWAYS L ENABLE ALWAYS tenant_send_freeze_bump [6s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
13 0069:25 FK L member_contacts.tenant_id -> spine.tenants [3E] :: coh.RI_REPLICA(348 pin) || -
14 0069:27 CHECK L member_contacts.channel IN (sms,email) [4E+3r] :: - || -
15 0069:36 RLS L ENABLE RLS spine.member_contacts [2s] :: mig.REPLICA_anchor, mig.L6, mig.rls_law || -
16 0069:37 FORCE L FORCE RLS spine.member_contacts [2s] :: mig.rls_law || -
17 0069:39 POLICY L tenant_isolation ON spine.member_contacts USING [2s+0r] :: - || -
18 0069:51 TRIGGER L member_contacts_no_delete [5E] :: imm.PER_PERSON || -
19 0069:52 ALWAYS L ENABLE ALWAYS member_contacts_no_delete [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
20 0069:62 CHECK D deliveries.channel IN [1s] :: - || -
21 0069:64 CHECK D deliveries.state IN [1s] :: - || -
22 0069:77 UNIQUE-C D deliveries UNIQUE (tenant_id, notice_id, member_ref, channel) [1s] :: - || -
23 0069:80 RLS D ENABLE RLS spine.deliveries [1s] :: mig.REPLICA_anchor, mig.L6, mig.rls_law || -
24 0069:81 FORCE D FORCE RLS spine.deliveries [1s] :: mig.rls_law || -
25 0069:83 POLICY D tenant_isolation ON spine.deliveries USING [1s] :: - || -
26 0070:44 CHECK L delivery_projections_state_check@0070 [7E] :: mig.WIDENING || -
27 0070:52 UNIQUE-C L delivery_one_row_per_person_channel [2E+16r] :: - || -
28 0070:71 RAISE D spine.delivery_moves_are_lawful RAISE#1 [2s] :: - || -
29 0070:79 TRIGGER D delivery_moves_are_lawful [2s] :: - || -
30 0070:81 ALWAYS D ENABLE ALWAYS delivery_moves_are_lawful [2s] :: mig.REPLICA_anchor || -
31 0070:92 TRIGGER L delivery_projections_no_delete [7E] :: imm.PER_PERSON || -
32 0070:94 ALWAYS L ENABLE ALWAYS delivery_projections_no_delete [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
33 0070:98 TRIGGER L delivery_projections_no_truncate [7E] :: imm.PER_PERSON || -
34 0070:100 ALWAYS L ENABLE ALWAYS delivery_projections_no_truncate [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
35 0070:114 RAISE D spine.a_contact_changes_by_supersession RAISE#1 [2s] :: - || -
36 0070:123 TRIGGER L member_contacts_supersede_only [5E+3r] :: - || -
37 0070:125 ALWAYS L ENABLE ALWAYS member_contacts_supersede_only [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
38 0070:130 TRIGGER L member_contacts_no_truncate [5E] :: imm.PER_PERSON || -
39 0070:132 ALWAYS L ENABLE ALWAYS member_contacts_no_truncate [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
40 0070:134 UNIQUE L contacts_one_live_per_member_channel [2-] :: - || sms_inbound×1
41 0071:26 RAISE D spine.delivery_moves_are_lawful RAISE#1 [2s] :: - || -
42 0071:32 RAISE D spine.delivery_moves_are_lawful RAISE#2 [2s] :: - || -
43 0071:49 RAISE D spine.delivery_moves_are_lawful RAISE#3 [2s] :: - || -
44 0071:58 TRIGGER L delivery_moves_are_lawful [7-] :: - || cascade_cancel×1, notice_page×2, send_worker×2
45 0071:60 ALWAYS L ENABLE ALWAYS delivery_moves_are_lawful [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
46 0071:74 RAISE L spine.a_contact_changes_by_supersession RAISE#1 [6E+3r] :: - || -
47 0071:79 RAISE L spine.a_contact_changes_by_supersession RAISE#2 [5E+3r] :: - || -
48 0071:83 RAISE L spine.a_contact_changes_by_supersession RAISE#3 [5E+3r] :: - || -
49 0072:41 RAISE D spine.delivery_moves_are_lawful RAISE#1 [2s] :: - || -
50 0072:49 RAISE D spine.delivery_moves_are_lawful RAISE#2 [2s] :: - || -
51 0072:66 RAISE D spine.delivery_moves_are_lawful RAISE#3 [2s] :: - || -
52 0072:76 RAISE D spine.a_contact_is_born_present RAISE#1 [2s] :: - || -
53 0072:81 RAISE D spine.a_contact_is_born_present RAISE#2 [2s] :: - || -
54 0072:89 TRIGGER L member_contacts_born_present [5E+3r] :: - || -
55 0072:91 ALWAYS L ENABLE ALWAYS member_contacts_born_present [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
56 0073:42 UNIQUE L delivery_page_token_unique [6E+13r] :: - || -
57 0073:56 RAISE D spine.delivery_moves_are_lawful RAISE#1 [2s] :: - || -
58 0073:65 RAISE D spine.delivery_moves_are_lawful RAISE#2 [2s] :: - || -
59 0073:73 RAISE D spine.delivery_moves_are_lawful RAISE#3 [2s] :: - || -
60 0073:78 RAISE D spine.delivery_moves_are_lawful RAISE#4 [2s] :: - || -
61 0073:94 RAISE D spine.delivery_moves_are_lawful RAISE#5 [2s] :: - || -
62 0073:106 RAISE L spine.a_contact_is_born_present RAISE#1 [5E+3r] :: - || -
63 0073:111 RAISE L spine.a_contact_is_born_present RAISE#2 [5E+3r] :: - || -
64 0073:115 RAISE L spine.a_contact_is_born_present RAISE#3 [5E+3r] :: - || -
65 0074:58 RAISE D spine.delivery_moves_are_lawful RAISE#1 [2s] :: - || -
66 0074:67 RAISE D spine.delivery_moves_are_lawful RAISE#2 [2s] :: - || -
67 0074:75 RAISE D spine.delivery_moves_are_lawful RAISE#3 [2s] :: - || -
68 0074:80 RAISE D spine.delivery_moves_are_lawful RAISE#4 [2s] :: - || -
69 0074:96 RAISE D spine.delivery_moves_are_lawful RAISE#5 [2s] :: - || -
70 0075:65 CHECK L notices.urgency IN (routine..critical) [7E+4r] :: - || -
71 0075:92 RAISE L spine.a_timezone_must_be_real RAISE#1 [7-] :: - || cascade_wire×1
72 0075:103 TRIGGER L tenant_timezone_is_real [7-] :: - || cascade_wire×1
73 0075:105 ALWAYS L ENABLE ALWAYS tenant_timezone_is_real [6s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
74 0075:126 CHECK D send_policy_value_is_typed@0075 [1s] :: - || -
75 0075:152 SEED L send_policy fallback_cascade_window 15 [1E+0r] :: - || -
76 0075:178 RAISE D spine.delivery_moves_are_lawful RAISE#1 [2s] :: - || -
77 0075:187 RAISE D spine.delivery_moves_are_lawful RAISE#2 [2s] :: - || -
78 0075:193 RAISE D spine.delivery_moves_are_lawful RAISE#3 [2s] :: - || -
79 0075:198 RAISE D spine.delivery_moves_are_lawful RAISE#4 [2s] :: - || -
80 0075:207 RAISE D spine.delivery_moves_are_lawful RAISE#5 [2s] :: - || -
81 0075:224 RAISE D spine.delivery_moves_are_lawful RAISE#6 [2s] :: - || -
82 0076:64 CHECK D send_policy_value_is_typed@0076 [1s] :: - || -
83 0076:94 SEED L send_policy page_fetch_suppression 10 [2E+0r] :: - || -
84 0077:47 RAISE D spine.delivery_moves_are_lawful RAISE#1 [2s] :: - || -
85 0077:56 RAISE D spine.delivery_moves_are_lawful RAISE#2 [2s] :: - || -
86 0077:62 RAISE D spine.delivery_moves_are_lawful RAISE#3 [2s] :: - || -
87 0077:67 RAISE D spine.delivery_moves_are_lawful RAISE#4 [2s] :: - || -
88 0077:72 RAISE D spine.delivery_moves_are_lawful RAISE#5 [2s] :: - || -
89 0077:93 RAISE D spine.delivery_moves_are_lawful RAISE#6 [2s] :: - || -
90 0078:26 CHECK L reports_source_channel_check@0078 [7E] :: mig.WIDENING || damper×1
91 0080:46 CHECK D send_policy_value_is_typed@0080 [1s] :: - || -
92 0080:88 SEED L send_policy ai_spend_ceiling 200 [3-] :: - || spend×4
93 0081:33 FK L channel_suppressions.tenant_id -> spine.tenants [3E] :: coh.RI_REPLICA(348 pin) || -
94 0081:34 CHECK L channel_suppressions.channel IN (sms,email) [1E+2r] :: - || -
95 0081:42 RLS L ENABLE RLS spine.channel_suppressions [1s] :: mig.REPLICA_anchor, mig.L6, mig.rls_law || -
96 0081:43 FORCE L FORCE RLS spine.channel_suppressions [1s] :: mig.rls_law || -
97 0081:45 POLICY L tenant_isolation ON spine.channel_suppressions USING [1s+0r] :: - || -
98 0081:58 TRIGGER L channel_suppressions_no_delete [4E+1r] :: - || -
99 0081:60 ALWAYS L ENABLE ALWAYS channel_suppressions_no_delete [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
100 0081:65 TRIGGER L channel_suppressions_no_truncate [4E+1r] :: - || -
101 0081:67 ALWAYS L ENABLE ALWAYS channel_suppressions_no_truncate [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
102 0081:90 RAISE L spine.a_suppression_changes_by_supersession RAISE#1 [4E+1r] :: - || -
103 0081:95 RAISE L spine.a_suppression_changes_by_supersession RAISE#2 [4E+1r] :: - || -
104 0081:100 RAISE L spine.a_suppression_changes_by_supersession RAISE#3 [4E+1r] :: - || -
105 0081:110 TRIGGER L channel_suppressions_supersede_only [4E+1r] :: - || -
106 0081:112 ALWAYS L ENABLE ALWAYS channel_suppressions_supersede_only [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
107 0081:119 RAISE L spine.a_suppression_is_born_present RAISE#1 [4E+1r] :: - || -
108 0081:124 RAISE L spine.a_suppression_is_born_present RAISE#2 [4E+1r] :: - || -
109 0081:132 TRIGGER L channel_suppressions_born_present [4E+1r] :: - || -
110 0081:134 ALWAYS L ENABLE ALWAYS channel_suppressions_born_present [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
111 0081:139 UNIQUE L suppressions_one_live_per_endpoint [2E+4r] :: - || channel_suppressions×1
112 0082:11 SEED L send_policy quiet_hours 22:00-07:00 (the live value) [8E+0r] :: - || -
113 0083:115 CHECK L send_freeze_episodes.scope IN (global,tenant) [3E+0r] :: - || -
114 0083:117 CHECK L send_freeze_episodes (scope='global')=(tenant_id IS NULL) [3E+0r] :: - || -
115 0083:118 CHECK L send_freeze_episodes.action IN (frozen,unfrozen) [3E+0r] :: - || -
116 0083:122 CHECK L send_freeze_episodes.actor_ref is a name [3-] :: - || freeze×1
117 0083:127 CHECK L send_freeze_episodes.reason is stated [3E+0r] :: - || -
118 0083:135 RLS L ENABLE RLS spine.send_freeze_episodes [1s] :: mig.REPLICA_anchor, mig.L6, mig.rls_law || -
119 0083:136 FORCE L FORCE RLS spine.send_freeze_episodes [1s] :: mig.rls_law || -
120 0083:138 POLICY L tenant_isolation ON spine.send_freeze_episodes USING [1s+0r] :: - || -
121 0083:139 POLICY L tenant_isolation ON spine.send_freeze_episodes WITH CHECK [1s+0r] :: - || -
122 0083:157 POLICY L global_episodes_visible ON spine.send_freeze_episodes USING [1s+0r] :: - || -
123 0083:157 POLICY L global_episodes_visible ON spine.send_freeze_episodes WITH CHECK [1s+0r] :: - || -
124 0083:167 TRIGGER L freeze_episodes_no_update [5-] :: - || freeze×1
125 0083:169 ALWAYS L ENABLE ALWAYS freeze_episodes_no_update [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
126 0083:172 TRIGGER L freeze_episodes_no_delete [5-] :: - || freeze×1
127 0083:174 ALWAYS L ENABLE ALWAYS freeze_episodes_no_delete [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
128 0083:177 TRIGGER L freeze_episodes_no_truncate [5-] :: - || freeze×1
129 0083:179 ALWAYS L ENABLE ALWAYS freeze_episodes_no_truncate [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
130 0083:187 CHECK L tenant_send_freeze.thrown_by is a name [7E+1r] :: - || -
131 0083:190 CHECK L tenant_send_freeze_reason_is_stated [5E+1r] :: - || -
132 0083:256 RAISE L spine.a_freeze_names_its_human RAISE#1 [8-] :: - || freeze×1
133 0083:298 RAISE L spine.a_freeze_names_its_human RAISE#2 [9-] :: - || console_posture×1, freeze×1
134 0083:319 RAISE L spine.a_freeze_names_its_human RAISE#3 [8-] :: - || console_freeze×2, freeze×3
135 0083:361 TRIGGER L send_policy_freeze_names_its_human [7-] :: - || freeze×3
136 0083:364 ALWAYS L ENABLE ALWAYS send_policy_freeze_names_its_human [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
137 0083:387 TRIGGER L send_policy_freeze_is_an_episode [7-] :: - || console_posture×1, freeze×3
138 0083:390 ALWAYS L ENABLE ALWAYS send_policy_freeze_is_an_episode [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
139 0083:397 TRIGGER L tenant_send_freeze_names_its_human [6-] :: - || console_freeze×7, console_posture×2, freeze×5, send_worker×3
140 0083:399 ALWAYS L ENABLE ALWAYS tenant_send_freeze_names_its_human [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || console_posture×2
141 0083:407 TRIGGER L tenant_send_freeze_is_an_episode [6-] :: - || console_freeze×4, console_posture×4, freeze×4
142 0083:409 ALWAYS L ENABLE ALWAYS tenant_send_freeze_is_an_episode [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
143 0083:463 TRIGGER L tenant_send_freeze_is_never_rekeyed [6-] :: - || freeze×1
144 0083:466 ALWAYS L ENABLE ALWAYS tenant_send_freeze_is_never_rekeyed [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
145 0083:469 TRIGGER L tenant_send_freeze_no_delete [6-] :: - || freeze×1
146 0083:471 ALWAYS L ENABLE ALWAYS tenant_send_freeze_no_delete [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
147 0083:474 TRIGGER L tenant_send_freeze_no_truncate [6-] :: - || freeze×1
148 0083:476 ALWAYS L ENABLE ALWAYS tenant_send_freeze_no_truncate [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
149 0083:488 TRIGGER L send_policy_a_key_is_its_identity [7-] :: - || freeze×1
150 0083:491 ALWAYS L ENABLE ALWAYS send_policy_a_key_is_its_identity [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
151 0083:500 TRIGGER L send_policy_freeze_no_delete [7-] :: - || freeze×1F
152 0083:503 ALWAYS L ENABLE ALWAYS send_policy_freeze_no_delete [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || freeze×1F
153 0083:509 TRIGGER L send_policy_no_truncate [7-] :: - || freeze×1F
154 0083:511 ALWAYS L ENABLE ALWAYS send_policy_no_truncate [5s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
155 0085:27 CHECK L send_classes.class shape [2E+0r] :: - || -
156 0085:28 CHECK L send_classes.summary length [2E+0r] :: - || -
157 0085:35 SEED L send_classes: honest seeding (emergency_alert claims ratification) [2E] :: send_classes.SIX || -
158 0085:49 SEED L send_classes: the six named (community_notice renamed) [2E] :: send_classes.SIX || -
159 0088:52 RAISE D spine.delivery_moves_are_lawful RAISE#1 [2s] :: - || -
160 0088:61 RAISE D spine.delivery_moves_are_lawful RAISE#2 [2s] :: - || -
161 0088:67 RAISE D spine.delivery_moves_are_lawful RAISE#3 [2s] :: - || -
162 0088:72 RAISE D spine.delivery_moves_are_lawful RAISE#4 [2s] :: - || -
163 0088:77 RAISE D spine.delivery_moves_are_lawful RAISE#5 [2s] :: - || -
164 0088:103 RAISE D spine.delivery_moves_are_lawful RAISE#6 [2s] :: - || -
165 0089:91 RAISE L spine.delivery_moves_are_lawful RAISE#1 [7-] :: - || notice_page×1, send_worker×2
166 0089:100 RAISE L spine.delivery_moves_are_lawful RAISE#2 [7-] :: - || send_worker×1
167 0089:111 RAISE L spine.delivery_moves_are_lawful RAISE#3 [7E+5r] :: - || -
168 0089:118 RAISE L spine.delivery_moves_are_lawful RAISE#4 [7-] :: - || notice_page×1
169 0089:123 RAISE L spine.delivery_moves_are_lawful RAISE#5 [7E+5r] :: - || -
170 0089:128 RAISE L spine.delivery_moves_are_lawful RAISE#6 [7E+5r] :: - || -
171 0089:151 RAISE L spine.delivery_moves_are_lawful RAISE#7 (edge list: guard made always-true) [7-] :: - || cascade_cancel×1
172 0091:98 CHECK D send_policy_value_is_typed@0091 [1s] :: - || -
173 0091:149 SEED L send_policy channel_timeout_sms 30 [3-] :: - || restore_reach×1
174 0091:152 SEED L send_policy channel_timeout_email 60 [3-] :: - || policy_floors×2, restore_reach×11
175 0091:155 SEED L send_policy restore_reach_opens_at_timeout immediate [3-] :: - || policy_floors×2, restore_reach×15
176 0091:158 SEED L send_policy high_need_pages_at_timeout immediate [3-] :: - || policy_floors×2, restore_reach×15
177 0091:170 CHECK D restore_reach_tasks.reason IN @0091 [1s] :: mig.WIDENING || -
178 0091:181 FK L restore_reach_tasks_notice_fkey (tenant_id, notice_id) -> notices [3E] :: coh.FK_TENANCY || -
179 0091:190 UNIQUE L restore_reach_one_open_task_per_person_notice [2-] :: - || restore_reach×5
180 0092:42 FK L operators.tenant_id -> spine.tenants [4E] :: coh.RI_REPLICA(348 pin) || -
181 0092:58 UNIQUE-C L operators_one_handle_per_tenant [4E+7r] :: - || -
182 0092:60 CHECK L operators_handle_is_a_name [5E+0r] :: - || -
183 0092:62 CHECK L operators_display_name_is_present [5-] :: - || session_oidc×1
184 0092:64 CHECK L operators_hash_is_bcrypt [5-] :: - || session_oidc×1
185 0092:67 RLS L ENABLE RLS spine.operators [3s] :: mig.REPLICA_anchor, mig.L6, mig.rls_law || -
186 0092:68 FORCE L FORCE RLS spine.operators [3s] :: mig.rls_law || -
187 0092:74 POLICY L tenant_isolation ON spine.operators USING [3s+0r] :: - || -
188 0094:89 CHECK L restore_reach_tasks_reason_check [2E] :: mig.WIDENING || -
189 0095:95 CHECK L restore_reach_resolved_together [2-] :: - || console_escalations×1
190 0097:105 UNIQUE L outbox_one_dispatch_per_notice [1E] :: - || living_loop*×1
191 0099:76 UNIQUE-C L operators_one_idp_subject_per_tenant [4-] :: - || session_oidc×1
192 0099:82 CHECK L operators_idp_subject_is_a_subject [5-] :: - || session_oidc×1
193 0101:90 CHECK L staging_quarantine_reconciled_together [3-] :: - || console_quarantine×1
194 0103:182 CHECK L releases_kind_check@0103 [7E] :: mig.WIDENING || -
195 0103:234 CHECK L notice_templates.urgency_key IN [2E+0r] :: - || -
196 0103:252 CHECK L notice_templates.authority IN [2E+0r] :: - || -
197 0103:261 UNIQUE-C L one_template_per_reachable_shape [2-] :: - || notice_templates×2
198 0103:262 CHECK L a_ratified_text_carries_its_cite [2-] :: - || notice_templates×1
199 0103:271 CHECK L a_cite_names_a_sitting_and_a_date [2-] :: - || notice_templates×2
200 0103:273 CHECK L every_slot_the_body_names_is_declared [2-] :: - || notice_templates×3
201 0103:275 CHECK L the_body_carries_no_stray_brace [2-] :: - || notice_templates×1
202 0103:286 CHECK L the_body_is_bounded [2-] :: - || notice_templates×1
203 0103:330 TRIGGER L notice_templates_insert_only [4E] :: imm.INSERT_ONLY, imm.REPLICA || notice_templates×4
204 0103:331 ALWAYS L ENABLE ALWAYS notice_templates_insert_only [5s] :: imm.ALWAYS_census, imm.REPLICA, mig.REPLICA_anchor || -
205 0103:432 FK L notices_template_fkey (template_release, template_id) -> notice_templates [4E] :: coh.RI_REPLICA(348 pin) || notice_templates×1
206 0103:436 CHECK L the_selection_is_whole [7-] :: - || notice_templates×1
207 0105:89 CHECK L ai_model_routing.rank >= 0 [2E+0r] :: - || -
208 0105:97 CHECK L ai_model_routing.authority IN [2E+0r] :: - || -
209 0105:102 CHECK L a_ratified_route_carries_its_cite [2-] :: - || model_routing×5
210 0105:104 CHECK L a_cite_names_an_authority_and_a_date [2-] :: - || model_routing×1
211 0105:106 UNIQUE-C L one_route_per_step_and_rank_per_authority [1E+1r] :: - || -
212 0105:119 TRIGGER L ai_model_routing_insert_only [3E] :: imm.INSERT_ONLY, imm.REPLICA || model_routing×10
213 0105:120 ALWAYS L ENABLE ALWAYS ai_model_routing_insert_only [6s] :: imm.ALWAYS_census, imm.REPLICA, mig.REPLICA_anchor || -
214 0105:126 CHECK L ai_model_prices.usd_per_mtok_in >= 0 [2E+0r] :: - || -
215 0105:130 CHECK L ai_model_prices.usd_per_mtok_cached_in >= 0 [2E+0r] :: - || -
216 0105:131 CHECK L ai_model_prices.usd_per_mtok_out >= 0 [2E+0r] :: - || -
217 0105:132 CHECK L ai_model_prices.authority IN [2E+0r] :: - || -
218 0105:138 CHECK L a_ratified_price_carries_its_cite [2-] :: - || model_routing×5
219 0105:140 CHECK L a_price_cite_names_an_authority_and_a_date [2-] :: - || model_routing×5
220 0105:154 TRIGGER L ai_model_prices_insert_only [3E] :: imm.INSERT_ONLY, imm.REPLICA || model_routing×9
221 0105:155 ALWAYS L ENABLE ALWAYS ai_model_prices_insert_only [6s] :: imm.ALWAYS_census, imm.REPLICA, mig.REPLICA_anchor || -
222 0105:173 SEED L ai_model_routing: the founder-ratified route [2-] :: - || model_routing×12
223 0105:183 SEED L ai_model_prices: the ratified price (in 3.00 -> 0.30) [2-] :: - || model_routing×2
224 0106:86 CHECK L an_instruction_is_a_visible_line [7-] :: - || notice_templates×1
225 0106:124 SEED L notice-templates/v2 ordinary.critical body ('Safety notice' -> 'Notice') [5-] :: - || notice_templates×5
226 0106:186 RAISE L spine.forbid_notice_content_change_after_approval RAISE#1 [8-] :: - || console_instruction×1, notify_compose×1
227 0106:209 RAISE L spine.forbid_notice_content_change_after_approval RAISE#2 [8-] :: - || notify_compose×1
228 0106:244 TRIGGER L notices_content_sealed_after_approval [8-] :: - || notify_compose×2
229 0106:246 ALWAYS L ENABLE ALWAYS notices_content_sealed_after_approval [6s] :: imm.ALWAYS_census, mig.REPLICA_anchor || send_worker×1
230 0107:184 CHECK L tenant_send_freeze_reason_is_visible [5E+1r] :: - || -
231 0107:192 CHECK L send_freeze_episodes_reason_is_visible [3E+0r] :: - || -
232 0107:199 CHECK L operators_display_name_is_visible [5E+0r] :: - || -
233 0107:207 CHECK L restore_reach_resolved_by_is_visible [2E+0r] :: - || -
234 0107:213 CHECK L restore_reach_resolved_reason_is_visible [2E+0r] :: - || -
235 0107:219 CHECK L staging_quarantine_reconciled_by_is_visible [2E+1r] :: - || -
236 0107:227 CHECK L staging_quarantine_reconciled_reason_is_visible [2E+1r] :: - || -
237 0107:235 CHECK L notices_instruction_is_visible [7E+3r] :: - || -
238 0107:243 CHECK L approvals_approver_ref_is_visible [5E+1r] :: - || -
239 0107:250 CHECK L approvals_reason_is_visible [5E+1r] :: - || -
240 0109:95 FN L is_visible_text returns true (the whole visible-line class relaxed) [7E+8r] :: - || -
241 0109:99 FN L is_visible_text clause (2) bidi controls (0109's widening reverted) [7E+8r] :: - || -
242 0110:72 UNIQUE L staging_quarantine_one_open_dead_letter_per_overflow_row [2-] :: - || damper×1
243 0111:90 CHECK L graph_nodes_node_id_is_not_a_way_to_reach_a_person [8-] :: - || prompts×2
244 0112:36 TEXT L L6: a replacing spelling where a plain CREATE FUNCTION stood [2s] :: mig.L6 || -
245 0112:40 RAISE L spine.an_appeal_is_not_removed RAISE#1 (TRUNCATE: the statement trigger returns instead of raising) [3E] :: appeal.T8 || -
246 0112:46 RAISE L spine.an_appeal_is_not_removed RAISE#2 (DELETE: the row trigger returns OLD instead of raising) [3E] :: appeal.T1, appeal.T2, appeal.T7 || -
247 0112:60 RAISE L spine.an_appeal_is_not_removed RAISE#3 [4E] :: appeal.T3 || -
248 0112:75 RAISE L spine.an_appeal_is_not_removed RAISE#4 [3E] :: appeal.T4, appeal.T9 || -
249 0112:90 TRIGGER L an_appeal_is_not_removed [4E] :: appeal.T1, appeal.T2, appeal.T3, appeal.T4, appeal.T7, appeal.T9 || -
250 0112:92 ALWAYS L ENABLE ALWAYS an_appeal_is_not_removed [6s] :: appeal.T7, imm.ALWAYS_census, mig.REPLICA_anchor || -
251 0112:96 TRIGGER L an_appeal_is_not_removed_by_truncate [4E] :: appeal.T8 || -
252 0112:98 ALWAYS L ENABLE ALWAYS an_appeal_is_not_removed_by_truncate [6s] :: imm.ALWAYS_census, mig.REPLICA_anchor || -
253 0113:36 VIEW L card_triage_signals: tier order (tripwire before LEP) [7-] :: - || console×2, triage×7
254 0113:45 VIEW L card_triage_signals: breaker_open floors ungated [7-] :: - || console×1, triage×4
255 0113:49 VIEW L card_triage_signals: card_deadline floors (0113's own arm) [8-] :: - || triage×2
256 0113:51 VIEW L card_triage_signals: the gated/half-DAG guard on timeout causes [4-] :: - || triage×1
257 0113:58 VIEW L card_triage_signals: a refused card is flagged refused [6-] :: - || console×2, triage×2
258 0113:61 VIEW L card_triage_signals: a card with no report is excluded (phantom) [3-] :: - || console×1
259 0115:57 CHECK L escalation_resolution_is_named [1E+0r] :: - || -
260 0115:62 UNIQUE L escalation_one_open_per_kind [1E] :: - || living_loop*×13
261 0115:73 CHECK L stale_blocks_terminals [10E+25r] :: - || -
262 0115:80 CHECK D send_policy_value_is_typed@0115 [1s] :: - || -
263 0115:145 SEED L send_policy approval_escalation 30/240 [1E+0r] :: - || -
264 0115:152 SEED L send_policy waiting_card_escalation 240 [2-] :: - || stale_clock×8
265 0116:38 ROLE L spine_app NOBYPASSRLS [9E+0r] :: - || -
266 0116:43 GRANT L GRANT spine_app TO CURRENT_USER (widened to the console reader) [7E] :: mat.NO_WRITE, mat.PINNED, mem.NO_ROLE || assignment×2, criteria_declared×1, policy_floors×2 (measured after: console_escalations×1, console_ledger×1, neither a named E*)
267 0116:45 GRANT L GRANT USAGE ON SCHEMA spine (+CREATE) [7E+0r] :: - || -
268 0116:46 GRANT L GRANT USAGE ON SCHEMA console (+CREATE) [7E+0r] :: - || -
269 0116:47 GRANT L GRANT USAGE ON SCHEMA graph (+CREATE) [7E+0r] :: - || -
270 0116:48 GRANT L GRANT USAGE ON SCHEMA intake_meta (+CREATE) [7E+0r] :: - || -
271 0116:50 GRANT L GRANT S/I/U ON ALL TABLES IN spine (+DELETE) [7E] :: mat.RUNTIME_RULE || -
272 0116:51 GRANT L GRANT SELECT ON ALL TABLES IN console (+INSERT) [7E] :: mat.RUNTIME_RULE || -
273 0116:52 GRANT L GRANT SELECT ON ALL TABLES IN graph (+INSERT) [7E] :: mat.RUNTIME_RULE || -
274 0116:60 GRANT L GRANT S/I/U/D ON ALL TABLES IN intake_meta (-> ALL) [7E+0r] :: - || -
275 0116:62 GRANT L GRANT USAGE, SELECT ON ALL SEQUENCES in spine (+UPDATE) [7E+0r] :: - || -
276 0116:63 GRANT L GRANT EXECUTE ON ALL FUNCTIONS in spine (+console reader) [7E+0r] :: - || -
277 0116:67 GRANT L DEFAULT PRIVILEGES spine tables (+DELETE) [7E] :: mat.RUNTIME_RULE || -
278 0116:70 GRANT L DEFAULT PRIVILEGES spine sequences (+UPDATE) [7E+0r] :: - || -
279 0116:72 GRANT L DEFAULT PRIVILEGES spine functions (+console reader) [7E+0r] :: - || -
280 0116:73 GRANT L DEFAULT PRIVILEGES console tables (+INSERT) [7E+0r] :: - || -
281 0116:75 GRANT L DEFAULT PRIVILEGES graph tables (+INSERT) [7E+0r] :: - || -
282 0116:78 GRANT L DEFAULT PRIVILEGES intake_meta tables (-> ALL) [7E+0r] :: - || -
283 0117:28 CHECK L estimated_rows_carry_tokens [5E+0r] :: - || -
284 0119:22 CHECK D send_policy_value_is_typed@0119 [1s] :: - || -
285 0119:97 SEED L send_policy campus_window 08:00-18:00 weekdays [2E+0r] :: - || -
286 0120:69 CHECK L card_scope@0120 (events: a card-free seal only in the enumerated scopes) [7-] :: - || intake×1
287 0120:86 TEXT L F-3 counting tripwire: a CREATE TABLE shape the strict parser cannot classify [1s] :: mig.F3 || -
288 0120:87 FK L oncall_contacts.tenant_id -> spine.tenants [3E] :: coh.RI_REPLICA(348 pin) || -
289 0120:89 CHECK L oncall_contacts.channel = 'seam' [1E+0r] :: - || -
290 0120:93 RLS L ENABLE RLS spine.oncall_contacts [1s] :: mig.REPLICA_anchor, mig.L6, mig.rls_law || -
291 0120:94 FORCE L FORCE RLS spine.oncall_contacts [1s] :: mig.rls_law || -
292 0120:96 POLICY L tenant_isolation ON spine.oncall_contacts USING [1s+0r] :: - || -
293 0120:107 FK L pages.tenant_id -> spine.tenants [3E] :: coh.RI_REPLICA(348 pin) || -
294 0120:108 CHECK D pages.subject_kind IN @0120 [1s] :: mig.WIDENING || -
295 0120:119 CHECK L page_ack_is_named [1E+0r] :: - || -
296 0120:121 UNIQUE-C L page_one_per_subject [1E+2r] :: - || paging×10
297 0120:125 FK L pages_card_fkey (tenant_id, card_id) -> cards [3E] :: coh.FK_TENANCY, coh.CARD_EDGE || -
298 0120:134 RLS L ENABLE RLS spine.pages [1s] :: mig.REPLICA_anchor, mig.L6, mig.rls_law || -
299 0120:135 FORCE L FORCE RLS spine.pages [1s] :: mig.rls_law || -
300 0120:137 POLICY L tenant_isolation ON spine.pages USING [1s+0r] :: - || -
301 0120:143 CHECK L send_policy_value_is_typed@0120 (live) [6-] :: - || send_policy×6
302 0120:223 SEED L send_policy oncall_page_ack 30 [1E+0r] :: - || -
303 0121:29 CHECK L pages_subject_kind_check (live) [1E] :: mig.WIDENING || -
304 0122:84 CHECK L assignment_states_ack_is_named [3-] :: - || assignment×1
305 0122:89 CHECK L assignment_states_acknowledged_by_is_a_name [3E+0r] :: - || -
306 0122:102 CHECK L assignment_states_state_check (live) [2E] :: mig.WIDENING || -
307 0122:113 UNIQUE L assignment_one_open_per_card [2-] :: - || assignment×2
308 0124:98 FK L ai_prose.tenant_id -> spine.tenants [5E] :: coh.RI_REPLICA(348 pin) || -
309 0124:106 FK L ai_prose (tenant_id, card_id) -> cards [5E] :: coh.FK_TENANCY, coh.CARD_EDGE || -
310 0124:107 FK L ai_prose (tenant_id, run_id) -> ai_runs [5E] :: coh.FK_TENANCY || -
311 0124:110 RLS L ENABLE RLS spine.ai_prose [2E] :: mig.REPLICA_anchor, mig.L6, mig.rls_law || -
312 0124:111 FORCE L FORCE RLS spine.ai_prose [2E] :: mig.rls_law || -
313 0124:113 POLICY L tenant_isolation ON spine.ai_prose USING [2E+0r] :: - || -
314 0124:137 GRANT L ai_prose column grant to the console owner (+person_ref) [6-] :: - || console×1, understand×1
315 0124:162 VIEW L card_evidence: claim withheld when withheld [5-] :: - || api×1, console×5, understand×1
316 0124:166 VIEW L card_evidence: prompt_hash withheld when withheld [4-] :: - || api×1, console×4
317 0124:177 VIEW L card_evidence: withheld when THIS card was shredded [3-] :: - || console×1, understand×1
318 0124:179 VIEW L card_evidence: withheld when source_refs is not an array [4-] :: - || console×1
319 0124:181 VIEW L card_evidence: withheld when ancestry is empty [4-] :: - || console×1
320 0124:200 VIEW L card_evidence: withheld when an ancestor is unresolvable/elevated/shredded [4-] :: - || api×1, console×5
321 0124:205 VIEW L card_evidence: the tenant belt [5-] :: - || console×1
322 0124:212 VIEW L card_evidence: security_barrier [2E+0r] :: - || -
323 0124:231 TEXT L L3 self-record: 0124 records itself [1E] :: mig.L3_self || -
324 appl:1749 TEXT L a cited named= probe is a live probe (harness spelling moved) [1s] :: mig.CITED || -
325 0111:112 TEXT L L4 fictional-only: a non-register email domain in a migration [2E] :: mig.L4_fictional || -
326 0112:56 RAISE L an_appeal_is_not_removed OVER-REFUSES (un-answer clause fires on every state) [3E] :: appeal.T2, appeal.T3, appeal.T5 || -
327 0124:120 SURFACE L no surface enters unremarked (a new console view with no pin and no reason) [4E] :: mat.TOTALS || -
E1  file-level: mv 0124_… -> 0126_… (and back); DB byte-equal :: mig.gapless, mig.L3_self, mig.L6 || -
```

The first attempts that failed to build, kept in `ledger_first/`, were σ 177, 230–239 and 294 in the `CHECK (true)` form (0.5). Every red listed above is a FAIL or ERROR in a module run with the σ applied. No G6 test was ever fixture-red. The only fixture-red in the ledger is `test_freeze.FreezeEpisodes` tearDownClass on σ 151–153, which rule 8 excludes from signal.

## Appendix B — the scripts, and how to re-run them (all in the volatile `scratchpad/4539/`)

- **Catalogue:** `laws.py` blanks comments and keeps offsets; `catalog.py` writes `sigmas.json` with offsets, old and new text, class, and live or dead.
- **Map:** `tmap.py` and `tmap2.py` build the static map; `ring.py` builds the DML ring.
- **Driver:** `sab.py <lo> <hi>` for σ ranges, `sab.py --ring`, `sab.py --clean-dump`. `runmod.py <outdir> <module>…` gives one process per module with the brief's run line.
- **Analysis:** `analyze.py`, `final.py` and `emit.py`, which produced this report's tables. I wrote the report itself by hand.

To re-derive a verdict: apply `sigma/<id>.diff` to a worktree at `d68cc7ad`, then run the module with `SPINE_TEST_WORKER=<W> python3 -m unittest -v packages.spine.tests.<m>`. For a σ that reddens a G6 test, run E\*-core the same way.
