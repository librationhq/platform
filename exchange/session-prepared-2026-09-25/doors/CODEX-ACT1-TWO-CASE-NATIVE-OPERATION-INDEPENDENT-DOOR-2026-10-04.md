# ACT1 two-case native operation: independent door

2026-10-04. Independent checker /root/act1_witness_door, distinct from the witness/native proposal makers. T2 ordinary report; off runtime, database, provider and activation cliffs. This door is a static proposal review. Root owns acceptance. All behavior remains UNRUN.

## Scope and receipts

Read the complete bounded native-input brief, 5126 bytes / SHA256 fc81d8d031961a07726267659db3ebef08ffd4e22c20d8a389167c430ff40e7d, and complete NATIVE-INPUTS-AND-OPERATION.md, 19111 bytes / SHA256 d8f3b73e160b8fd335d57ce1ea810b9dd5975e413e7523cac35bd87238261634. Reused my corroborated SOURCE-CLOSURE review and frozen two-file witness target. Recovered the proposal's acquisition, ordered operation and complete caller spans for precise findings.

Product basis is only origin/main f05c1bc6be77437b03643cf3e9b7aac83a8eb36b through git show. No executable payload was downloaded or installed; no third-party/product import, SQL, connection, container, image process, test or metadata rerun occurred. Official documentation/source was read only for pip configuration, libpq defaults and unittest classification. All prior held readers/paths, Q39-Q45, RET-R5 and rejected apparatus remain excluded; no ACT0 collector is adopted.

Frozen witness: test_activation_incumbent.py 18307 / f2e4c2582e6dc35848ce184d009ae7e6b93f113c0ffff48d1633d790c9e1b1b7; HANDOFF.md 19067 / 3c44a458ca2d74553d6039778735372965b7d44b3f24d83170749bbe2458b208. Source-closure report 25414 / 529aac48a3f71de0291b97d07ab40ebad69d4a7511ecaf91d104a397d7fdb5f9; my completed source door 17924 / 4ba5061fc14ca7035383fabdb0acb7466f720a9b46460325b97dc96efefa4c2c. Those artifacts are unchanged.

## Disposition

The seven-wheel clean environment is a coherent acquisition candidate. The owned PostgreSQL operation is not ready for execution: three finite P1 prerequisites below remain. They can be addressed together in one append-only correction carrying the exact acquisition/owner/caller payload. No product-source reopening, witness rewrite or generic framework is needed.

Neither package metadata nor this source comparison qualifies interpreter/native libraries, image lifecycle, connections, bootstrap, runtime evidence or cleanup. No permission to acquire or run follows from this door.

## Corroborated proposal boundaries

- The seven named wheel sizes total exactly 7366858 bytes. The proposal binds filenames, lengths and SHA256, pins CPython/framework/bundled pip candidates, uses a fresh venv, local hash-locked wheels, --no-index, --no-deps and --no-cache-dir. Downloaded bytes and loaded native identities are still unobserved; publisher metadata is the maker's reported input.
- Empty environment plus PIP_CONFIG_FILE=/dev/null and --isolated is consistent with pip 26.0. Its configuration loader returns before file parsing when that environment path is os.devnull; --isolated does not defeat this explicit control. [Pinned pip 26.0 source](https://raw.githubusercontent.com/pypa/pip/26.0/src/pip/_internal/configuration.py).
- Python -I -S with only the frozen product tree and fresh package directory avoids site processing and working-tree imports in the case child. Prior closure establishes the 22 admitted modules/eight empty initializers and the import-time secrets.token_bytes(32) call; execution of that graph still requires the later packet.
- Static reread of all 128 original migration blobs found exactly one specified quoted substitution literal per file. The LF filename stream remains 7028 bytes / a3bbf1dd0e6f5795853955d101ecd82d9c4f0f8bbbcaf66be2739d22618abf84. Prior content-manifest comparison remains 16010 / 4d36f4f699981293cbab8fe7360c0a4c123600935466710df472942e29334412. This verifies original content identity and substitution cardinality; applied bytes, successful SQL execution and the installed ledger are unobserved.
- Fresh name, owner label, CID, immutable image ID with pull disabled, loopback port55441, tmpfs data, fictional database and distinct creator/application logins are appropriately specific. Collision stops and CID-only retirement are the correct ownership boundaries. The temporary spine_app LOGIN arrangement preserves the frozen witness's actual-login/effective-role check and needs explicit isolated-operation authorization.
- The intended order is baseline first, then a separate fresh safety fixture. The witness preserves invocation exceptions, exact result/callback/row evidence and the signed artifact. Strict JSON serialization correctly refuses lossy conversion; an evidence-write failure must remain an apparatus failure.

## F1 - P1: libpq isolation is incomplete

Claim: proposal lines68 and97-101 promise no ambient connection configuration but explicitly supply only host/port/database/login/password, timeout, application_name, autocommit and row factory.

Evidence: libpq defaults include sslmode=prefer and gssencmode=prefer; the password-file default is the user's home .pgpass, and SSL options have home-directory file defaults. Clearing PG environment does not explicitly disable those mechanisms. This finding does not claim a private file was actually read. [PostgreSQL18 libpq parameters](https://www.postgresql.org/docs/18/libpq-connect.html).

Consequence: the proposed invocation does not yet enforce its configuration-isolation claim before connection. A post-connect role check cannot establish that earlier boundary.

Finite correction: pass sslmode="disable", gssencmode="disable", passfile="/dev/null" on BOTH connects, keeping explicit password and all endpoint/login arguments. Carry the empty child environment into the actual frozen invocation. These settings fit the proposed newly owned loopback SCRAM fixture; no existing credential/configuration inspection is needed. Failure to support them stops as apparatus failure.

## F2 - P1: a generic unittest failure is insufficient incumbent red evidence

Claim: proposal line69 says setup exceptions remain errors; caller109-118 stores generic result.failures and permits any safety failure to complete normally.

Evidence: CPython3.14.3 runs setUp inside the same outcome machinery that classifies AssertionError as result.addFailure. A setUp AssertionError can therefore produce one ordinary failure with testsRun=1 while the behavioral assertion was never reached. The caller has no completed-invocation or failure-origin classifier and exits normally even after its baseline stop condition. [Pinned CPython3.14.3 unittest source](https://raw.githubusercontent.com/python/cpython/v3.14.3/Lib/unittest/case.py).

Consequence: an apparatus/setup/assertion failure could be mistaken for the expected safety red, or process exit0 could be reported as two-case completion.

Finite correction: the exact two-case caller/owner must produce a structured disposition, distinct from generic process status:
1. Baseline: exactly one selected test, no errors/failures/skips, complete before/after/result/exception/callback/artifact evidence and its exact one-fake-call oracle.
2. Safety incumbent red: exactly one selected test, no errors/skips, exactly one AssertionError originating at the frozen safety method's final ACT1 assertion; complete _invoke evidence with a normal result, exception=None, complete before/after rows, and the exact reached fake callback for that fresh case. Bind endpoint, rendered body plus persisted page token, and client_ref to that case's artifact/delivery. Retain the assertion's actual structured exception and traceback origin plus its ACT1 message; a message prefix alone is insufficient.
3. Require the intended violations assertion and captured row differences to agree. A setup failure, another assertion, partial capture, missing selector, native/import/connection exception or serialization failure is apparatus/unexpected failure. Safety passing is a separate unexpected-incumbent outcome, never silently accepted as the expected red.

Zero callbacks is the intended refusal behavior, not the expected incumbent red. The current source calls the fake and returns normally; that is the foundation defect this frozen companion exposes. No future typed refusal is guessed or promoted.

A small TestResult override retaining exc_info/failure origin is sufficient; the frozen witness need not change. Preserve a nonambiguous owner-level overall disposition, including an early baseline stop. Expected semantic red may use a normal process exit only when that explicit completed disposition is present.

## F3 - P1: time bounds and all-failure ownership cleanup remain prose

Claim: operation65 says bounded readiness;70 and124 promise owner finally/retirement. Only the two-case connection caller is executable in the proposal. There is no concrete owner binding for create, bootstrap, readiness, caller timeout or evidence failure.

Evidence: connect_timeout=5 bounds an individual connect attempt, not Docker creation, readiness, 128 migrations, SQL statements, the caller, pipe draining or retirement. Caller119-121 stops its close loop if one connection.close raises. A timeout or lost create response can occur before the proposed CID file is durably recorded.

Consequence: an indefinitely running operation, an orphan after uncertain creation, or incomplete evidence/retirement is possible within the stated proposal. These cannot become cleanup-success or safety-red claims.

Finite correction: freeze one small owner payload with numeric overall/readiness/per-command/retirement deadlines and bounded owned SQL execution, signal handling, pipe handling and exception capture. It must:
- Exclusively create R and record an ownership intent before Docker create. Use the previously isolated Docker configuration and explicit local daemon in EVERY invocation; immutable image, name/label/port/tmpfs bindings must be literals.
- Obtain/record and validate the newly created CID before start/exec/connect; define bounded recovery for an uncertain create result using only the exact proposed name/label/intent. Never adopt/delete a preexisting or mismatched object. If no owned CID can be established, retain the exact uncertainty and stop; do not claim retirement.
- Wait only for the owned cluster with a fixed deadline; bind all migration commands to its CID/database/creator. Verify original hashes, exact single substitution and applied hashes before SQL; use -X and ON_ERROR_STOP. Compare all128 installed ledger entries to original input hashes before fixture setup.
- Carry private passwords through owner-controlled input/environment, without argv or raw evidence exposure. Capture command/classifier failures with credential-safe evidence. Avoid fabricated case records when import/setup/serialization fails.
- On every exit path, terminate/reap owned children, attempt each connection close independently, record every cleanup failure, restore NOLOGIN if available, and stop/remove only the verified owned CID with bounded calls. NOLOGIN restoration failure must not prevent attempted container retirement. Preserve partial evidence and an explicit retirement result even if the main evidence write failed.
- Make timeout, incomplete bootstrap/ledger, unexpected exception, incomplete result or cleanup failure an apparatus disposition. Successful artifact acquisition does not bypass these execution prerequisites.

This is an executable binding requirement for this one operation. It does not require another general collector, adopted ACT0 apparatus or global audit.

## Smallest independently reviewable scopes

A. Acquisition/install only: the seven tabled wheels (7366858 expected bytes), pinned interpreter/framework and bundled installer, fresh R/wheels and R/venv, strict pre-install filename/length/hash verification, offline local hash lock and empty pip environment. Freeze the exact downloader/URLs/lock/command payload and finite transfer/install bounds in the single correction. Restrict redirects/outputs to the seven official public artifacts and stop on mismatch or collision. Preserve verification/installer evidence. This scope includes installer execution, and excludes native/product test imports, Docker/container/SQL/connections and test execution. Acceptance of A cannot authorize B.

B. Owned execution only after separately accepted concrete corrected payload: reuse byte-verified acquired artifacts; authorize the exact native identity/import measurements; materialize only admitted source/migrations/frozen witness; create/use/retire the exact new local container and two logins; apply/check all128 migrations; run exactly the two selectors; capture and classify fake-only evidence; retire with explicit outcome. Include F1-F3 in that payload. Its publication destination, if desired, needs an explicit ordinary evidence binding.

One append-only correction can freeze both scopes for separate root dispositions. The current packet is a candidate and does not combine acquisition approval with automatic test permission. D3 cure/authorized-positive contract remains open.

## Stop

This door closes the finite static native-proposal review with F1-F3. No refusal occurred. Only this new ordinary exchange door is written. No held source was opened and no runtime action is armed by this report. Root owns the next scope and acceptance; all behavior remains UNRUN.
