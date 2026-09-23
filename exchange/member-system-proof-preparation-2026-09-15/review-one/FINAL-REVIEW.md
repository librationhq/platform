# Independent verifier source, instrument and evidence review

T0/off-cliff, exchange-only. **The prospective standalone verifier satisfies this bounded contract suite; no actionable finding remains in the reviewed source/instrument scope.** I authored the independent tests, not the candidate verifier or root runner. Root reviewed and executed the tests; I read their complete evidence without repeating execution.

Exact subjects: verifier `71e965fc211e5d5f9ccaa5ad5275a73518681bcb51797a1def9a56851c0e01f7`, runner `63f1382794dbae3645e443ecb8fdd4d7923945e9dbe4e2dbee991cff4e54e8f9`, manifest `8fe0cfd5a836af67968105a3ad4335571d7ca4ff35bba7ed5ffc3164bcd42a84`, independent tests `2403f0f10b225c6f1edbf04d6b7d2cb39f52362aa88cb2b957e47bea6acf530b`. Exact run-artifact bindings are in `FINAL-BINDINGS.json`.

I read the full finite runner and manifest. The runner loads the exact standalone verifier and independent suite directly, clears its environment, fixes OpenSSL lookup/configuration, uses a new packet-owned output directory and temporary scratch, and preserves test/result output. Final input hashing is guarded separately from scratch cleanup. Source review establishes no database, exporter, producer, SQL, service or network execution path in this instrument. Its 18 bindings are a finite selection, not a complete transitive dependency lock.

The root-produced records and complete logs agree:

- `baseline01`: 29 methods; 6 failures, 0 errors, 0 skips; unsuccessful as expected.
- `candidate01-run`: 29 methods; 0 failures, 0 errors, 0 skips; successful.

The six baseline failures represent unsupported new-contract expectations, not six established production bugs: five require new system-event/head behavior; one expects refusal when a card-only bundle declares the new format without its mandatory tenant checkpoint, which the predecessor ignores. Baseline negative-case passes do not individually prove its ability to distinguish malformed new-format cases.

Candidate evidence covers genuine local RFC 3161 tokens, independent digest construction, external CA/head trust, strict new-format shape, same-tenant contiguous sequence, exact final-head coverage, domain binding, preservation of every card-proof layer, legacy compatibility and the unpinned-head warning. Both records contain the exact 18-entry preflight map, complete final hashing, no drift and scratch removal. I independently rehashed all 18 current bindings plus runner/manifest; all match.

This approves the bounded prospective verifier behavior and reviewed no-service instrument. It does not qualify exporter serialization, database snapshots, migrations, immutable SQL enforcement, producer transactions, real external TSA custody, member authorization, platform completion or landing. Ordinary successful cleanup was observed; arbitrary interruption and unavailable storage were not tested. Earlier preparation artifacts remain preserved.

Stop recorded: review complete; root owns the next separately bounded preparation.
