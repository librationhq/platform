**Save status: not saved.** I have no Write tool here, and the harness tells sub-agents not to write report files. I did not route around that through Bash (ruling 142). Please save the text below verbatim to `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/INV-L-beat-on-app-login.md`.

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

----

# INV-L — the beat and the living loop on a non-owner `spine_app` login (worker 4887, report-only, 2026-10-11)

**Basis**
- main `a2eed0dfb`. `git rev-parse` gave `a2eed0dfb42a…` for both HEAD and the pin.
- The worktree is unchanged by me. Its `git status --short` shows the same three entries as the session-start snapshot.

**Export**
- Command: `git archive a2eed0dfb -- . ':!sheets' ':!exchange' | tar -x` into `scratchpad/4887/export`.
- I excluded `exchange/` entirely. The seven modules mention it only in docstrings (`grep -n "exchange/"`).
- The walled-name scan (`find … *DOSSIER* / crucible/ANSWERS* / .env`) printed nothing.

**Environment**
- Container: `spine-intake-test-pg-4887`, port 10388.
- Image: `pgvector/pgvector:pg18` (`2ba9ca5f2e7d`), local, not pulled.
- Clock window: 04:59:25 to 05:21:55 IST (`date`). That is well under the 60-minute cap.
- No container is left: `docker ps -a --filter name=…-4887 -q | wc -l` returned 0.
- Python is 3.14.3 locally; CI uses 3.12. This is **not the same oracle**.

## 0. Headline

1. **Every beat organ ran without a single privilege or RLS error on the login.**
   - The login is NOSUPERUSER, NOBYPASSRLS and owns nothing, with forced RLS. `current_user` was `spine_app` and `session_user` was `spine_app_login`.
   - In the final run, 128 of 128 beats were recorded as `spine_app/spine_app_login`.
   - Each organ's run, moved and error counts match the control's, apart from six beats lost to the three tests that ended early (§4).
   - The only organ errors were the tests' own deliberate injections, and they appear identically on the control.
2. **One product break among the seven modules: the console's reduced-role reads.**
   - `console/queue.py:63` runs `SET LOCAL ROLE spine_console_reader` and gets `permission denied to set role "spine_console_reader"` (42501).
   - The cause is `0015:83` (`GRANT spine_console_reader TO CURRENT_USER`). 0116 never grants that role to `spine_app`.
   - The code already names this as the Q-12 app-role decision (`queue.py:456-462`).
   - With one container-only grant (`GRANT spine_console_reader TO spine_app`), journey 1 runs green through leg ⑧, the stranger.
3. **One product break outside the seven modules, established by a direct probe (no test was run).**
   - The intake damper's overflow drain `DELETE FROM spine.intake_overflow …` (`damper.py:980`, `:1015`, `:1103`) gets `permission denied for table intake_overflow` (42501) on the login.
   - Its callers are the intake worker (`intake/worker.py:138`, `:171`), not the beat.
4. **Every other red was a fixture step or a test observation.** There were four fixture shapes and one observation (§3).
   - Without any redirect, cascade wire (11), journey 3 (1) and console freeze (15) were green on the pure login.
   - Journey 4 was green once its breaker-reset fixture ran as superuser. That run included the shipped entry `python3 -m packages.spine.worker --once` as a child process on the login DSN, and the stranger's verification.

## 1. Method

**Driver.** `scratchpad/4887/driver.py` (sha256 prefix `8514b1183d6cf888` in its final state). Usage: `driver.py EXPORT MODE OUTDIR MODULE…`.
- It imports `packages.spine.tests.db_util` from the export and wraps `start_db`. After the original migrations it runs, as superuser:
  `CREATE ROLE spine_app_login LOGIN PASSWORD 'test' NOSUPERUSER NOBYPASSRLS IN ROLE spine_app`
- It does this in **every** mode, the control included, so the DSN is the only difference between control and login.
- It wraps `stop_db` to keep each container's server log (`pglog-NN.txt`) before removal.
- It overrides `db_util.DSN` and `os.environ['SPINE_DATABASE_URL']` **in process only**. No export file was edited.
- The login DSN is `postgresql://spine_app_login:test@127.0.0.1:10388/postgres?options=-c%20role%3Dspine_app`.

**Identity**, printed by the driver at every `start_db`, verbatim:
```
[ident plain] (current_user, session_user, session_user.rolsuper, session_user.rolbypassrls, current_user.rolbypassrls) = ('spine_app_login', 'spine_app_login', False, False, False)
[ident role-option] (current_user, session_user, session_user.rolsuper, session_user.rolbypassrls, current_user.rolbypassrls) = ('spine_app', 'spine_app_login', False, False, False)
```
- No SET ROLE statement is needed. The startup option seats `current_user = spine_app`. Without it, the login inherits spine_app's grants as `spine_app_login`.
- All runs used the role-option DSN, which is the shape INV-K §0 item 5 says the sender admits. I did not run the staged sender's guard; it is not on main.

**Runs.** Each runs the seven modules via `unittest.defaultTestLoader.loadTestsFromName` in a single process. Results are in `scratchpad/4887/runs/<run>/out.txt`.

| run | what differs |
|---|---|
| `control` | superuser DSN |
| `login` | login DSN for everything: fixtures, product and witness reads |
| `loginplus` | login, plus three fixture helpers sent to superuser: `_close_super` (breaker reset), `_campus_super` (only the new tenant's row; the campus's connection stays on the login), `_flip_super` (at-rest token flip). Run on the three modules that needed them. |
| `loginq12` | loginplus plus `GRANT spine_console_reader TO spine_app` in the container (Q-12) |
| `final` | loginq12, plus journey 1's `TRUNCATE spine.appeals` probe sent to superuser, plus a per-organ beat recorder (`_recording_beat`) |
| `control-rec` | control plus the recorder |

**Catalog and probe facts** come from `scratchpad/4887/rolecheck.py` on a fresh container.

## 2. Results

Command: `grep "===== RESULT" runs/<run>/out.txt`. ran = tests run, F = failures, E = errors.

| module | control | login | loginplus | loginq12 | final |
|---|---|---|---|---|---|
| test_living_loop | ran 20 F0 E0 | ran 20 **E20** | ran 20 **E2** | E2 | **E2** |
| test_terminal_organ | ran 28 E0 | ran 28 **E28** | ran 28 **E1** | E1 | **E1** |
| test_cascade_wire | ran 11 E0 | ran 11 E0 | — | E0 | E0 |
| test_journey_1_member_reports | ran 1 E0 | **E1** (line 540) | — | **E1** (line 750) | E0 |
| test_journey_3_recipient_guided | ran 1 E0 | E0 | — | E0 | E0 |
| test_journey_4_maintainer_recovers | ran 1 E0 | **E1** | E0 | E0 | E0 |
| test_console_freeze | ran 15 E0 | E0 | — | E0 | E0 |

Totals, summed from the same lines:
- control: 77 run, 0 failures, 0 errors.
- login: 77 run, 50 errors.
- loginplus: 49 run (three modules), 3 errors.
- loginq12: 77 run, 4 errors.
- final: 77 run, 3 errors.

**Failures were 0 in every run.** Every red was a raised exception, never an assertion. So no witness in this set observed an RLS-silent empty read.

**Control line, verbatim** (one of seven):
`===== RESULT packages.spine.tests.test_living_loop mode=control ran=20 failures=0 errors=0 skipped=0 ok=True secs=35.1`

## 3. Every red, with its statement and verbatim PostgreSQL error

Statements and errors come from the server logs (`pgerr.py runs/<run>`). I left out the errors that also appear in the control, because those are the tests' own refusal probes: the outbox duplicate and lock timeout, the bad timezone, the outcome_ambiguous edge, and the freeze no-op.

| id | where | statement | error, verbatim | class |
|---|---|---|---|---|
| **P1** | `GET /api/console/cards/{id}/evidence` (`app.py:619`) → `read_evidence` → `_assume_reader` (`queue.py:452`, `:63`). `read_queue` shares it (`queue.py:353`). Reached at `test_journey_1…:540`. | `SET LOCAL ROLE spine_console_reader` | `permission denied to set role "spine_console_reader"`, re-raised as `RuntimeError: the connected role cannot assume 'spine_console_reader': 0015 grants it to CURRENT_USER at MIGRATION time…(Q-12).` | **(i) product** |
| **P2** | damper census W1 (`damper.py:980-982`), probed directly on the login with the tenant set | `DELETE FROM spine.intake_overflow WHERE tenant_id = %s AND overflow_id = %s` | `InsufficientPrivilege 42501: permission denied for table intake_overflow` | **(i) product**, outside the set |
| F1 | `LivingLoop.setUp` (`test_living_loop.py:637`) → `_close_the_circuit` (`:1858`). Journey 4 borrows both (`j4:186-187`). | `DELETE FROM spine.provider_health WHERE provider = $1` | `permission denied for table provider_health` (21 times: 20 living loop, 1 journey 4) | (ii) fixture. No product code deletes `provider_health` (`grep -rn provider_health … \| grep -i delete` printed nothing). |
| F2 | `TheTerminalHolds._campus` (`test_terminal_organ.py:158`), `test_the_BEAT_RECORDS_ITS_OWN_LAST_BEAT` (`test_living_loop.py:1694`) | `INSERT INTO spine.tenants (…) VALUES (…,true)` | `new row violates row-level security policy for table "tenants"` (28 terminal, 1 living loop) | (ii) fixture: creating a second campus. The policy is `0001:50-51`. |
| F3 | `_flip` (`test_terminal_organ.py:251`); inline in `test_a_REWRITTEN_TAIL_EVENT…` (`:362`) | `ALTER TABLE spine.events DISABLE TRIGGER events_insert_only` | `must be owner of table events` | (ii) adversary-tamper fixture; it needs the owner |
| F4 | `test_the_RAIL_REFUSES_A_SECOND_ARM_AT_THE_SCHEMA` → `_arm_directly` (`test_living_loop.py:1581` → `:1672`) | `INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref) VALUES ($1,'notice.dispatch',$2)` | `new row violates row-level security policy for table "outbox"` | (ii) a latent test defect that superuser masks. See below. |
| O1 | journey 1 leg ⑦ (`test_journey_1…:750`) | `TRUNCATE spine.appeals` | `permission denied for table appeals`. The test expects 0112's trigger `RaiseException` ("none can remove it", `0112:41`). | (iii) superuser-only observation: the privilege check refuses before the trigger can |

**Why F4 is a test defect.** The test's second connection `other` (`:1562`) is not autocommit. Its `set_config('app.tenant_id',…,false)` (`:1565`) is undone by `other.rollback()` (`:1578`). A probe on the same shape gave `app.tenant_id before rollback='00000000-0000-4000-8000-000000000001' after rollback=''`. On superuser, RLS does not bind, so the expected `UniqueViolation` still arrives.

**After the redirects,** the server log of `final` holds only F2 (living loop), F3 inline and F4, and **no** `permission denied` other than those.

## 4. Organ by organ

Command: `organs.py runs/control-rec runs/final`. Counts are summed over the seven modules' in-process beats. Definitions:
- **ran** = the organ returned a report that was not `{"unconfigured": …}`.
- **moved** = that report contained a nonzero number, a true boolean or a non-empty list anywhere (`_nonzero` in the driver).
- **err** = an entry in `out["errors"]`.
- **unconf** = the seam was absent.

Beats recorded: control 134 (`postgres/postgres`), login 128 (`spine_app/spine_app_login`). The six-beat gap is consistent with the three login reds ending their tests early (`:1581`, `:1694`, `:362`). I did not attribute it beat by beat.

| organ (`worker.py:1762-1853`) | control ran/moved/err/unconf | login ran/moved/err/unconf | runs on the login? | what it needs |
|---|---|---|---|---|
| emergency_handoff | 133/2/0/0 | 127/2/0/0 | yes | nothing beyond 0116 (its `LOCK TABLE … SHARE`/`ROW EXCLUSIVE` passed) |
| understanding | 56/23/0/77 | 51/23/0/76 | yes | nothing (the durable breaker's writes passed) |
| lifecycle | 132/3/1/0 | 126/3/1/0 | yes | nothing; the one error is the injected "the sweep died" (`test_living_loop.py:2941`), present on both |
| dispatch | 57/38/0/76 | 52/33/0/75 | yes | nothing (FakeWire only; the staged sender is not on main) |
| last_inch | 131/61/2/0 | 126/57/1/0 | yes | nothing; the errors are the same injection |
| chain | 133/96/0/0 | 127/93/0/0 | yes | nothing |
| terminal | 47/31/1/86 | 46/30/1/81 | yes | nothing; the one error is the injected `CalledProcessError` (`test_terminal_organ.py:679`) |
| ratified | 9/4/0/124 | 9/4/0/118 | yes | nothing |
| workorder | 133/19/0/0 | 127/19/0/0 | yes | nothing |
| stale | 133/19/0/0 | 127/19/0/0 | yes | nothing |
| page | 9/0/0/124 | 9/0/0/118 | ran without error; moved nothing on either role | not established beyond "no refusal" |
| last-beat mark | no error recorded on either role | no error recorded | yes | nothing |

**Paths outside the beat:**

| path | runs on the login? | what it needs |
|---|---|---|
| API routes on the TestClient: reports, SMS STOP/START, email events, `/n/…`, console session, ratify, freeze/lift, notices, escalations, export, holds, confessions | yes, in the green journeys and in console freeze | nothing |
| Console queue and evidence reads (`read_queue`, `read_evidence`) | **no** (P1) | membership in `spine_console_reader` (Q-12) |
| `worker.main(["--once"])` and `run_forever` in process (`test_living_loop.py:1749-1785`) | yes | nothing |
| `python3 -m packages.spine.worker --once` as a child process, and a worker killed mid-pass (`j4:208-213`, `:267`, `:282`) | yes; journey 4 green | nothing |
| Migration runner (`infra/migrate.py:253-254`) | out of scope by design; it demands `SPINE_MIGRATE_DATABASE_URL` | the owner DSN, held separately |
| Intake damper drain and sweep (intake worker) | **no** by probe (P2); `sweep_expired_keys` on `intake_meta` is granted (`0116:60`) | DELETE on `spine.intake_overflow`, or a drain that does not delete |

**Catalog** (`rolecheck.py`):
- `spine_app` owns 0 relations and is `(rolsuper, rolbypassrls, rolcanlogin) = (False, False, False)`.
- It can INSERT on 75 of 75 spine tables and DELETE on 0 of 75.
- 60 spine tables are FORCE RLS.
- The only member of `spine_console_reader` is `postgres`.
- No non-spine sequence lacks USAGE (`None`).

## 5. What this measures for Gate A (facts; the decision stays his)

On this set, the swap's database-side needs are:
1. **A LOGIN role in `spine_app`.** `role=spine_app` at connect if the sender's `current_user = spine_app` shape is wanted.
2. **Q-12's grantee named:** `spine_console_reader` granted to the app role. Without it, the console queue and evidence routes raise.
3. **The intake worker's overflow DELETE** (P2). It is outside the beat, but it is the same Gate A swap.

The tests would need a superuser side channel for F1 to F4 and O1 if the suite is ever to run on the login. Under INV-K §E those are bound-file questions (rulings 123 and 194).

## 6. Not established

- Whether the staged sender's guard (INV-K `st:entry.py:71-91`) admits this login. The staged code is not on main and was not run.
- The other ~100 database test files, `test_damper` itself, and the intake worker process.
- Console routes these seven modules never call.
- Behaviour on CI's Python 3.12.
- Whether the page organ ever moves anything on the login: it moved nothing on either role here.

## 7. Slips, disclosed

1. One read-only command began `cd /dev/null 2>&1;`. That is row E-3's class. It failed (`not a directory`), wrote nothing, and printed no walled path.
2. **The first `final` run is void.** My appeals redirect called the patched `execute` on its own superuser cursor and recursed until the container hit `FATAL:  sorry, too many clients already`. A backend-count probe (`runs/probe-login`) showed `postgres idle` climbing to 148. I cured it by calling the original `execute`, kept the void run as `runs/final-VOID-recursion`, and re-ran everything. All `final` figures above come from the re-run.
3. My first `rolecheck.py` sequence query raised `WrongObjectType: "pg_toast_16385" is not a sequence`. I guarded it with a CASE and re-ran. Only the second run's output is cited.
4. The driver grew between runs: the modes and flags were added after the `control` and `login` runs. Each addition is gated by its mode or environment flag. The `control` and `login` code paths were unchanged, but those runs used earlier bytes than the final digest above.

**Files:** `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4887/` holds `driver.py`, `rolecheck.py`, `pgerr.py`, `organs.py` and `runs/{control,login,loginplus,loginq12,final,control-rec,probe-control,probe-login,final-VOID-recursion}/`.
