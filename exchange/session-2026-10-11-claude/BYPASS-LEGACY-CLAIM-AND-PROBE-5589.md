Saved 2026-10-19T03:16:35.345520+05:30;5589 independent bypass original follows verbatim; source-only limits remain. Original SHA256dc632cf4a4ed1adc77145c78193caab2cce31345edd9e6db78dbfd2e4f940413.

# 5589 — independent bypass review of 5582 and 5584

**Subject A disposition: SAFE for the bounded 5582 source correction.**

**Subject B disposition: SAFE for the bounded 5584 source correction.**

These are two separate source judgments. I found no supported blocking defect in either correction. Neither is an executed acceptance result, a complete-prefix approval, adoption permission or landing authority. Both candidates and their prospective witnesses remain UNRUN; the operational/composition status remains NOT_READY pending the separate reviews, qualified execution and normal ceremony.

## Accountability and scope

Reviewer: the fresh `/root/corrections_bypass_5589` actor. I built neither 5582 nor 5584. I am not the former 5578 or 5583 reviewer. I did not read 5585, 5588, interrupted 5583 findings/coverage or another current judgment. I independently inspected the old source concern, exact successor bytes and actual surrounding implementation paths. Inherited parent context is not treated as a prior signature or an executed result.

The registered 5589 brief governs this review. Classification: T2 off-cliff STATIC REVIEWER; only 5589 report files were written. Configuration was inherited without a model/effort override. The actual served model/effort was not independently established from service telemetry, and this report makes no stronger assertion.

The fresh allocation began 2026-10-18T21:35:24Z and ends 2026-10-18T22:15:24Z, with handback due to begin no later than 22:10:24Z. This is a new bounded assignment, not an extension or completion claim for a missing prior actor. Final timestamps are recorded in TIMING.json.

I read the complete goal objective and Card, START_HERE, the whole campaign THE_HANDOFF, the Codex adapter, the Vision, and relevant primary rulings 132, 160, 172, 173 at the explicit public commit. No session status/resume, INITIATE, target helper, target import, scanner, test, database, SQL execution, Docker/native/process fixture, browser, build, network/provider, installation, spending or publication occurred. The current narrower STATIC instruction controls over historical execution examples in the documents.

Primary public basis: 7d9185acef112b0da5b3123350f9de6e9428066c, verified as a local commit by read-only Git. Card marker-exclusive bytes, including boundary newlines: 3212; SHA256: e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a. Vision SHA256: 512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21. Both pins match.

## Exact subjects and actual verification

| Subject | Artifact | Bytes | SHA256 |
|---|---|---:|---|
| A |5582/candidate/packages/spine/intake/queue_receipts.py |9110 |47cdeedb256d49844d1e8e4a4c8373654d04d1f6ed0ef1f3ef60fd553cd00640 |
| A |5582/candidate/packages/spine/tests/test_queue_receipts.py |56116 |89872eccd174193b9834f9d5b66777debf37e8ceaa956d77dbe878d81dcaf7c3 |
| B |5584/candidate/db/apply_harness.py |183179 |423d2d8f1f8c5344dff981a410e72d51c0c6485789431257069c19fe38c82d6e |

Subject A manifest SHA256: d8da635066fc5287140d38be221e134f093dbdb90a502f5c34425060d1da8808. Subject B manifest SHA256: 8eb055500fee8d35119b147989e1b107943e2951997ab88ae9eb4185e6535001.

The reviewer-owned STATIC-IDENTITY-CHECK.py reads inert source, parses Python ASTs, derives exact patches and calculates hashes. It imports only standard-library analysis modules; it never imports or invokes the target. Its recorded command completed with exit 0. It independently establishes:

- Both successor manifests match every named candidate file: two files in A and one in B.
- All six 5576 base identities and all thirteen 5570 base identities match their pinned manifests.
- Both supplied SOURCE.patch files exactly equal independently derived unified diffs against their named bases.
- The entire 47606-byte 5576 queue-test file is an exact prefix of the 5582 successor. It gains 8510 bytes and one test method: 34 original methods + 1 new method = 35. The new method has six statically enumerated fixture shapes: finite, future year 12000, infinity, negative infinity, BC and unclaimed.
- `_carry_report_display` is byte-identical before and after 5582. The other four 5576 files are unchanged referenced ingredients: 0137 migration, handoff reader, migration tests and staging tests. 5582 is a two-file overlay, not a complete checkout.
- 5584 differs from 5570 by exactly 12 bytes: the module-level `import json` line. Removing that single addition restores the entire 183167-byte base, SHA256: d58848fe4448c395d9e0ba295947a269eafcf2066be70ed825fff7289a8b2058. The inverse AST also matches, and all six top-level function source spans are exact.
- The actual 0134 probe remains byte-identical, SHA256: 4bca9c97d21deb89c5d1e99aa6969eef21fdd3e954d6ac75c0c1f2a0e3a40be8. Its source/AST census remains 25 cases: 8 native steps + 7 malformed-native cases + 6 legacy/degraded cases + 4 other boundaries. Its single direct main call remains in place before the final GREEN print.

STATIC-IDENTITIES.json carries the detailed results. READ-PROVENANCE.json carries identities of the exact sources consulted or used for identity comparisons. A file appearing in that inventory means its whole bytes were identified; it does not claim every line was substantively reviewed. The symbol-level coverage below and in BYPASS-COVERAGE.md states the substantive scope.

## Subject A: reason for the SAFE source judgment

The old 0136 column is a timestamptz without a finite or Python-year-range constraint. An old claim can therefore inhabit a wider timestamp domain than ordinary Python datetime objects. In 5576, both `lookup` and `transferred` select that timestamp directly before testing whether the newly added observation is present. That is the precise source-order concern. I did not establish the installed psycopg loader's concrete exception or sentinel behavior, and I did not reproduce a runtime failure.

5582 removes that avoidable dependency. Its SQL CASE returns the shown timestamp only when the observation column is non-NULL. For unknown legacy history, the result sent to the Python timestamp field is NULL. `lookup` separately returns `(shown IS NOT NULL AND observed IS NULL)` as `unverified_claim`. Because each operand uses IS NULL/IS NOT NULL, this is a definite Boolean rather than SQL UNKNOWN. The active and terminal Receipt constructors both carry it.

The distinction matters: suppressing the old typed value alone would make an old claim look never claimed. 5582 prevents that by refusing `state.unverified_claim` at the start of `acknowledge`, before the `already` test and before the NULL-only first-write UPDATE. It does not treat an old finite value as more trustworthy than an old out-of-range value. It does not erase the old value, replace it with migration time, write an observation for it, or claim a browser/human act from a server calculation.

The schema remains an independent boundary. 0136 `queue_receipt_kept` retains a non-NULL first shown value and the terminal transfer identity. 0137 adds the observation column with no default or legacy UPDATE; its `queue_guidance_observed` trigger rejects preclaimed INSERTs and changes to an incumbent observation. A truly never-claimed row can still make the first NULL-to-non-NULL transition, where the trigger writes one actual database clock into both fields and acknowledgement reads both back. A duplicate requires the retained pair to agree. 5582 changes none of those guards.

The actual API and drain joins keep their existing boundaries. The frozen 5540 receipt routes validate the queue-domain/tenant capability and use the queue helper; `_queue_read` and `_queue_guidance` do not fetch the old timestamp separately. The public response dictionaries and routes are unchanged. Unknown history can still be read as a queued or exactly transferred receipt without being certified as an old render. Acknowledgement is refused through the existing Unavailable response path. The additional Boolean is internal and is not returned as a new disclosure.

`damper._CLAIM_SQL` reads overflow id, payload, priority and enqueued_at, not the legacy guidance timestamp. `_drain_locked` keeps its outer row transaction, inner intake savepoint, then `transferred` and terminal scrubbing outside the poison catch. The new CASE in `transferred` therefore avoids feeding an unknown historical stamp into Python or the seal branch while retaining ordinary report/appeal binding. A failure in binding or later scrubbing still propagates and rolls back the transfer. It is not reclassified as poisoned intake. The exact source scope is these concrete joins; I am not claiming that every arbitrary database client or diagnostic avoids all old timestamp domains.

For an unknown old claim, binding still occurs and the old shown value remains in the database, but `_carry_report_display` is not called because the projected shown value is NULL. The lookup synthetic-tenant guard and the transfer exact-report, card-state and pair checks remain. The emitted actor and the downstream source checks also remain. The sealing helper is byte-identical. The corrected path does not widen appeal capability, fabricate a report for an unanchored collapsed appeal, reopen a terminal human state, or gain runtime DELETE.

The unchanged 0137/Python predecessor readers are the actual downstream classification mechanisms. The queued payload includes the exact UTC render stamp, requires compatible retained insertion observations, preserves source actor/report/shape checks, checks the real folded chain and correlated earlier deflection, and retains the old nonqueued shape separately. The public fold seals the supplied actor and semantic payload, strips only `_actor` from the payload, retains the staged row, and flips only folded. 0131's whole-row guard retains the added insertion observation beside that flip. This review does not approve the full predecessor design afresh or claim protection against a hostile database superuser or privileged forged producer.

## Subject A: assessment of the upgrade witness

The added class uses the actual db_util migration runner with the prefix below 137 and requires that prefix to end in 0136. It inserts the six fictional rows under the real old schema, then applies the actual 0137 SQL. It does not fake the old table or supply a recovered observation. Each shape gets a separate synthetic tenant and explicit tenant context.

Setup never asks Python to decode the invalid-domain values: timestamp parameters are strings or None, inserted with a SQL cast; the returned retained identity is `shown_at::text`, and later old-value comparisons also use text under UTC. The five claimed cases check that the original text and NULL observation survive upgrade, lookup, refusal, attempted backfill, actual intake transfer and a second empty drain. Each checks an exact terminal report binding, one report for that tenant, an internal unknown-claim classification and absence of redirect stages. They do not count a fabricated historical seal as success.

The sixth row is an essential positive control. It starts truly unclaimed under 0136, is acknowledged after 0137 through the actual helper, receives an equal shown/observed pair, and acknowledges again as a duplicate. It drains through the actual intake implementation. Its two ordered redirect stages must exactly match independently assembled payload/actor/report/render data, their insertion observations must bound the claim, the actual fold runs, both real readers must classify it eligible, and SQL origin must equal the captured render timestamp. No positive helper, fold or reader is mocked.

This is a substantive prospective upgrade witness, not a demonstration that the installed adapter previously failed. On old code it may fail because the new internal unknown-claim contract is absent before reaching a later extreme-value case; no causal RED/GREEN pair has been observed. The witness covers report queues, not a new full-domain appeals matrix, and does not itself qualify HTTP upgrade, restricted roles, concurrent schedules or full human emergency completion. Existing normal appeal, HTTP, transaction/locking and source-reader witnesses remain byte-identical and UNRUN. The complete operational continuation for uncertified history remains separately owed.

The maker's TEST-FIRST record matches the final test bytes and declares preparation before implementation. I verified that identity and preserved prefix, but static reading cannot independently reconstruct the edit chronology or substitute for red-then-green execution.

## Subject B: reason for the SAFE source judgment

The old harness's only `import json` occurs inside `probe_0127_governed_handoff`. That local name does not establish a module global for its sibling `probe_0134_native_refusal_priority`. The latter builds a first native-u1 case with a non-None literal and calls `json.dumps` while constructing that case's SQL. It has no local binding, argument or global assignment supplying json. Main calls this probe directly. If execution reaches this point under the ordinary module environment, the missing name is a source-level failure; this review did not execute it to produce a NameError capture.

5584 supplies the missing module binding through the standard library already used in this harness. There is no new external package, model, API or provider route. Whole-file inverse identity is the strong evidence against a disguised weakening: the one import is the entire difference. Every probe, case, expected value, assertion, call, Docker/psql protocol, failure path and final GREEN placement stays byte-identical.

The existing actual 25-case view probe remains the appropriate regression witness. Its source still tests eight native steps, malformed actor/run/step/cause boundaries, legacy/degraded behavior, report presence and card correlation. It still compares actual psql output against the expected row and rolls back each fixture. Nothing here proves model authenticity or the producer's run/event transaction; the probe's own docstring assigns those to the separate producer tests. No target probe was run, and this narrow source judgment is not the missing full P2 composition review.

## Limitations, accounting and next action

No supported new source blocker, authority conflict or requested founder decision arose in this bounded review. The precise old-claim decode concern is resolved at the source boundary, conditionally on the governed schema and actual assembled dependencies; runtime behavior and upgrade qualification remain unestablished. The missing-json scope defect is corrected by an exact additive import, with no claim that the broader harness is green.

Two read attempts used incorrect migration basenames: 0136_queue_receipt_bindings.sql and 0131_staging_kept.sql. Both failed as missing paths, changed nothing, and were corrected through explicit file-name discovery to 0136_queue_receipt_transfer.sql and 0131_a_staged_event_is_kept.sql. Truncated tool displays were reread at the affected spans before using those spans. No failed target execution was concealed because none was attempted.

The holds remain: 5520/5521 reviews were not read, retried or substituted; 5497 native/resource stops and 5214 round 4 NOT_READY remain. No protected/hidden/sealed/founder lane, .env, sheets, DOSSIER/ANSWERS or vault content was accessed. No target source files or prior evidence were edited. The report's source signatures do not authorize adoption, merge, public copying, deployment or real use.

Next action belongs to root: verify this report and its hashes, combine the two separate judgments with the independent ordinary review, preserve the exact reviewed ingredients, and carry the remaining composition, qualification and ceremony obligations explicitly. Full P2 review is still owed independently of B. Do not use this report to mark either unrun witness green.
