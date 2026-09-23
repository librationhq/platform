# Independent SQL evidence audit

T0/off-cliff, finite read-only audit. **Accept the eight-group SQL-only result within its declared scope.** No rerun or service inspection by this reviewer.

Read sqltest02 parent fields and complete stdout/stderr; independently compared every applied SQL path with the frozen manifest, the observed markers with the exact ordered eight-marker list, and the runner/manifest digests. All 133 SQL inputs were applied in the declared order. PostgreSQL contracts exited 0; all eight complete groups emitted their required marker; stderr is empty. All 147 named input digests still match. Parent elapsed time is 15.869682000018656 seconds, with complete empty drift, no recorded interruption and the owned worker absent.

Cleanup is the reviewed instrument's labelled-disposal/absence record, not a separate Docker inspection by this reviewer. The parent's externally reported terminal exit/consumption likewise is not an independent terminal observation here. No contradictory outcome found.

The first failed run remains byte-identical: psql exit 3, zero completed groups, exact permission-message assertion mismatch as recorded in SQL-V2-READINESS. Its output was not replaced by the successful successor.

| Evidence | SHA-256 |
|---|---|
| sqltest02/results.json | `22e2f6b09815bb7ad32d47d0a6e05b831f03f58ec1794236351a83103c8f72b9` |
| sqltest02/tests.stdout.txt | `b6005589c4558b466a800cac930b91fd953dc3e3b651fbd755a033a7e1b91152` |
| sqltest02/tests.stderr.txt | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| SQL-BOUND-FILES-v2.json | `5c8d53f0d30a1fb187f1a764a0ba583a3dcbea0a3a834e401ee727944f21111a` |
| run_sql02.py | `46969ee66f5312bc9d29564ad09117b023f3468bf5814ff98e93781d1eac38dd` |
| sqltest01/results.json | `8430a5f9f78b53c1abfe9454f96b9d9e8fc96b1a29cff5089c0fe7b478c8ca09` |
| sqltest01/tests.stdout.txt | `79488488398f5f5aed236dd6e9f914599370d04dfe70fda61b8c83bf739b1088` |
| sqltest01/tests.stderr.txt | `d004cdcf67ae91f405abfa073dd7f18fb7276291a9984122c87f27e7fa367227` |

This supports the actual SQL assertions: selected trigger/privilege/RLS/publication restrictions, nested receipt witness transitions, tombstone/ABA retention and transactional source/witness rollback on fictional fixtures. The synthetic-flag insertion test is not an API admission test; the structural assessment fixture is not a qualified real producer. No Python candidate was executed. The original 18 source-fence methods, owner-registry behavior, concurrency/fairness, integrated case metadata/routing, protected-reference validation, production authorization, proof, full oracle and landing remain outside this evidence. The newly identified responsibility metadata-role privilege gap also remains a separate integration obligation; this SQL success does not resolve it.
