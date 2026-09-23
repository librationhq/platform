# Qualification candidate run01 — independent outcome audit

The saved run passes its bounded fourteen-method candidate-representation contract. No material discrepancy was found between the approved preparation, enabled instrument and actual records. This is an outcome audit, not signature verification, model-quality acceptance or permission to use a candidate as current authority.

Reviewer: Codex subagent `runtime_preflight_review`. I authored the preceding candidate source review, but authored neither the candidate module, tests, launcher nor execution. I inspected saved evidence and rehashed exact inputs using isolated stdlib-only static reads; I did not rerun tests, import targets or perform external actions. Scope is T0, off-cliff, exchange-only reporting.

## Exact evidence

| Artifact | SHA-256 |
| --- | --- |
| `run-enabled.py` | `973dc579eec7f6db26cbe4998f53f67b70b5abb339e485ea6e271e501dd59fc3` |
| `SELECTION-enabled.json` | `58f747def3a9bffea643137879c06f369fa243d5d239570712d28240df4d3337` |
| `run01/parent-results.json` | `f6fd21f316372d0a62161f9fe4dd2cee83c0314063f36b2611ba356703752397` |
| `run01/child-results.json` | `e0351fd2f61d948d86382f08c987bb8c67e4321fe1e9329db6737cb0c3c976c0` |
| `run01/tests.txt` | `f1b4dedc79bfb1a7bc3437e683309ffdf08b91d445a50b7b92a9656f8a66932d` |
| `qualification_candidates.py` (packet root) | `a47c9b7230453ae4d38adff4f6633870c761e068170057e3a5cf782d9ee39430` |
| `test_qualification_candidates.py` (packet root) | `f7886c3259f9ea6ad734fb15ec8ad4f130dcd61d15e340fdc252ade8ba210a6a` |

Both stdout and stderr are empty, with SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`. All four output lengths and hashes agree with the parent record.

## Enabled selection and actual result

The entire launcher delta from reviewed `run.py` (`6843ee06…`) is the selection filename. All function/class ASTs are identical. The selection changes only the enabling flag, exact source/instrument review references, enabled launcher path/length/hash and cleared prerequisites. Bound reviews are source `d77b56d5…` and instrument `e608a021…`; their full hashes and bytes matched the actual files. No test, subject, runtime or inventory change was smuggled into enabling.

All fourteen recorded test identities exactly match the enabled selection, sorted preparation inventory and fourteen methods parsed from the frozen test source. The complete transcript reports fourteen `ok` results in 0.010 seconds. Child accounting confirms fourteen entered methods, success, zero failures, errors, skips, expected failures or unexpected successes. This includes canonical/duplicate-field and finite-value refusal, strict types and resource bounds, both adapter-setting shapes, independent unknown identity fields, complete commitment binding, immutable values, signature-envelope structure, and the explicit test that well-formed tampering remains unverified. Representative regression coverage is not exhaustive proof over all inputs.

The parent records child exit 0, spawned/reaped true, no timeout and no handled interruption; elapsed time is 0.862441125 seconds. Child elapsed time is 0.491728208 seconds. The reused parent/helper source spans match their pins. The parent retains its 30-second child timeout and finalization signal cutoff after child reaping and evidence inspection. This successful run did not exercise timeout or interruption handling.

## Origin, runtime and cleanup evidence

I rehashed all 34 preparation/selection reference occurrences (32 distinct files), all 99 observed runtime files and every file-backed module origin: no mismatch. The 129 recorded module origins contain exactly the two selected whole application/test modules outside the selected Python standard library. Their source paths and hashes match the frozen subjects; there are no site-package module origins. The recorded 102 file-backed origins include aliases/frozen-module backing files and are not 102 distinct runtime files.

The selected interpreter is bound by `30b2a6bf…`, helper by `82a8d306…`, and runtime manifest by `9b9aca92…`. Startup origin drift, observed runtime drift, input drift and audit-refusal lists are empty. Host identity is revalidated and matches the bound macOS 26.6.2 / build 25G83 / Darwin 25.6.0 / arm64 record. Before/after native observations match: one file-hashed Homebrew OpenSSL 3.6.3 `libcrypto.3.dylib` (`43d6912451594740da0af43cdb054d5f3ef69b65c235d6b8006bb4ddcc3e33e5`), independently rehashed here, plus the two explicitly admitted macOS shared-cache paths `/usr/lib/libcrypto.46.dylib` and `/usr/lib/libssl.48.dylib`. The latter use bound host/path trust, not invented standalone file hashes or a complete OS-image attestation.

The source-installed Python audit boundary continues to deny external actions and socket creation; there are no recorded refused attempts. Final thread enumeration reports no additional live threads. This establishes the observed run boundary, not that no transient thread ever existed or a general hostile-code sandbox. Parent and child cache paths remain absent. No DB, listener, provider or target subprocess is part of this suite; the instrument's one bounded Python child is explicitly accounted for and reaped.

## Disposition and limits

Accept this saved run as a passing regression for the exact candidate codecs, structural validation and commitments. It establishes no cryptographic signer verification, trusted issuer/key policy, stage quality, served-model attestation, withdrawal/currentness decision, attempt snapshot, authorization, provider call or platform qualification. No candidate gains authority by parsing successfully or by carrying unverified signature bytes. Those deliberately absent mechanisms remain separate implementation and verification work.
