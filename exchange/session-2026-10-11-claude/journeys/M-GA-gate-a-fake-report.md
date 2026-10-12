*Saved verbatim by the orchestrating hand from worker 4957's SubagentHandback message (; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:19 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4957: Gate A for the fake (rulings 244 and 256)

**What I built.** The fake now runs on a `spine_app` login. Built on main `a2eed0dfb` (no fetch). Branch `claude/gate-a-fake-4957`, worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/gate-a-fake-4957`. Committed locally and **not pushed**, as the brief said. Four commits: `264283d2` (the red witness), `7043db49` (the cure), `b1481d8c` and `44060bf5` (wording only, in the register entry).

**Files** (numstat, then sha256/16, then lines):
- 5/3 `ARCHITECTURE_MAP.md`, `5bb9cb3a572939f7`, 1620 (regenerated)
- 43/0 `db/migrations/0129_the_app_role_may_read_the_console.sql`, `243120f20bf1ca97`, 43
- 2/0 `exchange/ACTIVATION_SHEET.md`, `f7f65af68161cdf0`, 391
- 13/0 `exchange/CHECKER_CHANGES.md`, `61244c2e5756fc87`, 738
- 11/13 `packages/spine/console/queue.py`, `e2397e6f44212702`, 470
- 13/4 `packages/spine/tests/test_console.py`, `de897e285de78072`, 2340
- 17/0 `packages/spine/tests/test_migrations.py`, `23e429b604cfcc17`, 1985
- 229/0 `packages/spine/tests/test_the_fake_on_the_app_login.py`, `7abf1575122243ea`, 229

**The migration's grant, verbatim:** `GRANT spine_console_reader TO spine_app;` It has no DELETE, no LOGIN and no password. Its header says three other unlanded units also claim 0129 and the landing order renumbers.

**Env value:** `SPINE_DATABASE_URL`. I added no new name. The API, console API, session and worker already read only this one; migrations use `SPINE_MIGRATE_DATABASE_URL`; the tests set the superuser DSN. A second name would be a second source of truth.

**Activation-sheet line, verbatim:** **`SPINE_DATABASE_URL`, Gate A for the fictional deployment (rulings 244 and 256 of 2026-10-11):** once the Q-12 grant (the migration after 0128, `GRANT spine_console_reader TO spine_app`) has landed, you run `ALTER ROLE spine_app LOGIN PASSWORD '‹password›'` on the fictional campus's own database and set `SPINE_DATABASE_URL=postgresql://spine_app:‹password›@‹host›:‹port›/‹database›` in the `.env` the fake's API and worker run from; the password is chosen and placed by you, never in the repository and never in a record, and the migrations keep their own `SPINE_MIGRATE_DATABASE_URL`; what you hand back is **"the fake is on the app login"** (a phrase proposed by this line, not ruled).

**The witness.** It does the founder's `ALTER ROLE` act on its own database, with a password made at run time and kept in memory. On that login it runs eight steps:
- checks the connection is `spine_app` and that row security binds it;
- files a report through the route;
- runs the shipped `python3 -m packages.spine.worker --once` as a child process;
- runs a beat with the stub mind;
- reads the console queue and evidence;
- takes a STOP through the SMS webhook;
- signs and sends — STOPped residents are suppressed;
- verifies the route's export with the published verifier, head pinned.

**Red and green:**
- **Red at `264283d2`**, on exactly the two console reads, each failing with `RuntimeError: the connected role cannot assume 'spine_console_reader': 0015 grants it to CURRENT_USER at MIGRATION time, so it only works while the migrating role and the application role are the same. Naming the grantee needs the app-role decision (Q-12).` Result: `Ran 1 test in 21.832s` / `FAILED (errors=2)`.
- **Green** with the migration: `Ran 1 test in 22.218s` / `OK`. At the tip: `Ran 1 test in 18.800s` / `OK`.
- The other modules, all `OK`: `test_migrations` 10 tests in 0.428s · `test_console` 54 in 18.250s · `test_access_matrix` 6 in 17.392s · `test_tenancy_guard` 11 in 18.492s · `test_health_seam` 31 in 19.643s · `test_api` 23 in 39.214s · `test_suite_integrity` 6 in 37.369s · `test_schema_immutability` 5 in 18.027s.
- `archmap --check` drifted (163→164 files), was regenerated, and now reads `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- Local Python is 3.14; CI runs 3.12, which is **not the same oracle**.

**Base assertions changed (checker changes):**
- `test_console`'s `test_the_readers_membership_is_COUPLED_to_whoever_applied_0015`: `members, [applier],` became `members, sorted([applier, "spine_app"]),`, and its message words changed. Two docstrings gained one dated paragraph each. Control: the base version against the new migration fails with `AssertionError: Lists differ: ['postgres', 'spine_app'] != ['postgres']`.
- `test_migrations` (no assertion changed): `ALLOWED_WEAKENINGS` gained `"0129": ["GRANT"]` with its reason. Control: the base L6 test fails with `AssertionError: Lists differ: ['GRANT'] != []`.
- `test_access_matrix` needed no change.

**Entry heading (number provisional):** `## 32 · 2026-10-11 — the console reader's membership pin moves from the migration applier alone to the applier and the app role, and the weakening allowlist enumerates the new migration's one GRANT: Q-12 decided, Gate A for the fake (rulings 244 and 256; ruling 235 for this entry; rulings 64 and 89)`

**What the brief asked that I did not do, and why:**
- **The second broken intake path is not cured.** INV-L's P2 is the damper's `DELETE FROM spine.intake_overflow`. Granting DELETE is excluded by the brief ("no DELETE"), by 0116 and by `test_access_matrix`'s rule. Unit OV-1 owns this: `985fec62` carries `0129_the_flood_queue_is_never_deleted_from.sql`.
- **Consent triggers:** the sender's consent triggers are not on main (no trigger names `spine_app`). STOP and the send are witnessed through the webhook and dispatch suppression only.
- **Harness and db-apply:** I did not edit `db/apply_harness.py` and did not run db-apply, because it is not on the allowed list.
- **Product change beyond the brief:** `queue.py`'s Q-12 refusal text in both reads now names the decided grantee (it still names `spine_console_reader` and Q-12).
- **Slip:** one command chain began with `cd "$W" &&` (row E-3's class). It ran in my own worktree and wrote only a scratch file.
- **No doors yet.** The register entry names them for the landing: one ordinary door and one bypass door.

Containers for 4957: `0`. Tree clean, nothing ignored. No credential is written anywhere.

**Revert:** `git revert 44060bf5 b1481d8c 7043db49 264283d2`

44060bf55ee4772d811fdcba0bbeaa12a368f70d
