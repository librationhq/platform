# Independent card-verifier recovery contracts — frozen preparation

T0/off-cliff, exchange-only. The reviewer authored these eight test methods and no candidate verifier/producer code. Nothing in this packet was executed except static Python AST parsing and SHA-256 inspection. No tests, OpenSSL, keys, imports, database, service or network ran during preparation.

Load the unchanged prior helper as `independent_contract_tests`, then load this file as `card_verifier_contracts`. Call:

```python
card_verifier_contracts.configure(
    verify_export=reviewed_verifier.verify_export,
    openssl_path=exact_reviewed_absolute_openssl_path,
    scratch_root=existing_owned_scratch_directory,
)
```

This is the same keyword-only interface as the prior verifier suite. `configure` verifies the prior helper's exact source hash. Root should load this module's `CardReceiptRecovery` suite alongside, not in place of, the unchanged original 29 verifier tests. The helper is imported as a module; its existing test class is not re-exported or duplicated here.

The eight methods cover both proof formats, stored null/empty/malformed/wrong-authority tokens with good/bad order permutations, all-invalid refusal, validly signed wrong ranges, actual-range replacement, malformed checkpoint structure, growing roots, and unchanged canonical/chain/leaf/head/CA/tenant protections. The missing-token-key/non-object/wrong-type cases require a controlled `format` refusal; a present nullable or empty historical token is an invalid receipt candidate and must not poison a valid replacement.

When separately executed, setup creates two fictional local TSAs using the unchanged helper's bounded OpenSSL calls and caches repeated test digests; class cleanup removes the owned temporary fixture. Root owns the finite process deadline/reaping and preservation of execution results. Tests do not exercise database admissibility, worker discovery, storage atomicity, real provider authority/custody, or production configuration. No pass/fail verdict is claimed before execution.

`PREPARATION.json` binds the exact test and helper. Explicit stop: source frozen; no running work or service created.
