*Saved verbatim by the orchestrating hand from door 5107's SubagentHandback message (DOOR-REG1-a: the ordinary door over REG-1 at e3fc04f14); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 12:20 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5107: the ordinary door over REG-1 (the fictional campus registry, maker 5103, ruling 259 class 5). Branch `claude/reg1-5103`, tip `e3fc04f14`. I am Claude Opus 5.5. I built none of this unit. Report-only: nothing was written in H or in the unit's worktree. Everything I wrote is under `scratchpad/5107/` (`work/` holds my scripts, `logs/` holds the captures).

**Verdict: SAFE.** There are no blocking findings. A1 is the advisory that matters most. The application role can get past ruling 140's enclosure by flipping its own campus's `synthetic` flag. The unit's disclosure names where that ends up, but not who can do it. That has to be closed before any consumer gives the shield seats power.

**Clock and where things stood (from `date`, IST)**
- Start, 07:24:39: the unit's worktree HEAD was `e3fc04f142a9e9c1263a87530355189ab265c515`, porcelain 0. It holds nine commits on `e397136c5`, which is `origin/main`; the local `main` ref is stale at `a2eed0dfb`, an ancestor of it. No container was named 5107. Pins: CARD_SHA256 `e6859954…923a`; `1_Vision.md` sha256 `512407f882187748…`.
- Close, 07:56:55: HEAD `e3fc04f14`, porcelain 0. `docker ps -a | grep 5107` exited 1, so no container is left.
- The trees I tested:
  - `git archive e3fc04f14` with the three walls excluded, into `5107/tip`.
  - `git archive e397136c5` the same way, into `5107/base`.
  - An indexed copy in `5107/idx` (`git init` and `git add -A`). It holds 1765 paths, and a diff against the tip's `ls-tree` with the three walled prefixes filtered out is empty.
- How I ran things:
  - Modules: `SPINE_TEST_WORKER=5107 python3 -B -P -m unittest discover -s <tree>/packages/spine/tests -t <tree> -p <module>.py`. I did not use `-I`, because psycopg is installed in the user site-packages and `-I` disables them. `-P` keeps H off `sys.path`.
  - The harness: `python3 -I -B work/dbapply_5107.py <tree>`. The wrapper changes one thing, `CONTAINER` → `spine-scratch-pg-5107`, after asserting the old value.

**1 · The registry against the seed**
- I wrote my own parser (`work/reg_compare.py`, a regex over the table rows between `## 1 ` and `## 2 `). I compared its output with the live `operator_roles ⋈ operators` on my 5107 database, field by field (handle, display name, role, zone). Verbatim: `registry rows: 8 db rows: 8` / `only in registry: []` / `only in db: []` / `duplicates registry: 0 db: 0`.
- The two new seats, `shield-officer` and `shield-backup`, both read `active t`. Each hash is bcrypt (prefix `$2a$`, length 60), and the two have different salts. Each one checks out against 0092's documented sandbox password, which 0092 uses in three `crypt()` calls. Source: `0129:123-130`. No value is printed here.
- I grepped for each of section 2's eleven handles and found them where the registry says:
  - `test_living_loop.py`: SEAT at `:109`, OTHER_SEAT at `:116`, DESK, WREN, OKAFOR, NADIA, TAM and EP at `:121-127`, and `_report` at `:702`.
  - Journey 1, `:163-167`: OKAFOR, WREN, VISITOR.
  - Journey 2: `:181` (`DISPATCHER, ABSENT, ASSIGNEE = loop.SEAT, loop.OTHER_SEAT, "r-okafor"`) and `:183-188` (LEFT, GHOST, ONCALL, REPORTER).
  - Journey 3, `:177`. Journey 4, `:347` and `:428-450`.

**2 · The table's laws, driven live** (`logs/laws_live.txt`; every case in its own rolled-back transaction)
- **Grant naming another campus's seat** (the composite foreign key). Refused all three ways I tried, each time with `ForeignKeyViolation 23503 constraint=operator_roles_seat_is_in_the_directory`:
  - campus 1 naming campus 2's seat;
  - campus 2 naming `dean-rivera`;
  - spine_app, inside campus 1, naming campus 2's seat.
- **A fifth role** (the role CHECK). Both `'janitor'` and `'Approver'` were refused with `CheckViolation constraint=operator_roles_role_is_known`.
- **A zoned shield seat.** A zoned officer or backup on an empty second campus was refused with `operator_roles_shield_is_campus_wide`.
- **A second shield seat or a duplicate grant.**
  - A second officer, or a second backup, on campus 1 was refused with `UniqueViolation operator_roles_one_shield_seat_each`.
  - A duplicate approver row was refused with `operator_roles_one_grant_each`.
  - Officer and backup on one seat was admitted. That is a ceiling the maker named with `ponytail:`.
- **A shield seat on a campus with `synthetic = false`** (the trigger). Both officer and backup were refused with `CheckViolation 23514`, `constraint=None`, message `a shield seat outside the fictional enclosure is the founder's to create (ruling 140); the build refuses to seat one`, context `PL/pgSQL function spine.operator_roles_shield_enclosure() line 6 at RAISE`. The same refusal came back in each of these cases:
  - turning an existing approver row into `shield_officer` with an UPDATE;
  - running under `session_replication_role = replica` (so the trigger really is ALWAYS);
  - writing as spine_app.

  An approver on that campus was admitted. spine_app seating an officer on a synthetic campus was admitted, so the trigger can read `spine.tenants` when it runs as the app role.
- **Row-level security, as spine_app.**
  - Rows seen, by session tenant: campus 1 sees 8; campus 2, the non-synthetic campus and no context see 0 each.
  - Inserting a campus-1 row while in campus 2 fails with `42501 new row violates row-level security policy`.
  - Updating campus-1 rows while in campus 2 reaches 0 rows.
  - Moving a row's `tenant_id` from campus 1 to campus 2 fails with 42501.
- **spine_app's privileges on the table.**
  - SELECT, INSERT and UPDATE are true; DELETE, TRUNCATE, REFERENCES and TRIGGER are false.
  - DELETE and TRUNCATE both fail with `permission denied for table operator_roles`.
  - Its DISABLE TRIGGER fails with `must be owner of table operator_roles`.
- **Ceiling: the superuser's DISABLE TRIGGER.** The table's owner is `postgres`, a superuser. After DISABLE TRIGGER, a shield officer on a non-synthetic campus was inserted. This is a ceiling, named here. It belongs with ruling 262's committed hardening ("DISABLE TRIGGER refused to non-superusers").
- **Ceiling: a campus flipped from synthetic after its shield seats exist** (the one the maker named), measured. I seated an officer on campus 2, then set `synthetic=false`. The seat stays: `holds` answers True and `holders` answers `['two-seat']`. Any UPDATE of the kept row is refused by the enclosure.
- **Beyond the named ceiling, see A1.** spine_app alone, in its own tenant context, did all of this: it flipped a non-synthetic campus to synthetic (rowcount 1), seated a `shield_officer`, then flipped the campus back (rowcount 1). The end row reads `(False, 'real-seat', 'shield_officer')`, and `holds` answers True.

**3 · The reader's answers** (`logs/reader_live.txt`; my expected answers come from my own parse of section 1)
- **`holds`.** I asked 7 handles (the 5 seeded seats and 2 that do not exist) × 4 roles × 11 zones. The zones were None, `campus-meridian`, `zone-north`, `bldg-aspen`, `bldg-cedar`, `floor-aspen-2`, `space-aspen-lobby`, `entr-aspen-west`, `space-loop-hall`, a made-up zone, and `""`. Result: `holds matrix: 308 questions, 0 mismatches, 48 True`. The 48 split as 11 + 4 + 11 + 11 + 11: dean-rivera, ops-lead, r-okafor, the officer, the backup.
- **The zoned approver.** ops-lead answers True for exactly its four granted nodes. It answers False for `space-aspen-lobby`, `entr-aspen-west`, `campus-meridian` and None. Containment is not walked; see A2.
- **`holders`.** `44 questions, 0 mismatches`. Results are sorted by handle and have no duplicates: when ops-lead was given a campus-wide grant on top of its zoned ones, it appeared once.
- **Seats that have left.** With ops-lead and shield-officer deactivated, there were 0 mismatches. `holders(shield_officer)` gave `[]`, and `holders(shield_backup)` gave `['shield-backup']`.
- **A handle that does not exist** gets False.
- **The tenant check.** Every mismatch raises `ValueError`:
  - session in campus 2, asking about campus 1;
  - an empty `app.tenant_id` ("no tenant context");
  - a malformed one ("not a readable tenant id");
  - session in campus 1, asking about campus 2.

  Campus 1 asking about campus 1 gets `True` and `['dean-rivera']`.
- **Roles it does not know.** An unknown or miscased role quietly returns `False` or `[]`; see A4.

**4 · The anchor moves (`cc41a83e9`)**
- `test_migrations`' own method: its `sqltext.strip_comments` plus its two regexes (`work/anchors_mig.py`).

  | Corpus | Files | ALWAYS | RLS |
  |---|---|---|---|
  | tip | 129 | 107 | 65 |
  | base | 128 | 106 | 64 |
  | 0129 alone | 1 | 1 | 1 |

- `test_tenant_coherence` and `test_access_matrix`: their own catalog queries, run on my tip database.

  | Count | At the tip | After `DROP TABLE spine.operator_roles` (rolled back) |
  |---|---|---|
  | surfaces | 86 | 85 |
  | governed foreign keys | 54 | 53 |
  | internal RI triggers | 460 | 456 |

- All three modules are green at the tip. They assert 107 and 65 (`test_migrations.py:1747,1753`), 54 and 460 (`test_tenant_coherence.py:285,392`), and 86 (`test_access_matrix.py:254`).
- **The old record text is kept.** `git diff --word-diff=porcelain` over the three modules deletes exactly these words: `85,` `(84→85` `106,` `64,` `53,` `(50` `456,` `"(440`. That is the five pinned numbers plus three message openings. Each old sentence carries on verbatim after "Before: " in the new text.
- **Why does one trigger move the RI count by four?** It doesn't. The census (`test_tenant_coherence.py:341-392`, condition at `:374`) counts only internal triggers (`tgisinternal`) on tables that have a `tenant_id` column. The enclosure trigger is not internal (`tgisinternal f`), so the census never sees it. The +4 comes from the one foreign key, `operator_roles_seat_is_in_the_directory`. PostgreSQL builds a foreign key out of four internal triggers:
  - `RI_FKey_check_ins` and `RI_FKey_check_upd` on `spine.operator_roles`;
  - `RI_FKey_noaction_del` and `RI_FKey_noaction_upd` on `spine.operators`.

  Both tables have `tenant_id`, so all four are counted. All four read `tgenabled 'A'`; the event trigger `graph_ri_stays_always` → `spine.harden_graph_ri_on_ddl` sets that after any DDL. The maker's message ("ONE FK … both sides carry a tenant_id, so ×4 = +4") is correct.

**5 · The harness probe and the sabotages**
- **Red over main's 128.** I ran the tip's harness against base's 128 migrations; `diff -rq` against base is empty. It exited 1. 165 progress lines printed, including `• 0127: …`, and then: `✗ psql failed (as postgres): SELECT count(*) FROM spine.operator_roles WHERE tenant_id = '…0001'; psql:<stdin>:1: ERROR:  relation "spine.operator_roles" does not exist`.
- **Green at the tip.** It exited 0, with `• 0129: the campus registry's 8 grants are read by their own campus as spine_app and by no other campus or empty context; …` and `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`. The harness's own `finally` removed `spine-scratch-pg-5107` both times.
- **Sabotages.** These are my own edits, not the maker's, made in a scratch copy (`5107/sab`, applied by `work/sab.py`; each edit asserts it matched exactly once, and all were restored). Every one turned `test_operator_roles` red:
  - (A) `o.active` dropped from the reader: `FAILED (failures=2)`, `a seat that has left still approves`.
  - (B) a zoned grant answers a None question: `FAILED (failures=2)`, `a zoned approver answered for None`.
  - (C) one registry row's zone drifts (floor-aspen-2 → floor-aspen-3): `FAILED (failures=1)`, the seed comparison `Lists differ`.
  - (D) the trigger's CREATE and its ENABLE ALWAYS removed: `FAILED (failures=2)`, `CheckViolation not raised` for each shield role.
  - (E) the policy changed to `USING (true)`: `FAILED (failures=1)`, `AssertionError: 8 != 0 : 00000000-0000-4000-8000-0000000005b2`.
  - (F) the role CHECK removed: `FAILED (failures=1)`, `CheckViolation not raised` for `operator_roles_role_is_known`.

**6 · The record: entry 32** (`exchange/CHECKER_CHANGES.md:727-739`)
- Append-only: numstat `14 0`, and the hunk `@@ -723,3 +723,17 @@` sits at the end of the file.
- These parts are present and correct:
  - marked provisional (`:729`);
  - rulings 259 class 5 and 140 cited in the heading;
  - the trigger disclosed (`:734-735`);
  - all five anchor moves given before and after.
- The revert order is newest first and leaves out only `e3fc04f14`, which touches nothing but `CHECKER_CHANGES.md`. The history is linear with no merges, so the revert applies cleanly by construction. I did not run it.
- Two things are missing: the clash over the two seat handles with AC-16, and the fact that the cited ruling file is not on main. See A3.

**7 · Module runs at the tip**, one per shell call, worker 5107. Every row is green.

| Module or check | Result |
|---|---|
| test_operator_roles | `Ran 6 tests in 28.059s` OK |
| test_rls_probe | `Ran 5 tests in 23.495s` OK |
| test_tenancy_guard | `Ran 11 tests in 27.211s` OK |
| test_migrations | `Ran 10 tests in 0.598s` OK |
| test_migration_release | `Ran 18 tests in 54.205s` OK, `current corpus 129 hashes and repeat verified` |
| test_schema_immutability | `Ran 5 tests in 29.412s` OK |
| test_tenant_coherence | `Ran 6 tests in 26.737s` OK |
| test_access_matrix | `Ran 6 tests in 40.987s` OK |
| test_suite_integrity | `Ran 6 tests in 44.834s` OK |
| test_fictional_register (indexed copy) | `Ran 13 tests in 16.234s` OK |
| test_stranger (indexed copy) | `Ran 34 tests in 7.178s` OK |
| journeys 1–5 | each `Ran 1 test` OK: 49.697s, 36.830s, 50.205s, 54.107s, 31.303s |
| test_living_loop | `Ran 20 tests in 74.814s` OK |
| `tools/archmap.py --check` | exit 0, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| person-data guard (`non_fictional_pii`), one diff per path | `kinds=[]` on every path: 10 paths, 611 added lines (13+46+48+154+14+62+8+18+234+14) |
| sealed set | 12 paths; overlap with the 10 changed paths `[]` |
| ruling 123 (`stranger_sources.json`) | 14 bound files; overlap `[]` |

Note on `test_rls_probe`: it covers `operator_roles` because of how it is built. It reads every RLS table from `pg_class` (`test_rls_probe.py:102-111`) and fails if any one goes unprobed (`:318-321`). It passed.

## BLOCKING
**None.**

## Advisory
- **A1. The application role can get past ruling 140's enclosure, and the disclosure names where that ends up but not who can do it.** The trigger refuses a shield seat only while the campus row reads `synthetic = false`. 0116 lets `spine_app` UPDATE every column of `spine.tenants`, `synthetic` included (`0116_the_role_that_rls_binds.sql:50`, `GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA spine TO spine_app`). Row-level security lets it reach its own campus's row.
  - Measured as spine_app with no superuser: flip to synthetic (1 row), seat a `shield_officer`, flip back (1 row). The end state is `(False, 'real-seat', 'shield_officer')`, and `holds` answers True.
  - The unit says this about the gap: 0129's header (`:46-49`, "a tenant flipped from synthetic to not after its shield seats exist keeps them") and the test docstring (`:30-32`) name the end state. Entry 32 (`:737`) adds nothing on who can flip. None of the three says the app role can make the flip, in either direction. 0129's line 43, "It refuses everyone, the founder included", is literally true of writes to a non-synthetic campus only.
  - Why I do not block:
    - The end state is the maker's own named ceiling.
    - The grant is older than this unit, and 0127's `eh_synthetic` enclosure rests on the same flag.
    - No production code writes `synthetic`. I grepped `packages`, `web/src`, `tools` and `scripts` with tests excluded: zero lines.
    - No real campus exists.
    - No consumer reads the roles yet, so a seat seated this way has no power.
  - What I recommend, for the hand to decide:
    - Make the disclosure name the actor (0129's header and the register) before landing.
    - Make "refuse `synthetic` flips by the app role" a precondition for AC-16's consumer and for ruling 262's hardening before any real campus. Either refuse the flip in a trigger on `spine.tenants` (the maker's named upgrade) or revoke spine_app's UPDATE on that column.
    - This is binding on whichever landing first gives `holders(shield_officer)` power, not on this one.
- **A2. ARCHITECTURE §7.1 says roles are "scoped by zone/building where the graph says so" (`ARCHITECTURE.md:1905-1907`); the reader matches zones literally.**
  - 0032's graph has `contains` edges: zone-north → bldg-aspen and bldg-cedar, bldg-aspen → floor-aspen-2 → space-aspen-lobby. It also has `entr-aspen-west part_of bldg-aspen`.
  - The registry gets round this by giving ops-lead one row for each of the four zone and building nodes, so the letter of §7.1 holds for those four.
  - But ops-lead answers False for the lobby and the entrance, which sit inside its scopes. A zone-north grant on its own would not answer for anything inside it.
  - Whether that honours "where the graph says so" turns on the caller. The `ponytail:` comment puts the job on the caller ("the caller resolves a card's zone"), yet the API takes only one zone per question.
  - This fails closed: a legitimate zoned approver is refused, and nobody is over-granted. Recommendation: AC-2 cure 5's brief should say how it resolves a card's zone (nearest ancestor zone or building node, or walk `contains` in the reader). Otherwise zoned approvers will be refused on cards located at spaces, entrances or assets.
- **A3. Entry 32 leaves out the seat clash and the ruling file's absence from main.**
  - It names the clash over entry number 32 and over migration number 0129. It does not name the seat clash: AC-16's `0129_the_shield_officer_and_the_named_backup.sql:109,112` seeds the same `shield-officer` and `shield-backup` handles into `spine.operators`, which would hit its UNIQUE (tenant_id, handle). I confirmed that on `claude/ac16-shield-5007`. The clash is named in 0129's header (`:28-31`), in registry line 30 and in the maker's report, but not in the register.
  - `exchange/RULINGS_2026-10-13.md` is cited by `FICTIONAL_CAMPUS_REGISTRY.md:3` and `0129:5`. It is absent at `e397136c5` and at `e3fc04f14`. It is tracked only on H's local branch, at `35ffbfaad` (03:14:58 IST, not pushed). The maker's "exists only untracked in your tree H" was true when it started (02:27) and stale by the time it finished.
  - The ruling file has to reach main before this unit or with it. A dated line in the register should name the seat clash.
- **A4. The reader accepts any role string.** `holds(..., role="Approver")`, `holds(..., role="janitor")` and `holders(..., role="approvers")` return False, False and `[]` without complaint. The table's CHECK refuses an unknown role on write, but the reader does not refuse one on read. A consumer's typo would read as "nobody holds it".
  - For approvals that fails closed.
  - For a shield resolution that falls back on an empty `holders`, `[]` could read as "no officer".

  A one-line check of `role` against the four known roles (raise `ValueError`) would close it.
- **A5. Today the shield seats are ordinary console sign-in seats.** Both carry 0092's sandbox password. No consumer reads the roles, so each holds every console power any operator seat holds. Registry line 30 says they are "outside the dispatch and approval chain, so an elevated report … is never resolved by one of them". That is true of the data and enforced by nothing yet. The test docstring's "What this file does not witness" says so. Registry line 30 would be accurate if it read "will never be resolved, once AC-16's consumer reads this table".

## Could not verify
- The full oracle, `scripts/land.sh` and CI on Python 3.12 were not run; they are not mine to run.
- Some modules outside the brief's list read `spine.operators`, and this unit adds two rows there: `test_session_oidc` (`:824` counts operators per tenant), `test_governed_handoff`, `test_governed_handoff_races` and `test_human_act_actor`. I did not run them, and I did not establish whether `:824` is a delta or a pinned count.
- No consumer is wired, so no refused approval and no refused shield resolution could be witnessed. AC-16's re-cut, which drops its own seed, is the hand's decision; I carried it and did not test it.
- I reproduced sabotages A–F with my own edits, not the maker's diffs. I did not re-run the maker's reds at `062acffb0`, `ec7c36e9a` or `117a14602`. Base counts (85/53/456) came from a rolled-back DROP of the table on the tip database, not from a base database. The base 106/64 came from the migration text.
- The 64(b) bypass question over the anchors and the probe (checking every check before and after) belongs to the other door, and I did not do it. A1 is the one bypass I found inside my own mandate.
- H's porcelain changed while I worked. New untracked files appeared under `exchange/session-2026-10-11-claude/` and its `floors/` and `appeals/`, and `M-REG1-5103-report.md` no longer shows as untracked. None of that was written by me, and I did not look into who did.

Disclosures:
- **Walled paths.** I opened no walled path. The archives excluded `sheets/`, `exchange/founder-lane/` and `exchange/sealed-lane/`, and none of them exists in my trees. One `git ls-tree` name listing was filtered by those prefixes: names only, no content.
- **What I wrote.** Nothing in H or in the unit's worktree. Every write is under `scratchpad/5107/`.
- **Containers.** I used only `spine-intake-test-pg-5107` and `spine-scratch-pg-5107`. Neither exists at close.
- **The sandbox password.** The literal appears in my scripts' commands because it is already in 0092 and 0129 in the repository. It is not reproduced here.
- **Cost.** I did not measure my token use.

Files relevant to this report:
- Registry: `/Users/deepankerseth/Work/.libration-platform-worktrees/reg1-5103/db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md`
- Migration: `/Users/deepankerseth/Work/.libration-platform-worktrees/reg1-5103/db/migrations/0129_the_campus_seats_its_roles.sql`
- My live captures: `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5107/logs/` (`laws_live.txt`, `reader_live.txt`, `dbapply-red128.txt`, `dbapply-tip.txt`, `sab-A…F.txt`, `m-*.txt`)

SAFE
