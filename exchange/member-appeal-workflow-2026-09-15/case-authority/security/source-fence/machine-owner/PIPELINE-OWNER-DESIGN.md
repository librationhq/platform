# Independent pipeline ownership design

T0/off-cliff; prospective exchange preparation. No implementation, target import, database, provider, or test execution. Read spans are the public pipeline entry/lease and persistence call graph, walk entry/tail, selected worker entry and health factory, selected `record_step`, actual tenancy and source-fence helpers. Prompt bodies and their import closure were excluded.

**Recommend explicit `persistence_dsn` propagation and one private owned-connection context helper.** The selected worker already has the configured `draft_dsn`; pass that value as `persistence_dsn` through `walk.understand_and_route` to `run_pipeline`. Require this keyword at those entry points and internal persistence paths. Missing/blank configuration must fail before lease acquisition, state changes, or provider work, outside the construction-failure catch. Do not recover a DSN from connection metadata, environment, or breaker state.

The examined walk/pipeline signatures have no existing tenant persistence factory. `worker.durable_health` (1335–1366) does supply `DbProviderHealth(connect)`; that factory makes independent global breaker transactions (`health_store.py:87–119`), not tenant-owned source writes. Reuse its explicit fresh-connection pattern, not its object or authority.

For each write unit, the private helper checks the legacy connection is open, idle/autocommit and actually declares the requested tenant. It opens `psycopg.connect(persistence_dsn, autocommit=True)`, enters the selected actual `tenant_transaction`, then `enter_source_write` before domain reads/locks. It never clears inherited context. It yields only that fresh write connection; commit/rollback and connection close finish before its caller publishes a result or resumes waiting. The legacy session retains `_card_lease` and read/prompt duties. Never reacquire its advisory key on the writer connection or transfer its owner registry.

| Boundary | Required integration |
| --- | --- |
| `enter_understanding` (1908–1953), called at 1582 | Own the existing CAS/read as one short unit, after existing prompt/ref preconditions and before provider work. Keep existing allowed states and refusal behavior. |
| `_land_the_card` (1484–1520), called at 1733 | Stage landing and perform CAS in one owner. Only set `landed` after commit/close, then re-await the same provider slots with no owner held. |
| `_seal` (1865–1897) / selected `record_step` (355–480) | Evaluate `model_for` and step-input assembly before opening the owner. Invoke the real selected `record_step` on the fresh connection; its nested transaction remains a savepoint. Return the parsed claim only after outer commit/close. Its repeated shared entry is lawful. Preserve both ordinary and spend-ceiling paths. |
| `_seal_pipeline` (1956–2051) | Build the existing payload before the owner; keep terminal staging and optional human-queue CAS atomic. Thread the same explicit DSN through `_land_for_a_human` (1423–1481), retaining its best-effort landing and original exception propagation. No owner spans `_run_pass`, `_await_round`, prompt construction, or provider invocation. |

This changes two orchestration entry signatures plus their internal propagation; direct helper callers/tests must supply the explicit configuration or use an explicitly owned primitive. Do not retain an unowned legacy fallback to keep old fixtures green. `record_step` itself remains an owned-connection primitive, without a second connection API.

**Second-best:** an internally constructed, narrowly scoped persistence-context factory, passed through these same calls, could centralize future pooling. It still needs the identical actual ownership and clean-checkout checks; it saves little signature work now and adds a callable/lifetime contract. A caller-supplied arbitrary factory is not justified by the examined seams. Reconsider after measured connection overhead or a real existing pool contract warrants it. Fresh connections per seal add cost; no performance qualification is claimed.

Two limits matter. A live-connection check cannot atomically couple a separate writer's commit to survival of the legacy advisory-lease session; this is not durable fencing against lease loss or a cure for existing multiworker interleavings. Also source-lock/connect waits can delay the deadline landing. Do not claim timing from ownership. Actual qualification should exercise each atomic unit, commit failure, inherited context, provider-wait transaction absence, construction failure, and retained legacy lease/tenant state. The post-pipeline walk advance/route tail still needs its separate exclusive owner; source freshness, complete writer participation, import closure, and full-worker acceptance remain owed.

Exact finite source bindings (SHA-256):

```text
2138386ed52a7468bf5b9d6d0954c2f8aa4fb27d957070f172df4746f4f89c0b  machine-owner/ENTRY-MAP.md
142679e395d8bf64ed143bb700d565f11c96df1872aa158d62d79922fe408473  machine-owner/candidate01/worker.py
5737d224f79f50f9bf5ddafca119b462bef1f2b4d83d0616b4607ab21e3533e4  packages/spine/understand/pipeline.py
ecf6b1ba00513ae23872e1643a050d59535a0ec074c8f5d9c39becf28d9aea24  packages/spine/walk.py
0832f30970b3b63b835f75863cbdaddc4e3e2b4e65452674a4bc986ad9c3c40a  case-access/candidate01/files/packages/spine/understand/runs.py
bbd3d8f5368626b7d20ee5de02abc9ff69fb04a671029183a6fe6183e251a6cc  tenant-context-errors/candidate01/tenancy.py
b5da4162d3b919b36179aa8c47f6d72a5fba875977faaf79425e6b14f62a96a9  source-fence/candidate01/security_fence.py
ff91022806b64c0ffa2cc3246d58e6af3a6da8ce9b273adea243b71eb2a4c860  packages/spine/understand/health_store.py
```

Abbreviated exchange paths resolve within `exchange/member-appeal-workflow-2026-09-15/case-authority/security/`; `machine-owner` and `tenant-context-errors` are under its `source-fence/` directory. Public package paths resolve from the repository root.
