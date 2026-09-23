# Independent successor recheck — iteration 06

**APPROVED for the bounded first-unit source recheck and closure of the original F1/F2 findings.** The frozen iteration-03 refusal remains valid for its original bytes and is preserved. No later source, production enactment or full R3 qualification is approved here.

Subject: `exchange/r3-intake-engagement-2026-09-15/iterations/iteration-06/source-manifest.json`, SHA-256 `f0ea3464fa33b7935ab899a033a393de94ecb9de34f4d1e2931f05da493b3eec`. All 80 selected hashes were verified. The full runtime delta from iteration 03 comprises damper, API, release and prospective SQL; the maker test target also changed. The four runtime diffs were independently read in full. `own-source-bindings.json` binds all 11 own targets. I authored none of those targets. The 69 inherited selections and earlier component reviews remain inherited basis, not a new blanket approval.

## Findings closed by the unchanged probes

**F1 — transfer-time raw destruction:** the prospective SQL now binds an actual top-level `xid8` at destination insertion. It refuses changes to that marker and immediately rejects raw destination changes while the original transfer transaction is active. This addresses the gap left by deferrable checks: forcing those checks to run early no longer releases raw-field preservation.

The original report and quarantine post-flush UPDATE probes now both reject with SQLSTATE 23514 from `keep_intake_source`, and the original overflow source survives rollback with `comparison_available=true`. The default-deferred and immediate-before-destination controls still refuse. Destination DELETE remains blocked by missing DELETE privilege (42501); no claim is made that those controls exercised the new immediate DELETE branch. The valid transfer still commits, removes its source, recovers the same receipt and retains the original engagement clock.

**F2 — extra affirmative burst exemption:** the damper now skips burst accounting only for a retained lexical hit. With actual unchanged settings of two identical submissions per 60 seconds and cap 20 per 60 seconds, both ordinary and affirmative-only controls produce admitted/admitted/overflowed; the lexical control produces admitted/admitted/admitted. This closes the recorded ENTRY clause 6 deviation without deciding a new policy or changing either numeric setting.

The retry controls also still recover the original observation when server enrichment changes, reject changed external contact under the same key, and preserve separate receipt identity for a separate intent.

## Exact execution

`run-01/results.json` records **9 independently authored methods passed; 0 failures, 0 errors, 0 skips**. These are exactly the original nine methods, still SHA-256 `224026c5ea410ba9bafcdda9c90e49d4c47e8ff2810bfce981bda27fd30a3c9e`. This result is separate from the maker's 23-method claim and from the original 6-pass/3-fail execution. No maker test method was imported or run.

The authorized command was `/private/tmp/libration-r6-py312-olh27u7l/bin/python -B exchange/r3-intake-engagement-review-one-2026-09-15/successor-06/run.py`. Runner SHA `b4692b93e6d02b874c634c95a3bb1ebf10817fd3f605f121227cc68add22b065` differs from the original only in selected manifest/hash, output path and directory depth. The helper remains SHA `25158c54d09a4e9b32764a99818f22b942b73f3cb39208209bf7f096e10428d7`. Hashes were sent before execution under the root's explicit same-scope rerun authorization.

The actual run verified **311 unchanged bound inputs**, zero unbound repository Python imports and label-checked removal with volumes of worker 4318. The owned container was absent afterward. It used loopback port 9819, the exact cached PostgreSQL image, no-pull, 1 GiB / 2 CPU / 256 PID bounds and the same exclusive label as the original run. There is no active runtime handle.

## Cumulative review and limits

The additional API delta uses the retained acceptance response for the SMS redirect instead of freshly recomputing lexical truth on a retry. Source inspection supports that consistency repair; this nine-method suite does not independently execute the SMS endpoint. The release exception now truthfully describes refusal of the legacy confirmation path without implying that a replacement manual workflow already exists. This is a factual source observation, not enactment of reserved member guidance or safeguard text.

No additional blocking defect was identified in these exact runtime changes. The transaction marker stores no narrative and does not grant a new reader. Source inspection shows a separate later-transaction cleanup branch that marks comparison unavailable. The original nine methods do **not** execute that later-cleanup branch, marker tampering or destination birth in a released savepoint. One separate independent method with report/quarantine subcases was prepared in `test_transaction_identity.py`; its exact plan and runner were sent for root review and **were not executed**. It contributes zero passes and no runtime evidence to this approval. No maker savepoint/cleanup claim substitutes for that missing independent execution.

All original report limits continue: T0/off-cliff, fictional disposable PostgreSQL only; historical 127 plus selected fold 128, origin 131 and unnumbered prospective SQL total 130 explicit fixture inputs; no current gapless/P0/privilege-enactment claim. No external service, provider, actual SMS carrier, browser, native/AT or real-data journey was exercised. API/client composition, legacy Quarantine HTTP owner/RLS qualification, full protected readers, terminal/merge concurrency, late-model consumers, contextual support, dispatch, manual confirmation, staffing and escalation remain outside this recheck. Those unfinished full consumers are not counted as first-unit defects. No new founder policy decision is inferred.

**Recorded stop:** the authorized nine-method successor recheck is complete. Preserve the original refusal and this append-only closure. Additional prepared runtime awaits its separate required root review; do not infer execution or permission from this report.
