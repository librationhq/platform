# Successful machine tail: bounded design recommendation

T0/off-cliff, independent source-only design. No implementation, target import, provider, SQL, service or test execution. Reads are the named walk/worker flow, pipeline owner entry, selected route/draft entries and human-tail precedent; this is not a full import-closure review.

## First choice: one explicitly named walk

Keep orchestration in `walk.py`, but name the expanded entry **`understand_route_and_draft`** and update the worker's import/call. Retire the old route-only entry deliberately rather than silently aliasing it to an operation that now creates assessments/notices. Its required persistence DSN already requires caller adaptation; adding a generic boolean or callback mode would make the contract harder to verify without establishing a real compatibility need. Other direct callers/tests require finite inventory and deliberate migration before integration; this investigation does not claim that the named worker is the only caller.

Use one private deterministic tail helper in that module; it performs database work and is not a pure function. It receives only the current invocation's in-memory successful result and existing arguments, extracts the routing inputs once, and owns the following sequence:

1. After `run_pipeline` returns, preserve both early exits: human-review route, or `continue` with sticky `landed=True`. Neither enters advance, routing or drafting.
2. For the remaining continue path, validate the explicit DSN and legacy open/idle/autocommit tenant context again. Open a clean connection, enter the actual tenant owner, then **source X before any card mutation or graph/shield read**. Do not reuse `pipeline._persistence_unit`: it enters shared mode, whose later upgrade is forbidden.
3. On that same connection call the unchanged `_advance_to_triaged`, then actual selected `route_card`. Preserve U2's leaf, exactly U3's top-ranked entity, U4's urgency, and the supplied calendar window/`now`.
4. If the result is an actual `Assignment`, call actual selected `assess_and_draft` with the same entities, `outcome.owner_ref`, `now`, U4 urgency **and safety_adjacent**. Its reentrant X and nested producer transactions remain inside the outer owner. A `RoutingException` commits its existing card state/reason with no draft. Zero recipients commits the existing assessment with `notice_id=None`; it is not a refusal.
5. Return the outcome and actual draft result only after owner commit and connection exit. Use a distinct `draft=None` for no assessment, versus the real assessment dictionary whose notice ID may be null. Worker removes its second `_assess_and_draft_owned` call and counts the returned notice identity only after this return. No query after commit is needed to manufacture a response.

This preserves the existing layer direction: walk already imports pipeline, routing and statespec; adding the draft orchestrator does not invert those dependencies. It does add draft's actual criteria/compose/template import closure to walk, so old route-only tests cannot be represented as qualification of the new entry. A bounded extraction can qualify the deterministic helper separately; full walk/pipeline imports remain another obligation. The human-ratified helper at worker lines 937–1002 demonstrates the intended single-owner nesting, not runtime evidence for this machine path.

## Failure and accounting are different from the human tail

The pipeline completion and per-step records committed before the tail. A definite tail rollback leaves the card in `understanding` with that completion retained; it removes the advance, routing staging, assessment and notice together. The next worker beat takes the **existing narrow recovery**, advancing only to unclaimed `triaged`, where the ruled waiting clock and named human ratification apply. That is a truthful human handoff, **not automatic draft retry**. Do not catch tail errors inside pipeline's best-effort `_land_for_a_human`, re-run the provider, re-stage completion, or route from reconstructed “latest” AI rows.

An uncertain commit or close failure is not proof of rollback. If the atomic tail committed, its active/routing-exception card leaves the pending machine queue; the exception must remain an honest failure observation, not an instruction to repeat drafting. Exact-pass identity and uncertain-outcome reconstruction are not supplied by this change.

The worker currently increments `understood` after walk returns but before its separate draft. Moving the draft inward means draft/commit failure no longer increments it. Explicitly describe this as completed-walk returns, not the total number of durable model completions. Preserve pipeline evidence and failure output. No examined consumer contract justifies a new exception/result framework solely to preserve the older count. The sticky landed path and routing exception retain their existing counter distinctions.

## Second choice and limits

An alternative is a worker-owned transaction around a single deterministic helper extracted from walk, with pipeline completion returned before that call. This can preserve stage-specific worker accounting and keeps full drafting out of route-only callers, **if those callers have a demonstrated requirement**. It costs another orchestration seam: successful/sticky/human routing disposition and result ownership must remain defined once, not copied into worker. The worker must never call today's `understand_and_route` inside its owner, because that includes provider work. Without an actual independent caller need, this split is less clear than the explicitly renamed complete walk.

No new job table, replay key, callback framework or fabricated pass ID is necessary for these future atomic writes. A later durable automatic retry requirement would need actual completion/pass causality and must respect the human-recovery ruling; it is not earned by absence of a notice.

Source X protects participating writers during this tail, not the freshness of model claims produced earlier. The pass's graph release is supplied to pipeline, while route and draft resolve the graph currently in force. Membership/declaration/global-publication participation limits remain as recorded in the prior handoff investigation. Pipeline's session lease has already been released before the tail; the new owner is not a multiworker pass protocol. Do not claim those gaps, timing floors or whole-platform readiness cured by transaction atomicity.

The next evidence should distinguish populated assignment, zero recipients, routing exception, both sticky/human exits, deferred commit refusal, advance/route/draft rollback, and post-commit counting. It should observe that providers execute outside every tail owner and that rollback is followed by the existing human-waiting recovery, not a second model pass.

## Exact source subjects

`F/` means `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/`. Hashes bind whole files; only the named relevant functions were followed.

| Source | SHA-256 |
| --- | --- |
| F/machine-owner/pipeline-candidate01/walk.py | `aff096d54e14a2eb79e8bed8d9a8c7e9566f68eee113b8822512a9820fca3593` |
| F/machine-owner/pipeline-candidate01/worker.py | `6b9fc41055bc5a12a2541ef4994083e7393b8f92e60cf5baeefa7e4df8114d73` |
| F/machine-owner/pipeline-candidate01/pipeline.py | `d689c83f7755dfb2933287421a6637d8f34354df8b82d5d5fc648a3166c49f76` |
| F/machine-owner/pipeline-candidate01/README.md | `d37284430609410efe23aa6469662d1d6cdddd22e423ddc29668ccedae716057` |
| F/machine-owner/pipeline-candidate01/SOURCE-BINDINGS.json | `ee689a8792df2f0975f26a445246136bf25fb1c8690f1e6008473afe0b4cdf36` |
| F/candidate01/files/packages/spine/route/apply.py | `4a5ee858a1daaf83679b59131da5c37d6e9a2645981cb8e1ecd1c06bffca061f` |
| F/draft-entry/candidate01/draft.py | `365f5aa96f7c7d57f222882651a32571dcad0f55428a1c6b344650180f769c69` |
| F/worker-ratified-owner/candidate02/worker.py | `b53d4f3d2a52a3fd9e09238850b24da7a3ecb5b896425ef131e593be6dd825e8` |
| F/tenant-context-errors/candidate01/tenancy.py | `bbd3d8f5368626b7d20ee5de02abc9ff69fb04a671029183a6fe6183e251a6cc` |
| F/candidate01/security_fence.py | `b5da4162d3b919b36179aa8c47f6d72a5fba875977faaf79425e6b14f62a96a9` |
| F/worker-draft-owner/ROUTE-HANDOFF-INVESTIGATION.md | `23e3ab7254815a91e9543f5a6152682cdca428f6d868e3727e27bf5276e40353` |
