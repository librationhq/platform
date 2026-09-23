# Independent atomic machine-tail source review

T0/off-cliff, exchange-only source review. I authored neither this tail design nor implementation. **Bounded source approval: no material defect found in the declared walk/worker delta.** This is not runtime, integration, landing or complete-platform acceptance.

Reviewed final subjects, relative to `machine-owner/`:

```text
97d6bf6e9ca66216041e4c07d0561ade9d3a75136c85c6495883ae2b7aafebe8  tail-candidate01/SOURCE-BINDINGS.json
9cf0ab7bdf4094a74446a118b51f7d48562272fbce9cdb0f5ae9dc1b62694c73  tail-candidate01/walk.py
cde65026aaea60e5e9f3b02dadfdc49900a503f2d7b5200ab202f4c7c9594dd3  tail-candidate01/worker.py
2e05cde7c936a148f8806a30fdc20509593795fcb3bd0f80ecbefd8524936f1e  tail-candidate01/walk.patch
312c9a99a8b41a3cf44a6d975147b6623422428a440b0ab598db22720485b56e  tail-candidate01/worker.patch
```

I read the full design, both patches, new walk flow/helper, changed worker organ, README/bindings, and named route/draft entry bodies. Static stdlib checks confirm all 13 source and five artifact size/hash bindings and both exact parent patches. Walk's advance is unchanged. Worker retains 27 definitions byte-for-byte, including both recovery functions and human-ratified work; only `_understand` changes, and the obsolete draft wrapper is removed. The remaining direct draft call belongs to the unchanged human tail.

The renamed walk calls `run_pipeline` before entering the new owner. Both sticky-landed and non-continue exits return with no assessment. For a remaining continue result, the helper validates explicit DSN and legacy idle/autocommit tenant context, opens a clean connection, enters actual tenant ownership, then exclusive source admission before the advance CAS or graph/shield reads. Actual routing and Assignment-only actual assessment/draft share that same connection. Nested source entries preserve exclusive mode; the selected producers' transactions compose as savepoints. Top-ranked entity, issue, urgency, safety-adjacent flag, owner and supplied time/window remain connected to the existing values.

Routing exceptions return no draft; zero recipients retain the actual assessment dictionary with `notice_id=None`. The helper returns after owner commit and connection exit. Definite tail failure therefore rolls back advance/routing/assessment/draft together, without claiming to roll back the already committed pipeline evidence. Existing narrow recovery remains unchanged; no automatic provider or draft retry was introduced.

Worker consumes the returned draft once. `understood` now means completed walk returns, not every durable model completion; a tail/commit exception records failure before incrementing it. `drafted` increments only for an actual non-null notice ID. Human-route and sticky/routing-exception counter distinctions are preserved.

The final wording correctly says `run_pipeline` returns; it does not claim every abandoned provider thread has finished. No provider calls or provider waits are introduced inside the tail; database/fence waits remain possible. Old public-name/direct-caller adaptation and added draft import closure remain owed. No test ran. Source freshness, exact-pass identity, all-writer participation, lease-loss/multiworker behavior, deadline performance and uncertain commit/close recovery remain outside this approval. Prior tests keep their original bindings and confer no pass on this successor.
