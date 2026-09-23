# Tests02 classification compatibility review

T0/off-cliff, source-only fixture/classification-coverage review. I made the selected implementation correction, not the tests; this is not independent implementation approval. No concrete blocking defect was found in the two added probes or their selection delta. No target/third-party imports, SQL, HTTP, tests or services were executed.

The exact unified diff matches `successor.patch`. All 23 original class methods are byte-identical, including the eight original tests; the fixture is byte-identical. The only additions are the selected tenancy-module import and two methods, yielding ten tests. All 38 non-peer-review manifest bindings matched their bytes and hashes; peer-review content was not inspected.

The tenant-context probe reaches the actual renderer after observing the pending instruction UPDATE. `templates.py` imports `assert_session_tenant` directly and calls it before its notice/template SELECT. The probe verifies both that global's identity and the console's exception-class identity, then changes LOCAL context to another valid fictional UUID. The selected guard's ordinary tenant-mismatch branch raises the exact shared `TenantContextError` without a database cause. The console's explicit exclusion precedes its domain `ValueError` translation. This meaningfully distinguishes the new branch from a renderer 422. The body savepoint and outer owner provide the intended rollback path; separate committed-state observations and an unpatched same-cookie request check rollback and recovery.

The second probe produces a real PostgreSQL division error and explicitly creates its own plain `ValueError` wrapper. Identity, direct-cause type and SQLSTATE assertions discriminate the narrow backend-cause exclusion. It does not claim the canonical renderer naturally creates that wrapper. Neither added probe fabricates authentication, owner/fence behavior or the underlying database error. They are deliberately injected renderer-boundary failures, not complete renderer qualification.

The suite uses `TestClient(app)` without disabling server-exception propagation, and the named app source declares no custom exception handler/middleware that converts these failures. Exact exception-object escape is a reasonable intended test observation, not a verified installed third-party/runtime fact. The tests do not assert deployed HTTP 500 formatting. Recovery uses another HTTP request; it does not independently prove reuse/reset of the same backend connection.

All tests01 limits remain, including complete app/import and schema assembly, clean environment, approved dependency availability, parent deadlines and actual execution. The selected confession module is a bound import dependency, not an exercised confession journey. The changed selection uses the combined console and one typed-tenancy owner registry; it must not mix historical modules at runtime. This source-ready disposition provides no runtime, activation, case-permission, protected-store or landing approval.

## Exact subjects and selection

Paths in the first five rows are relative to the sibling `tests02/` directory.

| Subject | SHA-256 |
| --- | --- |
| test_instruction_owner_independent.py | `f7c835fb0ea1ec916b45a41c7d480091be7ddfc21257469a31c8d0c78a4a35dd` |
| fixture.sql | `d94ee18a46f5bd132ac31d322d5ee7d39ed49fb33ec9f32e22a99316697a797d` |
| README.md | `98ac973426f44fc2ca70811f491a20c52a688b30cdd32c2dcc2691fa1b67d56f` |
| successor.patch | `a97746170911ad8c3082e5b08823bce7cfa589524b60cd4fb6aeb7f5a2586007` |
| PREPARATION.json | `ff31199794a9aa5112910f588b0f56801a85a2239892f17e68a47755f4231f98` |
| source-fence/confession-owner/candidate01/console_api.py | `a024a5d10326c0f5215a9f944847bdf593eff441dde4a900e49e330aaf9916fc` |
| source-fence/tenant-context-errors/candidate01/tenancy.py | `bbd3d8f5368626b7d20ee5de02abc9ff69fb04a671029183a6fe6183e251a6cc` |
| packages/spine/notify/templates.py | `b8066ebc9d5b1f3e707d5431855f27cbe08f92e7ebf88ea39353faf4799eac83` |
| packages/spine/api/app.py | `4a2b33e6776983313b2d40f22249a434fd1833192ede4e3ff99fb6f1023c4e5e` |

PREPARATION supplies full repository-relative paths and the remaining exact dependency bindings. The predecessor review remains `COMPATIBILITY.md`, SHA `e85fda1d5ea6c66796877da321aa5094b5a051084b2277b9574f70dfb3659b96`.
