*Saved verbatim by the orchestrating hand from door 5101's SubagentHandback message (DOOR-STAGING1-a: the ordinary door over STAGING-1, `a2eed0dfb..b394962ed` on `claude/staging1-5100`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:55 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5101: ordinary door over STAGING-1 (maker 5100), branch `claude/staging1-5100`, delta `a2eed0dfb..b394962ed` (12 commits)

I am Claude Opus 5.5, worker id 5101. I built none of this unit. This door is report-only: I edited, committed, pushed and fetched nothing, ran no `gh`, and spawned no agent. The harness refuses report-file writes, so this text is the report.

**Clock** (the local machine clock, IST, read with `date`):
- Opened `Tue Oct 13 02:15:33 IST 2026` (`Mon Oct 12 20:45:33 UTC 2026`).
- Closed `Tue Oct 13 02:50:00 IST 2026`.

**State at start and at close** (all reads with `--no-optional-locks`):
- **The maker's worktree W** (`/Users/deepankerseth/Work/.libration-platform-worktrees/staging1-5100`):
  - At start: HEAD `b394962ed489bcd53307d6f27747f59d53760e64`, branch `claude/staging1-5100`, porcelain `0`.
  - At close: the same HEAD, porcelain `0`.
- **The hand's tree H**:
  - HEAD `a2eed0dfb42a3416b5ef437168285d245d555c81`, equal to `main`, at both start and close.
  - Porcelain at close: ` M session/HANDOFF_LOG.md`, `?? exchange/FLOOR-ENUMERATIONS.md`, `?? exchange/RULINGS_2026-10-11.md`, `?? exchange/RULINGS_2026-10-13.md`, `?? exchange/SHEET-DRAFTS.md`, `?? exchange/digests/cost-ledger-2026-10-11.md`, `?? exchange/session-2026-10-11-claude/`.
  - `SHEET-DRAFTS.md` is not in the session-start snapshot. It was already present at my first porcelain read of H (about 02:38). I wrote nothing in H, so it is the hand's.

**The export.** `git archive b394962ed -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' | tar -x` gave pipestatus `0 0`.
- `ls` of the three walled directories in the export: "No such file or directory" ×3.
- A `find` for `*DOSSIER*`, `crucible/ANSWERS*` and `.env`: `0`.
- The indexed copy is a `cp -R` of the export, then `git init` and `git add -A`: 1757 files. That equals the tip's `ls-tree` file count with the walled prefixes filtered out by name.

### Evidence, by mandate item

**1. The guard, read whole and driven live**

I read `db/migrations/0129_a_staged_event_is_kept.sql` whole (142 lines, sha256/16 `4a0ac2953f4fc87d`, equal to the harness's `sha reconciled 4a0ac2953f4f…`). The function is at lines 112–126 and the two triggers with ENABLE ALWAYS at 128–137.

I drove it with my own script, not the maker's witness: `SPINE_TEST_WORKER=5101 python3 -B -P scratchpad/5101/tools/probe_live.py <export>`.
- It runs on real PostgreSQL in container `spine-intake-test-pg-5101`, through the export's `db_util.start_db()` (129 migrations applied with psql in order). Result: exit 0, `PROBES 126`.
- **The 126 lines are** 8 catalogue and privilege readings + 109 single-statement attempts + 9 fold and end-to-end readings.
  - Each attempt runs in a savepoint inside a transaction that is rolled back.
  - The attempts split into **15 ADMITTED + 94 REFUSED**.
  - The 94 refusals split into 63 `staging_rows_are_kept` (23514) + 6 `staging_never_truncated` (23514) + 18 `eh_proof_immutable` (23514) + 7 privilege (42501).
  - Command for the split: `grep -c` over `out/probe_live.txt`.
- **The catalogue.** Triggers on `spine.event_staging`, in name order:
  - `eh_existing_fact_mirror` (AFTER INSERT)
  - `eh_staging_guard`
  - `eh_staging_no_truncate`
  - `staging_never_truncated` (`BEFORE TRUNCATE … FOR EACH STATEMENT`)
  - `staging_rows_are_kept` (`BEFORE DELETE OR UPDATE … FOR EACH ROW`)

  All five read `enabled=A`. `staged rows at start 0`. `spine_app`'s privileges on the table, SELECT/INSERT/UPDATE/DELETE/TRUNCATE: `(True, True, True, False, False)`.
- **An ordinary row, both roles, unfolded and folded.** Each of these was `REFUSED 23514 constraint=staging_rows_are_kept`:
  - rewrites of `literal`, the payload body, the payload's `_actor`, `card_id` (to a new uuid, and to NULL), `created_at` moved by one microsecond, `staging_seq`, `staging_id` and `tenant_id`;
  - two no-ops: `folded = folded` and `payload = payload`.
- **The flip.**
  - The flip false → true: `ADMITTED rowcount=1` for both roles.
  - The un-flip true → false, and the re-flip true → true: refused by that name.
  - The flip plus a respelling (`1.0` → `1.00`), plus `created_at` moved, or plus `literal` changed: refused by that name.
  - The flip plus `payload || '{}'` (no stored change): admitted.
- **DELETE.**
  - Owner: `REFUSED 23514 constraint=staging_rows_are_kept`, unfolded and folded.
  - `spine_app`: `REFUSED 42501 … permission denied for table event_staging`.
- **TRUNCATE.**
  - Owner: `REFUSED 23514 constraint=staging_never_truncated` in five cases: rows staged, no rows visible, `TRUNCATE ONLY`, no tenant set, and a foreign tenant set.
  - `spine_app`: 42501.
- **Replica mode.** As the owner, under `SET LOCAL session_replication_role = replica`: the rewrite and DELETE were refused by `staging_rows_are_kept`, and TRUNCATE by `staging_never_truncated`.
- **A 0127-guarded row.** I seated it the lawful way, by an artifact INSERT as `spine_app`.
  - Every changing rewrite was refused `eh_proof_immutable`: 7 per role.
  - The owner's DELETE and TRUNCATE: `eh_proof_immutable`.
  - The un-flip, for both roles: `eh_proof_immutable`.
  - `spine_app`'s DELETE: 42501.
  - The fold's flip: `ADMITTED rowcount=1` for both roles.
  - The firing order holds. The one exception is a no-op (see A4).
- **INSERT.** A lawful INSERT was `ADMITTED rowcount=1` for both roles.
- **The fold as `spine_app`.** `fold_staging` returned `{'sealed': 1, 'quarantined': 1}`, and both rows read folded `[True, True]`. Afterwards a rewrite of the folded-and-sealed row and of the folded-and-quarantined row were both refused by `staging_rows_are_kept`, so the read model is kept.
- **The header's ceilings, measured.**
  - A forged or backdated INSERT: `ADMITTED` for both roles.
  - The hide: a writer's own flip was `ADMITTED`, and the fold then returned `{'sealed': 0, 'quarantined': 0}`.
  - The owner's (superuser's) `ALTER TABLE … DISABLE TRIGGER staging_rows_are_kept` was `ADMITTED`, then DELETE was `ADMITTED rowcount=1` (rolled back).
  - `spine_app`'s DISABLE TRIGGER: `REFUSED 42501 … must be owner of table event_staging`.
  - `spine_app` holds INSERT on `spine.events` and UPDATE on `chain_state`: `(True, True)`.
- **End to end, committed on the throwaway database.**
  - I staged a row as `spine_app`. `fold_staging` as `spine_app` on a second connection returned `{'sealed': 1, 'quarantined': 0}`.
  - A third connection reads `spine.events` as `[(1, 'notice.drafted', 'door-5101', True)]`: seq, literal, actor_ref, and the presence of `row_hash`. The staged copy reads `(True,)`.
  - A `spine_app` rewrite of that committed folded row was `REFUSED 23514 constraint=staging_rows_are_kept`.

**2. Over-reach**

- **A wrap-safe scan** (`tools/scan_writes.py`). It joins string-literal seams, then looks for UPDATE, DELETE FROM, TRUNCATE, MERGE, COPY and ALTER TABLE before every `event_staging`, over every `.py/.sql/.sh/.ts/.tsx/.js` outside the walls.
  - The only production non-INSERT writes are `packages/spine/store/fold.py`'s two `SET folded = true` (lines 480 and 506).
  - Every other hit is a test witness (`test_staging_kept`, `test_schema_immutability`, and `test_governed_handoff:1255`'s 0127 probe), an apply-harness probe, DDL, or a record.
  - There is no production DELETE or TRUNCATE.
- **Loops over table names.** 8 bare table-name literals feed loops; all are SELECT reads (`test_disposition_preflight:171`, `test_reassess_identity:275`, `test_governed_handoff:2580`, `test_living_candidate:225`, `test_confession:420`, `test_console:872`, `test_schema_immutability` ×2).
- **Other routes in.**
  - No staging INSERT carries ON CONFLICT (`tools/scan_upsert.py`: none).
  - No FK references the table, and its own two FKs are NO ACTION (`0002:158`, `:160`), so there is no cascade path.
  - No `TRUNCATE … CASCADE` reaches it.
- **No lawful double flip.** The fold locks `chain_state FOR UPDATE` (`fold.py:248-250`) before it selects `folded = false` (`:346-350`), so no lawful writer flips a row twice.
- **Journeys 1–5 and `test_living_loop` are green** (item 5). A grep for `staging_rows_are_kept|staging_never_truncated|CheckViolation` over all 22 module captures matched 0 files.

**3. The seven cleanup sites**

Assertions counted by AST (`tools/astcount.py`: calls named `assert*` or `fail`; test methods; bare `assert`), `a2eed0dfb` → `b394962ed`:

| module | assertions | tests | bare `assert` | per-kind diff |
|---|---|---|---|---|
| test_console | 171→171 | 54→54 | 0→0 | none |
| test_console_quarantine | 119→119 | 25→25 | 0→0 | none |
| test_damper | 162→162 | 57→57 | 0→0 | none |
| test_human_act_actor | 44→44 | 10→10 | 0→0 | none |
| test_drain_worker | 30→30 | 14→14 | 0→0 | none |
| test_api | 86→86 | 23→23 | 0→0 | none |
| test_migrations | 34→34 | 10→10 | 0→0 | none |
| test_schema_immutability | 14→16 | 5→6 | 0→0 | assertEqual +2 |

- **No assertion removed.** The whole delta removes 22 lines (`git diff --no-renames … | grep -E '^-[^-]'`). None is an assertion call. The anchor's `106` → `108` inside its `assertEqual` is the sanctioned move.
- **No `DISABLE TRIGGER` in executable code.** The added lines that mention it are comments and record text. The only new `session_replication_role` is the new census leg's replica probe, which strengthens the check.
- **`test_damper` still witnesses what it witnessed.**
  - The mark is `coalesce(max(staging_seq),0)` for T, taken just before `drain_overflow`.
  - `staging_seq` is `bigserial NOT NULL` (`0096:95-96`), and the test writes nothing to staging before its drain.
  - So `literal='report.received' AND staging_seq > mark` is exactly the drain's rows, the population the old `setUp` DELETE gave. `len(rows)==1` still catches 0 and 2.
- **`test_console`'s banner still witnesses what it witnessed.**
  - It uses its own tenant: slug `named-banner-campus`, distinct from `banner-campus` and `second-campus`, and slug is UNIQUE (`0001:35`).
  - The tripwire card carries no pipeline event, so it is `not_run`, not `raw_degraded`.
  - The banner is `bool_or(assist_state = 'raw_degraded') OVER ()` (`console/queue.py:102`). So page one (`limit=1`, the tripwire card) can carry the banner only through the whole-queue window.
  - `truncated` and `assertNotIn(degraded, page one)` still guard against a vacuous pass. The T2 "not a constant" leg is unchanged.
  - The old DELETE existed only to clean the shared T1; the degraded row no longer touches T1.
- **The other sites.**
  - `test_console_quarantine`: its staging reads key on `quarantine_id` (`:901-903`, `:905-913`) or on the card (`:1037-1039`).
  - `test_api`: its staging reads key on `card_id`, and `_intake_rows` is a before/after delta.
  - `test_drain_worker`: reads no staging.
  - `test_human_act_actor`: it folds leftovers in `setUp`, so each test's `fold_staging == {…}` counts stay that test's own. `card_free_seals()` (`:617-620`) is an exact-list equality and would turn red if a leftover entered its population.

**4. The record**

- **The header against the bytes.**
  - Every "holds" claim was driven above.
  - The order claim: driven for 0127. AC-10's names `resend_seal_immutable` and `resend_seal_no_truncate` are confirmed at `b53f41209` (read-only `git show`), and they sort before `staging_…`.
  - The primary-key claim: `0001:19`, `version text PRIMARY KEY`.
  - The ceilings were measured as in item 1.
  - **One sentence is false** (A1). One claim is now stale (A2).
- **Register entry 32.** `exchange/CHECKER_CHANGES.md` is `+33 −0` (numstat), so it is append-only. Record (d) is present. The F6 corrections match the bytes:
  - `0116:29-31` is verbatim.
  - `0013:31-33` is verbatim.
  - 0013's second phrase, "nothing is ever deleted from this table", sits at `0013:71-73`. It is cited as `:70-72`, carried from 5099's F6.
  - `fix_plan.md:6423-6425` is verbatim.
- **The renumber's reason is named plainly:** "The reason is the hand's brief error, which the hand's round-2 message names as such". The header's lines 14-16 say the same.
- **The earlier messages stand as written.** `git log --grep=0131 a2eed0dfb..b394962ed` lists the eight commits the maker named, plus the two round-2 commits. History is linear: 0 merges, and `f4d04d383` and `a2eed0dfb` are both ancestors of the tip.
- **The revert line.** `git rev-list a2eed0dfb..b394962ed` equals the round-2 report's revert list exactly, 12 commits, newest first. The entry's revert bullet plus its range-form correction covers them.

**5. Modules and other checks**

Each module ran once, from the export (the indexed copy for two), with `SPINE_TEST_WORKER=5101 PYTHONPATH=<export> python3 -B -P -m unittest packages.spine.tests.<module>`, one per shell call. Result lines verbatim:

- `test_staging_kept`: `Ran 6 tests in 18.501s` / `OK`
- `test_schema_immutability`: `Ran 6 tests in 19.255s` / `OK`
- `test_migrations`: `Ran 10 tests in 0.485s` / `OK`
- `test_migration_release`: `Ran 18 tests in 38.726s` / `OK`
- `test_console`: `Ran 54 tests in 19.010s` / `OK`
- `test_console_quarantine`: `Ran 25 tests in 22.313s` / `OK`
- `test_damper`: `Ran 57 tests in 23.578s` / `OK`
- `test_human_act_actor`: `Ran 10 tests in 18.483s` / `OK`
- `test_drain_worker`: `Ran 14 tests in 23.557s` / `OK`
- `test_api`: `Ran 23 tests in 48.963s` / `OK`
- `test_governed_handoff`: `Ran 91 tests in 727.812s` / `OK`
- `test_rls_probe`: `Ran 5 tests in 21.649s` / `OK`
- `test_tenancy_guard`: `Ran 11 tests in 22.208s` / `OK`
- `test_suite_integrity`: `Ran 6 tests in 46.899s` / `OK`
- `test_fictional_register` (indexed copy): `Ran 13 tests in 13.849s` / `OK`
- `test_stranger` (indexed copy): `Ran 34 tests in 6.134s` / `OK`
- journey 1: `Ran 1 test in 61.039s` / `OK`
- journey 2: `Ran 1 test in 48.721s` / `OK`
- journey 3: `Ran 1 test in 47.869s` / `OK`
- journey 4: `Ran 1 test in 38.753s` / `OK`
- journey 5: `Ran 1 test in 27.551s` / `OK`
- `test_living_loop`: `Ran 20 tests in 47.222s` / `OK`

In total: **22 modules, 408 tests, all OK** (`awk` over the 22 captures: `modules=22 tests=408`).

- **The apply harness.**
  - Its container name is a module constant, `CONTAINER = "spine-scratch-pg"` (`db/apply_harness.py:109`), with no port mapping and no worker id. So I ran it as `python3 -I -B -c "…import apply_harness as h; h.CONTAINER='spine-scratch-pg-5101'; raise SystemExit(h.main())" <export>/db`.
  - Result: exit 0, 129 `• applied` lines, `• applied 0129_a_staged_event_is_kept.sql · sha reconciled 4a0ac2953f4f…`, the `• 0129: a staged event is kept — …` line, and `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.
- **The map.** `python3 -B -P <export>/tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **The person-data guard.** `packages/spine/pii.py`'s `non_fictional_pii` over every added line of `a2eed0dfb..b394962ed`, one `git diff --no-renames --text -U0` per path (`tools/piiscan.py`), printed `paths=13 added_lines=698 hits=0`. 698 equals the numstat total of added lines. Controls: a look-alike domain gives `['email']`; `example.edu` plus `555-0142` gives `[]`.

## BLOCKING

**None.**

## Advisory

- **A1. A sentence in the migration header and in the witness's docstring is false, and the migration header cannot be corrected once it lands.** `0129_a_staged_event_is_kept.sql:35-38` and `test_staging_kept.py:4-6` describe the staged copy's readers as "seventeen production read lines and six migrations' views, none filtering on `folded`". Two of the seventeen do filter.
  - `packages/spine/worker.py:924-926`: `… FROM spine.event_staging s WHERE … AND s.literal = %s AND NOT s.folded)`.
  - `packages/spine/notify/correction.py:383-385`: `… FROM spine.event_staging WHERE … AND literal = 'correction.issued' AND NOT folded`.
  - Both lines are in 5099's own list of seventeen (`worker.py:924`, `notify/correction.py:383`). 5099 wrote only "Neither filters on folded", and that about two examples (`workorder/store.py:49`, `ride_back.py:327`). The quantifier was widened in the relay.
  - The six views hold: a grep for `\bfolded\b` over 0018, 0022, 0025, 0026, 0038 and 0113 returned nothing. The conclusion still stands: the staged copy is a read model after the fold.
  - Cure: correct the phrase while the number is provisional, for example "most not filtering on `folded`; `worker.py`'s re-entry probe and `correction.py`'s pending-correction read do".
  - Not behaviour or security, so this is advisory under this brief. A records door may weigh it more heavily.
- **A2. Decision 1 is answered, but the header and entry 32 still call it open.** The header's lines 82-84 say "Whether E5.4's 'proof-bearing' reaches a staged row is the founder's (item 52, decision 1)". Entry 32 says the same.
  - Ruling 262 was recorded at 02:07 IST 2026-10-13, after round 2 closed at 01:54. It confirms that permanence begins at the fold ("The record's reading stands"). It also commits decisions 2 and 3 (the fold's own role, the chain closed to the app role, and DISABLE TRIGGER refused to non-superusers) as a hardening before the first real campus.
  - The ceilings' "Upgrade: … the founder's (item 52, decision 2 / 3)" lines are now ruled work, not open questions. The landing should cite ruling 262 before the header becomes immutable. The maker could not have known it.
- **A3. A writer's flip that lands mid-fold now aborts that tenant's whole fold for one beat, where before it was sealed.** I drove this with the same script: I wrapped `fold._canonical` so that a second autocommit `spine_app` connection flips the row after the fold's SELECT and before its seal UPDATE.
  - Verbatim: `[race] fold result when a writer flips mid-fold  RAISED 23514 staging_rows_are_kept`, `[race] events carrying the raced row afterwards  0`, `[race] next fold (clean beat)  {'sealed': 0, 'quarantined': 0}`.
  - Mechanism: the UPDATE at `fold.py:480` re-reads the committed row (OLD.folded true) and is refused. The poison path's UPDATE at `:506` is refused too. The exception leaves `fold_staging`, so every row in that tenant's batch rolls back.
  - `worker.beat` keeps the beat going (`worker.py:1741-1742`, `out["errors"][name] = …`), and the batch re-folds on the next beat.
  - On main, by reading only (not driven), the true → true UPDATE was admitted and the raced row was sealed. So the race used to defeat the hide; now it completes the hide and leaves a named error line.
  - This sits inside the header's named "hide" ceiling, and no lawful writer can cause it. Worth one clause in that ceiling. The `events.staging_id` upgrade closes both.
- **A4. "0127's rows keep 0127's names" holds for every change, but not for a no-op.**
  - `[0127 row, spine_app] rewrite card_id -> NULL  REFUSED 23514 constraint=staging_rows_are_kept`, and the same for the owner. The artifact fact is card-free, so this is a no-op.
  - 0127's guard refuses only `IS DISTINCT FROM` changes and admits no-ops; 0129 then refuses the no-op under its own name.
  - Every changing rewrite, the DELETE, the TRUNCATE and both un-flips kept `eh_proof_immutable`. The witness's REWRITES all change values, so its `name=EH` assertions are sound. Informational only.
- **A5. The combined tree with HARDENER-1 and AC-10 is untested.** Both siblings key 0129.
  - The maker flagged that two `"0129"` keys in `ALLOWED_WEAKENINGS` would silently keep only the last.
  - AC-10's `test_ac10_crash_replay.py:1112` expects `resend_seal_immutable` on the owner's TRUNCATE, with T1 set. That trigger fires before `staging_never_truncated` by name. With another tenant or no tenant set, AC-10's EXISTS read is blinded by RLS and 0129 refuses instead, under its own name. AC-10's witness does not probe that change of name.
  - A line grep at `b53f41209` (tests and records excluded) finds AC-10's production staging writes are only the fold's two flips.
  - The ALWAYS anchor must be re-measured at integration: 108 here, and 109 on AC-10's tip according to door 5075 by way of 5099.

## Could not verify

- **A non-superuser table owner.** "Answers item 52's decision 3 for TRUNCATE without a SECURITY DEFINER" was measured only as the superuser owner, with no tenant set and with a foreign tenant set. For a non-superuser owner it holds by reading: the TRUNCATE branch reads no table.
- **`spine_app`'s direct chain write.** The ceiling (a hash-correct INSERT into `spine.events` plus a `chain_state` advance) was measured as privilege only, `(True, True)`. I did not drive the insert.
- **The maker's red-first and sabotage claims.** I did not re-drive `FAILED (failures=34)` on main, the harness red over main's schema, the census red without 0129, or sabotages S1–S6. My brief names no sabotage or red run.
- **The interpreter and the database version.** Everything ran on local Python 3.14.3, psycopg 3.3.4, and the image `pgvector/pgvector:pg18`, whose tag floats. CI's Python 3.12 is a different oracle.
- **The renumbered combined tree** with HARDENER-1 and AC-10: not built, not run.
- **Errors caught silently.** That no product path catches a guard refusal without printing it was not established. The captures name neither trigger, but I did not inspect beat `errors` dicts inside every test.
- **The bypass question (ruling 64(b))** is door 5102's, and I did not answer it.

**Disclosures.**
- **No walled path was opened.** All reads were from the export.
  - One tip `ls-tree` listed names only, with the walled prefixes filtered out, to count files.
  - Read-only `git show` and `git grep` (with exclusion pathspecs) of `b53f41209` and `0a8bbce92` printed only `evidence/`, `packages/` and `db/` paths.
  - I grep-read two of maker 5100's scratch captures (`imm-green.txt`, `final-imm.txt`) to source a timing figure. They differ (18.005s, 18.944s), and both are real captures. I did not raise it.
- **One convention slip.** `cd <scratch>/out; for f in m-*.txt; …` is a `cd` in a command chain. It was read-only, in my own scratch, with no consequence.
- **One failed run.** The first live-probe run used `python3 -I` and died on `ModuleNotFoundError: No module named 'psycopg'` before any container started. I re-ran it with `-B -P`.
- **Containers.** I used `spine-intake-test-pg-5101` (removed by each module's `stop_db` and by the probe's `finally`) and `spine-scratch-pg-5101` (removed by the harness's `finally`). At close, `docker ps -a … | grep -c 5101` gave `0`. I touched no other worker's container.
- **Scratch at close.** The export and the indexed copy are deleted. Kept under `scratchpad/5101/`:
  - `tools/`: `probe_live.py`, `scan_writes.py`, `scan_upsert.py`, `astcount.py`, `piiscan.py`.
  - `out/`: `probe_live.txt`, `scan_writes.txt`, `harness.txt`, and `m-*.txt` (22 captures).

SAFE
