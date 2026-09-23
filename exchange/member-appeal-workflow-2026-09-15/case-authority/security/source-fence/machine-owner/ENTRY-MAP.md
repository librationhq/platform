# Machine-lane database entry map

T0/off-cliff; finite source investigation, not execution or implementation approval. No target module, provider, SQL, service or test ran. This extends the upstream ownership finding in `worker-draft-owner/ROUTE-HANDOFF-INVESTIGATION.md`; it does not repeat or resolve its remaining source-participation limits.

## Actual boundaries

The selected worker's `_connect` (317–345) creates an autocommit connection with session tenant context. `_understand` (556–658) first attempts the narrow sealed-strand recovery, then calls public `walk.understand_and_route`. Neither connection context nor the pipeline's session advisory lease supplies the actual tenant transaction owner required by the selected source hooks.

`pipeline.run_pipeline` (1379–1420) holds `_card_lease` (1156–1277) around `_run_pass`. This deliberately requires the legacy connection to remain idle/autocommit between short operations. `_spawn`/`_run_step` (306–357) run the provider callback in daemon threads without passing this database connection. The orchestrator waits in `_await_round` (545–680). The database boundaries below therefore belong around individual persistence operations, never around a provider round or the whole heartbeat.

| Entry reached from the machine path | Existing durable operation and placement | Required selected composition |
| --- | --- | --- |
| `pipeline.enter_understanding` (1908–1953), called at 1582 | Before provider work: conditional `received → understanding` card UPDATE; on no match, read current base and retain existing allowed/refused states. On the worker connection the UPDATE currently commits as one autocommit statement. | Clean owner, shared source-write entry before card access, unchanged CAS. End the owner before assembling/waiting on provider work. |
| `pipeline._land_the_card` (1484–1520), called at 1733 | While provider work can still be outstanding: one transaction stages `understand.card_landed` and moves `understanding → triage_review`; the existing already-landed/refusal rules remain. Caller then continues waiting outside that transaction. | Clean owner and shared entry before both writes; preserve their single commit. New fence waits do not establish the existing response-time floor. |
| `pipeline._seal` (1865–1897), called per resolved step | Calls `record_step`, which parses/minimizes the result, then atomically inserts an AI run and its step staging row. The next step/round proceeds after that short transaction. | Select the already prepared `case-access/.../understand/runs.py`; its line 400 calls `enter_source_write` **before** its nested transaction, so the caller must already hold a real owner. No provider callback inside this owner. |
| `pipeline._seal_pipeline` (1956–2051), called at 1856 | Terminal staging plus, for human-review routing, the card CAS share one transaction. Continue-routing stages completion while leaving the card in `understanding`. | Owner/shared entry before persistence; preserve literal, payload, CAS and atomicity. `_land_for_a_human` (1423–1481) reuses this path best-effort after construction failure and rethrows the original failure; ownership must not turn that into a success claim. |
| `walk._advance_to_triaged` (134–213), then `route_card` | After `run_pipeline` returns **and releases its session lease**, the successful non-landed continue path advances, derives returned claims and routes. Current advance is a direct card CAS. Selected routing subsequently demands source X before graph/shield reads. | Do not acquire shared mode and then upgrade within one owner. Any later atomic deterministic advance/route/draft unit must enter X first; it is a separate correction from short pipeline persistence. |
| Worker `_recover_sealed_strand` (425–518) | Before replay: metadata-only completion existence across staging/events, then the existing advance CAS alone. No new event, run, route or draft is authored by recovery. | The small first unit recommended below. |

The selected step writer's nested transaction preserves AI-run/event atomicity; its new Python entry and the case schema's AI-run witness guard both matter. Reusing canonical `runs.py` on the old connection is not an alternative way to satisfy them.

Provider health is separate. Worker `durable_health` (1310–1337) supplies a fresh-connection factory. `DbProviderHealth.record` (98), `admit` (150) and `release_probe` (195) use short independent operations on global provider state. Admission returns before a wire call; recording occurs after a result or timeout. They must not inherit a tenant source lock or reuse the leased pipeline connection. The inspected taxonomy load (56–90) and spend entry points (106, 179–205) read data; they introduce no additional persistence unit here. Spend measurement is not a new spend reservation.

## Smallest next correction

First prepare **owned sealed-strand recovery only**, using the worker's explicit configured DSN: validate that the legacy connection is open, idle/autocommit and in the expected tenant; open a clean checkout; enter the actual tenant owner, then shared source-write mode; perform the unchanged metadata discriminator and card CAS; return success only after owner commit and close. Preserve CAS refusal and failure reporting. No ambient DSN discovery, session-GUC reset, invented completion, provider replay or new job table is needed.

This is a pure mutation, not graph/shield/case admission. Shared entry is sufficient and preserves parallel ordinary writers. This refines my earlier message proposing X: X would not make the separately unguarded staging/publication lifecycle coherent. A subsequent route/draft unit requires X at its own beginning, not an upgrade of recovery.

The recovered card must remain unclaimed `triaged`: the existing ruled waiting clock and named human ratification govern its onward path. Do not automatically route from old model claims. Recovery already sits outside the pipeline session lease; this ownership correction alone proves neither multiworker recovery serialization nor complete retention/publication evidence. Future tests should distinguish retained staged and folded completion, missing completion, stale CAS, rollback/commit failure and connection cleanup, and establish that no provider call, new AI run, new completion event or draft occurs.

Then prepare the four short pipeline persistence boundaries above, preserving the session lease and releasing every owner before provider waiting. A healthy result after deadline landing remains enrichment of the human-owned queue; `walk` already returns without routing in that case. The later deterministic success tail requires its own bounded composition review. `_seal` discards the returned run ID, and `_seal_pipeline` exposes no durable pass identity: arbitrary latest AI rows cannot establish a coherent recovery source. This map does not require a new schema merely to own the existing writes.

## Scope and exact bindings

Reads followed the named worker/walk functions, ordinary pipeline persistence/provider boundaries and the listed helpers. Prompt-builder bodies, sealed prompts/evaluations, provider/client/contract import closure, fold/R3 Python and protected sources were not followed. No full worker, live provider, source-fence concurrency, deadline, deployment or landing qualification is claimed. Existing routing/draft participation gaps remain in the prior report.

Paths below are repository-relative. `F/` means `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/`; `C/` means its sibling `case-access/`. Whole-file hashes identify the exact subjects; they do not claim every unrelated function was read.

| Source | SHA-256 |
| --- | --- |
| F/worker-ratified-owner/candidate02/worker.py | `b53d4f3d2a52a3fd9e09238850b24da7a3ecb5b896425ef131e593be6dd825e8` |
| F/worker-draft-owner/ROUTE-HANDOFF-INVESTIGATION.md | `23e3ab7254815a91e9543f5a6152682cdca428f6d868e3727e27bf5276e40353` |
| packages/spine/walk.py | `ecf6b1ba00513ae23872e1643a050d59535a0ec074c8f5d9c39becf28d9aea24` |
| packages/spine/understand/pipeline.py | `5737d224f79f50f9bf5ddafca119b462bef1f2b4d83d0616b4607ab21e3533e4` |
| packages/spine/understand/runs.py | `db6ee5b2522cb9da7f0a6859192837b70a67a7be0f6320faed100fbc1d22db0d` |
| C/candidate01/files/packages/spine/understand/runs.py | `0832f30970b3b63b835f75863cbdaddc4e3e2b4e65452674a4bc986ad9c3c40a` |
| packages/spine/understand/health_store.py | `ff91022806b64c0ffa2cc3246d58e6af3a6da8ce9b273adea243b71eb2a4c860` |
| packages/spine/understand/spend.py | `7344284c6b50cd1592668539f156f2004c778a0a4b18af9ee820762b17a641d0` |
| packages/spine/understand/taxonomy.py | `6e64844f65938607dd337430912f534e6f5eb882325f865472848044d08228d2` |
| F/candidate01/files/packages/spine/route/apply.py | `4a5ee858a1daaf83679b59131da5c37d6e9a2645981cb8e1ecd1c06bffca061f` |
| F/draft-entry/candidate01/draft.py | `365f5aa96f7c7d57f222882651a32571dcad0f55428a1c6b344650180f769c69` |
| F/tenant-context-errors/candidate01/tenancy.py | `bbd3d8f5368626b7d20ee5de02abc9ff69fb04a671029183a6fe6183e251a6cc` |
| F/candidate01/security_fence.py | `b5da4162d3b919b36179aa8c47f6d72a5fba875977faaf79425e6b14f62a96a9` |
| F/schema/source_fence.prospective.sql | `8b565bed2207f95f6d17b6e2c9e2e141a367eccbbf6d40a30d623dfe323835e5` |
| C/schema/case_access.prospective.sql | `743cf5acadb72ec47eb96933bd4ac4c267adf5b8d757bfc247bdeccb72ecd3de` |
