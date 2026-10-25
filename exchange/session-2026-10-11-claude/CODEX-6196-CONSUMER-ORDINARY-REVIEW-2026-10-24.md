# Carried private review 6196

Source: /Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/6196/FINAL.md
Bytes: 8337
SHA256: 59ba624d75f31849cea69e5fe6b8da7f97d6a43ae8481b02254f8d17da402bae
Body below is verbatim, no substitution. Source evidence only.

---

# 6196 — independent ordinary whole-source consumer review

T2 OFF-CLIFF PRIVATE, report-only, independent checker. I did not build6193. **Changes requested in the new control leaf: one P1 and one P2; no supported P0.** Candidate6193 remains unselected, unaccepted and NOT EXECUTION READY. These are static source-derived consequences, not observed test outcomes. All behavior is UNRUN.

## Findings

**6196-F1 / P1 — special observer SQL responses are hidden by broad relation routes.** In `6193/source/qualification/tests/test_prepared_atomic_consumer.py:126–137`, `Borrowed.execute` handles broad `SELECT to_jsonb(x)... FROM spine.` forms before its specific ledger and associated-staging forms. The unchanged actual observer's `_snapshot:105` executes `SELECT to_jsonb(x) FROM spine.schema_migrations x ORDER BY version`. It matches the generic branch129 and indexes `snapshot['rows']['schema_migrations']`; the closed17-relation map has no such key. An otherwise unchanged positive `scenario('nonfinite_clock')` therefore predicts `KeyError('schema_migrations')` during the actual setup observer read, before returned read COMMIT, `_committed`, instance binding or reader/holder assertions. The same fault blocks the nominal preread of all three cases and the holder controls' setup. It blocks the proposed local control qualification, not an already-run gate.

A second concrete consequence of that routing order remains after correcting only the ledger route: the actual expanded-staging SQL at current observer108–111 begins the broad row/xmin prefix126. The control's `staging` mutation at consumer-test398 clears only `store['snapshot']['page_staging']`; the observer instead receives unchanged `rows['event_staging']` and `row_xmins['event_staging']`. Its specific payload route136 is unreachable for that query. The method's preservation assertion sees no change, so the expected `assertRaises`409 fails. Route the exact ledger and associated-staging reads before broad relation reads, preserving their distinct response vectors. A later authorized run can falsify both traces; no target code ran here.

**6196-F2 / P2 — the elapsed-support clock response violates `fetchone`'s row protocol.** Consumer-test282–287 returns an aware datetime directly from `fetchone`, while the actual unchanged observer112 uses `fetchone()[0]`. After F1 is corrected, the isolated late-clock control predicts a `TypeError` at datetime indexing before `_committed/_support`. The expected `WitnessRefused('support elapsed...')` cannot catch that error, so this does not discriminate expired original finite support. Return a one-element tuple containing the aware timestamp and retain the actual observer/support path. This is a separate latent defect, currently preceded by F1.

Exact locations, counterexamples and falsifiable consequences are in `FINDINGS.json`; all19 controls and their actual calls, fictional seams and present reachability limits are in `CONTROL-REACHABILITY.json`. Neither names nor AST counts are passing evidence.

## Implementation source assessment

The two complete6193 candidate leaves were read. Independent bytes/AST comparison against unchanged6080 confirms all34 original test names and order, all other31 complete test-method bytes, every other preexisting method/decorator, `ack:272–275`, seven-table `snapshot:277–290`, ancestry, and existing class-custody registration. Reversing only the four permitted existing method changes and removing exactly the new constructor/helpers/import/constants restores whole-module AST equality. Details are in `STATIC-COMPARISON.json`; ASTs were never compiled or executed.

The historical branch refuses missing/wrong/closed handoffs before unrelated genesis, retains the fixed three-method map and exact five-key per-instance input, and copies historical context/commitments/cutover while borrowing fixed connection references. Actual selected `_cutover`, `prepared_atomic_fields`, `_sources`, `_ordinary`, `_committed` and current `_authority/_observe` remain called. The unmapped `ConfiguredPreparationFixture.setUp` alias uses `getattr` and needs no Atomic constructor attributes; original legacy setup remains after that branch. No new selector/factory/DSN/approving callback or caller-connection repair/close was introduced.

The source checks ordinary and separate observer authority/context/database/backend and bounded idle/autocommit/tuple/UTC/READ COMMITTED settings before and after the fresh actual17-slice read, then again before binding/use. It preserves original pair/xmin/support and parses original at/deadline/expiry through the selected aware-UTC parser. Neutral post-corruption observation does not invoke the pristine `_committed` validator. Original5/6 preserve their deliberate infinity/policy mutations, isfinite results and seven-table assertions, adding exact exception type, chained23514/constraint and clock/companion/neutral-state preservation. The actual admitted product calls SQL ACK enclosure before its Python clock reader; the admitted enclosure119–127 carries the specific reader refusal causes. No actual SQL reachability is established here.

Original30 uses the third pristine seed, actual sticky guard, and one non-daemon guard-started thread; no raw connection factory or executor remains in that method. All five resources are checked before launch and the main thread does not probe worker thereafter. Known holder-body assertion/BaseException paths exit the holder transaction once and require its returned response/idle state before the sole guard finish/join. Uncertain source/holder enter/exit or unresolved reap retains transactions/resources/outcome/case/class/result through existing `_UnknownReap`; it performs no compensating exit, rollback, close or second join. Its blocker, admission0, absent/held/final head, raw55P03/constraint, joined pair/primary/time and unresolved-duty assertions are present. Its sampled DB timestamp is honestly a pre-exit release lower bound. These are source conclusions only; the response models cannot demonstrate native scheduling or actual COMMIT custody.

No additional supported P0/P1 implementation-body defect was established within this commission. That is not acceptance: F1/F2 require source correction, later independent checking and genuinely authorized qualification.

## Verification and stop

Initial exact input check:88/88 admitted names, sizes and SHA256 values matched at **2026-10-24T02:22:21.373835+00:00**. Own BRIEF and ADMITTED-SOURCE hashes match REGISTRATION's pins in `COMMISSION-CHECKS.json`. `INPUT-CHECKS-FINAL.json` repeats the exact88 input checks after report writing; no source change is authorized or made. `READ-COVERAGE.md` distinguishes whole candidate review, dependency ranges and identity-only admission coverage. Exact assembled imports/transitive bodies and native availability remain unproved; no reference was treated as a transitive read grant.

Original clock is unchanged: registered **02:21:35.427240UTC**, mandatory stop **02:56:35.427240UTC**, hard stop **03:01:35.427240UTC**, all on2026-10-24. `COMPLETION.json` records actual completion against those original deadlines. `INDEX.json` is the recursive own6196 census, including its own size and deliberately no self hash.

G01–G09 remain OPEN UNRUN, including authenticated historical whole-byte/context/commitment custody, cross-COMMIT exclusion, old-process end/distinct current source stage, actual roles/ACL/RLS/catalog/trigger/install/import identities, uncertain native responses and whole-phase deadlines. Other31 current factories, whole journey/import closure, all18 journeys and G07 current-issued writer controls remain separate. Atomic34/historical25/journeys18 floors are unchanged;24 observed historical methods reduces none. No source/runtime/installation/qualification authority follows.

**EXPLICIT STOP.** No next firing armed. Runtime STOPPED; Node FAILED/SPENT; JavaScript HELD_UNATTEMPTED; all behavior UNRUN; whole goal ACTIVE UNFINISHED. Only own6196 review outputs were written. No target import/eval/compile/discovery/test, SQL parser, DB/native/process/network/provider/session helper, children/fallback, source/canon/history/permission/attempt edit, other-current-review consultation or protected/env/secret/vault/memory read occurred.
