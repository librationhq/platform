# Independent artifact rehearsal outcome audit

T0/off-cliff, read-only outcome review. **Accept the recorded bounded result: seven methods passed, zero failures/errors/skips; no discrepancy found.** I authored neither the tests nor runner and performed no rerun, target import, service operation or environment repair. My earlier compose source review is separate from this measured result.

Read the complete runner, readiness record, bound manifest, test source, both result records and streams. Independently matched all eleven input hashes and nine AST extraction digests across four source files. Child and stderr method identities exactly match the seven frozen IDs; stdout is empty and stderr contains seven `ok` lines and `OK`. Both stream digests match the parent record.

| Evidence | SHA-256 |
|---|---|
| `run_tests.py` | `c49041652178003245be2b39dca167ec8a9280438408358ed024f2928ffc50b0` |
| `BOUND.json` | `31fda38fd5aa44195c3180cb9f13b87d94bb67a08c44f35db1c8c63df199ecdb` |
| `READINESS.md` | `097a0b4abecd1eca67d2f070b41c3048020071ba3d124109091a974830048b0a` |
| `run01/parent-results.json` | `406c8bfe5b1b2bd24c344f807887a34e4c5c36dce0567b3791c8ec33d0a84692` |
| `run01/child-results.json` | `f8490538b70bc44758605bb90495dfc183cd63e6b16fc7953d5153958e768e53` |
| `run01/stdout.txt` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `run01/stderr.txt` | `746af3f666a0fbba14dab7cf45789a2ff8bf97d39f6f945a00f18f73be2c554b` |

The parent records exit 0, normal spawn/reaping, no timeout/spawn error, 0.272846374893561 seconds and empty input drift. The reviewed `subprocess.run` normal-return path supports its reaping claim; this audit did not inspect live processes. Child elapsed time is 0.011139415903016925 seconds including post-test checks; unittest reports 0.003 seconds for the methods. These are different measured intervals, not a discrepancy.

The child records **92 module-origin files: 87 under the fixed stdlib root and five selected source/test paths**. All recorded file hashes still match. Runtime drift/additions are empty; no child cache was created and its named path remains absent. The pinned interpreter also still matches `30b2a6bf9706029b609327ca5db722cd458239df96efc87e1f8e37beed49db2e`.

The result supports the exercised field-boundary commitments, legacy encoding parity, correction format/origin binding, canonical signed forms and explicit refusal-versus-JSON-error boundary. It executes nine actual pure nodes with real stdlib dependencies, not full application modules. It does not qualify the database producer, source/freeze concurrency, approval identity, send path, protected storage, proof or full runtime supply chain. Prior dispatch/wire refusals and unrun PostgreSQL suites are unaffected; no landing or real-use acceptance follows.
