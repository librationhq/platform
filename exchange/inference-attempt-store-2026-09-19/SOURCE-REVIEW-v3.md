# Independent successor source review — attempt store v3

19 September 2026. T0, off-cliff static review of a prospective T2 fictional mechanism. **No material source defect established in this successor; ready for the separate test and instrument reviews leading to a bounded fictional rehearsal.** This is not a SQL/test pass, landing approval, production authorization or completion of Q5.

The preserved `SOURCE-REVIEW.md` (`33f2b6127fb4b6a92ffa857cfb5010b8868de8f0981cf6cd14686f3c6390c2d7`) refuses v2 and is unchanged. I made none of these successor implementation bytes. My earlier authorship of unchanged pass/source helpers remains disclosed there; this review does not independently re-approve those subjects. No target was imported or executed and no SQL, network, provider, Docker or Git operation was performed.

| Selected file | SHA-256 |
| --- | --- |
| `schema-v3.sql` | `234698d9d0f25a33a5296d10198d1c84c02c68017b08d7aea17d768a5a8d5315` |
| `helper-v2.py` | `d15602b3d3c18e2777549055fd9451858db8598d051ef0df3a87d1eceead07c3` |
| `README-v3.md` | `6eabaf60de713872fad62fc0c9e433130d4ed61fef8f44a92ae43f72a2f8ba3e` |
| Unchanged `INTERFACE.md` | `bb125f314c0bfb725eef3c97eb925c0c1494918fdaba21e59d87fef74aa21723` |
| Unchanged `README.md` | `4cb580f9b0ce1a042f334d8a9a17c1dbb67c3495e1581b6e06d2b1437a2a4efb` |
| Unchanged `README-v2.md` | `1290c442ab36bf7e7063c1dc9eeccab80cd737c00c5a13d7843fe413bd8990da` |

I read the complete successor deltas and new rationale against the already fully read v2 implementation, rehashed all selected files, and parsed/compared the helper AST without importing it. Only `SettlementFacts` changes among the helper's top-level definitions. SQL changes only the closed-facts consistency guard and health-sample predicate; the v2 live-probe-first correction and all ownership, currentness, immutable reconciliation, privilege and locking logic remain intact.

The refused case is corrected in source. `call_started=True`, `transport_started=False` and either deadline cause still yields a valid, immutable terminal observation, but `sample` remains NULL. With no probe, there is no global health write. With a probe, settlement still locks actual health and clears only its matching tenant/attempt/nonce; a replacement owner survives. Retrying the exact terminal identity/facts returns the old receipt before any new sample or probe mutation. No expiry is renamed as success, dropped from history, or given a renewed budget.

The separate Python/SQL guard consistently rejects refusal markers or remote-result outcome claims without transport entry. Genuine connection failure remains representable with transport started and request writing false. The existing false sample for a post-entry deadline or genuine transport/output/refusal failure remains, as does a validated answer/decline's success sample. These changes neither alter the six BREAKER parameters nor treat request-write completion or remote execution as established by a connection attempt.

The full v2 review's other finite conclusions and limits remain applicable. In particular, actual parser/recorder provenance, post-connect local-wait attribution, before-wire source/qualification authority, accepted attempt/run association, subsequent qualified reuse and late safety consumers are still owed. Closed facts constrain representation; they do not prove that a trusted recorder told the truth. No new transport capability follows from this store.

Before behavioral acceptance, the independent regression selection must exercise both pre-transport deadline causes with no sample, post-entry deadline and connection failure with their genuine sample, remote-fact contradictions in Python and direct SQL, immutable terminal retry, and owned-probe cleanup including a successor holder. It must also retain the prior ordinary-role, rollback, expiry, real lock-order and favorable-delayed-sample probe obligations. Runtime results must bind this schema and helper, not the refused predecessors. This source disposition alone does not authorize execution.
