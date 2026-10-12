*Saved verbatim by the orchestrating hand from worker 4990's SubagentHandback message (DOOR-GA-a, the ordinary door over Gate A for the fake; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:35 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 4990 — Gate A for the fake, `claude/gate-a-fake-4957` at `44060bf5` (four commits over `a2eed0dfb`). Report-only. Worktree `git status --porcelain --ignored | wc -l` gave 0 before and 0 after. Container count for 4990 is 0. Scratch deleted. No credential appears here.

**1. The witness's eight steps, observed.** The tip is green: `Ran 1 test in 23.386s` / `OK`.
- **Step 0:** the probe connection returned `current_user = session_user = spine_app`, with rolsuper and rolbypassrls both false. `count(spine.tenants)` with no tenant context is 0; with the context it is 1. `spine.tenants` has RLS enabled and forced (I measured it).
- **Steps 1, 4, 5, 6 and 7 (the routes):** the API reads `SPINE_DATABASE_URL` on every request (`app.py:145-146`, `console_api.py:346-347`, `session.py:226-227`). The witness points it at the login after the campus is seeded.
- **Who connected:** my driver turned on `log_connections`. Between markers placed around the test method there were 34 connections, all `user=spine_app`, and none as `postgres`. Before the markers there were 2 `postgres` connections (the seeding connection and the STOP seeded for Nadia, both disclosed) and 1 `spine_app` connection.
- **Step 2 (the worker child):** it is launched with a minimal env whose only DSN is the login (lines 141-147). I sabotaged that DSN's password and step 2 went red: `FATAL:  password authentication failed for user "spine_app"`.
- **Step 3:** the beat understood and drafted `(1, 1)`, and the card reached `active/owner_assigned`.
- **Step 4:** the queue and evidence reads both returned 200.
- **Step 5:** STOP through the webhook returned disposition `consent`.
- **Step 6:** these are real `assertEqual`s: `armed == 1`, `wire.sent` is exactly Wren and Okafor, and Tam and Nadia are `endpoint_suppressed/opted_out`.
- **Step 7:** these are real assertions on the verifier's exit code, `GREEN:` and `head pinned and reached`. I zeroed the pinned hash and it went red: `RED [truncation]: the chain head is seq 27, the pinned seq, but its row_hash is not the pinned row_hash`.
- **The password:** made by `secrets.token_hex(16)` and passed through `sql.Literal`. It lives only in the process's `os.environ` (restored by `mock.patch.dict`) and in the child's env. Nothing writes it to a file. The worker prints no DSN. Each test class gets its own container, removed with `-v` (`db_util.py:49`, `:81-82`).

**The red.** I ran the witness over `git archive a2eed0dfb` (walled paths and `exchange/` left out unopened; the walled-name scan found 0) and got `FAILED (errors=2)`, failing at `[the queue]` and `[the evidence]` with: `RuntimeError: the connected role cannot assume 'spine_console_reader': 0015 grants it to CURRENT_USER at MIGRATION time, so it only works while the migrating role and the application role are the same. Naming the grantee needs the app-role decision (Q-12).`

**2. The migration.** It holds one grant and the renumber note (lines 5-7). Fresh container, all migrations except 0129, then 0129 applied:

| measure | before | after |
|---|---|---|
| console.queue / card_evidence / intake_backlog | SELECT | SELECT |
| spine.reports, spine.cards | SELECT INSERT UPDATE | same |
| DELETE on the 76 relations in schema spine | 0 | 0 |
| DELETE anywhere | intake_meta.content_keys, intake_meta.report_meta (0116) | same |
| 595 table cells, 340 any-column, 12 sequences, 10 schemas, 121 function EXECUTE | hashes identical | |
| 63 policies; RLS 62 of 77 enabled and forced | identical | |
| spine_app can log in / has a password | false / no | false / no |
| policies naming the reader | 0 | 0 |
| pg_has_role MEMBER/USAGE/SET | false | true |
| pg_auth_members | 4 rows | +1: reader ← spine_app (admin false, inherit true, set true) |

`test_migrations` and `test_schema_immutability` are green (below).

**3. The activation-sheet line.** It names no value: only `‹password›`, `‹host›`, `‹port›`, `‹database›`. It names `SPINE_DATABASE_URL`, his `ALTER ROLE spine_app LOGIN PASSWORD` act (the one 0116:23-25 reserves for Gate A), and says the migrations keep `SPINE_MIGRATE_DATABASE_URL`. The phrase "the fake is on the app login" is labelled "proposed by this line, not ruled". It is a DRAFT and needs his word.

**4. `queue.py`.** Only the two refusal texts and one comment changed. Both texts are true once the grant is applied and still contain `spine_console_reader` and `Q-12`, so `test_a_role_that_cannot_assume_the_reader_fails_BY_NAME` stays green.

**5. The two checker changes, and entry 32 read against the bytes.** I reproduced both controls:
- The base membership pin against the new migration: `AssertionError: Lists differ: ['postgres', 'spine_app'] != ['postgres']`.
- The base L6 law: `AssertionError: Lists differ: ['GRANT'] != []`.

The entry's claims match the bytes:
- the per-commit numstats (13/4, 17/0, 5/3);
- the #1–#4 commit mapping;
- the message words, quoted exactly;
- the allowlist line sits after 0124.

The bypass answer holds: `members = sorted(...)` (test_console.py:225) is compared for equality, so a third member or a lost member turns it red. L6's equality runs both ways, so an allowlist key left behind by a renumber also turns red.

**6. The modules, all OK:**
- `test_console`: 54 tests, 20.364s
- `test_access_matrix`: 6 tests, 21.230s
- `test_tenancy_guard`: 11 tests, 21.842s
- `test_health_seam`: 31 tests, 21.583s
- `test_api`: 23 tests, 43.074s
- `test_migrations`: 10 tests, 0.540s
- `test_schema_immutability`: 5 tests, 21.298s
- `test_suite_integrity`: 6 tests, 39.044s
- `archmap --check`: `byte-equal to regeneration`

No changed file is in `SEALED`.

**7. What the maker left out is honestly stated.** The damper's DELETEs are at `damper.py:980`, `:1015` and `:1103`. OV-1's `0129_the_flood_queue_is_never_deleted_from.sql` exists at `985fec62`. No migration on main has a trigger keyed on `spine_app`.

## BLOCKING
**None.**

## Advisory
- **A1. The sheet does not warn about the intake worker.** The line moves "the fake's API and worker" to the login. The intake worker reads the same `SPINE_DATABASE_URL` (`intake/worker.py:266`), and its overflow drain is refused there, because `spine_app` has DELETE on 0 spine tables (measured).
  - The migration header and the witness say this. The sheet he acts from does not.
  - Ruling 244's option text said the console reads "need that one grant", and INV-L's P2 lies outside that.
  - Recommend one clause on the sheet or in the daily batch: until OV-1 lands, a report queued past the cap does not drain on the login.
- **A2. The grant inherits by default.** Only SET is needed. Today inheritance widens nothing (measured). But a later privilege granted to the reader, or a policy `TO spine_console_reader`, would flow to `spine_app`. `WITH INHERIT FALSE` is the narrower spelling.
- **A3. Small wording points in `queue.py`.** The new refusal states the membership as a fact even on a database without 0129. "connect as spine_app" leaves out a login that is a member of spine_app, which also works. The lead-in "MADE LEGIBLE RATHER THAN DECIDED" now sits above "DECIDED".
- **A4. "Three other unlanded units claim 0129" is not established.** Local refs carry six other distinct `0129_*` names. I could not tell which of them are live units.

## Could not verify
- CI's Python 3.12 (I ran 3.14.3); not the same oracle.
- `db/apply_harness.py` and db-apply (not named in the brief).
- The staged sender's guard (not on main).
- The maker's timings.
- Whether the founder accepts the hand-back phrase (his word).

SAFE
