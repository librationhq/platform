*Saved verbatim by the orchestrating hand from worker 5023's SubagentHandback message (DOOR-MIND-a round 2, the ordinary door over the mind unit's round-2 delta 0deb5b21d..6a9549d27; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 19:14 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5023: the mind on Claude, round 2 (M-MIND, maker 4975). Subject `claude/mind-claude-4975`, delta `0deb5b21d..6a9549d27`, six commits

**Measured opening.** Times are IST, read with `date`. First command at 17:22:19. The session limit ended my first run at about 17:25. I resumed at 18:49:22, re-measured, and finished at 19:10:25.
- **Subject HEAD.** `6a9549d2779c38dc48c0630a4f244ca3b361be04` at 17:22, at 18:49 and at 19:10. Unchanged.
- **Subject porcelain** (`git status --porcelain | wc -l`): 0 at all three points.
- **My containers** (`docker ps -a --format '{{.Names}}' | grep -c 5023`): 0 at the start, 0 at the resume, **0 at the end**. test_access_matrix left `spine-intake-test-pg-5023` running; I removed it with `docker rm -f -v`.
- **Interpreter:** local Python 3.14.3.
- **What I wrote:** nothing in any worktree.
- **The export.** Every drive and sabotage ran in a `git archive` export of `6a9549d27` under `/private/tmp/claude-501/5023/`. The walled pathspecs were excluded at archive time. The tar listing held 0 walled entries out of 2,105. Six target files were sha256-equal to the subject's blobs before any sabotage. The scratch directory is now deleted (`ls` → "No such file or directory").
- I read `exchange/THE_HANDOFF.md` §8 and §8.8 before any command chain.
- **What I had done when the first run ended:**
  - (1) read in full;
  - the 0129 migration and `spend.py` read;
  - the export built.
  - Nothing driven, nothing run.
- **After the resume:** everything below.

**(1) The delta whole.** `git diff --numstat 0deb5b21d..6a9549d27`:
- ARCHITECTURE_MAP 3/2
- 0129 74/0
- CHECKER_CHANGES 33/0
- PROVISIONAL_SETTINGS 3/3
- test_migrations 14/1
- test_mind_claude 172/25
- pipeline.py 3/2
- spend.py 22/5
- Added lines total 324. This matches the maker's per-commit figures.

What the diff does:
- **Product changes.**
  - `spend.py`: `_db_now` is new. In both public readers, `now or datetime.now(timezone.utc)` becomes `now or _db_now(conn)`. Docstring and comment words also changed.
  - `pipeline.py`: one comment only (1834–1836).
- **Schema:** 0129 only. It is the only migration added (diff stat).
- **Checker files changed** (`--name-status … -- packages/spine/tests evals tools scripts .github`): `M test_migrations.py` and `M test_mind_claude.py`. test_mind_claude has not landed; it is the unit's own module.
  - test_migrations: the only removed line is `for s in stripped), 106,`. The ENABLE RLS anchor `64` is untouched.
- **Callers of the spend readers.** Every product and test caller omits `now`. Product callers: `pipeline.py:1650`, `worker.py:2236`, `console_api.py:611–612`, `run_tranche.py:525`. So every reader now takes the database clock.

**(2) The 0129 migration.**
- **Read.**
  - The trigger: `send_policy_ceiling_moves_by_migration`, BEFORE UPDATE FOR EACH ROW, `WHEN (OLD.policy_key = 'ai_spend_ceiling')`, then `ENABLE ALWAYS`.
  - The function is SECURITY INVOKER. It asks `pg_has_role(current_user, <relowner of spine.send_policy>, 'MEMBER')` and raises with ERRCODE `insufficient_privilege` otherwise.
  - The collision class is in the header at lines 4–6 ("Other unlanded units also claim 0129 (STORE's, ruling 239 …) whichever lands second renumbers").
  - Measured across local refs (`git log --all --format='%h' --name-only --diff-filter=A -- 'db/migrations/0129_*'`, deduplicated by file name): 10 distinct `0129_*` file names, this one and **nine others**.
- **Fresh database.** All 129 migrations applied as `postgres` by the export's `db_util.start_db()` (worker 5023). Each drive ran in its own rolled-back transaction.
- **Catalog reads.**
  - The owner of `spine.send_policy` is `postgres`.
  - The trigger is present with `tgenabled = 'A'` (ALWAYS). The definition reads back as `… WHEN ((old.policy_key = 'ai_spend_ceiling'::text)) EXECUTE FUNCTION spine.the_spend_ceiling_moves_by_migration()`.
  - `pg_has_role('spine_app', owner, 'MEMBER')` = **False**.
  - spine_app holds UPDATE = True and INSERT = True on the table.
  - SECURITY DEFINER functions outside the system schemas: **0**.
- **The drives, verbatim:**
  - D1, as `spine_app`, `UPDATE … jsonb_set(value,'{usd_month}','1000000000') WHERE policy_key='ai_spend_ceiling'` → `REFUSED psycopg.errors.InsufficientPrivilege sqlstate=42501 message="the model-spend ceiling (send_policy ai_spend_ceiling) is ruling 255's value and moves by migration; spine_app may not change it"`.
  - D2, as `spine_app`, an `INSERT … ON CONFLICT (policy_key) DO UPDATE` raising the ceiling → the same refusal, 42501.
    - My first attempt carried a malformed value and was refused earlier, by `send_policy_value_is_typed` (23514). I corrected my probe and re-ran it on a fresh database. This is disclosed, not a finding.
  - D3, as `spine_app`, an UPDATE of `blast_radius_cap` → `OK rowcount=1`.
  - D4, `session_replication_role = replica`, then `SET LOCAL ROLE spine_app` and the ceiling UPDATE → refused, 42501, same message. ENABLE ALWAYS holds in replica mode.
  - D5, a fresh NOSUPERUSER role holding only USAGE plus SELECT/UPDATE on the table and no owner membership → refused, 42501, the message naming `door5023_nonmember`.
  - D6, the same role on `blast_radius_cap` → `OK rowcount=1`.
  - D7, a fresh **NOSUPERUSER** role granted membership in the owner role (`postgres`) → ceiling UPDATE `OK rowcount=1`. A member of the owner's role may still move it, so a migration can.
  - D8, the migrating identity itself (`postgres`) → `OK rowcount=1`.
  - D9, **the freeze switch driven through `notify/freeze.py::set_freeze`** with the connection at `SET LOCAL ROLE spine_app` (`current_user` read back as `spine_app`) → `global frozen False -> True`. The `global_send_freeze` row is still writable by the app role.
- **The anchor**, re-measured with the test's own expression: `strip_comments` and `MIGRATIONS` imported from `test_migrations`, and `sum(len(re.findall(r"ENABLE\s+ALWAYS\s+TRIGGER", s, re.IGNORECASE)))`.
  - 129 migrations → **107**.
  - Without 0129 (the `0deb5b21d` corpus) → **106**.
  - 0129 contributes 1.
  - ENABLE RLS → 64.
  - So the old expected value fails as `107 != 106`. test_migrations at the head is green (item 7).

**(3) The database clock.**
- **The code.** `_db_now` (spend.py:115–120) runs `SELECT now()` on the caller's connection and returns `.astimezone(timezone.utc)`. `_month_window` still asserts a tz-aware value.
- **The drive** reused `test_mind_claude.ClaudeCampus`'s fixtures in a subclass with one test of my own (`Ran 1 test … OK`). One beat over a fresh card (`beat errors: {}`) gave spend `0.1742309`. I then lowered the ceiling to half that spend (`_trip`, the owner path).
  - The database and process clocks agreed to within 0.001 s.
  - R1, real clocks → `True`.
  - R2, `spend.datetime` patched so the process clock reads 31 days behind (2026-09-10) → **`True`**. The patched clock was read 0 times.
  - R3, `spend.datetime` replaced by a stub whose `now()` raises → `True`. The process clock is not read at all.
  - R4, an explicit `now` 31 days behind → `False`. An explicit `now` is still honoured, and this is exactly the computation the old process-clock path made. It is why the maker's witness bites, by inference; I did not re-drive the maker's clock sabotage.
  - R5, session `TimeZone` set to +14 → `_db_now` tz = `UTC`, reached `True`.

**(4) The five widened witnesses, re-driven in the export.** For each one: the sabotage was applied by an exact one-site string replacement, test_mind_claude was run whole, and the file was restored in `finally`. After every run: "restored, sha256 equal to subject blob: True". Fixture key redacted as `<KEY>`.
- **a4** (overlay engaged→none at the pipeline merge, before the route decision, when U1's `campus_relevant is False`).
  - `FAIL: test_NO_ANSWER_the_mind_gives_LOWERS_a_TRIPWIRE … (relevant=False, emergency=True, urgency=None)` and `(relevant=False, emergency=False, urgency=None)`.
  - Both: `AssertionError: Tuples differ: ('tripwire_lexicon', 'none', 1) != ('tripwire_lexicon', 'engaged', 1)`.
  - `Ran 10 tests in 43.263s`, `FAILED (failures=2)`.
  - **Matches the maker.**
- **k1** (`print` of the key env value to stderr in `assemble_understanding`).
  - THREE_REPORTS and PROCESS_ENTRY each fail with `AssertionError: '<KEY>' unexpectedly found in '<KEY>\n'`.
  - `FAILED (failures=2)`.
  - **Matches.**
- **d1** (the provider set narrowed to `{wildcard.provider} | {routes['u1'].provider}`).
  - `FAIL: test_an_UNPRICED_first_pass_or_a_SECOND_provider_REFUSES_the_mind` at line 612 (the new u4 leg).
  - `AssertionError: ValueError not raised`.
  - `FAILED (failures=1)`.
  - **Matches.**
- **c1** (`CLAUDE_FIRST_PASS = "claude-fable-5-1"`).
  - `FAIL: test_the_CONSTANTS_are_RULING_253s_WORDS`, `AssertionError: 'claude-fable-5-1' != 'claude-haiku-5-5'`.
  - `FAILED (failures=1)`. No other test failed or errored.
  - **Matches.**
- **`main`'s `tenant_id=tenant_id` reverted.**
  - `FAIL: test_the_PROCESS_ENTRY_says_a_TRIPPED_month_ALOUD`, `AssertionError: 'understanding: spend ceiling reached — every pass abstains to a named human until the UTC month turns' not found in ['beat: {…`.
  - `FAILED (failures=1)`.
  - **Matches.**

**(5) The wordings** (exchange/PROVISIONAL_SETTINGS.md:198–203, and the pipeline comment):
- **The setter.** "Set by the hand (ruling 255; maker 4975's measurement)" in the prose, and the same in both rows' set-by column. ✓
- **The fictional-campus clause.** "both bind the fictional campus only, and a real campus's values are set with its staff and ratified by him at its seating". This matches ruling 209's words at :26. ✓
- **Per pass.** PS-104 reads "$0.7080 per pass (one understanding pass over one report; the script's line says "per report")" and "a card passed twice costs two passes". ✓
- **The interval bound.** PS-105 reads "a sleep of `BEAT_SECONDS = 30` between beats … a bound ONLY at the default `--interval`: `main` accepts `--interval 0`". ✓ The bytes agree:
  - `worker.py:2461`, `default=BEAT_SECONDS`;
  - `:2465`, the refusal only below 0;
  - `:2397`, `_sleep_unless_stopped(interval)` between beats;
  - `:597–598`, `CARDS_PER_BEAT` limits the one product pass site, `:612`.
- **Paid reviews and the per-tenant scope.** Ruling 255 is quoted exactly ("$200 per calendar month across the mind and any paid review"). The seated row is said to be "summed over the mind's `ai_runs` only and per tenant: paid reviews are not counted by code (the founder's item 27 is pending), and the per-tenant scope is a fork brought to the hand". ✓ That last clause is now out of date: see A4.
- **The pipeline comment** (1834–1836: "builds each step's call for `pairs[step][0]`, the id `model_for(step)` answers") is true of `worker.py:2218–2235,2251`. That covers both the one-model and the dispatcher branch. ✓

**(6) The entry** (CHECKER_CHANGES.md, `## 32`), line by line:
- **Heading.** The previous last entry is 31, so 32 is next, marked provisional. ✓
- **Round-1 account.** Both doors signed SAFE. ✓
- **The one existing checker.** The anchor `106 → 107` sits inside `test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING`, and the RLS anchor and the rest are unchanged. ✓
  - **The anchor's three prose places:** `_WEAKENING`'s note (+4 lines at ~1358), the docstring (+7 lines at ~1722), and the code comment above the assertion (+2 lines at ~1740). With the assertion line itself, 14 added and 1 removed equals the numstat. ✓
- **Added witness assertions.** Every added assertion it lists is verbatim against the diff. ✓
- **The replaced floor test's removed assertions** — the old test's assertions, verbatim from the diff:
  1. `self.assertEqual(out["errors"], {})`
  2. `self.assertIn((card, "u1", HAIKU, True), double.seen, "the mind was never asked, so it lowered nothing")`
  3. `self.assertFalse(runs["u1"]["emergency_like"])`
  4. `self.assertEqual(runs["u4"]["urgency"], "routine")`
  5. `self.assertEqual(self._lane(card)[:2] + self._lane(card)[4:], ("tripwire_lexicon", "engaged", 1), "the mind's 'normal' lowered the lexicon's verdict")`
  - The entry quotes 2–4 (messages elided). It names 5 as "its lane assertion" without quoting it. It lists 1 only as carried into the new test ("per beat"). See A2.
  - Its carriage claims hold:
    - 3–5 are the sweep's `(True, False, "routine")` case;
    - u1→HAIKU and the `x-api-key` flag stay asserted by THREE_REPORTS (test_mind_claude.py:366–376 and :413), whose emergency card is itself a lexicon tripwire (lane `tripwire_lexicon`).
- **Product and schema.** The paragraph is true to the bytes driven in (2) and (3).
- **"Why".** Lists door 5001's A1/A3/A4/A5/A7/A8/A13 and door 5000's A3/A7. ✓
- **Controls.** The five I re-drove match their quoted messages. A8-before-0129, the WHEN-dropped guard and A7's clock revert were not re-driven (not in my item 4). The anchor red follows from 107 above.
- **The doors owed:**
  - "one ordinary door over `4bd25e830..` the entry's commit" (see A3);
  - "one door charged only with the bypass question over the anchor move and every replaced or widened assertion";
  - "0129 is a schema act and its door reads the trigger against 0116's ruled reach".
  - **This door covered the ordinary delta.** It read 0129 against 0116's reach: test_access_matrix is green, and D3/D6/D9 show the other rows still writable. **It was not briefed as the bypass-only door.** That door is still owed unless the hand designates otherwise.
- **The revert order** is newest first, and the rule that `0842db408` must never be reverted before `415115983` points the right way (the map counts 129).

**(7) Modules.** Each ran once, one per shell call, against the subject worktree with `SPINE_TEST_WORKER=5023`. All exit 0. The figures are the `Ran N tests in Ts` lines:

| module | tests | time | result |
|---|---|---|---|
| test_mind_claude | 10 | 47.239 s | OK |
| test_model_routing | 17 | 44.792 s | OK |
| test_living_loop | 20 | 70.499 s | OK |
| test_access_matrix | 6 | 33.467 s | OK (container removed) |
| test_migrations | 10 | 0.512 s | OK |
| test_schema_immutability | 5 | 27.651 s | OK |
| test_spend (not run by the maker) | 11 | 23.805 s | OK |
| test_provider | 12 | 21.617 s | OK |
| test_console (not run by the maker) | 54 | 20.387 s | OK |
| test_tenancy_guard | 11 | 19.520 s | OK |
| test_suite_integrity | 6 | 38.956 s | OK |
| test_fictional_register | 13 | 11.940 s | OK |

12 modules, 175 tests in all. `python3 -P tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0. Its root is file-relative (`archmap.py:43`), so it checked the subject.

**(8) Person-data.** `packages.spine.pii.non_fictional_pii` was applied to every added line of `git diff -U0 0deb5b21d 6a9549d27` ("added" = starts `+`, not `+++`).
- **324 lines**, equal to the numstat sum.
- Lines with non-fictional person-data kinds: **0**. The joined text: `[]`.
- A key-shape grep over the same lines (`sk-ant-`, `sk-…`, `AKIA…`, `fw_…`, `-----BEGIN`): 0.

## BLOCKING

**None.**

## Advisory

- **A1. 0129 binds only when the deployment's connection is `spine_app`.**
  - The tree's own record says the shipped connection is a superuser via `SPINE_DATABASE_URL` (`0116_the_role_that_rls_binds.sql:4–6`; `worker.py:383–394`, "superuser via SPINE_DATABASE_URL").
  - A superuser is a member of every role, so on that connection the guard passes, just as RLS is inert there. Not driven on a deployment.
  - The header says "the runtime that spends against it must not be able to raise it". That holds once Gate A swaps the connection.
  - Suggest one header sentence saying so.
- **A2. The entry's removed-assertion list is not wholly verbatim.**
  - The old lane assertion appears as "its lane assertion". Its text is item 5 in (6) above.
  - `self.assertEqual(out["errors"], {})` was removed with the old test and reappears unchanged in the new one. It is listed only as new.
  - Low stakes, because the replaced test is the unit's own unlanded round-1 test. But the brief and the register's practice (e.g. entry 29) quote verbatim.
- **A3. "one ordinary door over `4bd25e830..` the entry's commit" excludes `4bd25e830` itself** in git's `A..B` notation, and that commit holds the witnesses. Write `0deb5b21d..6a9549d27`, or "4bd25e830 through the entry's commit, inclusive".
- **A4. Wording that time has moved.**
  - **The per-tenant clause.** PROVISIONAL_SETTINGS:198 still calls the per-tenant scope "a fork brought to the hand". The hand decided it at 17:22 (STATE-2026-10-11.md:471–473): per tenant while one tenant runs, and the insert-only ledger (SPEND-2) before a second tenant. The adopting hand should name that decision.
  - **The setter.** "Set by the hand" was written by the maker before adoption. The hand confirms it when it adopts.
  - **Polish.** The pipeline comment's re-wrap leaves a short line ("compares the request to the answer and", pipeline.py:1836).
  - **"One dated re-measure line each".** The entry says this of test_migrations, but the three notes are 4-, 7- and 2-line blocks.
- **A5. Collision class, measured.** Nine other `0129_*` names sit in local refs (command in item 2). Whichever lands second renumbers. That moves the file name, `ARCHITECTURE_MAP.md`'s row and the corpus anchor again. The anchor's *value* moves only if the other unit adds ALWAYS statements.
- **A6. The new floor test asserts only `(card, "u1") in asked`.** It no longer asserts the model or the key-header flag per tripwire card. THREE_REPORTS carries both for its own three cards. I found no sabotage that separates them (model choice precedes U1's answer). That is reasoning, not a drive.

## Could not verify

- **Name resolution inside 0129's function body.** Whether the trigger body holds up under name resolution was not examined by this door. The body names `pg_class` and `pg_has_role` unqualified, while `0009_anchor_resolution.sql:27–34` records the house rule that guard bodies schema-qualify every name. A schema-security door should take this before landing. My SAFE rests only on the drives above.
- **Sabotages not re-driven** (outside my item 4): the maker's A8-before-0129 red, the WHEN-dropped guard and the A7 clock revert. For A7, R4 shows by inference that the old path gives `False`.
- **The bypass-only door's enumeration** (every check before and after) was not my mandate.
- **Modules not run.**
  - test_health_seam reads the console's spend fields and is not in my list.
  - test_pipeline and the db-apply harness were not run.
  - The full oracle, `scripts/land.sh` and CI on Python 3.12 were not run (the never-line). Local is 3.14.3.
- **0129 under `db/apply_harness.py`'s definer and pin checks.** Not run. The catalog shows 0 SECURITY DEFINER functions after 0129.
- **The production migrating identity** (who owns `spine.send_policy` outside the test harness, where it is `postgres`). Not established.
- **Disclosures, my own slips:**
  - One `cd` into my scratch tools directory in a command chain; it took (exit 0).
  - The first D2 probe was malformed (above).
  - The fixture key appeared only in scratch output files, which are deleted, and is redacted everywhere above.

SAFE
