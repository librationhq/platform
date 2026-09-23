# Journey dependency correction — selection v2

2026-09-19. T0/off-cliff static instrument correction. Only this report and `PREPARATION-v2.json` were authored. Original preparation, subjects, test, fixture, readiness and failed run01 remain unchanged. Root reported run01 stopped before discovery because the selected canonical anchor lacks `checkpoint_tenant`; this document is not an independent run-outcome audit.

The exact source substitution is `packages.spine.store.anchor`: `packages/spine/store/anchor.py` (`f586fd9bd563754f069e1e92116fc74020bc60c24018cc493e0d5ee0544ae419`) → actual `exchange/member-card-proof-recovery-2026-09-15/candidate01/anchor.py` (`481637092e4cfed7d25403f6c82fd875b86f0ba8856b1cb1f8b1de53f8c45738`). I read the replacement in full. It defines both `checkpoint_card(..., trusted_ca_pem=...)` and `checkpoint_tenant(..., trusted_ca_pem=...)`, matching this selected worker. It is a real complete dependency, not a stub or extraction. Its prior qualification is not counted as a journey result here.

Only that module binding/import-edge entry changes. The anchor adds standard-library `binascii` and `uuid` imports (the latter supplies `UUID`); its repository dependencies remain the selected real Merkle and tenancy modules. Module initialization is imports, `_TIMEOUT = 30` and function definitions; subprocess, filesystem, signer and SQL operations are inside uninvoked functions. No new third-party package is required by this source. Actual origin observations remain the runner's obligation.

I statically checked every repository `from module import name` in all **58 selected source/package files plus the test** using stdlib AST. Direct top-level definitions, assignments and imported aliases count as module bindings; an empty-package import may resolve an explicitly selected child module. Imports inside functions were checked too, not silently excluded. No relative import occurred. There are **206 requested names: 202 resolve; four do not**. All module-scope requested names resolve with the anchor correction. The complete sorted audit-record digest is `bf826f149d0928c7c485b040b942b47724d835ad8ccf28279e92e0f566fa5960`; its encoding is recorded in the successor manifest.

| Still-unresolved name | Selected source | Enclosing scope |
|---|---|---|
| `recover_expired_claims` | worker.py:800 → notify.dispatch | `_dispatch` |
| `continue_dispatching` | worker.py:801 → notify.send | `_dispatch` |
| `reconcile_dispatch_receipts` | worker.py:801 → notify.send | `_dispatch` |
| `dispatch_recovery_debt` | worker.py:801 → notify.send | `_dispatch` |

These are real unresolved integration seams in this selection. The imports execute when `_dispatch` is called, so their presence does not itself prevent module import or the selected `_understand` entry. No fix is made to that unselected organ, and this correction does not claim full-worker call compatibility. A future dispatch/heartbeat journey must bind its actual compatible dependencies and earn separate evidence. The existing test forbids `beat`, `_seal`, checkpoint/fold/provider-builder/HTTP entries during the selected invocation. No additional function call is authorized here.

`PREPARATION-v2.json` retains all six methods, test/fixture hashes, 133 SQL inputs, runtime reference, port/credentials and all other 57 module bindings. It adds explicit predecessor/replacement provenance, this report binding and the four unresolved symbol records. No target import, test, SQL, Docker, dependency install or Git operation occurred. Static symbol presence cannot establish import-order behavior, runtime name deletion, decorators or successful execution. Root owns successor launcher/selection, independent readiness and run02.
