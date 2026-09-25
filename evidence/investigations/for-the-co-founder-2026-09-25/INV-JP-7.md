*Landed copy: the co-founder's name is removed from this copy — 0 occurrence(s) in the body written as [the co-founder], 1 in the offering's folder name written as for-the-co-founder-2026-09-25 (records door 4578, B2: a real person's name is person-data; whether a first name alone is inside the class is the founder's to rule).*

*Offered copy (branch session GOAL [a03a17], 2026-09-26 01:10 IST): measured at `origin/main` `96a6c051` (25 September 2026) unless a branch is named inside; the record has since moved to `e04556f5` (journey 4 landed 01:02 IST on the 26th) — what aged is listed in `CROSSCHECK-2026-09-26.md`. 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4); nothing else differs from the report the agent wrote. Offered to the build session for its own verification, docket line and records landing; not landed by the offering hand.*

# JP-7 — Security, privacy, accessibility, usability, performance, reliability: what the record proves (report only)

*Investigator JP-7 (Claude Opus 5.5, report-only). I made nothing, changed nothing in the repository, spawned no agents. Written 2026-09-25, 23:46 IST (from `date`).*

- **Tree read:** `origin/main` = `96a6c05129f70a03cc4f224ec58ea096cd113305` (`git -C … fetch -q origin` exit 0, then `git rev-parse origin/main`, at 23:22:52 IST and again at 23:43 IST — unmoved). Read through a throwaway worktree `~/Work/.libration-platform-worktrees/jp-7` (detached at that sha; removed at the end).
- **Branches read (read-only, never checked out, nothing run from them):** `origin/claude/rls-probe-4558` (`8bc3e5fb`), `origin/claude/worker-db-restart-4559` (`f3051bc2`), `origin/claude/shard3-isolation-4561` (`755d8797`), `origin/claude/land-m4-j4-v2-2026-09-25`, `origin/claude/land-records-8v2-2026-09-25`. **Anything cited from a branch is not on main and is labelled so.**
- **What I ran:** one catalog count of main's schema in my own container (details in §1.1), `gh` read-only API calls (branch protection, run history, one CI log, repo visibility). No test module, no oracle, no gate.
- **One departure, stated.** The brief names `SPINE_TEST_WORKER=jp7`. `packages/spine/tests/db_util.py:25` reads it with `int(...)`, so `jp7` cannot run. I used `SPINE_TEST_WORKER=7707` → container `spine-intake-test-pg-7707`, port 13208 (both checked free first; `docker ps -a --filter name=spine-intake-test-pg-7707` → 0 afterwards).
- **Walls kept.** I opened no walled path and nothing under `~/Work/Libration Docs`. Every repository search carried `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*'` or was scoped to named code paths. In the sister website repo I read only `src/` and `index.html` (its `private/` and `submissions/` were excluded and not opened). One tool output printed the sandbox operator password seeded by a migration; it is a credential class and is named below by path only, never by value.
- **Where I chose the conservative reading, I say so.** "Doored" below means a door file on main shows the witness module run green at the door's own tree; CI then re-runs it on every landing. A door report on a branch is cited as "on branch, not main".

---

## 0. The account in eight lines (each line is backed in §1–§3)

1. **The refusals are the platform's strongest proven part.** Of 61 refusal rows in the capability ledger, 52 are GREEN (a door drove the witness), 8 AMBER, 1 RED (my tally of `exchange/CAPABILITY_LEDGER.md` rows by class and state; it matches the file's own generated counts, `:98-115`: GREEN 54 in all, 52 of them refusals). Session tamper/expiry, the route census, the tenant-predicate sweep, fictional-only data, the send locks and the export gate are among them.
2. **Tenant isolation on the connection the code actually uses rests on application predicates, not on the database.** Every tenant table has row-level security (my count: 68 tables, 54 with RLS, 55 policies), but every runtime connection is the PostgreSQL superuser, for which RLS does not bind (`console_api.py:338-345`, `session.py:235-246`, `worker.py:353-366`). The role on which RLS binds (`spine_app`, `0116:38`) is used by no runtime path; switching to it is Gate A (the founder's act) and is recorded as breaking the intake drain ("P0 at Gate A", `crucible/BOOK_V_THE_GAP_LIST.md:1581`). **That coupling has no row in the capability ledger.**
3. **Privacy boundaries are thin in three places a privacy officer will find at once:** anyone who can reach the server can read every report's words from the open queue (declared posture, fork Q-13, open); every operator seat can download a whole-campus export carrying each reporter's contact, a roster-match flag for every texting number and who reported an emergency (door 4550); there is no role separation among operator seats and no read-access log.
4. **Nothing in the code can reach a real person by SMS or e-mail:** no adapter exists; the kill switch and the 150-person cap are stored and enforced at the send fence (doored).
5. **Accessibility is automated-layer only:** axe, focus and live-region checks run and gate CI; no assistive-technology run, ten console acts have no screen, the recipient's notice page has no `lang` and no guidance, and there is **no usability evidence with a person**.
6. **Performance has no load, soak or throughput measurement on main**; every AC floor is `UNMEASURED`.
7. **Reliability:** CI is green at `96a6c051`; main went red five times on 2026-09-24. The standing worker does not survive a database restart on main (door 4553, on a branch; the cure is not doored). The platform has never been deployed, so "it stayed up" has no measurement to point at.
8. **Documents that claim more than the bytes:** the ledger's J-4 row and the journeys map say database restarts are handled (a door measured the opposite); an August door record says "Isolation is the database's now"; the ledger's tenancy row is wider than its own witness's stated bound (§3).

---

## 1. The eight dimensions

Column words are COMMON's: **PROVEN** · **BUILT, NOT PROVEN** · **IN PROGRESS** · **NOT STARTED** · (and separately) **CLAIMED, NOT SUPPORTED**.

### 1.1 Tenancy and data isolation

**Measured by me (not a door), at `96a6c051`:** `SPINE_TEST_WORKER=7707 python3 <scratch>/jp7_catalog.py`, which calls main's own `db_util.start_db()` (all 125 migrations) and queries the catalog. Output, copied:

```
container spine-intake-test-pg-7707 port 13208 migrations 125
tables 68 rls_enabled 54 force_rls 54 no_rls 14
no_rls == GLOBAL_TABLES: True | no_rls - GLOBAL: [] | GLOBAL - no_rls: []
rls_enabled but not FORCE: []
policies, tables_with_policy (55, 54)
rls tables with no policy: []
role ('postgres', True, True, True)
role ('spine_app', False, False, False)
role ('spine_console_owner', False, False, False)
role ('spine_console_reader', False, False, False)
test DSN connects as ('postgres', True, True)
stopped
exit=0
```
(Definitions: "tables" = `pg_class.relkind IN ('r','p')` outside `pg_catalog`/`information_schema`/`pg_*`; role tuple = `rolname, rolsuper, rolbypassrls, rolcanlogin`.) This agrees with maker 4558's figures (68 / 54 / 14 / 55; commit `8bc3e5fb` message) and with `test_migrations.GLOBAL_TABLES` (14 names, `packages/spine/tests/test_migrations.py:56`). **The role line on main, verified:** `db/migrations/0116_the_role_that_rls_binds.sql:38` reads `CREATE ROLE spine_app NOLOGIN NOSUPERUSER NOBYPASSRLS`. The 55th policy is `global_episodes_visible` on `spine.send_freeze_episodes` (`0083:156-157`, `USING (tenant_id IS NULL)`), per the maker's hand-back as the docket copies it (`DOCKET-2026-09-25.md:322` on the records branch) and the migration text.

| capability | column | evidence | what is missing |
|---|---|---|---|
| Every statement on a tenant table carries its own tenant scoping; an unset tenant context refuses (R-ALL.tenancy) | **PROVEN** | witnesses `tests/test_tenancy_guard.py::TenancyGuard::test_NO_STATEMENT_TOUCHES_A_TENANT_TABLE_UNSCOPED`, `…::test_AN_UNSET_CONTEXT_REFUSES_AND_A_MATCHING_ONE_PASSES`; door `evidence/doors/r1-engine-unit-2026-09-24/DOOR-4522.md:100` ("test_tenancy_guard \| Ran 11 tests … \| OK"); re-run by door 4550 (`evidence/doors/m4-j1-2026-09-25/DOOR-4550.md`, fourth check: "`test_tenancy_guard exit=0`: `Ran 11 tests in 25.715s` / `OK`") | The witness is a static source sweep with a stated bound: it "cannot see: SQL assembled at runtime from non-literal parts … and a tenant assignment deep in a SET list reading as a predicate" (`test_tenancy_guard.py:165-168`). Door 4522 ran at `64b004d7`, which "is not an ancestor of `main`" (ledger `:27`). **This predicate discipline is the load-bearing isolation on today's connection.** |
| RLS present on every non-global table (ENABLE + FORCE + a policy) | **BUILT, NOT PROVEN** as a runtime control | text lint `test_migrations.py::…::test_rls_law_every_table` (`:1821-1840`: checks the statements exist, not the policy expression); my catalog count above | Binds no runtime connection: "this connection is `postgres`, rolsuper/rolbypassrls — measured true on the live database — so RLS does not bind on ANY read this `_conn` opens" (`packages/spine/api/console_api.py:338-345`); same in `session.py:235-246` and `worker.py:353-366`. No ledger row claims RLS as a control. |
| RLS binds for `spine_app` (wrong campus reads zero rows; cross-campus write refused) | **BUILT, NOT PROVEN** in the ledger's sense | `db/apply_harness.py:2291-2312` (the db-apply oracle row); August door record `evals/records/door-m3-the-floor-2026-08-27.md:25` "FINAL: CONFIRM"; CI log of run 36145808852 (`96a6c051`): "• gate: db-apply … ✓ pass" in all six shards (my read) | db-apply is an oracle row, not a `module::test`, and not in E\*. Investigator 4538 (report on branch `land-records-8v2`, not main): 44 of the 47 policies in `0001–0062` are "witnessed by it alone … **no unittest anywhere catches a tenant policy opened to `USING (true)` on those 44 tables.**" Investigator 4539 (same branch): "**No unit test reads `spine_app.rolbypassrls`.**" |
| Per-table live RLS probe as `spine_app` (the unit-test witness 4538 asked for) | **IN PROGRESS** | `origin/claude/rls-probe-4558` @ `8bc3e5fb`, `packages/spine/tests/test_rls_probe.py` (246 lines; red-first control at `:226-242`) | Not doored, not on main. I did not run it. |
| The application connects as `spine_app` | **NOT STARTED** (Gate A, the founder's act) | `0116:13-26` ("Gate A's apply is where the CONNECTION swaps"); `infra/secrets.tf:45` | **Known blocker not in the ledger:** `spine_app` has no DELETE on `spine.*` (`0116:50`), the damper deletes from `spine.intake_overflow` (`packages/spine/intake/damper.py:977`, `:1012`, `:1100`), and `test_access_matrix.py:393-410` asserts `DELETE: False` as law. Driven 2026-09-01: "the opportunistic drain's `DELETE` raises `InsufficientPrivilege 42501` before the arrival persists and a post-flood submit is WHOLLY LOST" (`crucible/BOOK_V_THE_GAP_LIST.md:1581`; `exchange/blind-investigation-2026-09-01/FABLE-RECORD.md:27-32`). Re-seen 2026-09-15 (`exchange/decision-enactment-2026-09-14/README.md:2494-2503`). I found no later grant (`git grep` of `db/migrations` for DELETE grants → only `0116:60`, `:78`, both `intake_meta`). Not re-driven by me. |
| A missing or cross-tenant id at the console answers a flat 404 (R-S5.tenant) | **PROVEN** | `tests/test_console_dispatch.py::Dispatch::test_a_MISSING_or_CROSS_TENANT_id_answers_the_FLAT_404_and_the_rival_stands`; DOOR-4522 | — |
| One process serves one campus | BUILT (a posture, not a control under test) | `session.py:491-500` ("The console is bound to one tenant (SPINE_TENANT_ID, the T0 house posture)"); `app.py:503`, `:531` read `SPINE_TENANT_ID` | ARCHITECTURE §7.2's pooled, transaction-scoped, pooler-probed design (`ARCHITECTURE.md:1843-1861`) is not what runs: connections are autocommit with a session-level GUC (`console_api.py:332-354`, `worker.py:367-373`). No pooler exists. |
| Per-tenant encryption keys (KEK), crypto-shred | **NOT STARTED** (the KMS slice and key ceremony) | `packages/spine/store/envelope.py:7-11` ("WRAP MODE — DEV-IDENTITY … wrapped_dek stores the salt UNWRAPPED"), `:50-56` (plaintext stays in `spine.reports.content_text` until the KMS slice) | The KEK and the ceremony are his. |

**What a campus security officer would ask that the record cannot yet answer**
- As which database role will the production service connect, on what date, and what happens to intake that day? (The record's answer is "Gate A", with a P0 recorded against it and no ledger row.)
- Who, today, can read across campuses? (Any process holding the superuser DSN; there is one DSN, `infra/secrets.tf:43-47`.)
- Is there any automated test that fails if a tenant policy is opened? (Only the db-apply harness today; the per-table unit probe is on a branch, not doored.)
- Is our data in its own database or pooled? Is it encrypted with a key only we control? (Pooled design; per-tenant keys not built.)

### 1.2 Authentication and authorization (the console API)

(The brief names `packages/spine/console_api.py`; the file is `packages/spine/api/console_api.py`, 3,377 lines, beside `api/session.py`, 860 lines, and `api/oidc.py`, 438 lines.)

| capability | column | evidence | what is missing |
|---|---|---|---|
| Operator session: signed HMAC cookie, 12 h, HttpOnly, SameSite=strict, `Secure` by scheme; tampered or expired refused; a login body cannot smuggle an identity; the password is verified (bcrypt in SQL); refusal is one sentence (R-OP.session) | **PROVEN** | `tests/test_session.py::SessionSeamTest::{test_a_tampered_token_is_refused, test_an_EXPIRED_session_token_is_refused, test_login_body_cannot_smuggle_an_identity, test_login_is_an_anti_oracle, test_the_password_is_actually_verified}`; door `evidence/doors/u2g-console-text-2026-09-24/DOOR-4472.md:246` ("test_session Ran 18 tests … OK"); code `session.py:194-199`, `:297-338`, `:601-617` | — |
| Every console route the app serves is gated by `require_operator` except named exemptions (R-OP.census) | **PROVEN** | `tests/test_console_route_guard.py::TheConsoleAuthorizationCensusIsDerived::test_EVERY_console_route_is_gated_except_the_named_exemptions`; DOOR-4522 `:124` ("Ran 7 tests … OK") | The census drops HEAD and OPTIONS (`test_console_route_guard.py:222-226`) and cannot see into opaque mounts; door 4550 A15/A21 (§2, S1). |
| A body naming the acting human is refused (R-OP.names); invisible reasons refused (R-OP.reason); NUL/surrogate refused value-free (R-OP.text) | **PROVEN** | ledger `:300-301`, `:299`; doors DOOR-4522, DOOR-4472 (`:259` "test_reason_visible Ran 22 tests … OK") | — |
| Session-less console reads, open by declared posture: the queue, per-card evidence, send-posture; per-card notices "docketed open" | **BUILT, finding open** | `test_console_route_guard.py:84-127` (RATIFIED_PUBLIC), `:159-166` (DOCKETED_OPEN: "OWED: the founder's ruling"); `app.py:481-505`, `:508-534` | The queue serves `report_id` and `content_text` to anyone (`packages/spine/console/queue.py:136`, `:151-152`); fork Q-13 "THE FIRST READ PATH IS UNAUTHENTICATED" (`fix_plan.md:18759-18772`) is still a standing posture question (`FORK_INVENTORY.md:71-72`). |
| Role-based authorization (who may do which act) | **NOT STARTED** | `spine.operators` has no role column (`db/migrations/0092_the_seat_gets_a_witnessed_name.sql:40-65`; later alters only `0099`, `0107`) | Every active seat of the campus may perform every act and every read, with one exception: the plain acknowledgment requires session = assignee (`console_api.py:2925-2940`). Door 4552 A1: a page addressed to the on-call contact can be answered by any seat (§2, S5). The shield-officer seat does not exist (G-A16-b, WAITS-FOUNDER). |
| A disabled seat stops at once | **BUILT, NOT PROVEN** as its own ledger row (witnessed inside J-2) | `session.py:488-519` (directory re-read on every request); ledger J-2.interrupted `:226` | — |
| Server-side session revocation | **NOT STARTED** (the T1 seam) | `session.py:853-859`: "a token already copied elsewhere stays valid until it expires" | ledger J-2.interrupted AMBER. |
| Brute-force protection on sign-in | **NOT STARTED** (nothing found) | `git grep` for rate-limit/lockout/throttle/WAF over `packages/spine/api` and `infra/` → none (one unrelated comment, `app.py:942`) | Absence is by search, not proof; a proxy outside the tree could exist. The latency oracle on unknown handles is named and accepted for T0 (`session.py:628-640`). |
| Seeded operator seats | BUILT (sandbox) | three seats with a published sandbox password class, marked non-production (`0092:77-97`) | How production seats are provisioned, and what becomes of the sandbox seats, is not in code; the SSO latch `oidc.required()` closes the password path when declared (`session.py:663-668`). |
| SSO (OIDC authorization-code; directory decides, IdP asserts) | **BUILT, NOT PROVEN** as a ledger row (I-9 is SCOPE-PHASE-2) | `api/oidc.py`; `test_session_oidc` "Ran 40 tests … OK" in DOOR-4472 `:247` | Unconfigured in this tree (`session.py:143-152`); SAML2/MDQ/Entra are SC-P2.sso. |
| Member authentication | **NOT STARTED** (WAITS-FOUNDER) | G-A13-a (`ledger :184`): "Member authentication beyond `unverified` (Q-36) is his" | Members are unauthenticated; the tier is always `unverified`. |
| Webhook authenticity (SMS inbound, e-mail delivery events) | **NOT STARTED** | I-2 `:235` "UNAUTHENTICATED IN THE SANDBOX"; I-4 `:237`; G-I-2g, G-I-4g RED | Signature validation comes after the provider accounts. |
| The stranger's lane: the export refuses without a session and names nobody (R-S8.export-gate); a stranger verifies a file an operator hands them with the published CLI | **PROVEN** (the gate) / **BUILT, NOT PROVEN** (the verifier path: HEDGED) | `tests/test_console_ledger.py::ConsoleLedgerTest::{test_both_card_ROUTES_refuse_FLAT_with_no_enumeration_oracle, test_the_export_REFUSES_without_a_session_and_NAMES_NOBODY}`, DOOR-4522 `:131`; J-5 AMBER `:221` | What the stranger then holds is the whole campus chain (§1.5). |

**Officer questions the record cannot answer yet:** Which staff can do which acts (there are no roles)? How are seats created, reviewed and removed, and by whom? How is a stolen session cut off before 12 hours? What limits password guessing? Who has read the reports (no access log, `packages/spine/criteria/people.py:22-26`: "there is no access log and no anomaly surface in this schema")? Why can an unauthenticated caller read report text?

### 1.3 Egress and the protection of real people

| capability | column | evidence | what is missing |
|---|---|---|---|
| No SMS or e-mail can reach a person | **BUILT (by absence, in code)** | `packages/spine/notify/sms.py:3-8` ("NOTHING in this repo can reach a phone"), `notify/email.py:3-5`; `worker.py:111-121` (no adapter assembled); runtime network imports are only `api/oidc.py:73-74`, `proof/tsa.py:34`, `understand/client.py:80,83` (`git grep` of import lines, non-test) | A structural fact, not a tested one; the day an adapter lands it ends. I-1/I-3 AMBER; G-I-1g, G-I-3g WAITS-FOUNDER. |
| Tests cannot egress | BUILT | socket tripwire `packages/spine/tests/__init__.py:36-79` (refuses every non-loopback connect) | Tests only; not a runtime control. |
| Kill switch (global + per-campus freeze) and blast-radius cap 150, stored and enforced at the send fence | **PROVEN** | `0067:22-47`; `dispatch.py:586-630`; R-S7.freeze `tests/test_console_freeze.py::FreezeRoute::test_the_FENCE_REFUSES_A_SEND_under_a_route_thrown_freeze` (DOOR-4522); R-S7.epoch `tests/test_epoch_hold.py::EpochHold::test_a_CAP_LOWERED_MID_HOLD_refuses_the_release` (DOOR-4464, redoor-d122) | Never drilled (SC-P4.kill-drill, Phase 4). Lock 1's type check not on the send path (G-A2-b RED); G-1 not on main (G-A2-a RED). |
| Emergency is never silenced: an urgent notice reaches an opted-out member (R-S7.emergency) | **PROVEN** | ledger `:280` | A design choice an officer should hear stated. |
| SMS STOP honoured (R-S1.sms-stop); STOP is per channel (ruling 116) | **PROVEN** (SMS) / **NOT STARTED** (e-mail opt-out before a first e-mail) | DOOR-4455; G-J1-b2 RED `:232` | — |
| Member words sent to a model provider only with the founder's funded key and under a spend ceiling (R-S2.funded-key, R-S2.spend) | **PROVEN** | `tests/test_living_loop.py::LivingLoop::test_the_MIND_REFUSES_ITSELF_without_the_founders_funded_key`, `…::test_the_SPEND_CEILING_refuses_BEFORE_anything_reaches_the_wire`; DOOR-4522 | Report text does go to the provider once configured. The runtime guard refuses prompts carrying non-fictional e-mail or phone shapes (`packages/spine/pii.py:155-179`, called at `understand/pipeline.py:1357`, `:1594`); "NOT CHECKED … names … postal addresses" (`pii.py:29-32`). Pre-model redaction is SC-P2.redaction-eval (Phase 2). Last real-provider record 2026-08-26, "59 run, 12 passed" (I-7). |
| The timestamp-authority act resolves its pinned anchor before egress (R-S8.egress) | **BUILT, NOT PROVEN** (HEDGED OpenSSL) | ledger `:296`; DOOR-4510 | Sends a hash, not person data. |
| What opens a real wire | **in ruling only** | ruling 71 (fake wires; `exchange/RULINGS_2026-09-24.md:397-419`), 85 (`:845-866`), 97 (SES sandbox, "fictional notices to his own verified recipient address and to no other", `:1359-1374`), 111 (SES domain, egress grant with a ceiling, Twilio when the pilot needs it, the design-partner search; `RULINGS_2026-09-25.md:42-43`), 100 (anything reaching a real person is his, `:5-6`) | No allowlist or recipient bound exists in code, because no adapter exists; ruling 97's bound would rest on the SES sandbox itself once built. |

**Officer questions:** Which third parties receive our members' words (model providers named in I-7), under what agreement, where, for how long? What stops a real phone number being messaged the day the adapter lands — a code allowlist, or a person's discipline? Has the kill switch ever been thrown in a drill?

### 1.4 Secrets, infrastructure, retention

| capability | column | evidence | what is missing |
|---|---|---|---|
| No person data in the tracked tree (e-mail and phone shapes against the fictional register) (R-ALL.person-data) | **PROVEN** | `tests/test_fictional_register.py::FictionalRegisterTest::{test_every_email_address_is_in_the_fictional_register, test_every_telephone_number_is_in_the_fictional_register}`; DOOR-4430 `:97` ("Ran 13 tests … OK"); oracle gate-check `pii-lint` (`evals/run_evals.py:145`); the required "deterministic checker" check 5 (`evals/check_landing.py`; `.github/workflows/door.yml:130-175`) | Shapes only: names and postal addresses are "NOT CHECKED" (`pii.py:27-32`). Docket D24:3 (i): the checker "reads nothing after a lone CR in an added line (checks 4 and 5)" — whether fixed on main I did not establish. |
| Sealed paths refused at landing | BUILT | check 1 of `check_landing.py` reads `tools/session.py`'s `SEALED` (`check_landing.py:100-101`, `:501-530`) | Note: `.gitignore` carries no sealed set (it is 11 lines: `.env`, `*.env`, caches, markers). |
| Runtime secrets | **BUILT (names only), NOT APPLIED** | `infra/secrets.tf:12-16`, `:31-59` (five names, no value resources); session key from env, ephemeral if unset, never hard-coded (`session.py:269-287`) | Values are his (Gate A). |
| Tier 0 material tracked in plaintext in the repository | a **risk accepted by the founder** | `exchange/VAULT_TIERS_2026-09-09.md:28-73` ("Anyone who can clone the repository can read Tier 0 in full"); repository visibility `PRIVATE` (`gh repo view librationhq/platform --json visibility,isPrivate` → `{"isPrivate":true,"visibility":"PRIVATE"}`) | — |
| Infrastructure | **NOT STARTED** as an act (reviewed text only) | `infra/gate.tf:29-40` (every value refused; "No -var, env var, or tfvars value opens this gate") | Nothing is deployed. |
| WORM retention of the record (S3 Object Lock, COMPLIANCE) | **BUILT (scaffold), NOT APPLIED** | `infra/s3_object_lock.tf:30-45` (retention days a variable with no default, "HIS WORD") | No code writes to it (`git grep` for boto3/object-lock in `packages` → none). |
| Backups and restore | **NOT STARTED** (restore) | `infra/rds.tf:46-55` (14 days, "14 IS A BUILD GUESS"); the oracle's `exit-drill` gate-check WAIVED: "There is no deployment, no infrastructure to rebuild and no restore target" (CI log, run 36145808852); G-A15-d RED, G-FM-4 RED | Never restored. |
| Retention and shredding of person data | **BUILT (store), NOT STARTED (performers)** | shred home `0124`; `store/envelope.py::shred_envelope` has no production caller (`git grep shred_envelope -- packages ':!packages/spine/tests'` → only its definition and docstrings); `retention_clocks`/`legal_holds` have no runtime reader or writer in `packages/` | G-A15-c RED, G-A13-d RED. |
| Insert-only record refuses UPDATE/DELETE/TRUNCATE (R-S8.immutable) | **BUILT, NOT PROVEN** | ledger `:295` AMBER: "No tracked record shows this module green by name" | A door run naming `test_schema_immutability`. |

**What the design names as data classes** (`VAULT_TIERS_2026-09-09.md`): Tier 0 (tracked, covenant-protected: `sheets/`, the founder and sealed lanes, one letter-answers file — the file names are listed at `:30-35`; I opened none); Tier B-agent (three GitHub Actions secrets, none set on 2026-09-09, `:77-91`); Tier B-runtime (the five names above, `:100-112`); never-travels (the vault, `.env`, `:114-122`).

**Officer questions:** What is the retention schedule for reports, contacts and notices, and what enforces it? When was a backup last restored? Where are keys held, and who can use them? Can we get our data out, and destroyed, on exit (G-A15-e, WAITS-FOUNDER)?

### 1.5 Privacy boundaries in the journeys

**Who can see what on main today** (read from code; each line cited):

| who | sees | evidence |
|---|---|---|
| Anyone who can reach the server, no session | every card's `card_id`, `report_id` and the report's words (`content_text`) unless the report is shield-elevated — and nothing sets elevated | `app.py:481-505`; `console/queue.py:121-152`; AC-16 `:147` |
| | per-card evidence (the shield resolves inside the view) | `app.py:508-534` |
| | the send posture, naming the operator who threw a freeze and the reason typed | `test_console_route_guard.py:116-127` |
| | per-card notices: the signed body, the operator's instruction, the approver and their reason, the recipient count | `test_console_route_guard.py:159-166` |
| | with a delivered token: the notice page (owner, "Approved by {approver}", validity; no guidance) | `app.py:1156-1190` |
| A member who reports | a receipt only; no read-back, no status, no standing, no appeal | J-1 `:217`, J-1.interrupted `:225`, SC-standing RED `:308`, AC-13 RED `:144` |
| Any active operator seat | every console read and act for the campus, and the export: "the campus's reporter list, a roster-match oracle for every number that texted, and a list of who reported an emergency" | door 4550 (§2, S3); `console_api.py:1440-1455` (the export is the full genesis-rooted chain; payloads carry `member_ref` and the harmed roster) |
| A stranger given an export | the same whole-campus content; there is no shielded export view | G-A16-c RED `:200` |
| A work-order vendor (packet) | neither the reporter nor the report's content (R-S4.packet) | **PROVEN**: `tests/test_workorder.py::WorkOrderTest::test_the_packet_bytes_carry_NEITHER_reporter_NOR_content`, DOOR-4522 |
| A recipient (page) | no other person's anything (R-S7.page) | **PROVEN**: `tests/test_notice_page.py::NoticePage::test_the_page_carries_NO_OTHER_PERSONS_ANYTHING`, DOOR-4464 |

| capability | column | evidence | what is missing |
|---|---|---|---|
| Shield read half: a shielded reporter is withheld at read (R-ALL.shield) | **PROVEN** | `tests/test_api.py::ApiEvidenceTest::test_the_EVIDENCE_endpoint_carries_the_shield_it_did_not_write`; DOOR-4522, DOOR-4472 | The producer that elevates (G-A16-a RED); the shield officer and backup seats (G-A16-b WAITS-FOUNDER). |
| Privacy boundaries across the journeys (J-all.privacy) | **BUILT, NOT PROVEN** (AMBER) | ledger `:230`; doors 4522, 4464, 4550, 4551 | The row itself names the export's reach and the open queue. |
| Reporter anonymity | BUILT on the web only | web contact is optional (`app.py:202`, `reporter_ref … default=None`); an SMS report carries the sender's number, sealed as the event's actor (`session.py:48-60`) | No anonymous SMS path; the contact then travels in every export. |
| The member's appeal | **NOT STARTED** | AC-13 RED; J-1.appeals RED `:231` | The appeal table cannot be removed (`0112`); nothing produces an appeal. |

**Officer questions:** Why can an unauthenticated caller read what a member wrote? Who approved every operator seeing every reporter's phone number, and every texting number's roster status? Can an auditor receive an export without member identities? How does a member see, correct or appeal what we hold about them?

### 1.6 Accessibility and usability

**The console's accessibility tests (vitest), listed.** Ten files under `web/src` (`a11y.test.tsx`, `console/{CaseRoom,ConsoleShell,Dispatch,Escalations,Holds,Ledger,Quarantine,Storm}.test.tsx`, `console/reason.test.tsx`). What the accessibility-bearing ones assert:
- `a11y.test.tsx` (425 lines): the standing safety line renders inside the banner landmark on a matched route (`:135-171`); focus moves to the status region when the async result lands (`:174-187`); the result is announced in a live region whose text changes (`:189-…`); axe over every route the router declares, `violations` must equal `[]` and `incomplete` is reported (`:260-326`); the console's degraded state is scanned (`:328-345`); failure pages carry the safety line (`:347-367`); the emergency control is a real, keyboard-reachable link (`:369-383`); two tripwires: jsdom cannot measure layout, so reflow is owed (`:386-398`), and the screen-reader half is "a HUMAN duty" with eight owed task scripts (`:400-424`).
- The panel tests each call `axe.run` and assert `violations` equals `[]`: `ConsoleShell.test.tsx:528-542`, `:892-893`; `CaseRoom.test.tsx:685-703`, `:997-1000`; `Dispatch.test.tsx:494-495`; `Escalations.test.tsx:424-442`; `Holds.test.tsx:434-435`; `Ledger.test.tsx:431-443`; `Quarantine.test.tsx:485-503`; `Storm.test.tsx:210-218` asserts no *serious or critical* violations only.
- Run by a door: `evidence/doors/w1-refusal-readers-2026-09-24/DOOR-4480.md:185-191` — "Test Files  10 passed (10) / Tests  281 passed (281)" at `6f0b39a6`. Gated: the "console witnesses (vitest)" job is inside the required `success-condition (the oracle)` (`.github/workflows/ai-code-gates.yml:120-134`, `:146-173`); it passed in 109 s at `96a6c051` (run 36145808852, my `gh` read).

| capability | column | evidence | what is missing |
|---|---|---|---|
| AC-7 accessibility by task completion | **BUILT, NOT PROVEN** (AMBER) | ledger `:138`; `tests/test_readability_floor.py::ReadabilityFloorTest::test_BOTH_surfaces_meet_AC7s_READING_GRADE_floor`, DOOR-4514 `:306` ("Ran 4 tests … OK") | Floor `UNMEASURED`; screens for ten API-only acts (G-A7-a RED); 24 task scripts and degraded profiles (G-A7-b RED); the 50-row WCAG matrix (G-A7-c RED); 72 professional AT runs (G-A7-d WAITS-FOUNDER). |
| The recipient's notice page | BUILT, not accessible to the floor | `app.py:1177-1180`: no `<html lang>`, one heading, no landmarks, and "The notice's own content is not published here yet" (`:1188-1189`) | Guidance words are the founder's (D-086); English only (seven bodies; `evidence/maps/personas-2026-09-24.md:530-535`, measured at `187deac9`); multilingual intake is Phase 5 (SC-P5.multilingual). |
| The inaccessible-interface failure path: how a person who cannot use the web form reports | **NOT STARTED** beyond SMS | member routes are `POST /api/reports` and `POST /webhooks/sms/inbound` (`app.py:537`, `:619`); the SMS webhook is a "fake-Twilio shape" (I-2) with no real carrier; there is no e-mail intake route, no voice, TTY, relay or paper path (`app.py` route list; `/webhooks/email/events` is delivery events, `:733`) | J-all.inaccessible AMBER `:224`. The distress tripwire covers English and Spanish only (AC-14: 2 of 12 lanes). |
| Plain language | BUILT (measured once) | FK 4.87 and 37/37 sentences ≤ 20 words on the seven templates, measured 2026-08-17 (`test_readability_floor.py:19-23`) | The CDC index is a human pass, not automatable (personas map C-F5). |
| Usability with a person | **NOT STARTED** | a search of `evidence/`, the ledger and `exchange/investigations/` for usability sessions or user studies found none; the "rehearsals" of M-4 are automated test modules | — |

**Officer questions:** Has anyone using a screen reader, or keyboard only, completed a task on the console? What is our VPAT/ACR (SC-P2.hecvat-vpat, Phase 2)? How does a deaf, blind or non-English-reading person report, and receive guidance?

### 1.7 Performance and scale

| capability | column | evidence | what is missing |
|---|---|---|---|
| Model-down landing within 5 s (AC-5) | **BUILT, NOT PROVEN** | `tests/test_pipeline.py::DegradedLandingTest::test_AC5_a_raw_report_reaches_the_operator_under_5_SECONDS`, "timed only in isolation, on a stubbed call" (ledger `:136`) | The AC-5 campaign (G-FM-1, WAITS-FOUNDER: the pinned box is his). |
| Throughput and contention (AC-12) | **NOT STARTED** | G-FM-2 WAITS-FOUNDER (2,000 ev/s × 60 min); G-FM-3 RED | No load or soak test exists on main. |
| Concurrency of work-order creation (R-S4.lease) | **PROVEN** (in isolation) | `tests/test_workorder.py::WorkOrderTest::test_ONE_HUNDRED_concurrent_creates_yield_EXACTLY_ONE_row`, DOOR-4522 | Crash replay (G-A10-a, G-A10-d RED). |
| Routing properties at depth (AC-11) | BUILT, short of floor | ledger `:142`: 24 examples per property against a floor of 2,000 | G-A11-a RED. |
| Worker cadence | BUILT, unratified | `worker.py:330-332` (`BEAT_SECONDS = 30`, "Unratified and deliberately a knob"); `:337` (`BACKOFF_SECONDS = 30`) | — |

Other numbers in the record, with what they are: CI shard jobs took 404–808 s each at `96a6c051` (my `gh run view 36145808852 --json jobs`, start→complete per job); `evals/run_evals.py:51-58` records "19 min serial → 291s at 6 workers, the same 968 tests" (measured 2026-08-11, one 10-core machine — historical). `evidence/maps/worker-latency-analysis-2026-09-24.md` measures a 21.68 s whole pass of a candidate whose evidence lives under `exchange/inference-whole-pass-2026-09-23/` (map `:11-13`, `:62-81`), on local Docker, and says "Every 'healthy source11/source12' number in §4 is a model, not a measurement" (`:453-455`); it is not a load measurement of main. The export is the whole campus chain every time (`console_api.py:1444-1449`), so its size grows with the campus's history; no measurement of that exists.

**Officer question:** How many reports, sends and operators can one campus carry, and at what latency? The record has no answer.

### 1.8 Reliability

| capability | column | evidence | what is missing |
|---|---|---|---|
| CI as the oracle of record | BUILT, green at the tip | required contexts `success-condition (the oracle)` and `the deterministic checker` (`gh api repos/librationhq/platform/branches/main/protection/required_status_checks`); six shards on `ubuntu-latest`, Python 3.12 (`ai-code-gates.yml:41-53`); run 36145808852 at `96a6c051`: every shard "RESULT: GREEN" (6 of 6, my read of its log) | The CI door is advisory; the `ai-review` job is a placeholder that echoes (`ai-code-gates.yml:176-194`). The CI log prints per-gate `✓ pass`, not per-module results, so it cannot discharge the OpenSSL hedge. |
| CI history | measured | `gh run list --workflow ai-code-gates.yml --limit 200` (2026-09-08T11:22Z → 2026-09-25T17:49Z): pull requests 111 success / 15 failure; pushes 69 / 5; **main pushes 74: 69 success, 5 failure**, all five on 2026-09-24 (failing jobs: shard 2 at `8a6815b9`; shard 6 at `1dbe9ab8`, `f2bdb7b7`, `bd1f50a9`; shard 1 at `2a52b6a9`) | The docket records a shard-6 template-race flake (`shutil.Error` on `maintenance.lock`, D24:76, :101, :135-139) and a runner database shutting down (D24:135-139). I did not open the five main failures' logs. The ledger's source map was taken at `2a52b6a9`, whose main CI run failed shard 1. |
| Local vs CI divergence | a known risk | local runs are macOS / Python 3.14 / OpenSSL 3.6.x (e.g. DOOR-4550: "I ran on OpenSSL 3.6.3 and Python 3.14.3 only"); CI is Ubuntu / 3.12 / OpenSSL 3.0.x | Five witnesses stay `HEDGED` until a door records CI's runs (ledger `:30-37`). The shard-3 red of 2026-09-25 (#246, #247) is a Linux-only fixture behaviour by maker 4561's account ("on Linux a bare close() does not wake it"; commit `755d8797` on `origin/claude/shard3-isolation-4561`), recorded by the hand as "reproducible, not a flake" (D25:319, records branch). The cure is not doored. |
| The standing worker survives its own death mid-beat | **BUILT, NOT PROVEN on main** | door 4553 (branch `origin/claude/land-m4-j4-v2-2026-09-25`, `evidence/doors/m4-j4-2026-09-25/DOOR-4553.md:25`, `:30`) walked a killed worker process | The J-4 rehearsal is not on main. |
| The standing worker survives a database restart | **IN PROGRESS** (false on main) | door 4553 `:157-169` (branch): "52 `beat:` lines carried `OperationalError` … **0 lines** said "reconnecting""; cure `origin/claude/worker-db-restart-4559` @ `f3051bc2` (maker 4559) | Not doored; G-J4-d is a RED row on the J-4 branch's ledger (`:325`), not on main. Not re-driven by me. |
| A send crash, repeated refusal | **NOT STARTED** | no reaper, no dead-letter, `outcome_ambiguous` terminal (`evidence/maps/journeys-2026-09-24.md:676-686`); G-A10-a RED | — |
| The model-provider circuit breaker (durable, leased probe) | **BUILT, NOT PROVEN** | `packages/spine/understand/health_store.py:1-40`; AC-5 AMBER (isolated witness) | — |
| Beat watcher; process-level end-to-end test (uvicorn and the worker as real processes) | **NOT STARTED** | G-J4-c RED, G-J4-b RED (`:204-205`) | — |

**What "the platform stayed up" can mean today.** Nothing has ever been deployed (`infra/gate.tf:8-10`); canon names no availability target (a search of `GROUNDWORK.md`, `ARCHITECTURE.md`, `exchange/MERGED_FLOORS_PROPOSAL.md` and `infra/` for SLO/uptime found only the runbook's planned monitoring step, `infra/README.md:96-102`: "business-hours human, automated degradation, a status page; never a pretended NOC", unapplied). Today "up" can only mean: CI green at a tip, and test processes that exit 0.

**Officer questions:** What is the promised availability and response time, and who is paged at 3 a.m.? (The pager is a seam, I-10.) What is the recovery point and recovery time? Has a restore ever been done?

---

## 2. Open security and privacy findings across the record

Each is quoted as its source wrote it. "Door" means a door file; where the source is an investigator, a test's own text or a canon book, I say so.

1. **S1 — the route census cannot see OPTIONS/HEAD-only routes or opaque mounts.** Door 4550, `evidence/doors/m4-j1-2026-09-25/DOOR-4550.md:698` (fourth check, A21, carrying A15 at `:560`): "**A15 is open outside this unit.** The shared census cannot see an OPTIONS- or HEAD-only route: D17 served her words under `/api/console` with the route guard green in round three. That is a checker change for the hand." **Owner:** the hand (a checker change, with its bypass door under ruling 89).
2. **S2 — a session-less route can seal a false deflection on an SMS emergency card.** Door 4550 (round one, concern 1; read, not driven): "So anyone with the queue could move an SMS card past `engaged`. The route would then seal a *false* `surface: member_web` deflection (`app.py:427-431`) on a card the web surface never showed. That is a false-event hazard, not a lawful path, and a product finding for `J-1.distress`, not a ground against this unit." **Owner:** the hand to dispatch a maker (J-1.distress).
3. **S3 — the export and the open queue expose reporters.** Door 4550 (concern 2): "the gated export is, to any seat, the campus's reporter list, a roster-match oracle for every number that texted, and a list of who reported an emergency. The *un*gated open queue serves `report_id` and `content_text` (B1)." **Owner:** the founder (the Q-13 posture; the shielded export G-A16-c follows his word), then a maker.
4. **S4 — notice content served to callers with no session.** Not a door: the route census's own docket, `test_console_route_guard.py:162-166`: "serves NOTICE CONTENT — the signed body, the operator's instruction, the named approver and their reason, and the recipient count — to a caller with no session. Reviewed 2026-08-27 against reporter contact only. OWED: the founder's ruling, the same one that gated the ledger beside it". **Owner:** the founder.
5. **S5 — no seat binding on pages.** Door 4552, `evidence/doors/m4-j2-2026-09-25/DOOR-4552.md:173`: "**A1. The product observation holds on the real route: any witnessed seat answers a page addressed to the on-call contact.**" Carried in J-2.unavailable. **Owner:** the hand.
6. **S6 — the Gate-A role swap loses member reports.** No door on main; the blind investigation drove it on 2026-09-01. `crucible/BOOK_V_THE_GAP_LIST.md:1581`: "at role `spine_app` the opportunistic drain's `DELETE` raises `InsufficientPrivilege 42501` before the arrival persists and a post-flood submit is WHOLLY LOST … `test_access_matrix` asserts `DELETE=False` and passes … Latent today (ships as superuser); arms on the Gate-A `spine_app` swap." Severity there: "P0 at Gate A". Statically unchanged on main (§1.1). **Not in the capability ledger.** **Owner:** the hand (a ledger row and a maker unit before Gate A); Gate A itself is the founder's.
7. **S7 — no unit test sees an opened tenant policy.** Investigator 4538 (report on branch `origin/claude/land-records-8v2-2026-09-25`; that landing, #248, was REFUSED by records door 4562 on other grounds, D25:324): "**no unittest anywhere catches a tenant policy opened to `USING (true)` on those 44 tables.**" **Owner:** a door for maker 4558's probe (IN PROGRESS).
8. **S8 — nothing unit-tests `spine_app`'s BYPASSRLS bit.** Investigator 4539 (same branch): "**No unit test reads `spine_app.rolbypassrls`.**" The branch probe asserts it (`test_rls_probe.py:200-204`). **Owner:** the same door.
9. **S9 — SEC-5.** `packages/spine/intake/damper.py:34-42`: "**SEC-5 REMAINS OPEN.** The law's rate-limit clause names two targets: `unverified` intake AND **safety-desk handoff issuance**. Only the first is damped here." Ledger AC-4 AMBER, G-A4-b RED. **Owner:** the hand (G-A4-b).
10. **S10 — unauthenticated webhooks.** Ledger I-2 `:235`: "[fake] SMS inbound webhook: "fake-Twilio shape", "UNAUTHENTICATED IN THE SANDBOX""; I-4 `:237`: "UNAUTHENTICATED IN THE SANDBOX". G-I-2g, G-I-4g RED. **Owner:** a maker after the founder's provider accounts.
11. **S11 — no server-side session revocation.** `session.py:855-859`: "a token already copied elsewhere stays valid until it expires. Server-side revocation (a session store, or a short TTL + refresh) is the T1 seam". **Owner:** the T1 crossing (founder) and a maker.
12. **S12 — sign-in timing oracle, accepted at T0.** `session.py:628-636`: "an unknown handle skips bcrypt and answers ~6-10ms faster: the *latency* still distinguishes a real seat from a phantom. At T0 this reveals nothing …". No sign-in rate limit found (§1.2). **Owner:** a maker (rate limit); T1 for the password path.
13. **S13 — approval integrity not complete.** Ledger G-A2-a `:155`: "Land G-1 and D10 jointly: approval bound to an authenticated reviewed artifact. Door 4436 found it SAFE and bypass door 4437 NO; it lands after the founder's act 10" (neither door file is on main); G-A2-b `:156`: "The type check on the send path: `load_token` on the wire path (ruling 77)" RED. **Owner:** the founder (act 10), then the hand.
14. **S14 — the reporter shield has no producer.** Ledger AC-16 `:147`: "The read half withholds. Nothing sets `shield_level = 'elevated'`. The export carries the whole tenant chain". G-A16-a, G-A16-c, G-A16-d RED; G-A16-b WAITS-FOUNDER. **Owner:** the founder (seats), then makers.
15. **S15 — forged global freeze episodes (status on main not established by me).** `crucible/BOOK_V_THE_GAP_LIST.md:1585`: "a global, tenant-NULL, year-3026, `actor='FORGED'` frozen row INSERTs, outranks a genuine 2026 throw in `posture.read_send_posture`" (P1 there). The policy it rides is live (`0083:156-157`). Not in the ledger. **Owner:** the hand, to re-derive and row it.
16. **S16 — the checker's lone-CR blindness (status not established).** Docket D24:3 (i): "main's deterministic checker reads nothing after a lone CR in an added line (checks 4 and 5); person-data is backstopped by the required oracle's pii-lint over whole files". **Owner:** the hand (instrument landing).
17. **S17 — no read-access log.** `criteria/people.py:22-26`: "there is no access log and no anomaly surface in this schema". **Owner:** unassigned in what I read (§7.4's work).
18. **S18 — report content at rest is not encrypted by the application.** `store/envelope.py:7-11`: "WRAP MODE — DEV-IDENTITY, LOUDLY (T0): wrapped_dek stores the salt UNWRAPPED." **Owner:** the founder (KMS slice, key ceremony), then a maker.

---

## 3. Documents that claim more than the bytes prove

1. **`exchange/CAPABILITY_LEDGER.md:220` (J-4): "model outage and restarts are handled".** Door 4553 (on branch, not main): "The ledger's J-4 "restarts are handled" is false for the database half." (`DOOR-4553.md:168`). **`evidence/maps/journeys-2026-09-24.md:687`: "Database restart: handled (reconnect loops)."** The same door: "is false" (`:169`). I did not drive it; maker 4559's commit (`f3051bc2`) describes the same fault on main's `beat` and its red-on-main run.
2. **`evals/records/door-m3-the-floor-2026-08-27.md:25`: "FINAL: CONFIRM. Isolation is the database's now — proven live".** True only for `spine_app`, which no runtime path uses: `console_api.py:338-345` ("RLS does not bind on ANY read this `_conn` opens"), and my catalog run ("test DSN connects as ('postgres', True, True)"). Canon already corrects it (`crucible/BOOK_V_THE_GAP_LIST.md:1176-1177`: "today's connection remains the bypassing one").
3. **`exchange/CAPABILITY_LEDGER.md:304` (R-ALL.tenancy, GREEN): "No statement touches a tenant-scoped table without its own tenant predicate".** The witness states its own bound ("What it cannot see: SQL assembled at runtime from non-literal parts … and a tenant assignment deep in a SET list reading as a predicate", `test_tenancy_guard.py:165-168`). The ledger's sentence is wider than its witness.
4. **`packages/spine/api/session.py:78`: "The queue serves only `card_id` from `console.queue`".** The route serves `report_id` (`console/queue.py:136`) and `content_text` (`:152`). The route census's reason for leaving it open (`test_console_route_guard.py:105-108`) names only the absence of `actor_ref`, not the words it serves. The ledger's J-all.privacy row (`:230`) states the exposure correctly.
5. **`ARCHITECTURE.md` §7.2 (`:1843-1861`) reads as mechanics** — "app connects as a non-owner role"; "THE AUTOCOMMIT PATH IS ABOLISHED … enforced by the data-access layer by construction" — while the bytes connect as the superuser in autocommit (`console_api.py:332-334`, `worker.py:367`). Its threat model says "person-data access logged (E10.2)" and "no recipient-list export" (`ARCHITECTURE.md:1907`, `:1911`); the code has no access log (`people.py:22-26`) and the export carries the harmed roster (`console_api.py:1446-1451`). ARCHITECTURE.md is the specification; anyone who reads it as a description of what runs is misled.
6. **Stale in the other direction (understatements, listed so no one relies on them):** `notify/dispatch.py:36-48` lists the kill switch and caps as having "no storage", while `0067` stores them and `dispatch.py:229-236`, `:586-630` enforce them; `web/src/a11y.test.tsx:33-37` says "AND THIS SUITE IS NOT GATED", while `ai-code-gates.yml:120-173` gates it.
7. **The brief itself, two small errors:** `.gitignore` holds no sealed set (the sealed set is `tools/session.py`'s `SEALED`); `console_api.py` is under `packages/spine/api/`.

**CLAIMED, NOT SUPPORTED, outside the repository:** a narrow search of the website's `src/` and `index.html` (`~/Work/Libration Website` @ `556d9bc`) for FERPA, SOC 2, HIPAA, WCAG conformance, encryption, tenant-isolation, uptime and privacy/proof claims found no security or compliance claim about the platform. This is not an audit of the website or of the demo; I did not read either in full.

---

## 4. Could not verify, and who owns resolving it

- **The RLS probe's own claims** ("each of the 55 opened alone turns the probe red"): I re-measured the catalog counts only and ran nothing from the branch. Owner: a door for maker 4558.
- **The database-restart failure on main:** cited from door 4553 (branch) and maker 4559's commit; not re-driven by me. Owner: the door for 4559.
- **The Gate-A drain loss today:** static evidence only (no grant; the DELETE statements; the matrix test's assertion); not driven. Owner: the hand.
- **Whether the five `HEDGED` witnesses pass on CI's OpenSSL 3.0.x by name:** the CI log at `96a6c051` prints per-gate results only. Owner: a door (the "HEDGED pin maker" named at D25:320, records branch).
- **Whether door 4522's green runs hold at main's bytes:** its tree `64b004d7` is not an ancestor of main (ledger `:27`); CI re-runs the modules and is green, but does not name them. Owner: the hand (the ledger's own caveat).
- **Book V row 5 (forged global freeze episodes) and docket D24:3 (i) (lone CR):** current status on main not established. Owner: the hand.
- **The five red main runs of 2026-09-24:** failing jobs named; causes not read by me beyond the docket's flake entries. Owner: the hand.
- **Absence of sign-in rate limiting or a WAF:** by search of `packages/spine/api` and `infra/` only. Owner: a door on the auth surface.
- **Door 4436/4437 (G-1) and door 4553's full report:** not on main; I read 4553 from a branch and 4436/4437 not at all.
- **Whether a door is currently running on maker 4559's cure:** a worktree named `door-4564-worker-restart` exists on this machine; I did not touch or read it.
- **The website and demo claims:** outside what I read (above).

---

## 5. Cost

- **Tokens:** the session counter read 14,987,823 remaining at my first read (the two briefs) and 14,621,278 at my last read before writing this file — about 366,500 consumed to that point, by the counter's own figure (not a per-call meter).
- **Tool uses:** about 180, counted by hand; not instrumented.
- **Wall time:** 23:22:52 IST (first command, `date`) → 23:46:22 IST (last clock read before writing), about 24 minutes, plus the writing of this file and the worktree removal.
- **Container time:** one migration-and-catalog run on `spine-intake-test-pg-7707` (removed).
- **Deliberately not done:** running any test module or the RLS probe (a door's act, and not in the brief); re-driving the restart and drain failures (a door's and a maker's); reading the vault or any walled path.

~/Work/libration-campaign/for-the-co-founder-2026-09-25/inv/JP-7-security-privacy-a11y-reliability.md
