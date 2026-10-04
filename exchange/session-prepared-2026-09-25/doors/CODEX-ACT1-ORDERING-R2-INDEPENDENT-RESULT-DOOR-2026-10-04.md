# ACT1 ordering R2 — independent result door

2026-10-04. T2 evidence/source review, no cliff. I made neither ordering witness nor its support/product. Reused the frozen ordering source/support doors and R1 diagnosis; no import, compile, subject execution, SQL, database/container command, acquisition, network, repair or retry occurred in this review. This new report leaves earlier reports and R1/R2 evidence unchanged. Root owns acceptance.

## Finite verdict

**QUALIFIED: two completed native methods at their exact scope. RED: third executed test, caused by an unlawful witness timestamp before its intended direct-STOP schedule. Six methods UNRUN. The nine-method ordering capability is incomplete.**

| Actual method | Evidence-supported result |
| --- | --- |
| test_no_writer_resume_enters_two | Native pass: genuine stranded mint, then two local SMS entries and durable acknowledgments through the actual resume path. |
| test_writer_first_helper_stop | Native pass: real helper STOP commits before resume; both queued rows become endpoint_suppressed, with no preparation/admission/local entry. |
| test_writer_first_direct_stop | Native P0001 before STOP write completion. No committed direct STOP or subsequent resume boundary was established. |

Each selected method has testsRun=1; the first two have successful=true, empty errors/failures/skips/expected failures/unexpected successes, apparatus=false. Third has one error, no assertion failure/skip, apparatus=false. Overall semantic_failure_stop is honest as an executed-test RED; it does not diagnose a sender ordering defect. The six exact unrun selectors are test_helper_stop_rollback, test_writer_first_registrar_revoke, test_entry_first_helper_stop, test_entry_first_direct_stop, test_entry_first_registrar_revoke, test_prepared_data_loss_no_repeat. Early/late schedules in those methods remain unproved.

## P1 — direct STOP witness violates the existing clock law

The actual direct branch at witness lines848–851 executes BEGIN, then INSERT into spine.channel_suppressions with as_of=clock_timestamp(). The unchanged canonical 0081 migration defines a_suppression_is_born_present with `IF NEW.as_of > now() THEN` and the exact future-opt-out refusal. now() uses the transaction's clock; clock_timestamp() advances after BEGIN. The test supplies a later wall-clock value to a guard whose admissible upper bound is the transaction clock.

Actual error is psycopg.errors.RaiseException, SQLSTATE P0001, primary “a suppression cannot be as-of the FUTURE: an opt-out the endpoint has not yet made is not an opt-out”, context a_suppression_is_born_present() line9 at RAISE; native diagnostics retain pl_exec.c/exec_stmt_raise. The traceback is test_writer_first_direct_stop1191 → _writer_first_stop1169 → worker _run386 → target848 → native cursor.execute117. It is the original worker exception, not a substituted assertion or apparatus wrapper.

Canonical source was read only by literal git show origin/main:db/migrations/0081_an_endpoint_can_say_stop_before_we_know_whose_it_is.sql:7046 bytes/SHA25625d77f6377742a0495fa97f851f1ee091e3a68aa0189b2687c26c93369cab8bf. The installed born-present function's catalog definition hash e4dfb5793be06f517a028e33061e568f2c3e9f26d360cd8a439624fd67a1ab0d is reproduced from that canonical body and PostgreSQL's definition formatting. The catalog retains its ENABLE ALWAYS BEFORE INSERT attachment. This function has hash/catalog/trace evidence; its full installed body was not separately captured as a focused definition. The two preparation guards have full installed-body evidence below.

The third case really reached module/authenticated source setup, real mint commit, exact declared mint-data close/CONTEXT_INVALID refusal and unchanged stranded rows. Then stop_begin occurs; native write raises, worker_rollback returns the failed transaction to idle, and the coordinator raises that same error after its bounded changed-event wait. There is no stop_uncommitted, stop_transaction_end, stop_end_observed, recovery guard/prepared/final trace or resume_complete. The direct ordering proposition therefore remains untested.

Minimum law-preserving repair criterion: change only the direct INSERT's as_of expression to now(), the same lawful transaction clock used by the real record_endpoint_suppression helper at send.py1224. Preserve explicit caller transaction, authenticated spine_app, direct DML, genuine source prerequisites, both ACT1 consent triggers/locks, unchanged 0081 guard, source marker, all cuts/oracles/cleanup and original failure. No guard weakening, clock override, cast, arbitrary backdating, owner write or replacement helper is justified. A different maker/review and separately dispatched new attempt are required. This report performs neither.

## Why the first two passes are bounded evidence

All three cases authenticate ten distinct native handles: spine_app for data/guard/STOP/observer and spine_activation_registrar for registrar; current_user=session_user, UTC, READ COMMITTED, statement_timeout30s, correct tenant/server, and eight negative privilege/ownership/membership checks. Actual public constructors, fixture authorization/source chains, frozen first-witness composition and immutable source pins remain the previously doored basis.

Both passes first reach run_send mint cut760 at offset1694, observe two committed queued rows with immutable origin, close only declared mint_data, retain the exact typed CONTEXT_INVALID exception, and show stranded capture equal to minted capture. No mock product decision, owner-forged state edge or first-witness test method substitutes for that path.

No-writer resume records two actual _drive_queued guard cuts888/382, two prepared cuts923/1188 and two NoticeEntryV1.acknowledge_entry final cuts368/672, each hit once with exact row/delivery/frame identities. Multiline continuations are retained separately. Two full typed LocalSmsCallV1 records match origin/endpoint/body/token/client references and revision2; observed calls are local inert adapter entries. Durable gateway_accepted rows have attempt_count1, preparation xid8 text923/928, fixture receipts and accepted timestamps, with exactly two admissions and expected sender seals. All source snapshots remain equal. This proves the fixed local path, not a provider socket or real delivery.

Helper STOP records its own uncommitted row in an explicit transaction, observer invisibility before commit, native locks, stop_transaction_end with status0, and observer-visible committed true/live suppression before resume guard cuts. Resume records exactly two guard cuts and no preparation/final cuts: both rows endpoint_suppressed/detail opted_out, attempt_count0, null marker/receipt/accepted timestamp, zero admissions and zero local calls; expected suppression seals and notice_active are retained. Source snapshots and caller durable captures change only suppressions. This is writer-first helper evidence, not a concurrent entry-first lock race or direct-DML proof.

## Identity, capture and custody checks

Public attempt-r2/RESULT.json and private RESULT.private.json are byte-equal:970101/SHA2567b90ffdfb98919971de742ed479da4cd1b652ac118e6108fb9166e5a815dffdd. Exact child files match embedded child objects:

| Case | Child bytes | SHA256 |
| --- | ---: | --- |
| 01 | 157800 | 888c79a0d16d88875821a03d18965949ba184abb6a6eb5d66e64de943640649b |
| 02 | 157790 | 9cd474a0684c93510d6b4bd0338729e267e74711f76dead5a9bd5ce7ec88982d |
| 03 | 161748 | 08121d0a64de0600a24251ce258db219bea3ad4221e7a62bf1823db767deee9e |

Authenticated all995 retained case raw captures (336/336/323), all147 command stdout/stderr pairs per case, and all160 materialization command pairs. All89 phase pins (34/34/21) reproduce. These phase files are included in the case-capture denominator. Verified all37 current input pins, current caller58729/77939e42207eb7ba5b5669c5c5f2d7665f6ad0969a2345d25d6c19ac6bd84a0b, controller55082/e7ef5a856189cb93f0c8ea595c1f660792c3c32c492662bc9d2dcbe486a1ab86, and witness72049/275a9e486d7490b665dfea4ef59c76b54769b4867a081f730e3ae75c93c1be9a. Source/controller input identity agrees with the actual loaded inventories; all324 seated/after loaded-file identities per case reproduce. Native maps report Python3.14.3, psycopg3.3.4 binary/libpq18, pydantic2.13.5/core2.46.5, PostgreSQL18.6/pgcrypto1.4; the four acquisition native-file pins also reproduce. Existing acquisition qualification is reused, with no new acquisition.

Each actual128-row migration ledger agrees with the admitted materialized ledger. Installed catalog before/after test is exact except phase/observer identity. Full focused definitions are exactly the two qualified preparation guards after sender apply and before/after test; both captured hashes and bodies reproduce the declared corrected sender SQL40434/856ce968fd4b964c110c56c1fbb227f7da01b4ab5f6865e89f8d2d11fdcb1c69. Other catalog functions retain hashes, not full captured bodies. Legitimate seating changes between after-apply and before-test are not misreported as whole-catalog equality across those phases.

Native create/retire inspect captures match intent nonce, owner label, exact CID and immutable image in each case. Before retirement, both runtime roles are observed NOLOGIN. Owned stop/remove outputs name the same CID; final inspect reports the exact owned name absent. All three retirement records report proved ownership, stopped/removed/retired=true and empty errors; caller/witness cleanup has no errors or live workers. Ten supplied handles end idle except the deliberately closed mint_data handle with UNKNOWN status. The Docker stop --time deprecation warning remains in raw stdout; it is not hidden or treated as a cleanup failure. No new resource query was run by this checker.

## Remaining work and limits

Accept only these two finite native schedules after root concurrence. Preserve the genuine third RED and all six UNRUN entries. A reviewed lawful direct-writer timestamp correction can enable a distinct future run; no retry is armed here. Full ordering/sender matrix, real providers, deployment, full oracle/CI/landing and later authority integration remain separate. Founder releases R239–246 do not change this report's read-only resource scope or release other preserved holds. FD1 execution still awaits its different source acceptance.
