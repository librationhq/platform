# Independent opening-target source review

Disposition: **bounded source approval** of candidate01. No concrete correctness defect found within the declared admission-only scope. T0/off-cliff, prospective exchange preparation; this is neither runtime qualification nor landing approval. Reviewer built none of this candidate.

Exact SHA-256 bindings:

| Input | SHA-256 |
| --- | --- |
| `candidate01/member_target.py` | `9a1128295874cd98a76499ba3d75849b349d5cb32bfc08062fa4241417010070` |
| `README.md` | `d1920b170549ef2cf30c6dc0f129e95daa32bbfc4e2017dca3d14ce4a08a39a6` |
| `SOURCE-BINDINGS.json` | `bdc4a7b833ca30ee523fe73879ab4f043529ba2a976abbefd53c854ca2edc9d6` |
| `ARCHITECTURE.md` (§5.9 appeal passage, lines 1028–1085 read) | `8131b94d38f838b19c30531cc3f1caf72107cad33f5b13b4201af6c97984215f` |

All 17 subject/documentation/dependency entries in the manifest independently match their recorded hashes. Complete candidate, README, manifest and assessment read; the selected public identity, ownership, receipt, origin, event, notice and delivery mechanisms were checked against the named dependencies. AST parsing confirms only the existing member-session and tenancy package dependencies, alongside standard-library imports; nothing was imported or executed.

The caller must own the registered same-tenant transaction. The bearer supplies the member identity; target constructors contain object references, never an appellant/actor field. The current member and credential session are SHARE-fenced before target work and reauthenticated after all successful target waits. Expiry is admission-time evidence, not a commit-time guarantee. Containing-savepoint rollback invalidates the result, as documented; the returned dataclass is not a durable permission capability.

Report ownership requires the retained member-web/direct provenance, authenticated tier, reporter identity, exact receipt/report/origin agreement, comparison availability and the actual submitting-session relationship. The selected `keep_intake_source` ALWAYS trigger locks that receipt FOR UPDATE for report UPDATE/DELETE. Receipt SHARE plus a fresh predicate read therefore fences relevant mutations without acquiring the report row after its receipt. Old submitting-session logout/expiry does not erase ownership; its ordinary-role identity/delete guards and the transaction's table lock support the documented historical relationship. This does not promise privileged trigger-bypass resistance.

Original-card admission accepts only the report's immutable origin and separately locks its existing card; a moved/current/merged card is not substituted. Report admission survives a missing original card and makes no writable-FK claim. Disposition admission selects the exact requested immutable human `not_campus` event on that origin; the actual producer is card-scoped. Its sequence/hash/time are stored evidence, not recomputed or timestamp-qualified proof. No reason, actor reference or raw event payload is returned.

Notice admission locks synthetic qualification, the notice and one exact own delivery, then rechecks that same association. Current member admission fences the namespace. Guidance/artifact validity is deliberately independent: unavailable text does not remove standing on a visible own notice. The result makes no delivery/contact claim and remains restricted to the synthetic-local mapping.

These choices implement a bounded part of the architectural standing right; unanchored admission requires no object. They do not establish other verdict families, arbitrary card visibility, real-campus mapping, departed-member proofing, protected-reference validation, appeal writes/routing/throttling, read-audit integration or a complete appeal surface. Missing/foreign/unowned targets share one refusal; authentication, transaction ownership and database failures are not swallowed into that refusal.

Next evidence must establish actual ordinary-role row-lock privileges, receipt/source and notice/delivery writer schedules, expiry after target waits, historical-session durability and missing-origin behavior. No global writer deadlock-freedom claim is made. No candidate tests, services, database, browser, Git or network actions were run in this review.
