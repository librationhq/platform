# ACT0 owned support implementation — independent source door

## Verdict

**CORRECTIONS REQUIRED: two P1 source defects, IS-F1 and IS-F2.** F's three implementation buffers are concrete review subjects, with an actual native bridge, collector, ordinary unittest result observer and exact-selector runner. They cannot yet receive a clean source-ready-to-unit-test verdict under the full accepted contract.

This is B's independent review of F's implementation, against D's frozen oracle. Requested GPT-6.1 Sol High; served telemetry unobserved. T2 acceptance-instrument review, off the execution cliff. All 24 future support controls remain UNRUN. No baseline or Q01 replay occurred. Source review does not arm a unit operation, native apparatus or ACT behavioral run.

The separately saved future-unit operation door remains a distinct result: SOURCE READY WITH EXPLICIT UNBOUND INPUTS, UNARMED / NOT DISPATCH READY. Its literal operation is not a cure for these implementation defects; its later source/admission bindings must identify the independently accepted actual successor bytes.

## Exact reviewed subjects and reading

All five whole actual subjects were read, without filtering operative clauses. Each source is below 32 KiB and was delivered in one contiguous complete source read, with one-based line numbers. Complete HANDOFF and MANIFEST were delivered together without truncation. No subject was imported, collected or executed.

| S-relative subject | Bytes | SHA256 | Actual reading |
|---|---:|---|---|
| packages/spine/tests/db_util.py | 27590 | aef6237fab6c537d0401947f16b22e9c31f4760cff0756e9ebee75dbca09b3e1 | whole, lines 1–571 |
| packages/spine/tests/act0_capture.py | 23411 | ffce208c4bb8d5dd8030af9ac168b35f466b8b358bde29f25e28e9552e035e2f | whole, lines 1–448 |
| act0_runner.py | 12935 | 99bcafeac32f10729a32707eba40a5070df7064db9eb31eead636d01304cc9dc | whole, lines 1–248 |
| HANDOFF.md | 10996 | 6b6cbe219664b9a3b3a120d4f8284618934ad0ae7ee7cb65f559d5628a43879f | whole |
| MANIFEST.json | 12858 | 559505f4c10d57cd4e115266d49c15237a8a584546ec61a6e7173fc115c931db | whole |

S is P/source/act0-owned-support-2026-10-04. P is the exchange/session-prepared-2026-09-25 directory of C, /Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923.

The complete controlling checker brief is 6668 bytes / 01482a63dad678d43617d81a0f866cf253b91e734327a43db494dc4afcc6054a. The whole maker brief is 13618 / b7d666dd93744cc60912aaefc9a705b6242b28cb9c15e38a54733c6b29a4187d. The whole current oracle CONTRACT is 20682 / 982c8013434222b9a9a0ca86030bbe6503dae071af914bc4f6c2c880fd0e12de. Prior complete oracle/support/plan reading is retained; it was not reopened as a general audit. Necessary current oracle source portions were inspected for configuration, native replies, retirement and subtest/error predicates. The unchanged enclosure was read whole again: 25999 / 32163f196525d504b88169e639840daf8380332d3f7231242b5eb0d5d0f0fcd3, lines 1–463.

Inert checks independently matched every MANIFEST input and output byte count/SHA: ten input rows and four output rows. All 93 declared class/function/method source loci match actual AST line boundaries (11 runner, 42 collector, 40 helper). AST parsing was inert; no subject compile/exec/import or runtime check was performed by B. The manifest has no recursive self-hash. Its acceptance=false, runtime_armed=false, native_effects=false and UNRUN declarations are appropriately qualified.

## IS-F1 — P1: uncertain removal is replayed by repeated stop

**Exact claim.** A removal attempt that is already acknowledged, or itself uncertain, is not distinguished from an untouched OWNED resource. A subsequent stop issues another destructive removal command.

**Source.** db_util.py:426–449 computes owned from status == OWNED, performs removal at 443–444, checks the ID/LF acknowledgement at 445–446, then checks final absence at 447. Only after every check succeeds does 448 set status RETIRED. A failure in acknowledgement or final absence latches REMOVAL_UNCERTAIN and quarantine via 291–294, but leaves the resource OWNED. The next stop again selects it at 427/441 and repeats removal at 444.

The simplest falsifiable path is:

1. Container removal returns native 0 and exact acknowledged container ID plus LF.
2. Its subsequent exact-ID absence query returns failure, timeout, malformed output or a nonempty reply.
3. The owner retains OWNED plus quarantine and partial command/result evidence.
4. A second stop emits container_remove again, rather than limiting itself to unresolved custody/observation.

This is reachable within one ordinary runner: the frozen fixture registers db_util.stop_db as class cleanup (enclosure:50, primitive:395). unittest suite class cleanup may encounter that uncertain removal, and runner.py:213–217 then calls helper.stop_db unconditionally in finally. No separate operator retry is needed.

**Contract.** CONTRACT:15 requires repeated stop to produce no fresh removal/adoption, exact-ID removal followed by checked absence, and permanent quarantine after uncertainty. CONTRACT:48 preserves the affected resource as OWNED on retirement uncertainty. Those two duties must be composed; preserving OWNED is not permission to repeat a removal. Maker brief:57/71 likewise requires visible incomplete removal, no replacement adoption and truthful lifetime/custody.

**Minimal cure.** Persist the actual removal-attempt and acknowledgement boundary independently of the closed public OWNED/RETIRED status. Record an attempted operation before issuing it, retain its exact actual result, and prevent another removal for that same resource. A successful acknowledged removal with only final observation outstanding can be followed by a separately retained exact-ID absence observation, without repeating deletion. Failed/timed-out/malformed removal acknowledgement must remain unresolved; absence alone must not fabricate the missing acknowledgement. Preserve partial evidence, OWNED where required and quarantine. Do not clear quarantine or start a new generation.

Keep LIVE_OWNER distinct: refusal before any removal at 433–439 may permit the first lawful ID retirement after actual late quiescence. Fully successful retirement remains idempotent. The cure should discriminate these paths, including runner-finally re-entry, without broad suppression of legitimate first retirement or blind retry.

**Limit.** This is a static reachable source defect. No native removal, retry or resource effect was executed or observed.

## IS-F2 — P1: non-assertion subtest error is labelled semantic partial failure

**Exact claim.** A real non-AssertionError subtest error with an otherwise complete lifecycle can receive SEMANTIC_FAILURE_PARTIAL from capture.finish.

**Source.** ACTResult.addSubTest at act0_capture.py:443–448 calls the native superclass, retains the actual diagnostic at 445–446, then transmits only params and error.exception_type. observe:287–295 marks subtest_failed=True for every non-null error type. finish:342 permits that flag to satisfy the method-outcome requirement; setup_bad:346 considers ordinary outcomes, not the subtest error's classification. semantic_bad:347 includes every subtest_failed. Consequently 354–355 labels a RuntimeError/native/setup-type subtest error SEMANTIC_FAILURE_PARTIAL if no unrelated instrument/native/setup debt dominates.

Concrete discriminator: a reached selected method raises RuntimeError inside a real subTest; its required capture (if E1) and start/stop/run-stop lifecycle are otherwise complete. Ordinary unittest retains this as an error through the superclass subtest path, not a separate addError callback. The collector still selects semantic partial because it has only the common subtest_failed flag. Full trace, exception_type and native error accounting remain retained, and runner.wasSuccessful is false, so this does not establish a false green. It nevertheless makes the source's semantic-versus-error decision untruthful.

**Contract.** CONTRACT:25 permits body assertion failure as partial semantic evidence and assigns ordinary errors/setup/cleanup failures to SETUP_FAILURE; it also requires actual superclass error/subtest accounting and unknown-error refusal. CONTRACT:27 requires truthful classification rather than a summary label establishing intended red. Maker brief:65 expressly distinguishes real failures/errors and forbids a favorable outcome supplying semantic phase. The actual accepted enclosure classes inherit the ordinary AssertionError failure boundary; they do not select arbitrary runtime exceptions as intended assertion failures.

**Minimal cure.** Retain and use the actual assertion-versus-error classification for failing subtests when deciding finish. A genuine body assertion subtest may remain semantic partial; non-assertion/unknown errors must not. Preserve native superclass counters, the genuine addSubTest callback and actual diagnostic/trace. Do not synthesize an addError callback that unittest did not issue, drop error evidence, broaden acceptable semantic exception families, or convert a setup/import/DB error into an intended red. Keep closed callback/snapshot/finish shapes; any private classification binding must be explicit and consistent with those shapes and selected real test failure boundary.

The frozen 24 support methods do not themselves qualify real ACTResult/native-subtest integration. C06 currently supplies a manual AssertionError-shaped subtest and then intentionally rejects addSuccess; that instrument-failure control does not discriminate this real non-assertion subtest decision path. A later separately qualified actual observer control must exercise the difference.

**Limit.** This is a source classification counterexample, not an observed unittest run or ACT behavioral red.

## Supported source behavior retained

### Opt-in, fixed buffers and legacy compatibility

db_util.py:189–273 implements present-any selection, closed JSON/type/identity/path/order checks and complete three-source/128 migration validation. Either key present, including partial/empty selection, cannot fall back to legacy. Module initialization:502–509 uses the real no-follow reader, validates actual selected file location and binds WORKER/PORT/DSN before import returns. The injected ACTOwner does not mutate unrelated legacy globals.

The entire fixed-main helper was authenticated by exact local git show at f05c1bc6be77437b03643cf3e9b7aac83a8eb36b: 3843 / 1fdd84c38d3f3dd06b4dbe7dc2e88a8fea40dc52b571e25ff3851365b50c7673. Independent inert AST comparison confirms unchanged _run/start_db/stop_db function bodies after the two private legacy renames. The original prefix's only other change is the conditional WORKER expression when any ACT selection is present. Public wrappers:548–558 choose these original bodies only with both ACT keys absent. Original image/pre-removal/glob behavior survives on that unselected legacy path; no ACT permission or qualification follows from preserving it.

ACTOwner retains ordered migration buffers before acquisition and installs those buffers, not a moving migration glob. Default file readers acquire regular files through no-follow directory descriptors. Config/source/output separation and exclusive output acquisition are implemented rather than asserted review flags. Exact physical paths, ancestor permissions/ownership and freshness still require later preparation evidence.

### Native owner and bridge

start:360–424 checks name absence, separate loopback availability, immutable image metadata, accounted image volumes, internal network request, run/generation label operands, returned acknowledged IDs, actual container image/network/loopback/running/mount values, readiness and ordered migration results. It never pre-removes/adopts an existing name. Unknown creation is quarantined separately from acknowledged resources. Successful generation retirement and late-quiescence/no-rearm source paths exist; IS-F1 remains their concrete ambiguity defect.

_RealNative:458–499 records request/stdin before execution, preserves original stdout/stderr/status/timeout/elapsed afterward and retains partial TimeoutExpired streams. Journal failure after execution retains the available actual result and refuses; it does not mint ownership. OSError projections are generated bridge evidence, not invented native child stderr. Actual list NDJSON versus fictional array replies is explicitly distinguished. Native failure is checked before absence interpretation. No unit fake proves real Docker serialization or resource isolation.

prepare_act_owner/bind_act_participants bind real owned roots and runner liveness; they do not accept an environment ownership flag. Native/client/evidence resource allocation occurs only on the actual selected runtime road, not module import.

### Capture, observer and runner

Collector:84–119 binds the exact ACT registry/provenance; E1 alone has primary response/start/result phases. 183–250 retains actual body, public CA, before/after/export-tail head, original argv/source/interpreter and returned verifier text, without invoking a verifier or substituting its result. A retained export head may survive later live-head advancement. 321–366 audits original blobs/event files and makes missing successful E1 capture, corruption or prior instrument debt nonpositive. Early E1 assertion failure may honestly precede all standalone calls; no completion is fabricated.

The unchanged carrier is authenticated: 28317 / d1fc9c4d31d0e7c44cd83ace1a497d89f47e6f3103e3a2b94f18925191a51f14. Its admitted activated539–547 and before_response550–554/response557–559 seams were inspected from fixed-main bytes. The runner uses the actual activated context; no five-story registry mutation/inactive capture bypass was introduced.

ACTResult:369–448 is a real TextTestResult subclass, calls superclass callbacks, retains trace diagnostics and distinguishes class/_ErrorHolder/unknown callback debt from completed selected methods. shouldStop respects owner/witness quarantine and cleanup errors. Those source mechanisms are not demonstrated runtime integration. IS-F2 remains a concrete classification hole despite preserved counters/trace.

runner:117–230 validates pinned config/source/witness/carrier/provenance, ordered explicit ACT subset and declared generation labels; no discovery/C/Q01 is selected. The whole unchanged witness buffer is compiled under its true test_activation_enclosure identity, actual case IDs are checked, and one real suite preserves class setup/cleanup and sequential generations. It records current threads/frozen race handles and owner quarantine, preserves runner failures and final collector/native accounting, and cannot return 0 on live/quarantined ownership. External supervision remains separately owed. Its final cleanup currently exposes IS-F1.

## Required next order and unperformed qualifications

1. Root adjudicates this exact source door. F makes only the finite IS-F1/IS-F2 correction, preserving this prior cut and unchanged witnesses. A different checker reviews actual successor buffers and interface/manifest joins.
2. Bind accepted actual three-source bytes to the closed future-unit admission; register exact operation limits and freeze its full literal command. Only a new explicit charge can execute the separately reviewed 24-unit operation. No missing API/import/setup failure earns an intended behavioral red.
3. Independently qualify the actual ACTResult/runner with real unittest setup/class/_FailedTest/subtest/cleanup/stop and thread/quarantine traces. The 24 support-unit operation's own Observed result class is not F's ACTResult. Manual collector callbacks are not a real runner qualification.
4. Separately bind actual image/entrypoint/storage/platform/Unix host/client roots/worker/port, Docker/native grammar and reply formats, host isolation/outbound denial, full source/initializer/interpreter/package/driver/OpenSSL/SQL/proof closure and process lifetime/capture custody. The source bridge does not establish these native facts.
5. Q44-held ACT consumers/E1–E4 apparatus and all real behavioral/product/floor/admission/activation/gate/CI/clone/landing claims remain outside this source review. No source-ready claim releases them.

All actual native resources, captures, process outcomes, 24 unit results and ACT E/P outcomes are unmeasured here. The two source findings are ordinary engineering corrections, not new founder policy choices or a new audit.

## Custody and stop

Only B's two separately authorized ordinary door reports were written in this charge. Candidate source, frozen witnesses and canon were not edited by B. Metadata/hash checks are distinguished above from complete semantic readings. No import, collection, test, native run, source execution, Docker/SQL/socket/network/provider/paid operation, resource/client state inspection, held/private/vault/secret/transcript/raw37/held44/Q44-consumer read, refused RET/R5/checkpoint retry, source/canon/sealed/main/Git/CI/gate/PR/landing/cleanup or real activation occurred. Exact local git show was used only for admitted fixed-main public blobs; no Git mutation occurred.

Q39–Q44 and every specific hold survive. No guard refusal occurred. Stop for root adjudication and a finite different-maker source cure.
