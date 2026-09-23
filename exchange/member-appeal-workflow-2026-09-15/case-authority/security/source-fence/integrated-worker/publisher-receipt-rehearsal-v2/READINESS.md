# Independent receipt setup successor readiness

2026-09-19 — `/root/retention_schedule_review`; T0/off-cliff static review. I made neither the original tests, adaptations, selected publisher, fixture correction nor launcher. Only this report changed. **READY for one bounded root-owned execution of the exact successor.** No material defect found in this correction or changed launcher binding. This is readiness, not a receipt pass or landing verdict.

| Input | SHA256 |
| --- | --- |
| `run_db.py` | `1987204f0ed0e6fbfb043026e51e95a6fc23fbadd642f211fbe44d33e248ac53` |
| `SELECTION.json` | `38ddc27529cbe9d8548081a467619716faaf2f7d2f467639067bc3506ab63afc` |
| `README.md` | `70b13c82412edb58f26c14a9ae70bc7e2f40b5db9070091da1c714d7d8341434` |
| `PREPARATION-v2.json` | `158f2388e314f36031285ac4f08110ac8b7f10bcfa65cf08a484a50f0cf20ad4` |
| `test_fold_receipts_v2.py` | `2627a92dbc054f30ab1e7e6fb3a77d3238eeb14800d7d22dea33243b3c72c84f` |
| `adaptation-v2.patch` | `6ae6a42ec2fa26f5aa8db70bff078963ce8491a222379ea7f478840743837a45` |

I read the previous failed-outcome correction and readiness, actual saved failure excerpt, exact adaptation, affected test/helper bodies, current typed transaction owner, source-fence schema and fixture grants, plus the complete successor launcher/selection and reused parent. Static hash/AST/diff checks did not import or execute any subject.

The recorded setup error is consistent with the actual statement trigger: card INSERT enters `case_source_fence_mode` without a valid owner nonce and raises PFS03 before looking up its tenant fence. Supplying only the row would not fix that error. The later absent-row PFS02 is a source-derived next failure, not something the old run reached. All thirty historical setup errors remain failures before the test assertions.

The successor creates the real fence row using the existing fixture owner. Both card sites then use `new_card`, which opens a fresh directly authenticated ordinary app connection and invokes the existing `tenant_transaction`. That helper demands idle autocommit, READ COMMITTED and no inherited tenant/owner settings, establishes its registry and LOCAL nonce, validates ownership, commits with the tenant available to deferred checks, and removes the registry entry. Exiting the outer connection context closes it. The actual INSERT still encounters the statement fence, tenant-coherence and source-witness triggers. Existing fixture grants permit its real row lock; no new grant, fabricated nonce, trigger bypass or admission upgrade appears.

AST comparison reproduced all thirty identities and all 116 original assertion-call trees. Twenty-nine complete test methods are unchanged from the first adapted version; the remaining method changes only the extra-card creation expression. The exact patch is reproduced by a source diff. Existing fold/receipt session contexts, actual concurrency calls and bounded pool cleanup remain unchanged. This fixes fixture creation without altering product behavior or lowering a receipt expectation.

The seven product module entries, schema recipe and runtime reference are identical to the predecessor. The new import resolves to the already selected real tenancy module. I rehashed 446 distinct referenced paths, including the exact eight-module selection and ordered 137-SQL recipe (`f381c3d4a43b839505f213b83986e7a3417c50c1ff8d4ce047d38e9c135e7b71`). The runtime preflight's bound parent and child both record success. No whole-stack requalification is inferred from that reuse.

The runner delta is exactly the selection hash and additional predecessor provenance bindings. Its child, loader, main and all other function bodies are unchanged; the only changed function is `bindings`. The extracted parent span still hashes `80df4f4b0211cf2a1fbf6316c852f58bbdce03c8f6ea133ad3438edf761b7872`. Strict discovery requires exactly thirty methods, with no skips or expected-failure credit. The source-only import gate, actual native/file observations and drift/cache refusal remain.

Run output is currently absent. The reused lifecycle retains loopback 9857, the exact cached ARM PostgreSQL image, unique checked container ownership, no pull or host mount, one GiB/two CPUs/256 PIDs, 150-second child and 360-second parent work limits, bounded TERM/KILL/reaping, exact owned removal and final absence evidence. Availability is checked at execution, not presumed here. Use the external runner pin above and preflight-result pin `4f8eaad8cbb1900bf520e3d08cb64a3729a86ed8e8f297c3995196464605040e`.

Actual receipt assertions, any remaining compatibility failures and cleanup still require the new run and saved-outcome audit. Preserve the old RED run. This permits no provider, HTTP/API, worker heartbeat, signing, stopped composite, recovery-policy, parked-package, canonical or Git action, and establishes neither production readiness nor platform completion.
