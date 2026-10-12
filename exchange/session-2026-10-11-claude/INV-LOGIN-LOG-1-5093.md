*Saved verbatim by the orchestrating hand from worker 5093's SubagentHandback message (INV-LOGIN-LOG-1, door 5029's A3 read on main a2eed0dfb and driven twice under PostgreSQL statement logging; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:59 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# INVESTIGATOR 5093 — LOGIN-LOG-1 (door 5029's A3), report-only

**Opening measured.** I read the clock with `date`: 06:39:09 IST at the start and 06:55:33 IST at the close, on 2026-10-12. The brief said "past 06:50", but the clock at the start read 06:39. The tip is `git log --oneline -1 a2eed0dfb` → `a2eed0dfb Integrate the reviewed delivery-receipt matrix (DL1) (#323)`. I read `main` through `git show a2eed0dfb:…` and through an export, `git archive … a2eed0dfb -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`, unpacked in my scratchpad. A `find` for `*DOSSIER*`, `crucible/ANSWERS*` and `.env` in that export printed nothing. H's porcelain at the close shows the hand's same five entries (` M session/HANDOFF_LOG.md`, plus four `??` paths).

**Headline:** the finding is true on `main`, with three qualifications. The plaintext reaches PostgreSQL as bind parameter `$3`; it never appears in the statement text. It is logged only if the deployment turns logging on; the shipped image's defaults log nothing. The ruling-free fixes either cure nothing (correcting the docstring) or mean writing the bcrypt cipher by hand. The small cure needs the founder: a new pinned dependency, which means editing four sealed files.

---

## 1. The login as built

- **The route is in `packages/spine/api/session.py`, not `console_api.py`.** `console_api.py` only refers to `session.py::LoginIn`. The route is `@router.post("/session/login")`, `def login` (session.py:629-694), under the `/api/console` prefix (:199).
- **The SQL** is at session.py:681-684, `_SEAT_SELECT + "o.handle = %s " "AND o.password_hash = crypt(%s, o.password_hash)"`, with params `(tenant_id, body.handle, body.password)`.
  - It runs on a default psycopg 3 cursor (`psycopg.connect(_dsn(), autocommit=True)`, :238-239), so binding is server-side.
  - **Measured:** the statement text carries `crypt($3, o.password_hash)`, and the password travels only as `$3` (§2). It is a bind parameter only, never a literal.
- **The hash scheme.** Migration `0092_the_seat_gets_a_witnessed_name.sql`:
  - :38 `CREATE EXTENSION IF NOT EXISTS pgcrypto;`
  - :51 `password_hash text NOT NULL,`
  - :63-64 `CONSTRAINT operators_hash_is_bcrypt CHECK (password_hash ~ '^\$2[aby]?\$')`
  - :93/95/97 seed the seats with `crypt('<0092's published sandbox credential>', gen_salt('bf'))`. I have not reproduced the value; it is documented at 0092:77-80.
  - **Measured on the container:** all three seeded seats carry `prefix=$2a$06$ len=60`. That is bcrypt via pgcrypto `gen_salt('bf')`, cost 6.
  - 0099:63-69 keeps the column "AS IT IS, DELIBERATELY", NOT NULL and bcrypt-shaped.
- **What the docstring says** (session.py:633-635): *"The password is verified IN SQL against the directory's bcrypt hash (`password_hash = crypt(input, password_hash)`) — the plaintext never leaves this request and no hash is recomputed here."*
  - In the server-log sense that sentence is **false**, as measured in §2.
  - 0092:33-35 carries the same claim, and test_api.py:491 quotes it.
  - On the cutover (session.py:644-647): *"the whole password path DISSOLVES at the T1 SSO cutover, which is why the fix is this honest scope + the flag (§11) rather than constant-work bolted onto a doomed path"*. Those words were written about the timing oracle (F2), not about logging.
  - The ruling it cites is **C3-1c** (session.py:117-120, :472). Its record is fix_plan.md:7961-7966: *"real SSO for operators, the sandbox password retires … OIDC authorization-code, the IdP replaces only the password check"*.
- **The cutover is already built.** The login refuses before it opens a connection:
  - `if oidc.provider() is not None: raise _PASSWORD_RETIRED` (410, :672-673);
  - `if oidc.required(): raise _OIDC_MISCONFIGURED` (503, :674-677).
  - The leak therefore exists only in the unconfigured T0 posture — "which is this whole tree today" (:157).
- **Fictional-only by construction? No.** The login reads `SPINE_TENANT_ID` from the environment (:678) and checks any active row of `spine.operators`. Fictional data is a matter of posture: the seeds, D-019, and Gate A's "fictional data only" at infra/rds.tf:57-58.
  - Every typed value is logged, on success and on refusal alike, including for an unknown handle (§2).
  - So a human who types a real password from another system by mistake lands it in the log.

## 2. What PostgreSQL logs (driven twice, worker 5093)

The image is `pgvector/pgvector:pg18` (db_util.py:10), server `18.6 (Debian 18.6-1.pgdg12+2)`. The container was `spine-intake-test-pg-5093`, port 10594 (db_util.py:24-27). The drivers are `scratchpad/drive/drive_login_log.py` and `drive_round2.py`; their outputs are `run1.out` and `run2.out`. The route was driven through `TestClient(app)` with the OIDC variables unset. The fictional passwords were `fiction-5093-pw` and `fiction-5093-typo`.

**Defaults** (`pg_settings`):

| setting | default | context |
|---|---|---|
| `log_statement` | `none` | superuser |
| `log_min_duration_statement` | `-1` | superuser |
| `log_parameter_max_length` | `-1` (whole value) | superuser |
| `log_parameter_max_length_on_error` | `0` | **user** |
| `log_min_error_statement` | `error` | — |
| `log_destination` | `stderr` (so `docker logs` reads it) | — |

| phase | setting | result (lines carrying `fiction-5093`) |
|---|---|---|
| D0 | defaults | route 200; **0** new lines |
| A | `log_statement='all'` | right pw 200, wrong pw 401, unknown handle 401 → **3** hits, each a `DETAIL:  Parameters: $1 = '<tenant>', $2 = '<handle>', $3 = 'fiction-5093-…'`; the statement line reads `… crypt($3, o.password_hash)` (password not in the text) |
| B | `log_statement='none'`, `log_min_duration_statement=0` | **2** hits: `duration: 0.749 ms bind <unnamed>` and `duration: 3.834 ms execute <unnamed>`, each followed by `DETAIL: Parameters: … $3 = 'fiction-5093-pw'` |
| C1 | logging off, an error in the login's own SQL text, `on_error` default 0 | `InvalidParameterValue: invalid salt`; **0** hits |
| C2 | same, `log_parameter_max_length_on_error=-1` | **1** hit: `CONTEXT:  unnamed portal with parameters: … $3 = 'fiction-5093-pw'` |
| E | `log_statement='all'`, `log_parameter_max_length=0` | route 200; **0** hits |
| F | a non-superuser login role tries `SET log_statement`, `SET log_parameter_max_length`, `SET log_min_duration_statement` | each → `InsufficientPrivilege permission denied to set parameter …` |
| R (round 2) | superuser runs `ALTER ROLE inv5093_app SET log_parameter_max_length = 0`; server `log_statement='all'`; the login SQL run as that role | role reads `0`; row found; **0** hits; the role cannot re-raise it (`InsufficientPrivilege`). The positive control for that session was not printed (see NOT ESTABLISHED) |
| route, bad salt | a `'$2a$'` seat (passes the CHECK) | the route answers **500**; under `log_statement='all'` the password is in the `DETAIL` |

Further measurements:
- **pgcrypto bf truncates at 72 bytes:** a 72-byte prefix plus a tail verifies against the hash of the prefix → `True`.
- `pgaudit` on this image: `pg_available_extensions` count = **0**.
- **Cleanup:** `db_util.stop_db()` ran after each run, sequentially. `docker ps -a --format '{{.Names}}' | grep -c 5093` printed **0** before the first run, after the first run and after round two.

## 3. What governs a cure

- **No ruling, decision or settlement makes in-SQL verification law.**
  - The grep the brief names gives these counts on `main`: ARCHITECTURE 8, DECISIONS 27, GROUNDWORK 11, RULINGS_09-03 1, 09-08 2, 09-12 2, 09-24 5, 09-30 3, SETTLEMENT-REGISTER 1. Most are substring noise (prede**ce**ssor, "keychain login", "ChatGPT login").
  - Relevant: GROUNDWORK.md:222 *"no SSO (local auth)"* (Phase 1); GROUNDWORK.md:352 *"Phase 2 · PILOT-ABLE — SSO (SAML2+MDQ + bilateral Entra)"*.
  - **Ruling 78** (RULINGS_2026-09-24.md:648, text :666-669): *"Phase-2 items (SSO, a CMMS adapter for the pilot's system, HECVAT and VPAT) are placed directly behind the walking skeleton."*
  - SETTLEMENT-REGISTER-2026-10-01.md:1237: `| 4834 | SC-P2.sso | ACTIVATION | NO OWNER | H/F2 |`.
  - STANDING_AUTHORITY.md has no password or login line.
  - The hand's untracked `exchange/RULINGS_2026-10-11.md:41-43`, **ruling 244**, brings Gate A forward for the fictional deployment, with the app on a `spine_app` non-owner login role. So a deployed T0 login on a managed database is near, and that role cannot lower the log settings (phase F).
- **The dependency rule:**
  - D-081 decision 4 (DECISIONS.md:4574-4582): runtime deps are *"declared in `packages/spine/pyproject.toml`"*.
  - E5.7 (3_Engineering.md:210-211): *"new dependency → flagged reason in the plan + Registry entry; supply chain pinned and verified"*. E14.1 (:513) makes a record mandatory.
  - The A41(10) precedent (design/console/DESIGN.md:937): *"D-081.4 makes adding a dependency a declared, pinned act, which is a ruling and not an import"*. The hand chose stdlib RS256 there and asked him for `pyjwt`.
  - Today there are **four** declared runtime deps: packages/spine/pyproject.toml:9-14, Dockerfile:80-84, ai-code-gates.yml:60-61, and the **§22 embedded workflow block** at 3_Engineering.md:1357-1362.
  - Every one of those files is sealed (`tools/session.py` `SEALED` :108-121; THE_HANDOFF §2.1, "the founder's hand only"). The §22 block is content-hashed by `evals/check_pins.py`, so adding a dependency is a §22 re-seal.
  - `bcrypt` is not installed: `python3 -c "import bcrypt"` gives `ModuleNotFoundError`. It is in no manifest; the only manifest on `main` is packages/spine/pyproject.toml.
  - The stdlib `crypt` module is gone (`ModuleNotFoundError` on 3.14.3; the Dockerfile runtime is `python:3.14-slim`). `hashlib.scrypt` and `pbkdf2_hmac` are present (`True True`).
- **Two law guards stand in the way of changing the hash scheme:**
  - `operators_hash_is_bcrypt` is witnessed by test_session_oidc.py:595-650.
  - Dropping it is `DROP CONSTRAINT`, an enumerated L6 weakening (test_migrations.py:1321-1325). It needs an `ALLOWED_WEAKENINGS` entry, which is a checker change; ruling 27 (STANDING_AUTHORITY.md:58-64) says *"any landing that adds or changes a checker is merged by him"*.
- **QG-1r (unlanded).**
  - Branches: `claude/qg1r-code-4883` at `1425c79a0` and `claude/qg1r-session-guard-4883` at `b6b0eef4f`. Their merge-base with `main` is `a2eed0dfb`, and neither is an ancestor of the other.
  - `git diff a2eed0dfb..1425c79a0 -- packages/spine/api/session.py packages/spine/api/console_api.py`: session.py gains 3 lines in `_verify_token` (`@@ -328,6 +328,9`, `if not msg.isascii(): return None`). console_api adds `Depends(require_operator)` to `/send-posture` and `/cards/{id}/notices` and a header note. **It does not touch the login or 0092.**
  - A three-way `git merge-file` of a geometry sketch against both tips' session.py reported **0 conflicts** for each. The sketch, kept only in scratch, touched the import block, the login docstring and the login SQL.
  - QG-1r's test_session.py hunks sit at `-28,+116`, `-391,24` and `-428,+96`. A witness placed in a **new module** avoids them.

## 4. The candidate cures

Detailed in the table below.

**What a red-first witness needs** (it is a maker's to write):
- **The file:** a new module, say `packages/spine/tests/test_login_never_logs_the_password.py`.
- **Setup:**
  - In `setUpClass`, call `db_util.start_db()`. The container name and port come from `SPINE_TEST_WORKER` through `db_util.CONTAINER`, `db_util.PORT` and `db_util.DSN`.
  - Set `SPINE_DATABASE_URL`, `SPINE_TENANT_ID=db_util.TENANT` and a fixed `SPINE_SESSION_SECRET`. Unset the four `SPINE_OIDC_*` variables so the T0 path runs; 200/401 prove the database was reached.
  - Seat a fictional seat **before** raising logging (the seating insert carries the password too).
- **Raise logging as high as it goes:** `ALTER SYSTEM SET log_statement='all'`, `log_min_duration_statement=0`, `log_parameter_max_length=-1`, `log_parameter_max_length_on_error=-1`, then `pg_reload_conf()`. Poll `SHOW` on fresh connections until it holds.
  - The seam already exists, unlanded, on `claude/ac16-shield-5007` at `1c3d0ca53`: `test_reporter_shield.py:920-935` `_log_every_statement` and `:984-989` `_db_log` (`docker logs db_util.CONTAINER`).
- **Drive the route:** right password → 200, wrong → 401, unknown handle → 401, one distinct fictional marker each.
- **Positive control:** the handle marker appears in a `Parameters:` line, which proves logging was live.
- **The assertion:** no line of `docker logs` and no captured app log line (the AC-16 `_captured` seam, :938-981) contains any marker password.
- **Red on `main` and the sabotage:** measured — phases A, B and C2 above show the leak. The sabotage that proves signal is restoring `crypt(%s, o.password_hash)`.
- **Green on the cure:** by construction; not measured, because no cure exists.
- **Teardown:** `db_util.stop_db()`.
- **Failure modes to enumerate first:**
  - a password over 72 bytes (`LoginIn` allows 256 characters, session.py:585; pgcrypto truncates, measured);
  - a malformed stored hash must give 401, not 500 (`main` gives 500, measured);
  - the anti-oracle witnesses `test_login_is_an_anti_oracle` (test_session.py:369) and `test_the_password_is_actually_verified` (:383) must stay green.
- **Regenerate the map:** a new test module means regenerating `ARCHITECTURE_MAP.md` (CHECKER_CHANGES.md:29).

## 5. The ceiling

- **What the code cannot do.** No code change can make server logging policy the code's. Settings are superuser-context, and a non-superuser session is refused (phase F). A Python verifier ends plaintext-to-database; the plaintext still transits the app process.
- **The end state is T1.** It is already built: configuring the IdP refuses before any connection (session.py:672-677). I read this; I did not drive the configured posture. Which IdP, the client registration and the seating are his (A41). Any cure is for the T0 window only.
- **Engineering, or a ruling?**
  - **The hand's (ruling 19, STANDING_AUTHORITY.md:53-55):** retiring the false sentence, and a stdlib-only verifier. No ruling collides with either.
  - **His:** a pinned dependency (sealed files and a §22 re-seal); a scheme change (a checker change, his merge under ruling 27); and the deployment's log settings (the deploy council, C3-1b; ruling 244 / 256 on the hand's record).
- **What the docstring commits to.** Its precedent is "honest scope + the flag" for a defect on the doomed path, and that precedent was written for a defect that "reveals nothing at T0". This defect can reveal a real password typed by mistake. The docstring also asserts "the plaintext never leaves this request", which the code does not keep.

## Candidates

| | what changes | plaintext reaches the database? | needs | witness | whose |
|---|---|---|---|---|---|
| (a1) Python verify with pinned `bcrypt` | login fetches `password_hash` by tenant + handle + active, then `bcrypt.checkpw`; about 10 lines at session.py:679-694 plus the docstring; no migration; stored `$2a$06$` hashes kept | **never** | `bcrypt` pinned in pyproject, Dockerfile, ai-code-gates.yml and the 3_Engineering §22 block, re-sealed by check_pins; E5.7/E14.1 record | the one above; red on `main` (measured) | **his** (sealed set, §22) |
| (a2) stdlib KDF (scrypt or pbkdf2) scheme | new hash format; migration drops and re-adds `operators_hash_is_bcrypt` (L6); 0092's seeds re-minted with precomputed constants; every test seated via `crypt(…gen_salt('bf'))` (10+ files) changed, or a SQL fallback kept | after transition no; re-hash-on-login sends it once per legacy row | `ALLOWED_WEAKENINGS` entry plus amending the law-guard witness test_session_oidc.py:595 | the same, plus a migration leg | his merge (ruling 27) |
| (a3) stdlib-only bcrypt written by hand | one new module (the Blowfish tables, the EksBlowfish setup) plus the login change; no migration, no dependency | **never** | nothing sealed; a differential witness against pgcrypto in the container | the same, plus agreement with pgcrypto | hand (ruling 19); large; a cipher written by hand; CPU cost unmeasured |
| (b1) server log settings | `log_parameter_max_length=0` suppresses (phase E) | yes (it reaches the database, only unlogged) | the deployment's parameter group | none in code | his (deploy) |
| (b2) `ALTER ROLE <app> SET log_parameter_max_length=0` | a superuser per-role setting; suppressed in phase R; the role cannot re-raise it | yes, unlogged | superuser at apply time; on RDS not established; overrides the operator's own logging choice for every app statement | — | his (a deployment decision made in code) |
| (c1) retire the false sentence plus a deployment flag | session.py:633-635 corrected append-only (0092's comment cannot be rewritten in place) | yes | nothing | prose; no biting witness | hand |
| (c2) cross to T1 / `SPINE_OIDC_REQUIRED` | configuration; 410/503 before any connection | no (read, not driven) | an IdP (A41) | the existing OIDC witnesses | his |

## Recommendation

- **First: (a1), with (c1) riding the same landing.** It is the only cure that keeps the plaintext out of the database with a small code diff. It leaves no stored hash, no test seating and no law guard changed. Its whole cost is one pinned line in four sealed places plus check_pins' digest. That is his §22 act, so the hand should put it to him in a small batch with the witness above. Before the founder decides, the maker brief must settle two things: `checkpw` behaviour on passwords over 72 bytes, and mapping a malformed hash to 401.
- **Second, if he declines a dependency: (c1) now, as the hand's correction, plus a flag for the deploy record.** The flag reads: "while the T0 password path is live, the database must not log bind parameters (`log_parameter_max_length = 0` in the parameter group), or the campus crosses to T1 first". The T1 crossing then ends the path. I do not recommend (a3): writing a cipher by hand on a path that C3-1c retires is the "constant-work bolted onto a doomed path" the docstring refuses. I do not recommend (a2) either: it costs a checker change and amends a law-guard witness.

## NOT ESTABLISHED

- How pyca `bcrypt` behaves (not installed here):
  - whether `checkpw` raises on passwords over 72 bytes (mirrors of the 5.0.0 changelog say `hashpw` does; [bcrypt 5.0.0](https://simple-repository.app.cern.ch/project/bcrypt), [PyPI](https://pypi.org/project/bcrypt/), [pyca/bcrypt](https://github.com/pyca/bcrypt));
  - that it verifies pgcrypto's `$2a$06$` hashes (I know this from its docs, not from a run).
- The CPU cost of a pure-Python bcrypt at cost 6.
- The RDS default parameter group's values. infra/rds.tf declares no parameter group, and I did not establish whether `rds_superuser` may run (b2).
- pgaudit's behaviour: it is absent from the image.
- `log_statement='mod'` and `'ddl'`: not driven. The docs say a SELECT is not logged under them.
- The configured (410) and required (503) postures: read, not driven.
- Phase R's positive control: the 6 new lines from that role's session were not printed, so "suppressed" there is consistent with the setting, not proved by a visible statement line.
- C1's `STATEMENT:` line: not printed. Only its 0-hit count is measured.
- Whether a new witness module counts as a checker change under rulings 64/89, and whether it joins E\*.
- Whether a gate would refuse an in-place edit of 0092's comment (`file_sha256` is reconciled at apply time, db/apply_harness.py:13, :350).
- Whether or when the AC-16 seams land.
- Any real deployment's logging posture.

## Disclosures

- **The login's location:** it is in `session.py`; the brief's grep pointed at `console_api.py`.
- **The merge check:** I used `git merge-file` on scratch copies against a geometry sketch, not `git merge-tree`. No cure commit exists, and making one would write objects into H's repository. The sketch is not a cure and never entered a repository.
- **Containers:** two sequential runs, each with one container named `spine-intake-test-pg-5093`, each removed; the final count is 0. Inside them I created fictional seats, a `'$2a$'` seat and a throwaway non-superuser role.
- **What I printed:** only fictional values — the `fiction-5093-*` passwords, the fictional tenant UUID and the handles. My tool output also showed 0092's published sandbox credential while I was reading 0092; I have not reproduced it here.
- **The hand's untracked files:** I read the docket line, door 5029's report (lines 64-80 and 128-136) and RULINGS_2026-10-11.md:41-43 / :89, read-only, from H's untracked tree. None of them is on `main`.
- **Walls:** no walled path was opened, and the export excluded all three.
- **Searches:** one web search, on the bcrypt changelog.
- **Files written:** only in the scratchpad — `main.tar`, `main/`, `drive/*.py`, `run1.out`, `run2.out`, `merge/*`.
- **Cost:** tokens unmeasured.

