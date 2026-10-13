*Saved verbatim by the orchestrating hand from door 5108's SubagentHandback message (DOOR-REG1-b: the ruling-64(b) door over REG-1 at e3fc04f14); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 12:20 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5108: the ruling 64(b) bypass door over REG-1 (maker 5103, ruling 259 class 5)

I am Claude Opus 5.5. I built none of this and edited, committed, pushed and fetched nothing. I used no `gh`. Nothing was written in H or in the unit's worktree. Everything I wrote is under `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5108/` (captures in `out/`, drivers in `scripts/`). The walls (`sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`) were named and never opened. Both exports were made with `git archive … ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`. The indexed copy holds 1765 tracked paths, which equals the tip's `ls-tree` minus 43 walled names. Those names were counted, never read.

**The unit at start and close (clock from `date`, IST):**
- 07:30:30: HEAD `e3fc04f142a9e9c1263a87530355189ab265c515`, porcelain 0, nine commits on `e397136c5`.
- 07:59:00: the same HEAD, porcelain 0, branch `claude/reg1-5103`.
- No container named 5108 existed at start. None exists at close: `docker ps -a | grep 5108` returned exit 1.
- Every database run used `SPINE_TEST_WORKER=5108` (`spine-intake-test-pg-5108`). The harness was re-pointed to `spine-scratch-pg-5108` by `scripts/db_apply_5108.py`, which sets `CONTAINER` before `main()` and edits no file.

## The mandate, item by item

**1. The three anchor moves (`cc41a83e9`): exact, re-measured, nothing weakened.**
- **Static anchors.** I re-measured with the test's own `sqltext.strip_comments` (byte-identical at base and tip, `cmp` exit 0) and the test's two regexes:
  - base: `128 migrations, ALWAYS 106, RLS 64`
  - tip: `129 migrations, ALWAYS 107, RLS 65`
  - 0129 alone: `ALWAYS 1 RLS 1 FORCE 1 CREATE TABLE 1 CREATE POLICY 1 CREATE TRIGGER 1 GRANT 0`
  - The pins are `test_migrations.py:1747` (107) and `:1753` (65).
- **Live censuses.** I ran the tests' own queries over live PostgreSQL built from each tree (`scripts/census_live.py`):
  - base: `governed 53 ri 456 soft [] surfaces 85`
  - tip: `governed 54 ri 460 soft [] surfaces 86`
- **What was added (member diff, base to tip):**
  - governed: `['spine.operator_roles.operator_roles_seat_is_in_the_directory -> spine.operators']`
  - surfaces: `['spine.operator_roles|r|postgres']`
  - internal RI triggers: four, each `tgenabled 'A'`, all from that one constraint: `RI_FKey_check_ins` and `RI_FKey_check_upd` on `spine.operator_roles`, and `RI_FKey_noaction_del` and `RI_FKey_noaction_upd` on `spine.operators`. Nothing was removed.
- **Why four triggers for one FK.** The census (`test_tenant_coherence.py:358-378`) counts every trigger with `tgisinternal` on any table that carries a `tenant_id` column. PostgreSQL builds one FK from four internal triggers: two on the referencing side (insert and update checks) and two on the referenced side (delete and update no-action). Both `operator_roles` and `operators` carry `tenant_id`, so all four are counted. The governed census (`:260-273`) counts the constraint once. So one FK gives +1 governed and +4 RI.
- **Old records kept.** Each new dated record is prepended and the old message survives verbatim from its opening, with only its "(" dropped (checked by parsing the AST of the messages):
  - access 85→86: head kept True, old record verbatim True
  - governed 53→54: True / True
  - RI 456→460: True / True
  - `test_migrations` docstring and `_WEAKENING` note: additions only
  - The only deleted lines in the three files are the 8 the register names (five numbers and three openings), listed by `git diff -U0 | grep '^-'`.
- **Still exact equality, nothing loosened.**
  - AST assertion calls at base → tip: 34→34, 10→10, 11→11. Test methods: 10→10, 6→6, 6→6. The multiset of `assert*` names is equal in all three files.
  - With string literals blanked, the AST is identical apart from these integers: `[(106,107),(64,65)]`, `[(53,54),(456,460)]`, `[(85,86)]`.
  - Every pin is still `assertEqual` on an exact integer.

**2. The harness probe (`78498f4f7`).**
- **The diff is +46 −0:** the 45-line `probe_0129_operator_roles` (`db/apply_harness.py:297`) and one call at `:2635`. No existing line changed. Bare `assert` statements go 72→75.
- **What it asserts:**
  - 0129 seeded more than zero grants on T1.
  - `spine_app` with T1's context reads exactly the seeded count; another campus and no context read "0".
  - A cross-campus INSERT is refused with `named="row-level security policy"`.
  - A fifth role is refused with `named="operator_roles_role_is_known"`.
  - Both shield roles on a `synthetic=false` campus are refused with `named="fictional enclosure"`.
  - An approver on that campus is admitted.
- **Red over main's 128:** the tip's harness over base `db/` (128 applied) exits 1 with `✗ psql failed (as postgres): SELECT count(*) FROM spine.operator_roles … ERROR: relation "spine.operator_roles" does not exist`.
- **Green at the tip:** exit 0, 07:33:09–07:34:25, `• applied 0129_… · sha reconciled e86a04136fd8…`, the 0129 probe line, then `db-apply: GREEN`.
- **Sabotage runs (whole harness, one run each):**
  - D, enclosure trigger removed: exit 1, `✗ expected refusal but succeeded (as postgres) … 'reg1-seat', 's…`
  - E, policy opened to `USING (true)`: exit 1. This was refused **before** the probe, by the existing step 3b (`apply_harness.py:589`): `a policy EXISTS but does not isolate by tenant on READ and WRITE … ['spine.operator_roles|tenant_isolation|ALL|true|true']`
  - F, role CHECK removed: exit 1, `✗ expected refusal but succeeded (as spine_app) … 'ops-lead', 'ja…`
  - G (mine), the trigger narrowed to `BEFORE INSERT`: **GREEN, exit 0** (A2).

**3. The enclosure's bypasses**, measured live in rolled-back transactions (`out/bypass-drive.txt`, `out/flip-around-app.txt`):
- **Controls:**
  - a shield seat on a synthetic campus: `OK -> 1`
  - a shield seat on a non-synthetic campus: `REFUSED CheckViolation … the build refuses to seat one`
- **The named ceiling, measured.** Flipping synthetic to false after the seats exist gives `OK -> [('shield_officer', False), ('shield_backup', False)]`. The seats are kept.
- **Wider than named.** `spine_app` alone, in R's own session, can flip R to `synthetic=true`, insert a `shield_officer`, and flip R back: `flip true rows: 1 / shield insert rows: 1 / flip false rows: 1 / R now: [(False, 'shield_officer')] / holders(shield_officer) on R: ['door-seat']`. The root is `spine_app` holding UPDATE on `spine.tenants.synthetic` (`[(True,)]`). See A1.
- **Superuser DISABLE TRIGGER:** `OK -> [('D',)]`, and the shield seat is admitted. As `spine_app`: `REFUSED … must be owner of table operator_roles`.
- **Replica mode:** a superuser in `replica` is still refused (ENABLE ALWAYS). `spine_app`: `permission denied to set parameter "session_replication_role"`.
- **UPDATE `role` to a shield role on R:** refused as postgres, and refused as `spine_app` in R's session. The trigger is `BEFORE INSERT OR UPDATE` (`0129:112-115`, `tgtype 23`).
- **`tenant_id` change of a shield seat X→R:** refused.
- **COPY a shield seat onto R:** refused.
- **The function runs as the invoker** (`prosecdef false`, no `proconfig`). `spine_app` can still seat a shield on synthetic X (`OK -> 1`). `spine_app` holds CREATE on no schema and not on the database.

**4. RLS on the new table.**
- Catalog: owner `postgres` (a superuser), `relrowsecurity t`, `relforcerowsecurity t`, one policy `tenant_isolation ALL {public} (tenant_id = spine.current_tenant())` with with_check NULL, so USING applies to writes.
- `spine_app` privileges: SELECT, INSERT and UPDATE true; DELETE, TRUNCATE, REFERENCES and TRIGGER false.
- **The probe line the maker did not print.** `test_rls_probe` reads its tables from the catalog (`_tables`, `test_rls_probe.py:102-111`) and loops over them (`:311-316`). `spine.operator_roles` is in that RLS set (`True`). Calling the module's own `probe(conn, "spine.operator_roles")` directly returns `defects []`, with no `NotProbed`.
- Reads: T2 `[(0,)]`, no context `[(0,)]`, T1 `[(8,)]`.
- T2 inserting a T1 grant: `new row violates row-level security policy`.
- T2 inserting a T2 grant that names T1's seat: `ForeignKeyViolation operator_roles_seat_is_in_the_directory`.
- T2 UPDATE of T1's rows: 0 rows.
- `spine_app` DELETE and TRUNCATE: `permission denied`.
- `spine_app` relabelling its own row T1→T2: refused by row security.
- **Owner path:** the owner is a superuser, so FORCE changes nothing today. Harness step 3 (`:429`) refuses `force != "t"`, and `test_rls_probe`'s docstring (`:49-56`) names this ceiling.

**5. The reader** (`roles.py:46`, `:58`: `assert_session_tenant` runs first in both functions):
- Session T2 asking about T1: `ValueError` from both `holds` and `holders`.
- No session tenant: `ValueError` from both. A malformed tenant: `ValueError`.
- `holders(role="janitor")` returns `[]`.
- `active=false` on shield-officer and r-okafor gives `(False, [], False, [], ['shield-backup'])`. Both functions honour it.
- `holds(ops-lead, approver, zone=None)` returns `False`. `holders(approver, None)` returns `['dean-rivera']`.
- As `spine_app` on T1: `(True, ['dean-rivera','ops-lead'])`.
- **Sabotage B** (a zoned grant answers `zone=None`), my own copy: `FAILED (failures=2)`, including `True is not false : a zoned approver answered for None`.

**6. Ruling 123 and the sealed set.**
- `git diff --name-only e397136c5..e3fc04f14` gives 10 paths. `tools/stranger_sources.json` binds 14. The intersection is `[]`, and the manifest itself is unchanged (`diff --quiet` exit 0).
- `stranger.check_source(idx)` prints `check_source PASS: 14 files bound; reviewed_base ac26388c7d8173a6d0942dbbfb351a58ace913b3`.
- `tools/session.py` `SEALED` (`:108-121`, 12 paths, parsed by AST) intersected with the diff is `[]`.

**7. The record.**
- `exchange/CHECKER_CHANGES.md` is +14 −0 (numstat), so every base line survives in order.
- Entry 32 is marked provisional. It gives every checker move with before and after (106→107, 64→65, 53→54, 456→460, 85→86, harness asserts 72→75).
- It carries the four reds verbatim, recorded at `117a14602` before the pins moved, plus the revert line, the doors owed and the ceilings.

**8. Modules**, once each, one per shell call, from the indexed copy, worker 5108, Python 3.14.3:

| Module | Result |
|---|---|
| test_operator_roles | `Ran 6 tests in 36.895s` OK |
| test_migrations | `Ran 10 tests in 0.591s` OK |
| test_tenant_coherence | `Ran 6 tests in 36.388s` OK |
| test_access_matrix | `Ran 6 tests in 39.329s` OK |
| test_schema_immutability | `Ran 5 tests in 38.460s` OK |
| test_rls_probe | `Ran 5 tests in 30.509s` OK |
| test_tenancy_guard | `Ran 11 tests in 27.255s` OK |
| test_suite_integrity | `Ran 6 tests in 49.560s` OK |
| test_fictional_register | `Ran 13 tests in 14.760s` OK |
| test_stranger | `Ran 34 tests in 7.051s` OK |

- The apply harness was red over 128 and green at the tip (item 2).
- The person-data guard (`packages/spine/pii.py:170`, `non_fictional_pii`) over every added line of `git diff -U0`: 10 paths, **611 added lines, 0 hits**, both per path joined and per line. This matches the maker's 611.

## BLOCKING

**None.**

## Advisory

- **A1. The enclosure's flag-flip ceiling is wider than the disclosure says. The application role itself can seat a shield officer on a real campus.**
  - Measured (`out/flip-around-app.txt`): as `spine_app` alone, in R's own session, three statements (flip R to synthetic, insert `shield_officer`, flip back) leave `[(False, 'shield_officer')]`, and `holders` then names the seat.
  - The root is outside this unit. `spine_app` holds UPDATE on `spine.tenants.synthetic`, and so does the predefined `pg_write_all_data`. The trigger on `spine.tenants` is only `tenant_timezone_is_real`.
  - On main, 0127's `eh_synthetic` guard (`0127:496`) reads the same mutable flag the same way, so this class is pre-existing.
  - The disclosure is understated, not false: 0129's header (`:46-49`), the witness docstring (`test_operator_roles.py:30-32`) and entry 32 name only a fictional campus that keeps its seats after a flip. The header's sentence "the enclosure fires on a write of a grant only" names the root, and its upgrade ("refuse the flip in spine.tenants' own trigger") closes both routes.
  - Why I do not block:
    - Nothing reads the shield roles yet; the reader has no consumer.
    - My grep (`SET synthetic|synthetic *=`, non-test `packages/`) found no product code that writes `synthetic`.
    - No real campus exists.
    - REG-1 strictly adds a guard where there was none.
  - Recommended:
    - Add a dated line in the register (or in the landing text) saying the app role can **create** a shield seat on a non-synthetic campus by flipping the flag.
    - Land the named upgrade (or revoke `spine_app`'s UPDATE on the `synthetic` column) before AC-16 fork F-2 wires `holders(role="shield_officer")` or before any real campus, whichever comes first. Note that the maker says two existing tests set the fixture campus's flag to false; the cure has to allow for them.
  - If the hand or door 5107 reads ruling 140's "the build refuses to seed them outside the fictional enclosure" as covering the app role at runtime, this becomes a refusal. That reading is theirs to make; I put the measurement on record.
- **A2. The UPDATE half of the enclosure works but nothing witnesses it.**
  - The shipped trigger refuses on UPDATE: approver→shield as postgres and as `spine_app`, and a `tenant_id` move X→R, all refused (item 3).
  - Sabotage G (trigger narrowed to `BEFORE INSERT`) passes all three witnesses: harness `db-apply: GREEN` exit 0, `test_operator_roles` `Ran 6 … OK`, `test_migrations` `Ran 10 … OK`. The ALWAYS anchor still counts 107. This is the register's own disclosed ceiling made concrete: "an anchor is a count; it refuses a changed count, not a changed trigger of the same count".
  - Not blocking: no witness claims the UPDATE path, and the behaviour is correct today.
  - Recommended: add one case to failure mode 6's witness (UPDATE an approver on REAL to `shield_officer`, refused by "fictional enclosure").
- **A3. A superuser's `DISABLE TRIGGER` defeats the enclosure; the app role cannot.**
  - Measured: `tgenabled 'D'` and a shield seat admitted on R. `spine_app` gets `must be owner`.
  - 0035's event trigger restores only internal triggers, so a disabled user trigger stays disabled, and no static anchor sees a change made at runtime.
  - This is the deployment closure ruling 262 commits "before any real campus". It is not a REG-1 regression.
- **A4. The file the unit cites is not in the tree it would land.** `exchange/RULINGS_2026-10-13.md` is absent at `e3fc04f14` (`git cat-file -e` exit 128). The maker discloses this as deviation 6. 0129's header, the registry and entry 32 cite it, so the landing should carry it or follow its landing. This is a records point for the hand and door 5107, not a bypass.

## Could not verify

- **CI (Python 3.12 on Linux)** was not run. Every run here used local `Python 3.14.3`, and §3.13 says that is not the same oracle.
- **Not run, by the never-line:** the full oracle, `scripts/land.sh`, the journeys, `test_living_loop`, `test_migration_release` and `tools/archmap.py --check`. They are outside my list, and I make no claim about them.
- **Whether a product path can reach A1's flip.** I grepped non-test Python only. I did not audit console or API routes for raw SQL passthrough, and did not check other languages.
- **The maker's own scratch captures** in `scratchpad/5103/` were not re-read as evidence. Every figure above is my own re-derivation.
- **Door 5107's view** of A1 and A4 is unknown to me.
- **Cost:** not measured; I cannot read my own token count. Wall clock was 07:30:30–07:59:00 IST.

RULING 123: `git diff --name-only e397136c5..e3fc04f14` ∩ the 14 files in `tools/stranger_sources.json` = `[]`; `check_source` PASS on the indexed tip; no re-binding; SEALED ∩ diff = `[]`.

SAFE
