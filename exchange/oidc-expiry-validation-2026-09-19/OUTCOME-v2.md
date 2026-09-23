# Paired OIDC expiry outcome audit

2026-09-19, T0 off-cliff saved-evidence review. I authored neither the OIDC source change, its eleven tests, nor these paired launchers. I independently reviewed execution readiness in `baseline-rehearsal-v2/READINESS.md` (`79ac6aa1127d9a9d94a1bdcd131b76812c6f61779bcf29d605ef39fe5fa4e2b8`). This audit reads and hashes the completed artifacts; it performs no target import or rerun.

**The baseline reproduces the defect; the candidate passes the same eleven methods.** Both runs completed the exact ordered inventory. Baseline `run01` remains RED: four failing subcases across two methods, with genuinely signed expiry literals `1e309`, `1e10000`, `NaN` and `Infinity` returning the fictional subject instead of refusal. It has zero test errors, skips, expected failures or unexpected successes. Candidate `run01` has zero failures, errors, skips, expected failures or unexpected successes. Both transcripts report eleven methods in 1.098 seconds. Baseline parent/child record `passed: false`, exit 1; candidate parent/child record `passed: true`, exit 0. A completed baseline is not relabeled a pass.

| Saved artifact | SHA-256 |
| --- | --- |
| baseline-rehearsal-v2/run01/parent-results.json | `60e51a48b0455b252ad9b7826b1033b6907095a80eb96460f5359f722ba30271` |
| baseline-rehearsal-v2/run01/child-results.json | `301119b5f799015c245a8f19e0588bd65e5905aa71e16350c7d8c2b4ccd101d2` |
| baseline-rehearsal-v2/run01/tests.txt | `020d916c2b3ee0f699dd8f3c0814400cdff3b1da12d7a8237151d57e785d604d` |
| cure-rehearsal-v2/run01/parent-results.json | `11106c767a78d36bb04bf697840392e4c58e00075e3e923d78a61a010e5d6386` |
| cure-rehearsal-v2/run01/child-results.json | `a505d406bbab77a397a50029af006b8cdfcb6b1419f9a7eb3a640fae6421e116` |
| cure-rehearsal-v2/run01/tests.txt | `22c8f23ea93319fc3b89cc7942ae8d85377fab68d264a343f02176ad418aea01` |

I read both complete transcripts and parent records, checked the child result fields, ordered method inventory, failures, native observations and module origins. All four child-output sizes/digests agree with their parent records. Each directory contains exactly its five output files; stdout and stderr are empty. The readiness hash and nineteen direct execution/prerequisite/public-CA reference occurrences still match.

Each child records 180 module origins and 148 observed files. I independently rehashed all 148 files in each record without drift. All seven selected repository/test module origins match their expected paths and hashes. Baseline loads canonical `packages/spine/api/oidc.py` at `2f404deacd34e3d141babb48606fe882d1b426396bbff22bcd0216de6dcc30de`; the candidate loads `candidate01/oidc.py` at `2da5c13290a320587d0cc5972a6666d954282942981fe8334b8b22896c7e8134`. The other six selected modules remain identical. No site-package module entered either record. The source review's actual RSA signing/verification and full-validator assertions remain the basis for these results; no replacement signature implementation is inferred from a test count.

Both runs record the same two hash-qualified Homebrew OpenSSL images before subject import, after import and after tests; I rehashed those images. Both exact macOS system image names are also present throughout, separately recorded with no standalone SHA-256. They were already loaded before subject import, so this audit does not attribute their initial loading to OIDC. The recorded macOS build/kernel matches the qualified selection. Public CA file hash and directory identity are unchanged across actual opener construction, with no CA-file drift.

The parents report child spawning and reaping, no timeout or handled interruption, and the explicit finalization cutoff. Parent elapsed times are 2.089 and 2.031 seconds; child elapsed times are 1.690 and 1.697 seconds. Input, observed-runtime, startup-module and public-CA drift lists are empty. Both children record no new live threads. Both cache flags are false, and the parent/child cache paths remain absent. These are consistent saved lifecycle observations under the reviewed 30-second instrument, not a new live process inspection or a timeout-injection test.

**No material outcome inconsistency found.** The evidence supports this finite-expiry correction and its existing skew, finite/integer, signature and selected claim-validation regressions. It does not qualify a full SSO/callback/session flow, a real IdP, provider interoperability, TLS verification, CA-directory contents, system proxy configuration, shared-cache authenticity, a hermetic host, or the complete platform. The optional trusted clock seam and broader token policies retain the source review's limits. No DB, network/provider operation, product edit, landing or activation was performed by this audit.
