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

## A2 - Frozen acquisition/controller correction review, 2026-10-04

Independent source review only. T2 report; root owns acceptance and dispatch. All acquisition/native/database/test behavior remains UNRUN. The preceding 13298-byte door is preserved.

### Whole-read and identity receipt

Read all of the frozen operate.py (48557 bytes / SHA256 26a60570c4d7af75d84356609688767e006f7103d5fee13a79fd887cdccfa5fc), case_caller.py (12588 / 604d75c4a9a28c60309107461ea464f8064d7b4be417eeeccf3f895930275750) and source HANDOFF.md (8349 / 1da8da833f1d770f8e781d2fa2ce664f99a6877c7b4e8b7bc635deb66226b33b). Read the complete native proposal correction. Its resulting 20679 / afce66dbcd0e5ffe7b1c340f61a71436c566bfbd5a785c4c6635f2a7abe0fb13 preserves the original19111 / d8f3b73e160b8fd335d57ce1ea810b9dd5975e413e7523cac35bd87238261634 prefix exactly; appended1568 / 95315a61867526577c9c3fcbbd46c89f3b67a8457c3c6f2706f7bddfc460ccfb.

AST parsing and compile-only inspection succeeded for both payload strings; neither was imported or run. All158 literal product/migration manifest entries independently match bytes/SHA256 from pinned git show origin/main at f05c1bc6be77437b03643cf3e9b7aac83a8eb36b. Counts are30 Python paths (22 modules/eight empty initializers) and128 SQL paths. Filename and content-manifest digests remain a3bbf1dd0e6f5795853955d101ecd82d9c4f0f8bbbcaf66be2739d22618abf84 and 4d36f4f699981293cbab8fe7360c0a4c123600935466710df472942e29334412. The seven literal wheel sizes total7366858. URL suffixes/filenames and table identities match the frozen proposal; root separately checked all seven official publisher entries/URLs, which I did not rerun.

For the specific startup issue I read the exact local Homebrew ensurepip module in full and the task-relevant local venv bootstrap/site implementation. Official CPython3.14.3 source supports the same control flow, although upstream ensurepip names pip25.3 and the actual Homebrew module names26.0. That difference is disclosed; my bootstrap conclusions use the local26.0 source, not an assumed upstream installer identity. No package/interpreter/Docker metadata invocation or executable acquisition occurred.

### F4 - P1, Stage A: base venv startup still enables ambient site

Specific evidence: operate.py422 runs [PY, "-I", "-B", "-m", "venv", ...]. It omits -S even though the top-level proposed owner invocation and download helpers include it. Isolated mode disables user-site/environment paths but does not suppress the base interpreter's automatic site initialization. Its system .pth/sitecustomize graph has not been qualified. [Python3.14 site documentation](https://docs.python.org/3.14/library/site.html).

Falsifiable consequence: ambient startup code can execute before the newly exclusive venv is built. Therefore Stage A does not yet enforce its promised clean startup boundary, independently of subsequent wheel hashes.

Smallest correction: add "-S" to the PY venv creation command, preserving "-I", "-B", the empty child environment and all pins. Freeze the changed owner bytes/hash before acquisition. No installed-site inventory or broad Python audit is needed.

Bootstrap review: local venv writes include-system-site-packages=false before invoking its newly created interpreter for ensurepip, with cwd set to the fresh venv and inherited controlled environment after removing PYTHONHOME/PYTHONPATH. Its temporary bootstrap site is fresh; local site disables user-site for that venv. Local ensurepip removes pip settings and explicitly sets PIP_CONFIG_FILE=/dev/null, then bootstraps offline. The local WHEEL_PKG_DIR literal is the empty string; its alternative-wheel search resolves the fresh venv cwd, where this operation places no wheel, so selection reaches the pinned bundled pip26.0 wheel. No additional bootstrap source blocker was established. Routine bootstrap temporary files belong to acquisition side effects.

[CPython3.14.3 venv implementation](https://raw.githubusercontent.com/python/cpython/v3.14.3/Lib/venv/__init__.py), [upstream ensurepip control flow](https://raw.githubusercontent.com/python/cpython/v3.14.3/Lib/ensurepip/__init__.py). These explain the flow; the locally read implementation supplies the Homebrew-specific installer selection.

Other A boundaries are concrete: exclusive R refuses collision; intent binds source identities; only seven literal HTTPS URLs, no proxy or redirect, exact response URL/status and expected length/hash; helper command75 seconds and owner600; venv/install120 each; offline local hash lock, no index/resolver/dependencies/cache or compilation. The acquired receipt binds installed file identities and native pins. The A branch returns after its receipt. It reaches no B call, product/native package import, Docker command, SQL, connection or witness execution.

Stage A disposition for the reviewed48557-byte owner: NOT READY because of F4. After the one startup correction is independently checked and the whole payload is finally frozen, no other Stage A source blocker has been established. Acquisition approval must remain separate from B.

### F5 - P1, Stage B: readiness can observe the temporary initialization server

Specific evidence: operate.py568 runs CID-owned pg_isready with -U/-d and no explicit host/port. Socket readiness can succeed during the official PostgreSQL entrypoint's temporary initialization server, which starts with listen_addresses='' and is stopped before the final server. The proposed cluster's migrations could then race initialization/restart. [Official PostgreSQL image entrypoint source](https://raw.githubusercontent.com/docker-library/postgres/master/docker-entrypoint.sh).

This source explains the race; it is not a read or runtime qualification of the local immutable image's entrypoint. Explicit TCP readiness removes this default-socket ambiguity without inspecting image-private/runtime content.

Smallest correction: add "-h", "127.0.0.1", "-p", "5432" to the existing CID-owned pg_isready call, retaining its five-second attempt and sixty-second overall readiness deadline. Migrations remain bound to the owned CID/database/creator and start only after this final TCP readiness.

Stage B disposition for the reviewed pair: NOT READY because of F5, and because its prerequisite A remains blocked by F4. No additional B blocker was established in this finite review.

### Preceding F1-F3 disposition against actual payload

F1 is addressed in source: both creator/application psycopg.connect calls explicitly bind host/port/database/login/password, sslmode=disable, gssencmode=disable, passfile=/dev/null and five-second connect timeout; child environment contains only closed necessary values. Statement/lock timeouts and READ COMMITTED are explicit. Actual libpq/connection behavior remains unqualified.

F2 is addressed in source: Result retains actual structured exception and traceback origins. A complete normal invocation must have full before/after rows, result/exception/callbacks/artifact, exact signed body plus persisted delivery token/client_ref, accepted fake delivery/receipt/counts, executed claimant/epoch/lease, unchanged signed sources and exact fake staging moves. Baseline must pass. Safety red additionally requires exactly one builtins.AssertionError at the frozen safety function/file/line327 and its actual expected violations message. A setUp AssertionError lacks completed invocation/final origin and cannot receive the completed red disposition. Other assertions, errors/skips/partial captures/serialization failures stop as apparatus failures; overall completion needs both distinct selectors and clean closes. Zero callbacks is not substituted for the incumbent callback expectation.

F3 is substantially concretized, subject to F5:
- A/B dispatches are separate. B validates the A receipt, exact installed-file identity and all artifact/native pins before a fresh exclusive operation intent/nonce.
- Every Docker invocation has the fixed local socket, fresh task config and controlled environment. Name collision stops. Create fixes image/pull/restart/loopback/tmpfs/credentials and a unique intent label. Inspect checks returned CID against immutable image and both fresh labels before start/exec/connect.
- Uncertain create is recovered by only that exact name/nonce/image, for retirement only; it never proceeds into cases. Mismatched ownership is retained without adoption/removal. Main-finally retries bounded exact-name recovery when necessary.
- All original source pins are checked and origin/main is checked before/after materialization. Migrations use one exact literal substitution, retain input/applied hashes, apply sorted0001-0128 with -X/ON_ERROR_STOP and compare exactly128 actual ledger rows to the originals before fixture setup.
- Generated passwords travel through environment/stdin, not value-bearing argv. LOGIN restoration intent is set before ALTER ROLE; a failed/uncertain response still attempts NOLOGIN. Application role ownership/RLS compatibility remains checked by the frozen witness.
- Numeric owner/command/readiness/SQL/caller/retirement bounds are real source literals. Child groups are terminated/reaped on command failure/timeout; each connection close has an independent handler. NOLOGIN failure cannot prevent attempted stop/remove. Persistence attempts follow retirement and cannot suppress it. Cleanup/publication failures prevent successful overall completion. Unprovable creation/retirement remains explicit uncertainty.
- Public RESULT uses an explicit projection and recursive removal of password keys/generated credential values. Private command records/rows remain in R. Publication collision fails rather than overwrites.

Actual evidence-limit precision: command stdout/stderr are written to private files and rejected if either exceeds1MiB AFTER command completion; this is not a live1MiB disk-write cap. site_identity allows at most10000 files/200MB. The caller's case-result JSON has strict serialization and an owner process deadline, but no separate byte-size cap before its write/read/public projection. Those are the implemented limits; this door does not strengthen them by description or demand an unrelated collector. Abrupt process/machine loss or inaccessible daemon/filesystem cannot guarantee finally; intent/CID/nonce and explicit uncertainty are the retained recovery boundary.

### Single correction and final scope boundary

Batch only F4 (venv -S) and F5 (TCP readiness) into one finite correction, then update exact owner/caller/handback/report identities as applicable and independently check the changed spans. The entire owner source hash binds the A receipt; a later B edit would invalidate an earlier A acquisition receipt. Finish/freeze both fixes before any A dispatch. This sequencing is part of the existing identity contract, not runtime authorization.

A can then be dispositioned solely for the seven-wheel acquisition/bootstrap/offline-install scope. B remains a separate later owned-container/migration/native-import/two-selector/evidence/retirement scope and needs its own root acceptance. No product contract/cure, authorized-positive verdict or acceptance promotion follows. The frozen incumbent witness pair and source closure remain unchanged.

No actual refusal occurred. Only this appendix to the existing ordinary door is written. All held exclusions and Q39-Q45 remain; no execution/import/download/install/SQL/Docker/Git mutation was performed. This finite source review is closed with F4-F5; all behavior remains UNRUN.

## A3 - F4/F5 command-only recheck, 2026-10-04

T2 independent source recheck; root owns acceptance/dispatch. No execution or native qualification occurred. This appendix preserves the preceding24836-byte door / SHA256 2d0118eace199c484a85cecd0cc9faa0a78ad3f6d9ce9af7a578147144ae9471.

Compared the entire corrected operate.py byte string to the reviewed ordinary source at9d60b140c. The old bytes reproduce48557 / 26a60570c4d7af75d84356609688767e006f7103d5fee13a79fd887cdccfa5fc; corrected bytes are48596 / 01aca2bd52e482427d6061d0c52b294945c90efe9bb0350ab520802e8ef529b9. The complete diff contains only:
- Line422: venv creation now uses PY -I -S -B -m venv, preserving the controlled environment and120-second bound.
- Line568: the existing CID-owned pg_isready probe now explicitly uses -h127.0.0.1 -p5432, preserving the creator/database binding, five-second attempts and sixty-second readiness deadline.

F4 is closed in source: this base-interpreter invocation suppresses automatic site startup. F5 is closed in source: readiness requires the owned cluster's TCP listener, avoiding the temporary socket-only initialization server. The previously reviewed bootstrap/caller/controller graph and bounds were not reopened because their bytes are unchanged.

Read both new receipt appendices completely and verified preserved prefixes:
- Source HANDOFF.md: full9305 / db4f76debd78b912a8f6359e8b8a0af55815f16c3d984950078e801a80806689; original8349 / 1da8da833f1d770f8e781d2fa2ce664f99a6877c7b4e8b7bc635deb66226b33b unchanged; appended956 / 7d6909acca5b43f9de072316c7bcf0392d6f2a2555d758d393dfdd46f9a3fa4d.
- Native proposal: full21499 / 0e2db2b72816fc1999e6c0aaf1caa7c8604f330d8dce13dc0bc160a6361b08a4; preceding20679 / afce66dbcd0e5ffe7b1c340f61a71436c566bfbd5a785c4c6635f2a7abe0fb13 unchanged; appended820 / eec3ff4d56bc32b27617954ee8f01c9ad799c89055235db46b21b3fb9e1ec000.
- case_caller.py remains12588 / 604d75c4a9a28c60309107461ea464f8064d7b4be417eeeccf3f895930275750.

The new appendices accurately supersede the old command/source identity while preserving history. Both fixes precede A; the acquisition receipt still binds the whole owner source. No adaptation of an earlier receipt is supplied or inferred.

### Separate source dispositions

Stage A: no remaining source blocker established for the corrected frozen acquisition-only payload. It is ready for root's separate acquisition disposition: the seven literal wheels, strict checks, fresh venv/bootstrap/offline installation and acquired receipt. This is a source-readiness finding, not acquisition permission, downloaded-byte verification or interpreter/installer/native runtime acceptance. A still terminates before B, product/native package imports, Docker, SQL, connections and cases.

Stage B: no remaining source blocker established by this bounded controller/caller review after F5. It remains a separate later root disposition, contingent on the completed matching A receipt and exact B scope. Container/image/native identity, actual ownership, complete migration application/ledger, connections, two-selector results, evidence and retirement are all unqualified until an expressly authorized operation measures them. The prior actual output-limit precision and abrupt-loss/uncertainty limits remain unchanged. A permission cannot authorize B.

This closes only F4/F5 and updated receipts. All held readers/actions, Q39-Q45, RET/ACT0 exclusions and frozen incumbent witness/source-closure boundaries remain. No import/download/install/SQL/Docker/Git mutation, test or promotion occurred. No actual refusal occurred. Only this ordinary door appendix is written; all acquisition/native/database/test behavior remains UNRUN.

## A4 - Actual B1 apparatus failure and B2 source correction, 2026-10-04

T2 independent bounded review; root owns acceptance/dispatch. This appendix preserves the preceding28535-byte door / SHA256 711dd70f62398ad8c391f41d80e76fb0fd5dae9b60899cc6f393f687b3a26b61. It corrects the earlier no-remaining-source-blocker disposition where actual B1 falsified it. No B2 execution occurred.

### Actual owned evidence: acquisition completed, B1 stopped before its first subprocess

Root reported Stage A exit0 and independently rehashed all seven wheels, all1153 installed files totaling35291661 bytes, native/source pins and intent. I read the complete owned acquisition receipt and intent bytes and independently verified:
- acquired.json174090 / 506e230a7d02dd409f4ccb461274184ac1971508644268c9b86e48abb2d72544, stage=A/complete=true, seven wheel entries and1153 installed-file entries totaling35291661.
- acquisition-intent.json286 / 2dac5df4d83cd2549044770e75938de5e2f664ecb52ec8b9bdf622d348813a2c, matching the receipt's intent hash and original owner01aca2bd52e482427d6061d0c52b294945c90efe9bb0350ab520802e8ef529b9/caller604d75c4a9a28c60309107461ea464f8064d7b4be417eeeccf3f895930275750.
- Receipt native entries match the prior pinned interpreter/framework/bundled installer. My corroboration here reads receipt/intent identity and contents; the full installed-wheel/file rehash is root's observed verification, not a new operation by this checker.

Root separately dispatched B1 and reported exit2. I read these exact owned nonsecret artifacts:
- operation-intent.json389 / 12a6f1e94985310492245590ae0ad2c2faec8dd4eae5c35b0a09f35c6854082d.
- operation-result.json342 / a3a919b6038d5f4b7275f9cf9fbf6452109af4a6098629cf40a4c72bc67e45af: stage=B, overall=apparatus_failure, commands=[], builtins.FileExistsError naming R/raw-1.stdout.
- retirement.json71 / 6cbd7673753baed3b6ff2fdaebb16686b01e106602c34010c1339edae760d72d: ownership=unestablished, retired=false, errors=[].
- Public original RESULT.json324 / 43b6e8e7dc7f8918a499fcdb90176b5aae417520bc5b05dd60906b59d6fa5bd6 retains the same apparatus exception/retirement outcome.

F6 - P1 actual apparatus defect: the original controller resets SEQ=0 at each dispatch and opens R/raw-1.stdout exclusively before Popen. Stage A already retained that name. B1's first command, exact-name container inspection, therefore fails its output-file open before spawning a subprocess. The source and captured exception/empty commands agree. The earlier static review missed this cross-stage collision.

No container ownership or retirement success follows from unestablished/retired=false. Root reported no CID/product/migration/case files; no case behavior was reached. This is apparatus failure, never safety red, refusal or incumbent acceptance. Stage A completion does not qualify the unexecuted native/product/DB/case behavior.

### Complete finite B2 diff and receipts

Read the complete diff against f23254d03, whose old owner48596 / 01aca2bd52e482427d6061d0c52b294945c90efe9bb0350ab520802e8ef529b9 and old caller12588 / 604d75c4a9a28c60309107461ea464f8064d7b4be417eeeccf3f895930275750 reproduce the previously reviewed bytes. All changed source spans were read; unchanged source remains covered by the retained whole readings.

New frozen payloads:
- operate.py49849 / 9f52895a8494f414eaf00c87e76a9f4e202f12f95e4b322ae97c470b4e6bd8b8.
- case_caller.py12637 / 4f4e7e51588fee826add34a60b89387f37982aaf67c664554e855b678e1a1c3d.

AST parse and compile-only succeeded for both strings, without importing/executing either.

Read the complete new handback/proposal appendices and verified preserved prefixes:
- Source HANDOFF.md11866 / 5285614fa6a3306bbb499f3e9a7688f5b21bf6a6f8fb3d28d20e9482f25f1517 preserves9305 / db4f76debd78b912a8f6359e8b8a0af55815f16c3d984950078e801a80806689; appended2561 / 8e2ebb7ee375b5e58fd4991db8c3c02aa8c55500f355be1785f2368ba81b21b6.
- Native proposal22965 / 1fbedfbd30c937d7aea33e5237b1a1971ed3b1b96cf6d5aeffc5bc9d7ddc0311 preserves21499 / 0e2db2b72816fc1999e6c0aaf1caa7c8604f330d8dce13dc0bc160a6361b08a4; appended1466 / 0f1c7518991bb0d056a808dcfa69ab38c735738512d7fa2ee0228d0b633a4e36.

### B2 correction disposition

F6 is addressed in source:
- Before any B2 subprocess, ATTEMPT.mkdir(mode=0700) exclusively creates R/attempt-b2. Collision refuses. WORK changes only after that fresh directory exists; all B captures, subprocess cwd, Docker configuration, source/migrations/witness/caller, CID, case outputs and retirement/result/publication-failure metadata use WORK.
- New public output is the separate attempt-b2/RESULT.json beneath the prior evidence directory. Exclusive creation preserves the original public RESULT.json. No A or B1 raw capture/result/intent is overwritten, removed or resumed.
- Original R is read for acquired venv/wheels/site/receipt/intent only during B2. Exact receipt/intent byte pins, original A producer/caller identities, receipt native entries, every site file, every wheel and all native payload pins remain checked. This is reuse of the actual completed immutable acquisition; it is not a rewritten receipt or a fresh acquisition.
- New intent separately records B2, fresh nonce, current controller/caller source identities, immutable acquisition pins/original producer, work/public paths and unchanged image/name/port/database bindings. It does not adopt the old B1 intent or any resource.
- Caller edits only split ACQUIRED package roots from the fresh attempt's product/witness/result roots and update the native module-path check accordingly. Exact manifest158 entries, runtime versions, native configuration, fixture/witness, selectors, final assertion origin and semantic result classifier are unchanged.
- Docker ownership/uncertain-create/retirement logic and numeric limits remain unchanged. The fixed SSL/GSS/passfile settings, base venv -S and final TCP readiness corrections remain present.
- The B dispatch literal is explicitly ACT1-TWO-CASES-B2-20261004; the handback command uses env -i, fixed PATH/LC_ALL, pinned Python -I -S -B and the corrected owner path. The Stage A branch is not part of B2 dispatch; no reacquisition is proposed or inferred.

B2 scoped source disposition: no additional blocking source finding established in this complete finite correction review. The correction is ready for root's separate B2 disposition under the exact frozen identities. This checker grants no execution permission and claims no B2/native/connection/SQL/test result. The original acquisition is preserved as actual completed evidence; actual B1 remains a stopped apparatus failure.

All prior actual evidence-limit precision, abrupt-loss/uncertainty boundaries and held/Q39-Q45/RET/ACT0 exclusions remain. No product-source closure or D3 cure/authorized-positive acceptance is reopened. The incumbent witness pair remains frozen.

Only this ordinary door appendix is written. No Docker/process/native/import/test/network action, download/install/reacquisition, SQL/DB/Git mutation, prior-resource adoption or runtime retry occurred in this review. No actual refusal occurred. B2 and the incumbent cases remain UNRUN; root owns acceptance and the next dispatch.

## A5 - Actual B2 evidence qualification, 2026-10-04

Independent review of retained owned evidence only. Root owns acceptance and the product-maker dispatch. This appendix preserves35718 bytes / SHA256 e3a7c5b84c9e2c5ece69646189af5ea64c038d6a78ae655991c9a40f5cc6ed1c. No test/process/SQL/Docker/native import or runtime rerun was performed by this checker.

### Result

The actual B2 evidence supports one completed baseline pass and one completed expected incumbent safety red. Both fresh fictional campuses reached the exact fake SMS callback once and returned accepted=1 normally. The companion failed its frozen final safety assertion at line327 after the full invocation and row capture. This reproduces the incumbent foundation defect: no campus authority was constructed, yet the dispatch claimed/executed the queue and reached the fake wire.

This is actual behavioral evidence for the two incumbent cases at f05c1bc6be77437b03643cf3e9b7aac83a8eb36b, not a post-cure safety pass or authorized-positive acceptance. The earlier B1 capture collision remains recorded apparatus failure; B2 is the distinct corrected attempt. Root reported its once-only exit0; the retained overall/case/retirement records independently support the completed classification.

### Complete owned record identities

Read/parsed the complete JSON bytes and verified:
- Public attempt-b2/RESULT.json123061 / cb2a7dff62842db89b6605a84cbd7bca930c71a8f3ae91286702ac19c7f5d6a9.
- Private operation-result.json195693 / 14edf4b12897896637dd2c43849b8d41f4f929fd0cdf847b771a4138a81af3bd.
- Private case-result.json54429 / 39bbf4bd5d96e0bb6c7e5e63b2732cab7441acc9a8e26bbb3da0021cd4e532bc.
- Private retirement.json206 / 6556118061cc26e1f6168901ea95742c6909f22adc8df283bdad881b486f51dc.
- Fresh operation-intent.json1203 / 218f20cf2a3c037c172cb4c8d72edbe5d48a0814953eb2e5b33a3b8f3b5be6b9 and cid.json245 / 40184c7d97724f39bf3b9e080eaf565313ed3919f56b095eb7c28a011e8c0f3d.

Public fields equal the corresponding private owner projection; its child case result and retirement equal the separately retained records. The controller/caller identities match the reviewed B2 pins; acquisition links match the immutable completed A receipt/intent/original producer. No contradictory disposition or omitted child cleanup failure was found.

### Load-bearing behavioral evidence

The baseline and safety IDs identify different freshly created tenant/card/graph/notice/snapshot/token/outbox fixtures. Each complete before/after snapshot contains all ten frozen row groups. Each initial tenant is fictional, non-synthetic, UTC, with an activated_at projection; no campus authority is constructed by the frozen fixture. That projection is not authority. This premise is bound by the reviewed owned bootstrap/fixture source and fresh identities, rather than inferred from a missing JSON field.

For both cases independently:
- Initial notice approved; initial dispatch outbox pending, claimant/claimed_at/lease/epoch NULL, no delivery rows.
- Artifact equals the approval's stored artifact; snapshot/recipient count and live token agree with the IDs/epoch. Token digest equals approval snapshot digest and token is unrevoked. I independently reproduced the pinned length-prefixed rendering commitment from recorded artifact fields: baseline e9afdd7cbe87555706701b8dd845abc25a41dc4b7505d63e45a33e482b091a6a; safety 5dd014d44968e1825a7f57b562d7dc9b143a5a430a51fcda6a97370925b3aa5c. Both equal the stored rendering hashes.
- Invocation exception=None and normal result accepted=1, all seven other counts0, correct notice_id. Exactly one callback has endpoint+15550101, the exact signed rendered_body plus fictional page URL/persisted page_token, and client_ref equal to that case's delivery_id.
- One gateway_accepted SMS delivery, attempt1, accepted_at present and fake-act1:delivery_id receipt. Notice becomes notice_active; outbox becomes executed with the fixture's claimant, captured exact epoch and non-NULL claim/lease times.
- Changed row groups are exactly notice/outbox/recovery_queue/deliveries/staging. Tenant/card/approval/snapshot/token rows remain byte-identical. Staging contains one notice.dispatched and precisely queued-to-sending-to-gateway_accepted fake/SMS moves.

Baseline records tests_run1/errors0/failures0/skips0 and no exception observations. Safety records tests_run1/errors0/failures1/skips0. Its single builtins.AssertionError traceback includes the exact copied frozen witness path, safety method and line327. The actual message contains the complete violations derived from those row changes and normal return. This is not a setUp assertion or generic process-failure classification. Both records carry complete invocation/artifact evidence; connection_cleanup_errors is empty.

### Actual source, engine, ownership and retirement evidence

Independently compared the public158-source manifest to the reviewed literal manifest. The30 materialized Python paths reproduce the frozen byte/hash pins; the128 retained applied SQL files reproduce their reported applied hashes. The corresponding original-source command records carry all158 expected input hashes/zero return codes. The actual128-row raw ledger agrees with the public ledger and every expected original migration hash/version. This qualifies these recorded materialized/applied bytes and installed ledger, without turning manifest comparison alone into runtime proof.

Recorded engine is PostgreSQL18.6/psql18.6 on aarch64 Alpine, pgcrypto1.4. Actual child identity is CPython3.14.3, acquired venv, psycopg3.3.4 binary, loaded/build libpq180000, Pydantic2.13.5/core2.46.5 and UTC; native module paths lie in the acquired installation. These are actual measurements for this operation, not qualification of every future interpreter/library/environment.

Owner records contain303 commands. The only nonzero commands are exact-name absence and the first readiness no-response; the next explicit127.0.0.1:5432 readiness accepts. I narrowly read and hash-correlated the owned name/image/create/inspect/start/readiness/ledger/retirement captures. Returned CID62409bc95e2c2895bfc77546345cef22885a540adccfb46aea429664da23a6db matches the intent/CID/retirement records; inspection binds the exact immutable image and fresh owner/intent nonce labels before start.

Final commands301/302/303 all return0: NOLOGIN restoration, stop and remove for that CID. Retirement says ownership=proved, nologin_restored=true, stopped=true, removed=true, retired=true, errors=[]; child close errors are also empty. Stop printed a --time deprecation warning but completed successfully. No rerun or unrelated-container observation was needed.

### Disposition and limits

No material contrary finding was established against this recorded two-case result. The narrow incumbent baseline/expected-red qualification and owned retirement evidence are supported. Root may now disposition that result and the next product work; this report grants no additional operation.

Only this exact fictional/fake-wire owned run is qualified. No real provider/person/campus, authorized-positive behavior, future D3 typed refusal, cure, broad native qualification or global product verdict follows. Prior actual output/abrupt-loss limits and all held/Q39-Q45/RET/ACT0 exclusions remain. The source comparison remains distinct from the behavioral evidence above. The incumbent cases are now actually run with the stated outcomes; post-cure behavior remains UNRUN.

Only this ordinary door appendix is written. No private credential/configuration source or unrelated raw capture was read; no product/held source was edited and no new process/SQL/Docker/test/import/network action occurred. No actual refusal occurred. Root owns acceptance.
