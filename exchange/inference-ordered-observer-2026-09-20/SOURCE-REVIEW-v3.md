# Independent ordered-observation SQL successor review

2026-09-23. Reviewer `/root/ordered_observer_review`, independent of this correction's author. T0/off-cliff report-only source review of prospective T2 fictional qualification. No target import, SQL/test execution, Docker operation, Git/canon change or parked-package action.

**Approved as the exact source preparation for the one-line SQL correction below; runtime qualification remains outstanding.** The failed predecessor run and its independently audited RED result remain preserved. This verdict does not turn that failed run into a pass or approve an unreviewed test/launcher successor.

| Artifact | SHA-256 |
| --- | --- |
| `BINDINGS-v3.json` | `e243d22aca14ae66f562b95f79fc3620b1333616e1946a795b5fe3f62cb8a05d` |
| `candidate03/schema.sql` | `b9852faf293cf4b4c0969ad2b996baca5709f3d7bbcd1865274150ff524cf57a` |
| `schema-v3.patch` | `e7bad2e350f119b7123ec60d266166d925c0e9ddea15363547fdac995bc68ec4` |
| `ORDERED-SQL-CORRECTION.md` | `83f086bc4e4d41980f62c5d53e446f4c9bdca55854439999645d2665c7caf023` |

The actual predecessor valid ordered append failed with `operator does not exist: boolean -> text`, with the failing query and PL/pgSQL context in preserved `rehearsal-v2/run01/tests.txt`. Its expression combined JSON extraction with containment without isolating the JSON operands. The successor evaluates both JSON extractions explicitly before containment: `NOT ((f->k) @> (previous_facts->k))`. This addresses the observed type/operator grouping failure while retaining the intended requirement that later refusal, identity-conflict and usage-error arrays contain their prior entries.

I read the corrected function and surrounding callers/validators, the correction note, patch and binding. Independent byte comparison establishes exactly one replacement of that expression; all other SQL bytes are unchanged. The patch exactly reconstructs the declared predecessor-to-successor difference. Independent structured-reference checking verified 68 paths with matching byte counts and hashes. Every selected Python source, unchanged product dependency and empty initializer is identical to `BINDINGS-v2.json`; the earlier Python source review and runtime observations are therefore not displaced by this SQL-only change. No new import closure or runtime dependency is introduced.

The change retains strict v2 facts/cursor validation, same request binding, whole-prefix advancement for changed/new fields, permitted later cumulative decreases, all array-preservation checks, retained locks, versioned v1 history/retry, one terminal settlement/health owner, at most one ordered final observation, existing function grants and exact-ID retry behavior. It does not catch/ignore the failure, remove a guard, fabricate an observation or alter provider-health policy.

The earlier failed run did not establish successful ordered final append, discriminating ordered cursor negatives, the periodic-progress thirty-second race, added-refusal retention or actual ordered COMMIT-acknowledgment-loss recovery. Those obligations must execute successfully in the complete retained suite under an independently reviewed successor instrument. The separately diagnosed relay and local-failure health-expectation test defects are not cured by this SQL change and still require their own reviewed test successor. The distinct acceptance-helper decimal usable-result-history defect remains outside this correction's scope.

No production qualification, whole-worker or Q5 safety/shared-queue delivery, real-person activation, platform completion or landing is established. The new source is suitable for bounded qualification preparation; actual verification must decide its outcome.
