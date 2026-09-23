# Route-to-first-draft handoff investigation

T0/off-cliff, finite source investigation only. No implementation, imports, provider calls, SQL, services or tests ran. The downstream draft-owner adapter's bounded source approval cannot establish whole-worker compatibility.

## Upstream prerequisite, before recovery

Candidate worker `71694042…` still uses `_connect` (315), which seats session `app.tenant_id`, for `_understand` (554) and `_route_ratified` (888). Only `_assess_and_draft_owned` (528) opens a clean tenant-owned checkout. Canonical `walk._advance_to_triaged` (188–200) directly UPDATEs cards. Canonical `route.apply.commit_action` (223–267) nests a transaction but installs no owner.

With the selected fence schema installed, the cards BEFORE STATEMENT trigger (schema 109–115) calls `enter_case_source_write`; `case_source_fence_mode` (30–41) rejects a missing owner marker with PFS03. Selecting the captured `candidate01/files/packages/spine/route/apply.py` instead also refuses earlier: its route entry (303) requires actual Python ownership before source X; commit_action (195) requires it before shared entry. Thus these inspected upstream paths cannot run against this schema just because drafting later owns its transaction. This is a concrete composition prerequisite, not a reason to weaken the guard. The candidate's module-selection binding is not a complete runtime allowlist.

The next owner integration must isolate actual short database phases, including advance/recovery and deterministic routing, before their first mutable read/lock/write. Provider work remains outside; do not wrap `understand_and_route` or the heartbeat wholesale. Its pipeline's earlier card-writing entries also need a separately read finite entry map before claiming the entire understanding path works. Their bodies were not inspected here.

## Existing evidence and retry boundaries

* `_pending_cards` (canonical worker 367–405) selects only received/understanding; `_route_ratified` (867–900) selects only triaged cards with folded ratification events. A successful route leaves those queues; a subsequent draft error is only a returned failure, not a durable retry item.
* `route_card` (canonical apply 343–375) stages the existing `route.resolved` action payload with owner, backups, SLA/deadline, graph release, rule path, reached and unknown entities. It does not bind the exact human claim event, machine run/pass, original entity list, urgency or safety flag. `routing_records` (0004:191–207) likewise has no claim or first-draft completion key. No assumption about its fold producer is made: fold content was excluded.
* `_ratified_claims` (worker 824–830) returns only the newest folded payload, discarding event identity/sequence. 0123 explicitly permits a named supersession. `walk.understand_and_route` (99–132) derives one top-ranked entity and urgency/safety from returned claims, then returns values without a durable pass/claim identity. Choosing latest AI rows independently would not establish one coherent pass.
* `assignment_states` is a different human work-assignment submachine. `assign/store.assign_card` (197–309) and `reassign` (493–591) require the human seat/clock/reason; the source explicitly says no key joins its clock to routing_records. It is neither a draft job nor authority to replace the routing owner.
* The selected draft factory (87–140) deliberately returns a sealed snapshot with `notice_id=None` for zero recipients. A second call otherwise seals another snapshot/notice. Neither “no notice” nor “some snapshot exists” identifies completion of this exact route. 0006's snapshot identity does not supply that causal link.
* Existing `_recover_sealed_strand` (worker 409–505) advances only the completed-pipeline gap and preserves the explicitly ruled unclaimed-triaged/waiting-clock path. It must not become an automatic replay/reroute from old machine claims.

## Smallest coherent durable addition

First qualify owned deterministic routing; then add one narrowly scoped first-assessment handoff/completion record, atomically with that successful route's card transition and existing staging act. Bind tenant/card, exact route identity, exact claims/pass source identity, typed entities/urgency/safety and routing outcome/context. Use no copied report body or new event literal. The existing inspected records do not provide this complete key: a small schema addition and producer-return/link change are needed, not a notice-absence query. Machine terminal sealing must expose its actual durable identity; the exact local sealing function is a remaining finite prerequisite, not something inferred from arbitrary latest runs.

A consumer acquires clean owner → source X → handoff/card locks, freshly validates exact source/current route eligibility, and runs only deterministic assessment/drafting. Completion stores its snapshot plus notice identity OR an explicit zero-recipient result in the same commit as those writes. Crash/rollback leaves pending; uncertain commit is resolved by reading that exact completion; concurrent identical consumers produce one completion. No external lease is needed for a wholly database-local unit. Do not lock a job/card before source X or upgrade shared mode. Stale/terminal/superseded evidence must remain visibly uncompleted/refused, without invented auto-reassignment, automatic approval, deadlines, paging or provider retry. Historical rows lacking an exact handoff cannot be silently backfilled by guessing.

## The fence does not close every input

The reviewed SQL guards reports, receipts, retained ancestry, cards, DEKs and tenant graph releases/nodes/edges, including same-release INSERTs. It does not cover event/staging append, membership/declaration changes, assignment rows or global ontology/release rows. `people.resolve_people` (389–444) and `union_declared_dependencies` (550–608) issue multiple READ COMMITTED queries over memberships/declarations; source X alone cannot make them coherent. `resolve` and `expand` consume graph.edge_expansion from ontology data; INSERT-only global release tables still permit new rows. A graph release ID alone is not a complete immutable-content witness. Exact claims must also account for already committed staging versus later folded visibility; rereading only folded latest does not solve that boundary.

Participating short writer entries or another explicitly reviewed stable snapshot/publication mechanism must cover those dependencies before claiming current-source recovery. Fresh resolution may detect a changed owner/path but must not rewrite an already placed card using `route_card`, whose legal entry remains triaged. This report selects no new routing or human-assignment policy. Acceptance must eventually exercise upstream owner refusal/cure, route/job atomicity, both crash sides, zero recipients, concurrent retry, stale claims/graph changes and membership/declaration races; none has executed here.

## Exact finite bindings

Repository-relative paths; whole-file hashes identify the subjects. Reads were the named functions/definitions and relevant trigger/view sections, not a full schema/import closure. `F/` expands to `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/`.

| Source | SHA-256 |
| --- | --- |
| F/worker-draft-owner/candidate01/worker.py | `716940421897f492264df92fae6077c5df0c9b2f3addcb54cb9f4c28ef6fa980` |
| F/worker-draft-owner/candidate01/README.md | `ffea5ae9efd54d08cee4e2f10b4879ed7f3cbad1fdaede3736fd86a715956281` |
| F/worker-draft-owner/candidate01/SOURCE-BINDINGS.json | `8d494dff53853e1f9688ed1b094ecf4b39b113f4a0c7394c35ca416233a3c251` |
| F/worker-draft-owner/candidate01/owner-delta.patch | `b1aea8e543545184f31a4b70f6d0282a9507362dbb1cd4f2c8da7feb42945279` |
| packages/spine/worker.py | `77f2e680c44b70d0f89690954b5a7640f301292770f84a9d824a1f6518880aef` |
| packages/spine/walk.py | `ecf6b1ba00513ae23872e1643a050d59535a0ec074c8f5d9c39becf28d9aea24` |
| packages/spine/route/apply.py | `15f7b40ea925d613d0c101b5bef0f27c20657874c2a9313b1bc038d0bfb37dad` |
| F/candidate01/files/packages/spine/route/apply.py | `4a5ee858a1daaf83679b59131da5c37d6e9a2645981cb8e1ecd1c06bffca061f` |
| F/candidate01/packages__spine__route__apply.py.patch | `39e6e62de4ce12894ff899a8b4a2d5a9c431c58372db36319d79c3ce995d7563` |
| F/draft-entry/candidate01/draft.py | `365f5aa96f7c7d57f222882651a32571dcad0f55428a1c6b344650180f769c69` |
| F/candidate01/security_fence.py | `b5da4162d3b919b36179aa8c47f6d72a5fba875977faaf79425e6b14f62a96a9` |
| F/schema/source_fence.prospective.sql | `8b565bed2207f95f6d17b6e2c9e2e141a367eccbbf6d40a30d623dfe323835e5` |
| packages/spine/assign/store.py | `752038c14b313beb32544f50fa0c85fa1fc8450104094683fa60b762aa8a2e48` |
| packages/spine/route/resolve.py | `789fad9032ebefacbe5d041b309d9da4a3248ba09529af4d2ea8fa25da629f2d` |
| packages/spine/criteria/people.py | `ce674b7796495387a4756db34e34d337680cd8b171673966f5076879a4f4a74d` |
| packages/spine/criteria/expand.py | `f1e08c1a5be274ec6fd914bcffd8824cca8c332038c8272845181c05e893fb5b` |
| db/migrations/0002_sealed_store.sql | `784601f174778ec302a3201839f4693f4edd100686395b3fcf0684fff2b23476` |
| db/migrations/0004_intake_and_cures.sql | `ec8c1c7458462fab436eb3a1b73d036b95aa91ee40b8ed84de14257f9f573d04` |
| db/migrations/0005_releases.sql | `af116937959cdf5b7e2ecb6c93602f959b33caedcb6eead288047d40292f3a80` |
| db/migrations/0006_approvals_and_projections.sql | `cd65ffbe716555752233d11970f69cfe13b6693a7e26cb0db136cea2f3ab32bd` |
| db/migrations/0007_retention_and_residue.sql | `3cf852bc440ea536972ea7842d81624c50473fa2755d742f747d579b10bfbf92` |
| db/migrations/0031_the_graph_release.sql | `3bff2393282fe4c53919122be6646be7064681c6c554dfa2843c9591f5cb0732` |
| db/migrations/0039_in_force_means_most_recently_ratified.sql | `fd38781319641d6e068133dc7fc53ced636928abaea91806a6ab63315914d840` |
| db/migrations/0057_the_snapshot_says_what_it_counts.sql | `9e0c07cff6ee617ff33a2233d866cebc30647511b8e2cce43bda6d855768a218` |
| db/migrations/0122_the_assignment_grows_up.sql | `2971628e2557531e58d21a8f376342f0fcf39a04d6e0fbc7e4aec21e765541ca` |
| db/migrations/0123_the_second_ratification_names_the_first.sql | `77784553047889640c76c321754432958084be886f53de81dc4241c418958160` |

Privilege qualification: the PFS03 path above assumes the role has the required explicit fence EXECUTE and row-lock privileges. An ungranted role refuses earlier; granting those privileges does not supply the missing transaction owner.

## Follow-up: atomic human-ratified tail is smaller

Root challenged the recommendation above against the existing nested transaction behavior. Accepted correction: a durable handoff table is **an option when preserving separate route/draft commits, not a necessary minimum for both lanes**. For the human-ratified lane, a clean owner can acquire source X, read/bind current exact ratification, perform deterministic route, and assess/draft on the same connection before one outer commit. The examined commit_action, seal_assessment and captured compose_notice use conn.transaction blocks, which become savepoints; no explicit commit/rollback or provider call was found in this local path. A draft or commit refusal then rolls successful routing back to the existing eligible triaged queue. Zero recipients commits a valid routed-plus-assessed result, so that card correctly leaves the queue. No new human-assignment or autoapproval policy is needed for this owner composition.

This is the preferred first engineering unit for new human-ratified work, subject to actual transaction tests, finite dependency closure, current-claim/staging visibility and the source-input participation gaps above. Latency/deadline adequacy is unmeasured; no source evidence establishes a mandatory separate commit here. Existing already-routed historical failures still need a trustworthy causal recovery decision and are not cured by changing future transaction boundaries.

The machine lane must be assessed separately: provider work stays outside, its exact durable terminal/pass identity remains needed, and the existing ruled sealed-strand recovery cannot be replaced by a new automatic machine route merely to make both lanes use one mechanism. A later decision to preserve independent route commits may justify the proposed handoff, but this investigation does not establish that choice as required.

This append corrects the recommendation without rewriting its original reasoning. Prior report SHA-256: `04f044fbd2448e9fffa961b8521aae5878a3c3a2e225acf6f6c471e6d2d659fa`. Additional exact producer inspected for nested transaction behavior: `exchange/member-appeal-workflow-2026-09-15/case-authority/security/case-access/candidate01/files/packages/spine/notify/compose.py`, SHA-256 `d04e4b0d17c20ebdb2db4bf19b9d0274ba2c39fe5615183711d322dc75cf4fc6`; named route/draft/people bindings remain above. No execution.
