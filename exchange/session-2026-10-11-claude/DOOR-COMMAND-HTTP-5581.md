# 5581 — independent ordinary review of 5580 authenticated HTTP witnesses

Disposition: **SAFE for this bounded source-only witness cut. All ten test methods are UNRUN. No installation, execution, readiness, platform acceptance or landing approval is granted.**

No blocking source defect was found in either complete subject file or their inspected dependency joins. This is a completed ordinary STATIC review of the two-file 5580 cut composed with frozen 5565 and explicit public commit `7d9185acef112b0da5b3123350f9de6e9428066c`. It does not accept all of 5565, another installation candidate, or a prospective assembled runtime. One nonblocking diagnostic-strengthening suggestion is recorded below.

## Role, independence and allocation

Reviewer: `/root/migration_5535_review`, assignment 5581, T2 off-cliff STATIC REVIEWER. I authored none of 5580's test/router bytes or the inspected 5565 command/router subject. Prior source-only investigation and review work did not author these inputs. The original actor and inherited model/configuration were retained; no model, reasoning setting or host configuration was changed for this review. This record does not independently attest an effective model identifier.

The complete brief was read and its SHA256 matched `b98de9a43023b9a818c080abc45b1b2f2a78ee3e465d22661bd2011719cfb8fd`. Allocation began at 2026-10-18 19:13:12 UTC. The 35-minute deadline is 19:48:12 UTC, with source work to stop and handback preparation to begin no later than 19:43:12 UTC. The clock was checked at tool boundaries. Source investigation completed well before that threshold; exact freeze and output verification times are in the provenance/readback records.

Only 5581 review artifacts were written. No subject source was edited or adopted. No current sibling judgment was read or borrowed, and no stopped 5520/5521 material was accessed. This is a separate source review, never a replacement or retry of those stopped reviews. No subdelegation occurred. Root owns integration and the ceremony.

## Exact subject and identity checks

The subject is exactly the two paths in `5580/SOURCE-MANIFEST.json`:

| Candidate path | Bytes | SHA256 |
| --- | ---: | --- |
| `packages/spine/tests/test_command_http.py` | 16407 | `2ed1a56749ff40f1bc630c151c032be35c78b106109d0450dca8367a28db7e76` |
| `packages/spine/api/console_commands.py` | 3864 | `28248609261af1f219ecc3f3a77eed808f011bd29a7c8c8cf94c01e605a45c92` |

Both files and the entire `5580/SOURCE.patch` were read. Independent inert reconstruction of the patch matched exactly. The router's bytes after its module docstring are identical to frozen 5565, and the executable AST after that docstring is identical. The sole implementation-file change is the header's description of existing lifecycle/restore machinery and still-owed durable installation/qualification. The other subject path is a new test module. No incumbent test is removed, rewritten or weakened by this patch.

All 31 paths listed by frozen `5565/SOURCE-MANIFEST.json` matched their recorded size and SHA256. That manifest's SHA256 is `527bc15265a9d9115db5f3236b3b10a86f0d265e838314bd8c0b58774b0ec636`. Identity verification of those 31 paths is not a semantic review of all their contents. Eight selected public files were compared byte-for-byte with their explicit `7d9185acef112b0da5b3123350f9de6e9428066c:path` Git objects. The complete inventory, hashes and exact read coverage are recorded in `STATIC-CHECKS.json` and `PROVENANCE.json`.

The maker's `INPUTS.json` discloses that its working-directory whole `console_api.py` differed from the public basis while the relevant `_conn` and `_dsn` definitions matched. This review did not silently treat that working copy as the public file. The file read under `codex-2026-10-16-main` was independently matched in full to the explicit public object, as were the other seven selected public dependencies. No checkout or ref was moved.

Both changed Python files were parsed only as inert AST. There are ten prospective test methods. No target import, helper, test, parser implementation, SQL statement, migration or runtime was executed. `TEST-FIRST.json` binds the final test hash before the router-header correction, but establishes no causal RED or GREEN run and no test-first claim for the already existing command implementation.

## Authentication and actual action path

The positive tests are genuine source-level HTTP compositions, not calls directly to `CommandService` pretending to exercise the router.

1. `test_command_http.py:49–55` supplies a fictional tenant, test database URL and explicitly public fictional session secret. It disables OIDC configuration in this fixture so the existing T0 password route is selected without contacting a provider.
2. `add_operator` inserts a fictional live directory row with a bcrypt hash through the real PostgreSQL connection. `login` posts to `/api/console/session/login`, requires 200, checks the returned tenant/operator identifiers and requires the actual session cookie. The public login path queries the active directory row and verifies its password in SQL; it mints the ordinary signed session cookie.
3. The test does not override `require_operator`; it explicitly rejects that dependency override. Each of the six actual command routes has `Depends(require_operator)`. The public dependency verifies the signed cookie, configured tenant and live active directory row. It does not accept an operator from request JSON.
4. The actual app includes both the session and command routers. The unchanged command router streams and bounds the body, runs the real closed parser, checks the installed service type and enters the real public `console_api._conn`. Its threadpool closure calls the installed real `CommandService` with the witnessed tenant/operator. The positive action path has no fake connection, fake authentication dependency or replacement performer.
5. The command core requires an idle autocommit connection and creates an outer PostgreSQL transaction. It checks synthetic scope, settings identity, ready control state, retained-accounting admission and the live operator again. The test fixture supplies those explicit prerequisites rather than changing their guards.
6. `_point` verifies ownership, current lawful disclosure and prepared-intent binding. The admitted action invokes the actual ratify/disposition performer through the bounded connection adapter. That performer calls the existing state-machine engine. The engine reads the locked real card state, asks the actual model guard, writes the transition and stages its exact event in the transaction. The command finalization checks the returned staging identity, card, allowed literal and operator-command identifier.

Consequently the ratify witness's asserted `claim.ratified` stage and human actor handle are causally tied to the authenticated operator and actual transaction. The fixture's `triage_review` card is an admitted starting state for `operator_ratify`; the model effect is `triaged`. A duplicate execute with the same prepared binding observes the final outcome and skips the performer. The test requires equal committed results and exactly one stage carrying that command identifier.

This remains a fictional T0 composition. It does not establish SSO, real key custody, a production session secret, cookie behavior in a real browser, proxy/TLS configuration or production-role isolation.

## Post-commit response failure and terminal-card recovery

The most important witness is `test_committed_response_failure_fresh_client_discovers_terminal_action` at test lines 165–205.

The test captures the real bound service `handle`. Its fault wrapper first calls that real method, then raises `ServiceUnavailable` only for `execute`. In the inspected core, a successful return from `handle` follows exit from the outer `conn.transaction()` context, its deferred checks and the final supervised-budget observation. Thus this wrapper's raised failure is after the real commit, not a savepoint release or a manufactured success. The HTTP response must be the fixed 503 unknown-outcome sentence, and exactly one command-tagged action stage must already exist.

The fixture then closes the original client, creates a fresh client and signs in through the real login route. Discovery is posted with `{}`: no remembered command or card identifier is supplied to that discovery request. The test requires one closed-shape committed result matching the prepared command, no continuation cursor, card-only recovery of the same result, acknowledgement of that result and an empty subsequent discovery list.

During discovery, recovery and acknowledgement, the actual disposition performer's function is patched to raise if called and its spy must remain uncalled. A repeated call would therefore fail both the expected successful HTTP response path and the explicit call-count assertion. The final stage-count assertion also rejects duplicate action staging. These are meaningful guards against repeating the action; the test is not merely checking a returned status label.

The actual `not-campus` path invokes `early_not_campus`; the inspected model admits the fresh `triage_review` card with no outstanding audience, notice, overlay or escalation obligation and transitions it to `closed_not_campus`. The inspected public `console.queue` definition filters that terminal base. The test separately requires a successful queue response with the card absent. In contrast, command disclosure deliberately has no active-queue terminal filter: it requires the current card, owner, current/captured sources, lawful visibility and retained recovery eligibility. That difference is what permits recovery of the terminal card's own action while the card is absent from the active queue.

The queue list route retains its declared T0 read posture; using a signed-in client for that GET is not evidence that the list route itself is authenticated. The six command endpoints are authenticated independently.

The witness intentionally retains the same server process, service object, key ring and retained-store connection. The fresh client's lack of remembered identifiers is exercised at the request boundary; no real browser storage was cleared. The injected failure is a server-side failure returning the result, not a broken socket, interrupted serialization, killed process, crash/restart or restoration of an old database. Those qualifications remain owed.

## Ten-method coverage and sensitivity

| Method / source lines | Actual assertion and a concrete condition that would fail it | Boundary |
| --- | --- | --- |
| Authenticated ratify replay, 148–163 | Real login, prepared/committed identity and shape, replay equality, one action stage, exact human actor, acknowledgement and empty discovery. A duplicate stage or forged/unwitnessed actor fails. | Sequential synthetic transaction; no concurrent lock or production-role result. |
| Committed response failure, 165–205 | Fixed 503 after real commit, one stage, fresh login, queue absence, identifier-free discovery of one committed command, recover/ack equality, performer never called, discovery removal. A repeated disposition call or loss of the committed command fails. | Same process and installed fixture; no real network/browser/process loss. |
| Cancel and acknowledge phases, 207–220 | Prepared acknowledgement returns the fixed 409, preparation survives, cancel/recover/ack return cancelled, discovery clears and no action stage exists. Premature acknowledgement, lost cancellation or an accidental performer stage fails. | Does not qualify all expiry, restore or concurrent cancel/execute schedules. |
| Every route requires a session, 222–229 | All six endpoints return the same 401 bytes; service invocation is a tripwire and must stay absent. All command replies also require no-store/no-referrer. An unauthenticated route reaching the core fails. | Not a complete parser or timing-oracle suite. |
| Disabled seat, 231–241 | A previously signed-in and prepared operator is disabled in the live directory; discover and execute return 401 and no stage appears. Trusting only the old signed cookie fails. | Two representative routes exercise the shared dependency; no revocation race or propagation timing claim. |
| Configured tenant mismatch, 243–247 | The valid signed cookie is refused under a changed configured tenant, then works again under the original tenant. Ignoring signed/configured tenant binding fails. | Does not stand in for independent tenant DB roles or every cross-tenant query. |
| Other authenticated operator, 249–267 | A second real directory seat logs in; discovery is empty and all four point actions return exact flat 404; no stage appears and the original owner still recovers the preparation. Sharing commands between operators fails. | One known command/card; not a statistical existence-oracle timing test. |
| Current source visibility revoked, 269–279 | Elevating the real source after preparation empties discovery and yields the fixed point-recovery 404, with no stage. Reusing captured visibility instead of current visibility fails. | This tests current elevation specifically; not every erasure, deletion, reassociation or retention-age schedule. |
| Unconfigured service, 281–290 | A logged-in request with the service explicitly absent returns 503, and command/slot counts remain zero. Default self-installation or command creation behind the refusal fails. | No genesis, worker or durable-installation qualification. |
| Client-supplied actor, 292–298 | The closed parser returns the fixed 422 for an extra actor field and discovery stays empty. Accepting that field or creating an intent fails. | Combined with the positive staged-actor assertion; not every malformed-body case. |

Every command response made through the shared `post` helper must also have `Cache-Control: no-store` and `Referrer-Policy: no-referrer`. The actual app middleware applies these to the fixed command paths even when authentication fails before the route body runs. The tests therefore do not leave the refusal headers outside the exercised boundary.

## Fixture and cleanup credibility

The ready/key/baseline state is explicit synthetic fixture installation, not claimed as earned readiness. The fixture creates a fresh synthetic tenant and live operator per test, inserts the matching current key inventory and control epoch, constructs a test-only key ring and a separate temporary SQLite retained store, and admits only the initial checkpoint-zero empty-safety baseline. The inspected retained implementation uses `check_same_thread=False` with its own lock and transaction/deadline discipline, so its use from the router's framework threadpool is a deliberate supported source seam rather than an obvious SQLite creator-thread violation. The traffic guard checks the retained baseline against the control epoch; neither guard is mocked away.

`ExitStack` cleanup is registered before setup begins. It restores the environment and prior app-state service, closes clients, closes the retained connection before deleting its temporary directory, and closes the PostgreSQL connection. Fresh tenants avoid cross-method row reuse; the existing class database protocol removes the isolated test container at class cleanup. `addClassCleanup(stop_db)` is registered before `start_db`, so a class setup failure has a cleanup attempt. These are credible source-level cleanup arrangements, not an observed successful cleanup run or a guarantee against forced host termination.

The existing `db_util` starts an isolated test database according to its worker identity and applies the ordered migrations from the assembled repository. It was only read. For execution, the exact candidate must first be assembled so the real import graph and migration list contain the intended 5565/5580 paths and prerequisites. Direct execution from the private two-file candidate directory is not accepted as equivalent composition. The TestClient is not entered as a lifespan context; these tests explicitly inject the service and do not claim startup/lifecycle installation hooks have run.

## Findings and limits

### Blocking source findings

None supported within this exact bounded subject and the inspected joins. No P0/P1 defect or necessary source correction was found. This is not a claim of absence of defects in all dependencies or the full platform.

### Nonblocking diagnostic improvement

C1 — The terminal-action case's queue assertion is currently negative only. Lines 187–189 require absence after the action, but do not first require this card in the queue, and do not independently query its final `closed_not_campus` base. The inspected model/engine/filter establish why the exact current composition should produce the asserted terminal absence, so this does not block the bounded witness source. However, a future regression making the queue always empty could preserve that one assertion. A paired pre-action queue-presence assertion and exact post-action base assertion would make the terminal/queue premise more diagnostic. This is a recommendation for a separately cut, reviewed test strengthening, not a source edit made here and not a newly imposed acceptance threshold.

### Conditional integration concerns

The source judgment is tied to frozen 5565 and the named public objects. Constructor, service-state, migration, settings or key/retained-provider changes in a later installation candidate must be checked in that new composition. This review did not inspect or accept 5579. Hash agreement is identity, not proof that the assembled import graph or execution environment is correct.

A later runtime claiming more than these ten methods actually cover must retain independent obligations for expiry and restore schedules, queue privacy beyond the elevated-source example, production DB roles, concurrency, real client/network interruption, process ownership and recovery, durable key/store installation and complete HTTP deadlines. None is discharged by the same-process TestClient path.

### Missing runtime evidence

All ten methods, all PostgreSQL/SQLite target operations, migration application, authentication/action requests, causal sensitivity or mutation runs, cleanup execution, browser/socket interruption, role checks and timing measurements remain **UNRUN**. Inert Python AST parsing is only a syntax check. The full platform goal and its acceptance suite remain open. No green gate, runtime pass or fulfilled acceptance row is implied.

## Preserved holds and handback

All native/resource/backend execution STOPs, 5214 round 4 NOT_READY and the pending 5520/5521 decision remain in force. This review neither overrides those holds nor authorizes their retry. No provider, network, installation, account, host, spending, protected-data or public act was performed. No hidden material was accessed. No merge, publication or source adoption is authorized by this report.

The complete source review is returned to root for integration. `REPORT.md` and `FINAL-TEXT.md` are byte-identical. `PROVENANCE.json` records actual read coverage, role and timing; `STATIC-CHECKS.json` records identities and inert checks; `OUTPUT-HASHES.json` indexes completed outputs. Their readback verifies their actual bytes, not their substantive truth.
