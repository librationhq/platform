# DOOR-S4-a: ordinary door over the STORE gate cures (worker 4874)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

Door 4874, Opus 5.5. Report only: I edited nothing in W, pushed nothing and fetched nothing. Clock: `date`, IST, 05:24 to 05:43. Container `spine-intake-test-pg-4874`: the harness's `finally` or each test's teardown removed it after every run, and at 05:43:04 `docker ps -a | grep -c 4874` printed 0. W: `git status --porcelain` printed 0 lines and HEAD is `758fb6b9e302bc1832f8048e1553d74af3fcc25c`. Scratch is `…/scratchpad/4874/`. That holds the exports `base` (d1f0cba2d), `c3` (7d190948a) and `tipx` (758fb6b9e), made with `git archive` with the three walled paths excluded. A `find` for `*DOSSIER*`, `crucible/ANSWERS*` and `.env` printed 0 in each export. Interpreter: Python 3.14.3 (CI uses 3.12; not the same oracle).

**Report file not saved.** My operating instructions forbid a sub-agent writing report `.md` files, so I did not write `…/store/DOOR-S4-a-ordinary.md`. This text is the report, for the root to save.

## 1 · The delta
- **Commits and numstat.** `git log --oneline d1f0cba2d..HEAD` lists the five commits as stated. `git diff --numstat d1f0cba2d 758fb6b9e` prints: `18 4 db/apply_harness.py`, `69 0 …/AUTHORITY-REPIN.md`, `17 4 …/authority.py`, `72 5 …/test_migrations.py`.
- **Digests at the tip.** sha256 is `1765fe09…cfbe5f`, `c2edd67d…5730e`, `4bfdc002…4645a` and `ac5725c9…a06be`, as stated.
- **Ancestry.** `a2eed0dfb` is an ancestor of `d1f0cba2d` (exit 0). `rev-list --count` gives 8.
- **Migrations untouched.** `git diff --quiet d1f0cba2d 758fb6b9e -- db/migrations/` printed `migrations-diff-exit=0`.
- **No sealed path.** `tools/session.py`'s `SEALED` list (read with `ast`) contains none of the four paths. No root canon file and no file under `evals/` changed. I found no pin in `evals/`/`tools/` naming these files.
- **The harness diff, read whole.**
  - The named throw and lift (`apply_harness.py:2383-2389`) go from `user="postgres"` to `user="spine_app", tenant=TENANT`.
  - `tenant=TENANT` is added at `:2421`, `:2432` and `:2506`.
  - A 13-line comment is added at `:2370-2382`. Nothing else changes.
- **Measured by parser, base against tip.**
  - `named=` strings: 118 and 118, digest `f7528518…` in both.
  - `assert` lines: 72 and 72, `9e48c854…` in both.
  - Role literals: `postgres` 58→57, `spine_app` 107→108.
  - `tenant=TENANT`: 157→161.

## 2 · The gate (4862's `run_gate.py` method; the root is an argument; `ah.CONTAINER = db_util.CONTAINER`; the tree is not edited)
**(a) Base export**, 05:24:20–05:24:56, `gate-exit=1`, 129 `• applied`. stderr, verbatim:
```
✗ psql failed (as postgres):
SET app.freeze_actor = 'harness';SET app.freeze_reason = 'probe: the bind is real';UPDATE spine.send_policy SET value = '{"frozen": true}' WHERE policy_key = 'global_send_freeze';UPDATE spine.send_pol
psql:<stdin>:1: ERROR:  ACT1 refusal
DETAIL:  CONTEXT_INVALID
CONTEXT:  PL/pgSQL function activation.invalidate_owned_source() line 17 at RAISE
```
**(b) 7d190948a export**, 05:25:04–05:25:40, `gate-exit=1`, 129 applied:
```
✗ EMPTY WITNESS: refusal came from something other than 'this switch is already where you are putting it' (as postgres):
psql:<stdin>:1: ERROR:  ACT1 refusal
DETAIL:  CONTEXT_INVALID
CONTEXT:  PL/pgSQL function activation.invalidate_owned_source() line 17 at RAISE
```
**(c) Tip, in W**, 05:25:47–05:26:46, `gate-exit=0`.
- stdout has 169 lines and 129 `• applied` lines; line 129 is `• applied 0129_notification_activation_store.sql · sha reconciled 93465f2498a9…`.
- The last line is `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.
- My stdout is **byte-identical** to the maker's `gate-c1c.stdout`: `cmp=0`, both sha256 `94616793a83e241059ee98da2af22e42879c2ccebcb6cfbab1f1838bac8c21ac`.

Line 131 (admission), verbatim:
```
• definer: admitted exactly one, activation.invalidate_owned_source() RETURNS pg_catalog.trigger, oid 19261, owner spine_activation_invalidator, body sha256 ef313536288e4a259771929a2a57a9335b083ed791b0fe8d0eab193451e460f8 (5231 B). Q92 R2: D1, D2, D3 within its stated universe, D4 shape and attachments, D5, and D6's catalogue half held at this snapshot. D4's RLS clause is step 3's (ENABLE/FORCE RLS and a policy, held above) and step 3b's policy check (the exact tenant USING/WITH CHECK, next; it refuses the run if it fails). D6 behaviour and the named ceilings are the native witness's: spine_app outside activation; sequences and MAINTAIN; table and sequence defaults; EXECUTE outside activation; roles beyond the four principals. Every other user definer stays refused
```
Line 132 (native values), verbatim:
```
  native values to confirm: hook proconfig ['search_path=pg_catalog, pg_temp']; regprocedure activation.bundle_bytes_v1(activation.notice_bundles); CHECK texts ['CHECK ((singleton = 1))', 'CHECK ((epoch >= 0))', 'CHECK (activation_lock_guard)', 'CHECK ((source_epoch >= 0))', 'CHECK ((authority_revision >= 0))', 'CHECK ((octet_length(last_act_digest) = 32))', 'CHECK (activation_lock_guard)', 'CHECK ((((authority_revision = 0) AND (last_act_id IS NULL) AND (last_act_digest IS NULL)) OR ((authority_revision > 0) AND (last_act_id IS NOT NULL) AND (last_act_digest IS NOT NULL))))']; format_type ['activation.global_source_epoch.singleton smallint', 'activation.global_source_epoch.epoch bigint', 'activation.global_source_epoch.activation_lock_guard boolean', 'activation.campus_control.tenant_id uuid', 'activation.campus_control.source_epoch bigint', 'activation.campus_control.authority_revision bigint', 'activation.campus_control.last_act_id uuid', 'activation.campus_control.last_act_digest bytea', 'activation.campus_control.activation_lock_guard boolean']; FK target/enforced/validated [('spine.tenants', True, True), ('activation.notice_acts', True, True)]
```
Line 148 (0083), verbatim:
```
• the gravest switch (0083): an UNNAMED flip refused BY NAME · the NAMED flip lands and its two episodes appear without anyone inserting one (the bind) · episode DELETE refused BY NAME · a rowless campus SEATED OPEN refused BY NAME and its FROZEN arrival is exactly ONE episode (the arrival test is the FENCE's reading) · a re-statement that moves NEITHER switch refused BY NAME · BOTH SWITCHES' own DELETE, TRUNCATE and RE-KEY refused BY NAME (an unfreeze is an UPDATE) — so the platform row's ABSENCE cannot be manufactured · ALL THREE DELETEs (the log, the campus switch, the platform switch) still refused under session_replication_role=replica (ENABLE ALWAYS)
```

## 3 · What the probes mean
Method: `probe_gate.py`. It ran the tip harness's `main()` and wrapped `ah.psql` in-process only. Immediately before each changed call it ran probes inside transactions that roll back or abort. The run went GREEN (05:27:48–05:28:51). Separately from the error CONTEXT lines below, I mapped PL/pgSQL line numbers by reading the files:
- `a_freeze_names_its_human` line 59 is `0083:256`, the raise inside `IF TG_WHEN = 'AFTER'` … `IF TG_OP = 'INSERT' AND NOT moved`.
- `a_freeze_names_its_human` line 101 is `0083:298`, the BEFORE seat's "never anonymous".
- Hook line 17 is `0129:517` (tenant NULL).
- Hook line 34 is `0129:534` (row tenant ≠ session tenant).

**Trigger order.** P0/Q0 list each table's triggers in name order, all `A`. `activation_policy_source` (AFTER) comes first on `send_policy`; `activation_freeze_source` (AFTER) comes ahead of `tenant_send_freeze_is_an_episode` (AFTER).

- **Named flip and lift (`:2383`): a global row.** `spine.send_policy` is in GLOBALS at `apply_harness.py:90`. A tenant context on it is D6's defensive clause:
  - P2 (SET ROLE spine_app, TENANT): `epoch before=0`, `epoch after=1 episodes(door4874)=1`.
  - P2b (login spine_app): `landed`.
  - P3 (spine_app, no tenant), P5 (postgres, no tenant) and P6 (tenant `''`) are each refused `CONTEXT_INVALID … line 17`.
  - **P4 (spine_app, tenant `…0000000000ee`, which names no campus): `landed under 00000000-0000-4000-8000-0000000000ee`.** Reading `0129:520-529,566` confirms it: on this branch `v_tenant` is never read again. The probe still witnesses the bind: the `count == 2` assert (`:2390-2394`) is unchanged and held.
- **The anonymous flip (`:2362`, unchanged).** P1 sets the tenant and runs it as postgres. It is refused with `the gravest switch is never anonymous…` / `CONTEXT:  PL/pgSQL function spine.a_freeze_names_its_human() line 101 at RAISE`. So 0083's own BEFORE seat refuses it, not the hook, even with the tenant set.
- **Seat-open INSERT (`:2415-2422`): a campus row for TENANT.**
  - Q0b: `tsf rows=0 campus_control rows=0`.
  - Q1 (TENANT): `ERROR:  this switch is already where you are putting it: a freeze that moves nothing is not an act, …` / `CONTEXT:  PL/pgSQL function spine.a_freeze_names_its_human() line 59 at RAISE`. That is 0083's AFTER seat, with the exact text `named=` expects. The hook passed first, because it fires earlier in name order.
  - Q2 (no tenant): `CONTEXT_INVALID … line 17`, which is the base red.
  - Q3 (foreign UUID): `CONTEXT_INVALID … line 34`. So the context must be the row's own campus, the one a real writer carries (`console_api.py:372` sets `SPINE_TENANT_ID`, and `:2394` writes that campus).
- **Frozen arrival (`:2426-2432`): campus.** Q4 (TENANT) gives `episodes(door4874)=1`. Q5 (no tenant) gives `CONTEXT_INVALID … line 17`.
- **Campus lift (`:2502-2506`): campus.** R1 (no tenant) gives line 17. R2 (TENANT) gives `lifted`. R3 (foreign UUID) gives line 34.

Every `named=` still witnesses what it says. The role change makes the bind probe stricter, not weaker: `spine_app`'s episode INSERT now passes RLS and the grant instead of bypassing them.

## 4 · F3
- **Equivalence.** `session_equiv.py` (4862's method) loads the base module from the base export (`cmp` against the maker's `authority_base.py` gives 0; 16942 B, `150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2`) and the tip module from `tipx`.
  - Result: `brief: cases=24 differing=0`.
  - I added 8 cases with a hex-letter UUID, so that `.upper()` really differs: `extra: cases=8 differing=0`.
- **The guard's refusals.** Unset, `''` and the other campus give `refusal:CONTEXT_INVALID<-ValueError` at the tip: the guard's `ValueError` becomes `ActivationRefusal('CONTEXT_INVALID')` (`authority.py:279-285`).
- **The guard's own failure.** `not-a-uuid` gives `native:psycopg.errors.InvalidTextRepresentation` in both versions.
- **Role and isolation.** `CONTEXT_INVALID` in both versions.
- **Callers.** `_session` callers pass only `CallerContextV1.tenant_id`, which is checked to be exactly `UUID` (`authority.py:82-88`, `:57`). So no `str` path exists.
- **test_tenancy_guard.** Tip: `Ran 11 tests in 26.612s` / `OK`. Base export: `FAILED (failures=1)`, `AssertionError: Lists differ: [] != ['packages/spine/activation/authority.py']`.
- **The stale pin.** `git grep -c 150ba9b0dee1547a 758fb6b9e` (walled paths excluded) finds 20 files and 62 lines. Without AUTHORITY-REPIN.md's own 2 lines that is 19 files and 60 lines, matching the maker. The 19 split as:
  - **15** under `exchange/session-prepared-2026-09-25/source/act1-store-integration-2026-10-06/` (count confirmed);
  - `native-source.json:113` (`inputs.authority[2]`) and `:760` (`product_graph`);
  - `product_door.json`, `product_handback.json` and `witness_handback.json` (×2).
  - `git diff --stat` over `notification_activation_store_data/` and `exchange/session-prepared-2026-09-25/` printed nothing, so no accepted file was edited.
- **Who catches the stale pin.**
  - The 44 support controls take expectations from `native-source.json` itself (`notification_activation_store_support.py:120-127`; `test_…support.py:149-159`). They passed with the new bytes (§6).
  - The only comparison against loaded modules (`support.py:670-686`) is reached after the PRECONDITION raise at `:528`.
  - So no running test catches it. That rests on the run plus a reading.
- **AUTHORITY-REPIN.md.**
  - Old: 16942 B / `150ba9b0…19f2`. New: `git show 861a8117a:…` and `758fb6b9e:…` both give 17671 B / `c2edd67d…5730e`. Both exact.
  - The command is reproducible and the record names no private coordinate (it uses `<worktree>` and `<scratch>` placeholders).
  - The `c987d227…` (29548 B) chain is confirmed in the 2 support files and the 2 exchange records it names.
  - It is an adequate proposal for a reviewed refresh.

## 5 · F4 (the lint's own `strip_comments` and regexes, `measure_f4.py`, on both exports)
- **Anchors.** ALWAYS: 126 stripped (133 raw), 106 without 0129. ENABLE RLS: 67 (67 raw), 64 without 0129. The assertion has `126` at `test_migrations.py:1798` and `67` at `:1804`.
- **L6.** 0129 has 29 shapes: `2 26 1`, in file order `['CREATE ROLE','CREATE ROLE', 'GRANT'×26, 'ALTER FUNCTION']`. Compared with `ALLOWED_WEAKENINGS["0129"]` (`:190`): `allowed equal True` at the tip, `False` at the base.
  - The comment (`:173-189`) cites `check_d2_custody` and `check_d3_privileges`. Both exist (`apply_harness.py:789`, `:828`) and run in the admission (`:973`). It also cites `STORE_RELATION_GRANTS` (`:506`) and `STORE_EXECUTE_GRANTS` (`:559`).
  - The two transient grants (`0129:669-670`) are revoked at `:672-673`. D2's "no memberships" and D3's "schema CREATE is held" re-witness them.
- **L1.** The entry is in GLOBAL_TABLES at `test_migrations.py:100` (`"activation.global_source_epoch",`) and in GLOBALS at `apply_harness.py:71` (`"activation.global_source_epoch",`). The table is a singleton with no tenant column (`0129:25-29`).
- **Tripwire.** 0129 yields 27 INTO targets, all inside `$$` bodies (27 of 27, naive pairing); no other version has any.
  - Sabotage in `tipx`, test `test_counting_tripwire_no_invisible_shapes`: the unmodified copy gives `OK`. A 28th `SELECT x INTO sabotage_table …` appended to 0129 gives `FAILED (failures=1)`. The same appended to 0128 gives `FAILED (failures=1)`.
  - After restore the copy gives `OK` again, and both files compare identical to the commit.
- **test_migrations.** Tip: `Ran 10 tests in 0.476s` / `OK`. Base: `FAILED (failures=4)`:
  - `AssertionError: 126 != 106 : the ENABLE ALWAYS TRIGGER anchor moved…`
  - `AssertionError: Regex matched: 'SELECT x.tenant_id,x.synthetic,x.timezone INTO t' …`
  - `AssertionError: Lists differ: ['CREATE ROLE', 'CREATE ROLE', 'GRANT', 'G[235 chars]ION'] != []`
  - `AssertionError: 'tenant_id' not found in '\n    singleton smallint PRIMARY KEY …`

## 6 · Runs on W at the tip (`SPINE_TEST_WORKER=4874`, `ut.py` chdirs to W, pycache redirected to scratch; 05:33–05:39)
- `…_definer_catalog`: `Ran 13 tests in 67.610s` / `OK`; it printed `native branch: 0129 PRESENT: the exact hook must be admitted natively; container spine-intake-test-pg-4874`
- `…_support`: `Ran 44 tests in 1.295s` / `OK`
- `test_migrations`: `Ran 10` / `OK`
- `test_tenancy_guard`: `Ran 11` / `OK`
- `test_suite_integrity`: `Ran 6 tests in 44.596s` / `OK`
- `test_archmap`: `Ran 13 tests in 5.886s` / `OK`
- `test_console_freeze`: `Ran 15 tests in 19.710s` / `OK`
- **`test_access_matrix`: `Ran 6 tests in 21.496s` / `FAILED (failures=2)`. `activation` does not pass it** (see B2).
- **`test_freeze`: `Ran 13 tests in 19.150s` / `FAILED (failures=1)`.** 12 tests pass, including the global-path ones, whose class connection sets the tenant session-wide (`test_freeze.py:75`). See B1.
- `test_installed_native56` (run once): `AssertionError: notification activation store: PRECONDITION` / `FAILED (failures=1)`. Its private capture was written to `/private/tmp/store-normal-capture-rfndyw0j` (it records `StoreNormalFailure` at `support.py:528`). I moved it into my scratch. This is expected and not this delta's.
- Both reds are **identical at the base export** (`test_access_matrix` 2 failures, `test_freeze` 1, the same tests).

## 7 · Disclosure
- **Added lines.** The 176 added lines across the five commits, run through main's `pii.py` `non_fictional_pii`, give `[]`. Account-path, URL, hostname and credential patterns each give 0.
- **Commit messages.** They give `['email']`. The only email tokens are 5× `noreply@anthropic.com` in the `Co-Authored-By` trailers. Each message carries `Claude-Session: libration-phase-1-784211`.
- **AUTHORITY-REPIN.md** names no private coordinate.

## 8 · What the landing may and may not claim
**May claim, re-derived here:**
- db-apply GREEN at 758fb6b9e on a door's container, exit 0, with the three lines above.
- The base was RED at the bind probe and 7d190948a was RED at the seat-open probe, both verbatim as quoted.
- F3: equivalence 24/0, plus 8/0 on hex-letter cases; tenancy_guard red→green.
- F4: anchors 126 and 67; 29 shapes; 27 targets; the sabotage goes red; migrations red(4)→green.
- The seven module results that are OK in §6.

**May NOT claim:**
- the suite green (B1, B2);
- the 56-entry green;
- the STORE complete;
- Road A;
- the authority pin refreshed;
- that every `set_freeze` test caller passes the hook (test_freeze refutes it for campus arrivals);
- any full-oracle or CI result.

## BLOCKING

**B1. The F1 class is still red in the suite: `test_freeze.FreezeEpisodes.test_an_ARRIVING_row_is_read_the_way_the_FENCE_reads_it` fails at the tip.** The test seats brand-new campuses `…a1` and `…a2` (`test_freeze.py:55-58`) through `set_freeze` from a connection bound to `T` (`:75`). 0129's hook refuses the arrival for row-tenant mismatch, and 0083's AFTER seat never gets to: `psycopg.errors.RaiseException: ACT1 refusal` / `DETAIL:  CONTEXT_INVALID` / `CONTEXT:  PL/pgSQL function activation.invalidate_owned_source() line 34 at RAISE`, then `AssertionError: "already where you are putting it" does not match …`. This is the empty-witness defect F1 cured in the harness, here in the suite's own 0083 witness. The masked second arrival (`…a2`, frozen) would hit the same hook. It is identical at the base export, so the five commits did not introduce it. It also corrects M-S4b's correction 2, which is right only for the global path. The tip cannot land on a green suite while this stands. The cure is a separate maker unit that the orchestrator dispatches; under Road B the same move applies, putting each arrival under the campus it seats.

**B2. The access matrix refuses the composed tree's `activation` schema: 2 failures at the tip, identical at the base.** The first: `NEW GRANTS appeared that nobody wrote a reason for: [('spine_activation_registrar', 'activation.campus_control', 'SELECT'), ('spine_activation_registrar', 'activation.global_source_epoch', 'SELECT'), …notice_bundles…, …notice_acts…]` (`test_access_matrix.py:230`). The second: `AssertionError: 89 != 85 : the surface count moved to 89` (`:253`). This is a security law ("a new grant cannot appear silently"), and the four 0129 tables and the registrar's grants are not pinned with reasons. The five commits did not cause it and do not touch it. The tip cannot land on a green suite while it stands. The cure is a reviewed law change to the matrix's pins.

## Advisory
- **A1. The registrar's `CREATE ROLE` flags (`0129:6-7`) are not re-witnessed by any gate check.**
  - `check_d2_custody` checks only the invalidator's flags (`apply_harness.py:793-799`).
  - The authorization comment (`test_migrations.py:173-189`) is accurate as written, but the registrar's flags rest on 0129's frozen digest (`apply_harness.py:237-238`) alone.
  - Say so in the comment, or add the check.
- **A2. Commit `d39328277`'s "no tolerance widened" is too strong.**
  - The regex is unchanged, but the test now admits 27 enumerated matches for 0129.
  - The ceiling the comment discloses (`test_migrations.py:126-128`) is real: a same-named CTAS at the same position passes this lint and is caught only by the db-apply row's digest.
- **A3. D6's tenant clause on a global change binds no campus** (P4). The harness comment (`:2370-2382`) states the rule correctly. M-S4's concern 3 (a possible fork about the platform-wide switch) is still open for the orchestrator.
- **A4. A correction to M-S4b should be filed as a later line pointing back** (B1): open concern 2 holds for the global path only.

## Could not verify
- The full oracle and every module outside the brief's list. B1 shows the hook's campus-mismatch class reaches the suite, so other modules may share it.
- Whether the 56 entry, given a binding, would catch the stale authority pin. That rests on reading only (`support.py:670-686` after `:528`).
- Whether production applies migrations as the role that owns `activation`, which decides whether production `postgres` passes the hook's caller check.
- CI under Python 3.12. Every run here was 3.14.3.

REFUSED
