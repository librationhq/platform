# Carried private review 6197

Source: /Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/6197/FINAL.md
Bytes: 5299
SHA256: 2407cd2c1631f02c021687fce151f125020617197b85bcdc46910c786879618e
Body below is verbatim, no substitution. Source evidence only.

---

# 6197 — independent prepared-consumer bypass review

T2 OFF-CLIFF PRIVATE, report-only. Independent of6193 maker; neither source leaf was edited or executed. The complete two-leaf candidate was reviewed against the selected corrected6192 contract/test plan and actual admitted interfaces. **Repair is required before source acceptance consideration.** Candidate remains unselected, unaccepted and NOT EXECUTION READY; all behavior UNRUN.

Three supported findings (source-derived predictions, not executed failures):

- **C6197-01 / P1 — valid setup cannot finish its actual neutral observer read.** `6193/source/qualification/tests/test_prepared_atomic_consumer.py:129–134` routes `SELECT to_jsonb(x) FROM spine.schema_migrations x ORDER BY version` through the generic JSON branch before the ledger branch. The model's closed17 `snapshot['rows']` excludes schema_migrations, which lives separately in `ledger`. Actual current fixture105 therefore leads to `KeyError('schema_migrations')` before observer COMMIT, fresh `_committed` validation or instance binding. The setup/reader/holder positives cannot reach the mechanisms claimed. Route the exact ledger response before the broad JSON family and recheck affected controls.
- **C6197-02 / P2 — expanded-staging mutant is hidden by response routing.** Controls126–137 also put the broad two-column JSON branch before the `payload->>'page_id'` branch. Actual fixture108–111's expanded event-staging query matches the broad branch. After repairing the preceding ledger defect only, clearing `snapshot['page_staging']` in mutant398 still returns unchanged `rows['event_staging']`/xmins, so the actual comparison never sees the named mutation. Give the expanded query its separate response before the broad family.
- **C6197-03 / P2 — expired-support control violates the row protocol.** Controls282–287's late-clock seam returns a datetime scalar from `fetchone`; actual fixture112 indexes `fetchone()[0]`. After repairing ledger routing, this predicts TypeError rather than the expected `WitnessRefused` containing `support elapsed`. Return the one-column row and retain the real observer/support validator.

`FINDINGS.json` supplies exact paths, counterexamples and falsifiable consequences. These are defects in authored local controls, not claims that the production observer or support validator is defective. No passing controls are claimed; all19 complete control bodies were examined in `CONTROL-REVIEW.json`.

The source boundary is preserved: all34 original names/order, all other31 complete bodies, original ACK, seven-table snapshot, class ancestry and every other existing method/decorator are exact. Independent nonexecuting normalization restores the whole original AST after removing only the new constructor/helpers/import/constants and restoring setUp/5/6/30; see `STATIC-COMPARISON.json`, `WHOLE-SOURCE-BOUNDARY.json` and `REVIEWED-CANDIDATE.diff`.

The consumer trace uses the fixed explicit five-key handoff before genesis, alias-safe unmapped configured setup, actual selected three-case validators, frozen adapter/profile checks, aware original times and actual bound ordinary/separate observer identities. Actual neutral preread/settings/authority/source checks repeat before binding/mutation/launch. Corrupted data is observed neutrally; methods5/6 retain exact cause/isfinite/seven-table assertions and add companion/neutral17 preservation. Method30 uses the third pristine seed and actual admitted sticky guard, one registered non-daemon thread and no main-thread worker-connection probes while live. Normal source rollback and returned holder exit precede sole guard join; uncertain local enter/exit/nonidle responses take existing `_UnknownReap`, retaining case/class/result/resources/scopes and skipping normal finish. Final blocker/admission/head/raw55P03/pair/time/duty assertions and honest pre-exit lower bound remain. These are static source traces; no extra consumer-body P0/P1 was established, and no runtime behavior is established.

`READ-COVERAGE.json` states whole, focused, AST/byte comparison and identity-only coverage. Initial and final checks verify exactly88 admitted bodies plus the registered brief/admission pins, with zero mismatches. No transitive or protected read, target execution, child, fallback or consultation with the other current reviewer occurred. Writes are confined to own6197 reports.

G01–G09 remain OPEN UNRUN. Authenticated historical whole-byte/context/commitment custody, cross-COMMIT exclusion, old termination/distinct current native identity, actual role/resource/ACL/RLS/trigger/catalog/install/import closure, deferred/uncertain response and worker/fault custody, and connection/observer/whole-phase bounds remain separate. Atomic34/historical25/journeys18 floors remain;24 observed historical methods reduces none. Other31 factories and all journeys remain separate. Node FAILED/SPENT; JavaScript HELD_UNATTEMPTED; whole goal ACTIVE UNFINISHED.

**EXPLICIT STOP.** Review closed before the unchanged original6197 mandatory stop; `COMPLETION.json` records the original registration/mandatory/hard clock and actual completion. `INDEX.json` gives the exact recursive own-directory census, including self size without self hash. No further firing is armed.
