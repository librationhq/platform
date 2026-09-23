# Independent terminal storage/protocol review — 2026-09-15

**T0 / off-cliff / report-only. Verdict: the production storage/protocol slice passes this bounded review; request a test-integration correction before treating the submitted eight-target candidate as a normal gate-ready unit.** No blocking I1/I5/I6 or reviewed-action transaction defect was found. The concrete P2 finding below remains at the reviewed bytes. This is neither deployment approval nor a door-identity review. I authored the earlier independent design, not this implementation; predecessor code is context, not newly independently approved here.

**Exact subject.** Cumulative patch bf2fa3282a336882b40a664efea1bf119469b266c4e146e369b4a0d9d51cca6a; own eight-target delta 01494ab5ed534477af55acf35e4082c9155469488d69e5daac4ddd92c3e8169c; source manifest 0bde1dc90ca5f579d484fbbb3bd7baf27c4b7d6f3153a8590b1622f88fa0fe5d; README 42b18dadb5e24c674d6110f914e16242df9e4faa206a590b5da3339f5fb5d56b. The unchanged predecessor is the 31-target Holds patch 88a5499a…0a6d8. Both cumulative and own delta patches were independently applied to finite disposable copies: all34 and all8 outputs respectively match the manifest. No patch was applied to the product tree.

**P2 — ordinary test loading expands the intended new population from33 to223.** The new [test_terminal_holds.py](/Users/deepankerseth/.codex/worktrees/c380/Libration%20AI%20Platform/exchange/terminal-hold-invariants-2026-09-15/guard-candidate/files/packages/spine/tests/test_terminal_holds.py:7) exposes four imported TestCase classes, then inherits whole suites in NoticeLocks and CorrectionDependency. The candidate runner registers only each new class's own __dict__ methods. The real [statespec shard invocation](/Users/deepankerseth/.codex/worktrees/c380/Libration%20AI%20Platform/evals/statespec_shards.py:354) uses ordinary python -m unittest module loading, which does not apply that filter.

I measured discovery without executing the223 methods:

| Discovered class | Methods |
|---|---:|
| imported Confession | 53 |
| CorrectionDependency | 54, including53 inherited |
| imported Holds | 19 |
| imported HoldsReview | 29 |
| imported NoticeActionReview | 18 |
| NoticeLocks | 22, including18 inherited |
| ReviewLocks | 2 |
| Storage | 26 |
| Total | 223 |

The intended own population is26+2+4+1=33; the new module exposes190 additional methods. That expands gate work and reintroduces compatibility populations absent from the stated registered-method run. It does **not** falsify the precisely described80-method maker result, and I did not claim the223 methods fail. Before test integration, use module-qualified fixture imports and explicit fixture/helper reuse instead of exposing/importing or inheriting whole TestCase suites; then measure ordinary discovery against the intended population. Root has accepted this as a successor correction. Preserve current source/logs. No maker source was edited by this review.

**Storage semantics assessed.** [0126](/Users/deepankerseth/.codex/worktrees/c380/Libration%20AI%20Platform/exchange/terminal-hold-invariants-2026-09-15/guard-candidate/files/db/migrations/0126_committed_cards_keep_their_holds.sql:5) matches the existing formal predicates in packages/spine/statespec/explore.py:34,60,68: I1 applies to completed protect on every base; I5 applies to resolved/closed_unverified/closed_not_campus/merged; I6 applies only to active with completed protect. It does not expand in-flight beyond approved/dispatching/notice_active, turn draft/pending into holds, exempt reopened correction from I1, or apply I6 to reopened/pending-proof. Existing row-local overlay, verified-resolution, prior-terminal and stale CHECKs remain.

The three ALWAYS, initially deferred constraint triggers have no WHEN filter. They resolve old/new parent identities and query final stored state. The VOLATILE invoker validator takes the parent NO KEY UPDATE lock, then issues separate fresh READ COMMITTED queries; it does not acquire child row locks during evaluation. The same-parent commit gate prevents a concurrent child's final validation from passing that parent while another validator/parent writer owns it. Canonical UUID ordering is used for the complete supplied parent set. This does not claim arbitrary unsorted multicard DML or every unbuilt application performer is deadlock-free.

Missing parent visibility refuses. App-role context must match the named tenant; migration/bypass roles use explicit tenant/card predicates. No SECURITY DEFINER, new grants, exemption or new mutable state is introduced. The installation preflight excludes writes on the three participating tables and refuses violations rather than inventing a historical repair. Actual production legacy reconciliation and complete application lock-order qualification remain dependencies, as the README states.

**Action binding assessed.** [lock_hold_cards](/Users/deepankerseth/.codex/worktrees/c380/Libration%20AI%20Platform/exchange/terminal-hold-invariants-2026-09-15/guard-candidate/files/packages/spine/terminal_holds.py:7) requires an enclosing READ COMMITTED transaction and returns the fresh scalar tuple. Holds and notice review helpers include that tuple in the private HMAC basis after taking the parent lock and before same-cookie reauthentication. Public shapes and authority are unchanged. The selected HTTP wait witnesses confirm expiry after the newly introduced parent wait refuses both preparation and final acts. Changing resolve alone invalidates both Holds reviews; the direct tuple witness covers base/resolve/protect/overlay/prior_terminal/stale values and UUID normalization.

[The notice API catch](/Users/deepankerseth/.codex/worktrees/c380/Libration%20AI%20Platform/exchange/terminal-hold-invariants-2026-09-15/guard-candidate/files/packages/spine/api/console_api.py:1657) recognizes exactly card_hold_i1/i5/i6 and uses its existing reviewed refusal sentence. The return remains inside the transaction context: commit failure cancels the prospective success result. A real terminal-approval failure returned exactly409/APPROVAL_REFUSED, left the notice unsigned, and recorded no notice.approved event. A separate temporary test-only real CHECK on approvals produced500, not a mislabeled hold refusal, and likewise left no approval/event. That check was removed in the fictional database; no arbitrary replacement performer was used.

**Independent actual evidence:12 methods passed in48.021s.** Ten new challenges plus two unchanged maker post-wait methods rerun independently; fixture helpers and existing fake-data setup were reused. The counterexamples included:

- Protect completion wins versus a concurrently inserted approved notice: the late child fails specifically I6; notice and approval insert roll back.
- A new audience wins versus waiting protect completion: the waiter sees the committed hold, fails specifically I1, and leaves protect unchanged.
- A repaired final reopened state with an ended obligation permits a fresh approved notice; reterminalization fails I5 without a blanket reopened exception.
- Savepoint rollback does not leave a phantom deferred child hold.
- An actual spine_app write followed by changed tenant context fails at deferred commit and rolls back.
- Concurrent commits by two existing approval/FK holders complete without an upgrade deadlock.
- Exact parent tuple, transaction requirement, changed resolve review binding, actual parent-wait cookie expiry, named floor receipt rollback and unrelated CHECK distinction.

The run used Python3.12.14 and the pre-existing PostgreSQL18 image sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a, exact manifest overlay and126 public/candidate migrations. Worker4292 was absent before use, bound only to127.0.0.1:9793, capped at1GiB/2CPU/256PID and started with --pull=never plus an ownership label. Cleanup checked the label and removed the owned container/volumes; the worker was absent afterward. independent-tests.txt, run-bindings.json, probes.py, discovery.json and patch-verification.json preserve evidence and exact source bindings.

**Dependency honesty and limits.** The candidate does not qualify the current fresh-slot correction constructor, default-axis engine, task/flag reconciliation, complete terminal performers, merged-survivor transfers or legacy repair. Those gaps prevent standalone deployment; they do not require weakening these invariant predicates. The reopened/ended-anchor probe is a storage representation control, not an implemented harmed-person correction workflow or approval for outsider reach. I did not run all80 maker methods, all223 discovered methods, the full oracle, a browser, provider/network actions or clinical/real-data scenarios. The general application lock-order and historical dataset remain unqualified. No additional founder policy choice is implied by this review.

**Explicit local stop.** Only reviewer-one evidence/copies were written. Candidate, predecessor, actual product/canon, Git, protected/vault material and parked packages were untouched. The earlier suppression maker packet remains frozen. No deployment, landing or background continuation was armed.
