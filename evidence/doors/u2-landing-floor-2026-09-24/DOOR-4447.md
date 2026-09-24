# DOOR 4447: u2-landing-floor (U2 / U2b / U2c)

Checker: worker 4447, Claude Opus 5.5. I built none of this. Report-only, no agents spawned. Ruling 89: only a BEHAVIOUR or SECURITY finding blocks. Everything else here is advisory.

## Tips pinned

Worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/u2-4446`, branch `claude/u2-landing-floor-4446`, pinned with `git log --format=%H origin/main..HEAD` while `origin/main` was still `d66930950b19567aee391b9c6e7b6ad06ae17301`:

| Commit | Full SHA | Files |
|---|---|---|
| U2 | `972ceffa8b47c21b47afe003db260dd63d49f331` | infra/migrate.py (new), infra/migrate.sh (+4/−54), packages/spine/tests/test_migration_release.py (new) |
| U2b | `553432ac31e493e5c91a5e800a7f63471cce5111` | packages/spine/api/app.py (+21/−3) |
| U2c | `68351ac5b9bd58f58a12657140bed75e96bd3d8e` (HEAD) | packages/spine/api/oidc.py (+3/−1), packages/spine/tests/oidc_expiry_rsa.py (new), packages/spine/tests/test_oidc_expiry.py (new) |

**Base moved during the review.** At 2026-09-24 10:15:14 +0530 a fetch by some other process (not me) fast-forwarded `refs/remotes/origin/main` from `d6693095` to `95a4e2b8e17045edddeb9c649f42690c090fc8ff`. That is six instrument/record commits, `4372e53e..95a4e2b8`. They change seven other files, including `packages/spine/tests/test_fictional_register.py`. None of those files overlaps the branch's seven. `git merge-tree --write-tree 95a4e2b8 HEAD` merged cleanly and listed no conflicts. Every finding below is against the pinned base `d6693095`.

## Item 1: U2, the migration release runner (`972ceffa`)

**What the runner does.** I read `infra/migrate.py` in full (276 lines).

- **Gates.** It checks the gate word and the owner DSN again itself (`migrate.py:251–254`), on top of the unchanged shell gates at `migrate.sh:40–53`.
- **Capture.** `capture()` (`:134–165`) globs `*.sql` and requires every name to match `[0-9]{4}_[a-z0-9_]+\.sql` (`:139–140`). It refuses duplicate versions (`:142`) and any gap, because versions must run contiguously from 0001 (`:143–144`). Each file is read exactly once (`:147`), and the SHA-256 is taken of those bytes (`:164`).
- **Envelope check.** Each file must have exactly one `BEGIN; … COMMIT;` envelope (`:149–150`). Top-level SET, RESET or DISCARD is refused unless it is `SET LOCAL app.tenant_id = literal` (`:156–158`). Internal transaction control is refused (`:159–161`), and so are unquoted routine bodies (`:162–163`). The lexer refuses psql backslash commands, NUL bytes, `U&` tokens, non-ASCII unquoted tokens and the parsing-control names (`:39–131`).
- **Script.** `script()` builds one psql stream (`:184–247`). It pins the session settings (`:187–191`), takes a session advisory lock with `pg_try_advisory_lock` and refuses if the lock is busy (`:199–201`), and loads the captured manifest into a temp table (`:204–205`). It then checks the existing ledger. A `spine` schema without a ledger is refused, and so is an empty ledger. Otherwise the ledger must be exactly the captured prefix: same count and a symmetric EXCEPT on (version, sha) (`:168–181`, `:207–219`).
- **Applying.** Only migrations with index above the applied count run (`\if :release_pending`, `:223`). Inside each migration's own transaction, just before its COMMIT, the runner fills in the real sha. It updates only the row whose sha is still the placeholder, requires exactly one row changed, and re-checks that the ledger is the prefix up to that migration (`:227–237`). A final check runs at `:240–245`. psql is started with `exec` and flags `-X -w -v ON_ERROR_STOP=1 -qtA -f -`, reading from an anonymous temp file (`:264–267`).

**Twice, out of order, or silently skipped: none are possible.**
- Order comes from the sorted, contiguous versions.
- A migration runs only if its index is above the verified applied count, so an applied one cannot run again.
- A migration that does not record its own placeholder row, or records the wrong version, raises and rolls back.
- Every commit and the end of the run re-check the ledger against the captured prefix.
- Cooperating runners are serialized by the session lock.

The maintained tests exercise all of this (`test_migration_release.py:281–459`). My own probe showed a ledger newer than the corpus is refused: I added a fake row `0125` and got `psql:<stdin>:167: ERROR:  migrate: ledger is not the captured prefix (changed history, hole, unknown version or placeholder)`, exit 3. I then deleted the row.

**SQL outside the migration files.** I extracted every runner-written line of main's generated script (965,966 bytes). Besides the migration bytes, the runner writes only:
- session SETs: client_encoding, standard_conforming_strings, backslash_quote, app.tenant_id='', search_path=public;
- an encoding check;
- the advisory lock;
- two TEMP tables and the manifest INSERT;
- ledger count and EXCEPT checks;
- the placeholder-only `UPDATE spine.schema_migrations`;
- psql `\gset`, `\if`/`\endif` and `\echo` lines.

Nothing else. Filenames (restricted charset), 4-digit versions and hex shas are the only values interpolated, so the runner's own SQL has no injection surface.

**Secrets.** The runner reads only the environment variables `RUN_GATED_MIGRATE` and `SPINE_MIGRATE_DATABASE_URL`. The DSN goes to psql's argv, as it did in the old `migrate.sh:63`. It is never printed: the messages at `:260` and `:275` do not contain it. No file-based secret is read.

**Main's real corpus (0001–0124, where 0124 is `0124_a_shreddable_home_for_ai_prose.sql`).**
- The packet's own manifest matches main byte for byte on 0001–0123 (123 identical, 0 differing). Only 0124 differs (`0124_the_review_opening_stays_private.sql` in the packet).
- Static capture of main's corpus: `captured 124 first 0001_tenants_and_rls.sql last 0124_a_shreddable_home_for_ai_prose.sql 05a476134d44a3fd`.
- End to end through `bash infra/migrate.sh` on a fresh PG18 in my own container: `migrate: captured 124 migration files before connecting` … `migrate: applied 0124_a_shreddable_home_for_ai_prose.sql sha 05a476134d44…` … `migrate: verified 124 captured migrations; previously applied 0`, exit 0.
- Second run: `migrate: verified 124 captured migrations; previously applied 124`, exit 0, with no `applied` lines.
- The ledger equals `[version|sha256(file)]` for all 124 rows (`True`).
- **The runner's end state matches the test-harness path** (`db_util.start_db`, which pipes each raw file): `pg_dump --schema-only` differs by 0 lines out of 7,358. Data is 67 tables with equal row counts. Only three seed tables (`spine.operators`, `spine.send_policy`, `spine.tenants`) differ, and only in timestamps, random UUIDs and bcrypt salts. After masking those, nothing differs.
- For this run I added a scratchpad psql shim that runs psql inside my container, because the host has no psql. The maintained test's proxy works the same way.

**What the −54 lines did, and where each safeguard went** (old `migrate.sh`, `d6693095`):

| Old lines | What it did | Replacement |
|---|---|---|
| 57–61 `sha256_of()` | Hashed a file with sha256sum or shasum, re-reading it from disk | `hashlib.sha256` over the single captured read (`migrate.py:147,164`). No re-read, so no TOCTOU gap. |
| 63 `PSQL=(psql "$DSN" -v ON_ERROR_STOP=1 -qtA)` | psql invocation | `migrate.py:267`: same flags plus `-X` (ignore psqlrc) and `-w` (never prompt) |
| 65–73 glob `[0-9][0-9][0-9][0-9]_*.sql`, count, refuse empty | Built the corpus; ignored non-matching names | `:135–144`: strict name check that refuses instead of ignoring; also refuses duplicates and gaps; `:136` refuses empty |
| 74 echo count | Output only | `:260` |
| 76–87 apply loop | Ran **every** file, each in its own session, on **every** run. There was no pending detection, so it was bootstrap-only. It then ran `UPDATE … SET file_sha256=<current file sha> WHERE version=…` in a separate session, overwriting whatever was recorded. | `:222–239`: one session, pending migrations only, placeholder-only update inside the migration's own transaction, prefix re-checked |
| 89–94 row count must equal file count | Post-hoc count check | `verify_sql(count)` count leg (`:171`, final at `:240–245`) |
| 95–108 per-row sha vs a re-read of the file | Post-hoc hash check | Symmetric EXCEPT against the captured manifest (`:172–178`) |
| 110 success echo | Output only | `:244` |

Lines 1–56 are byte-unchanged: banner, `set -euo pipefail`, gate 1, gate 2 (the "role guard" that `infra/iam.tf:103` and `infra/rds.tf:72` cite), and the psql check. The added lines 57–60 check for python3 and `exec` migrate.py. **No safeguard was removed.** Each one is replaced by an equal or stronger check.

Refusal witnesses:
- Unset gate word: `migrate: REFUSED. This is a gated release step (DEPLOY_RUNBOOK §IV-A step 3),`, exit 2.
- Unset owner DSN, even with the app DSN set: `migrate: REFUSED. SPINE_MIGRATE_DATABASE_URL is unset.`, exit 2.
- `migrate.py` run directly without the word: `migrate: REFUSED: explicit gated release word is required`, exit 1.

**Maintained regression.** Command: `SPINE_TEST_WORKER=4447 python3 -m unittest packages.spine.tests.test_migration_release`, plus `PYTHONDONTWRITEBYTECODE=1`. Verbatim output:
- `migration-release: spine-intake-test-pg-4447 sha256:2ba9ca5f… PostgreSQL 18.6 (Debian 18.6-1.pgdg12+2) on aarch64-unknown-linux-gnu, …`
- **`migration-release: current corpus 124 hashes and repeat verified`**
- `migration-release: cleaned spine-intake-test-pg-4447`
- **`Ran 18 tests in 36.499s`** / **`OK`**

This test runs with `--network none` and binds no port. Port 9948 was used by the `db_util` modules.

## Item 2: U2b, the report text boundary (`553432ac`)

**The change.**
- Imports at `app.py:26–29`.
- Line 31 is `from pydantic import BaseModel, ConfigDict, Field, field_validator`.
- A handler at `app.py:47–53`. For `POST` on `/api/reports` it returns `JSONResponse(422, {"detail": "Invalid report input."})`. Every other route goes to FastAPI's own `request_validation_exception_handler`.
- An after-mode `@field_validator('content_text', 'reporter_ref')` at `app.py:170–175`, the last member of `ReportIn`. It refuses a NUL and returns the value unchanged.

`ReportIn` has only three fields, and `occurred_at` is a datetime, so both text fields are covered. `create_report` opens `_conn()` only after validation (`app.py:482–484`), so a refused body never reaches storage.

The lone-surrogate refusal is not in the new validator. It comes from Pydantic's own `string_unicode` type error, which is now answered by the fixed handler. Model probe: `['string_unicode'] for ['content_text']`.

**Driven through the app's TestClient** against worker 4447's DB, HEAD's app side by side with main's `app.py` loaded from a scratchpad copy. "Echo" means the response contained the input marker or an escaped NUL or surrogate.

| Request | HEAD | main |
|---|---|---|
| NUL in content_text | `422 {"detail":"Invalid report input."}`, no echo | `500 Internal Server Error` |
| NUL in reporter_ref | 422 fixed, no echo | 500 |
| lone surrogate `\ud800` in content_text | 422 fixed, no echo | 500 |
| lone surrogate in reporter_ref | 422 fixed, no echo | 500 |
| NUL, `/api/reports?x=1` | 422 fixed | 500 |
| empty content_text | 422 fixed | 422 `string_too_short` detail |
| 20,001 chars | 422 fixed, no echo | 422 detail **echoing the input** |
| forged `verification_tier` (extra=forbid) | 422 fixed, no echo | 422 detail **echoing the input** |
| malformed JSON | 422 fixed | 422 `json_invalid` detail |
| normal report | `200 {"disposition":"admitted",…}` | 200, same shape |
| 20,000 chars | 200 | 200 |
| other route: deflection with malformed id | 422 default detail, identical | same |
| SMS missing `body` | 422 default detail, identical | same |
| SMS NUL / SMS lone surrogate | 500 / 500 | 500 / 500 (unchanged) |
| SMS normal | 200, identical reply | same |

- **No other behaviour changed.** Status codes are the same except the former 500s, which are now 422s. Length limits are unchanged. There is no normalisation: model probe `combining sequence preserved: True`. `reporter_ref=None` is still accepted. The one visible change is that the 422 body for `POST /api/reports` is now the fixed text for every validation error (advisory A5).
- **SMS route behaviour is unchanged.**
- **`StrictBool` and `model_validator` are absent** from HEAD's `app.py`. There are 0 added lines in the whole branch diff naming `StrictBool`, `model_validator`, `submit_received_report`, `is_r3_card`, `tenant_transaction`, `receipt_intake`, `affirmative_emergency_request` or `request_id`. No R3 module entered the tree.
- **Rebase check, done without opening the R3 directory.**
  - Reverse-applying the packet's own `candidate/validation.patch` (`4465eff6…`) to the reviewed candidate (`9f57029a…`) gives exactly `3a548195bfcb4935…`. That is the manifest's `original_source_sha256`.
  - The base→main diff and the candidate→HEAD diff have identical change bodies except the one import line. The base carries R3 names that main lacks (for example 12× `request_id`, 3× `submit_received_report`).
  - Main's `app.py` last changed at `95bad00e` (2026-08-28).
- **Tests** (`SPINE_TEST_WORKER=4447`):
  - `test_api`: **`Ran 20 tests in 33.355s` / `OK`**
  - `test_intake_interstitial`: **`Ran 4 tests in 16.188s` / `OK`**
  - `test_sms_inbound`: **`Ran 10 tests in 15.496s` / `OK`**

## Item 3: U2c, OIDC finite expiry (`68351ac5`)

**The change.** `import math` at `oidc.py:70`. At `oidc.py:427–429` the guard becomes `not isinstance(expiry,(int,float)) or isinstance(expiry,bool) or (isinstance(expiry,float) and not math.isfinite(expiry))`, so a non-finite float is refused. The signature check (`:409`), issuer, audience/azp, nonce, subject and `expiry + CLOCK_SKEW_SECONDS < now` (`:430`) are untouched.

**Matrix.** Genuinely signed fictional tokens run through `validate_id_token` on main's and HEAD's `oidc.py`:

| exp | main | HEAD |
|---|---|---|
| NaN | ACCEPT | refuse |
| Infinity | ACCEPT | refuse |
| 1e309 | ACCEPT | refuse |
| 1e10000 | ACCEPT | refuse |
| -Infinity, -1e309 | refuse | refuse |
| missing, null, `"1700000300"`, true | refuse | refuse |
| 1700000300, 1700000300.5, 10^400 (int), 1699999940 (skew edge) | ACCEPT | ACCEPT |
| 1699999939.75, 0 | refuse | refuse |
| NaN with a tampered signature | refuse | refuse |

So only the four non-finite forms changed. The accepted window for a valid `exp` is the same. A missing or non-numeric `exp` is still refused.

The committed test module run against main's old `oidc.py`: `Ran 11 tests in 1.161s` / `FAILED (failures=4)`. The failing subtests are `expiry='1e309'`, `'1e10000'`, `'NaN'` and `'Infinity'`, which matches the maker.

**Key hygiene.** `oidc_expiry_rsa.py:10–39` is identical to `test_session_oidc.py:63–92` on origin/main, which main describes as "A THROWAWAY 2048-bit RSA keypair … it signs a fake issuer's tokens on a loopback port" (`test_session_oidc.py:55–62`). No new key material entered. The issuer, client secret, nonce and subject in `test_oidc_expiry.py:14–20,45` are fictional (example.edu and `fictional-…` strings). No real issuer or provider call.

**Tests:**
- `test_oidc_expiry`: **`Ran 11 tests in 1.124s` / `OK`**
- `test_session_oidc`: **`Ran 40 tests in 32.911s` / `OK`**
- `test_session`: **`Ran 18 tests in 15.741s` / `OK`**

## Item 4: Tenancy and closure

- `test_tenancy_guard`: **`Ran 11 tests in 15.967s` / `OK`**
- `test_suite_integrity`: **`Ran 6 tests in 22.608s` / `OK`**
- `test_workorder` (run last): **`Ran 72 tests in 17.637s` / `OK`**
- `docker ps -a --filter name=spine-intake-test-pg-4447` returned nothing, so there was nothing to remove. The container used by my own probes was removed earlier with `docker rm -f -v`. No other container was touched.
- `git diff --name-only d6693095..HEAD` lists exactly the seven files in the table above: no sealed path, no `db/migrations/` file, nothing outside the three packets. Each commit touches only its own packet's files (`git show --stat`).
  - The same command against `origin/main`, run before the base moved, gave the same seven files.
  - Run after the move, `origin/main..HEAD` lists 14 files. The extra seven are main's own new files seen in reverse, not branch content.
- `git status --porcelain` was empty before and after. The `--ignored` listing is identical to the baseline.
- My writes were scratchpad files; my own container, now removed; and the unreferenced tree objects that `git merge-tree --write-tree` wrote to the shared object store. No ref, index or worktree change.

## Item 5: The maker's claims against the evidence

| Claim | Result |
|---|---|
| U2 committed bytes: migrate.py `c6d60cbd…`, migrate.sh `01d00029…`, test `b0fbacec…` | **Holds.** Recomputed, and they equal v4/integration-v2 candidate bytes. Applying the packet's `candidate.patch` (`04ce0513…`) to base `migrate.sh` reproduces all three. |
| Both packet reviews bind those digests and say "SAFE TO LAND" | **Holds.** `independent-review-one.md` `860eff63…` (table lines 11–14; `**SAFE TO LAND**` at line 127) and `independent-review-two.md` `b35f3cf1…` (lines 18–24; line 138). |
| Base migrate.sh = packet base `051164aa…`; db_util `1fdd84c3…` | **Holds.** |
| 0001–0123 byte-identical; only 0124 differs | **Holds.** 123 identical, 0 differing. |
| "No reconciliation was needed" (U2) | **Holds.** Bytes unchanged; main's corpus captured, applied, verified and a no-op on repeat; schema equals the harness path. |
| U2 18 tests OK, corpus 124 | **Holds**, reproduced on worker 4447. |
| U2b base is R3 iteration-06 `3a548195…`, not main | **Holds.** Reconstructed from the packet's own files without opening the R3 directory. |
| Only the delta was carried; equal to base→main apart from line 31 | **Holds.** |
| Two reconciliations (line 31 import; validator as last member at ~169–175); +21/−3; bytes `8d4a5856…` ≠ reviewed `9f57029a…` | **Holds.** Validator at `app.py:170–175`. |
| U2b reviews `32da9ab3…` PASS, `32a9c8e9…` APPROVE | **Holds.** Both are source-only. Reviewer two's root-path limit is carried as advisory A6. |
| U2c: `oidc.py` = candidate01 `2da5c132…`; base `2f404dea…` (last changed 2026-08-21) | **Holds.** The +/− lines equal `candidate.patch` `ad6dc178…`. |
| U2c: RSA helper = `fictional_rsa.py` `1071a5a1…`; test = `test_expiry.py` `300cc1d1…` except line 11 → `41cf9a98…` | **Holds.** `diff` shows only line 11. |
| U2c reviews `3e9c32e6…` / `7fa40fd6…`, and the old code fails 4 | **Holds.** The failures were reproduced. |
| Extra runs: test_living_loop, test_full_loop_rehearsal, test_session_tool | **Not re-run.** Outside my mandate. |

## BLOCKING findings

- **U2 (`972ceffa`):** none.
- **U2b (`553432ac`):** none.
- **U2c (`68351ac5`):** none.

## Advisory (non-blocking)

1. **U2: session settings differ from the test harness.** The release session pins `search_path=public`, `app.tenant_id=''` and the encoding/escape settings (`migrate.py:187–191`). `db_util.start_db` pipes raw files with server defaults. I proved the two equivalent for main's 124 migrations on default PG18 as superuser. A future migration could still diverge silently; for example, `0092:38 CREATE EXTENSION pgcrypto` has no SCHEMA clause, so it follows search_path. Keep the two paths aligned, or add a schema-equivalence witness.
2. **U2: new prerequisites on the release host.** python3 must be on PATH, and `infra/migrate.py` must travel with `migrate.sh`. The image does not ship `infra/` (Dockerfile:89 copies only `packages/`, and `.dockerignore` excludes more). `-w` means no password prompt and `-X` ignores psqlrc. If anything is missing the step fails closed.
3. **U2: stricter admission than the old script.** A non-conforming `*.sql` name, a gap, a duplicate, or an unsupported envelope now refuses the whole release instead of being ignored. Main's corpus conforms.
4. **U2 test: needs the image already on the host.** It runs with `--pull=never` (`test_migration_release.py:110,130`), so on a cold host it errors instead of pulling. Review one disclosed this.
5. **U2b: fixed body for every validation error on the route.** All 422s on `POST /api/reports` now return the fixed body, including empty, over-length, extra-field and malformed-JSON bodies. OpenAPI still advertises `HTTPValidationError` for this 422, so the contract has drifted. The web client ignores error bodies (`web/src/ReportPage.tsx:46`), and the tests assert status codes only.
6. **U2b: literal path match.** The handler compares the path literally (`app.py:51`), so it would not match under a root_path or mounted deployment (reviewer two's limit). The named deployment (`Dockerfile:123`) runs uvicorn with no root path. A miss falls back to the old behaviour, not a worse one.
7. **U2b: SMS webhook still returns 500.** It still answers 500 to a NUL or lone surrogate in `body`, on both main and HEAD. Same defect class, outside this packet.
8. **U2c: no lifetime cap.** Finite huge integers are still accepted as `exp`, by design. The session has its own 12h TTL (`session.py:199`). `session.py:335–336` has the same non-finite shape, but it only parses cookies whose server HMAC has already been verified (`:327`), so it is not reachable without the server key.
9. **U2c: second review owed.** The map calls for a second non-builder review. This door is a non-builder review of the landed bytes; whether it satisfies the map is the orchestrator's call.

## Could not verify

- Whether main's new tracked-tree person-data register (`test_fictional_register.py`, changed in `4372e53e..95a4e2b8`, which landed during this review) accepts the three new tracked test files. It is walled: not run.
- The full oracle, `land.sh` and `crucible/boot.sh`. All walled.
- The runner under the production posture: a non-superuser owner, RDS, a schema named after the role in `search_path`, or non-default server settings. Only default PG18 as `postgres` was exercised.
- The old `migrate.sh` was not executed (the host has no psql). Its behaviour in the table above is from reading the code.
- The R3 base file itself was not opened (walled). Its digest was reconstructed from the packet's candidate and patch.
- The maker's extra runs (test_living_loop, test_full_loop_rehearsal, test_session_tool) were not repeated.

Per commit: U2 `972ceffa` SAFE · U2b `553432ac` SAFE · U2c `68351ac5` SAFE
SAFE
