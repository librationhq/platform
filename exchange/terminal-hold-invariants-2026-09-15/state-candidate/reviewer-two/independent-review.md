# Independent actual-state engine review

15 September 2026. **ACCEPT the bounded four-target engineering delta on the exact dependency set below.** No material runtime defect was established. This is T0/off-cliff evidence, not full terminal-workflow acceptance, safeguard enactment, deployment approval, or a `libration-door` identity. I authored none of the candidate bytes and did not consult the other current review.

## Exact subject and independent reconstruction

| Artifact | SHA-256 |
| --- | --- |
| README.md | `67fe85fdc8211ae0cf4ca28c00c96c8b1bf75a16632a5022a49b58a084b52a0b` |
| own-delta.patch, four targets | `8c22fc3be403db07394469a4c5dd85daf6c3d4e7fcf12ddc42b9aa3a80dfba77` |
| candidate.patch, 38 targets | `c4462c1c07093cafbb37168a7429b30b2032e0804751b1aa72b5e1c05b609adb` |
| source-manifest.json | `c7cfbd5115b9b2b1df9042c5fda0e3bdf32c8698800ce8b8645b243df53a79a8` |
| Maker verification.json | `58eb5e624bb884abd33f3fe0f1666e8495c7a8d7edaccecf6dd5d51dc9a7c21d` |
| Candidate route/apply.py | `e6f1e2d9ad3b8c63d9bf1e5401399b1dfa5283e74cd01e66da8d6b2272d92ac5` |

My runner verified all 38 candidate files and independently reconstructed both patches from the recorded actual originals, with zero fuzz and no offsets. It also verified the finite dependencies, 124 migration bootstrap entries, and 21 frozen original entries. `source-checks.json` records 194 distinct source paths/hashes. All 194, plus 13 actual Python modules imported by my run, still matched afterward. Ratify's AST excluding docstrings is unchanged. The two `test_route.py` edits adapt the private helper argument; their assertions survive.

This acceptance depends on the unchanged parent helper `f2f9c8b2afce08f984c1525cf26a880169f85fdbfaa9b0d35f3582601d7945df`, guard migration0126 `4c4717fae88d152fac2fafac5c9b09c1f5f9287fa4f17cbe8c85610ec217c044`, model `73ac43e65480e19d0a848cf74c8483bc8e898ef5aa2248a8a0592e4f17108742`, and exact Dispatch helper/API in the manifest. It is not an independent reapproval of every inherited feature in the cumulative patch.

## Findings and causal basis

`route/apply.py:76–101` reads the stored scalar axes and every visible audience/notice under the parent gate. Signed sparse audience indices are mapped densely; the original reference relationship survives. Tenant/card predicates bind all three reads, and a missing notice anchor refuses rather than disappearing. Missing and foreign parents receive the same flat refusal.

At `:53–73,122–154`, the nine implemented names have an explicit boundary. The actual model guard and effect run after the lock; expected axes are assertions, not substitute state. Unsupported effects refuse whole. Only model-produced base/resolve/protect values are persisted. Internal actions stage no literal; other actions admit only the existing refinement member. The surrounding transaction/savepoint contains state, implicated scope and staging failure. First/reratification choice remains the existing caller's responsibility; membership alone does not prove it.

The lock argument is coherent for the stated READ COMMITTED protocol. The engine takes no child row locks after its parent lock. Migration0126's child commit check must obtain that parent gate before a conflicting child edit can commit. An existing uncommitted child edit therefore neither forces the parent engine into reversed row-lock order nor becomes an unnoticed committed terminal hold. This depends on the existing guard and tenant visibility policy; arbitrary privileged DDL, policy changes, guard bypasses and unsupported isolation modes are not qualified.

I inspected actual assignment acknowledgment, work-order polling, verification and ratification callers. Their enclosing card locks are compatible with the nested engine. The exact Dispatch helper locks card/assignment/work-order/directory/campus inputs before `reauthorize()` (`dispatch_review.py:111–179`); its API keeps review verification and acknowledgment in the same outer transaction (`console_api.py:2493–2517`). The engine's additional parent request is reentrant on that path. My probe exercises the real helper/store with a fictional authority callback; it is **not** a cookie/HTTP/session-expiry test.

## Independent PostgreSQL evidence

**8/8 independently authored methods passed**, unittest body time **0.263s**, Python3.12.14 and existing PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`. This is not a performance/SLO measurement and excludes migration startup. No maker test methods were replayed.

- Own-transaction audience endings and notice rejection are loaded before disposition; signed minimum/maximum indices preserve exact references and nondefault scalar axes.
- JSON serialization failure after the UPDATE rolls back its savepoint; a subsequent real action in the outer transaction succeeds with exactly one event.
- A parent waiter sees a committed child ending, while other-card and other-tenant obligations do not contaminate it.
- An existing child UPDATE begins first; the parent terminal still completes without waiting on that row, and the incompatible child commit then rolls back.
- Two competing engines produce one committed transition/event and one post-wait expected-state refusal.
- Under `spine_app`, foreign and nonexistent cards receive identical refusals without state detail.
- Dispatch reauthorization runs only after the measured parent-lock wait; a refusal leaves assignment, state and acknowledgment staging unchanged.
- Current reviewed acknowledgment completes while another connection holds its existing audience row FOR UPDATE, with the exact predicted resolve state and preserved protect axis.

The assigned container `spine-intake-test-pg-4303` was absent at preflight, bound only to `127.0.0.1:9804`, and capped at 1GiB/2CPU/256PIDs with `--pull=never`. The only created container was removed with its volumes after checking label `actual-state-review-two-2026-09-15-4303`; final absence was verified. No other fixture was touched.

Two earlier non-product failures are retained: my initial finite-prefix validator omitted the manifest's public web/evidence originals and stopped before Docker; the corrected sandbox attempt then failed Docker inventory before creating a container. Only that harness validation was corrected. `run-first.py`, both attempt logs and the final successful log remain. Maker baseline clobbers and the maker's initial NULL-fixture assertion are separate unchanged evidence, not my results.

## Copy classification and limits

`copy-classification.json` binds all 12 ValueError occurrences through engine line154 to the exact source. The added unsupported-performer/effect, loaded-model-predicate, unreadable-parent/anchor, literal/internal-action, and expected-state/CAS diagnostics are routine implementation/refusal explanations under D10's selected boundary. They confer no new approval, terminal authority, protection guarantee or proof completion. D10's initial authority/guard enactment remains reserved; this classification does not enact it.

One inherited wording precision should remain visible: “something else has moved it” is used for an expected/found mismatch. The engine establishes the mismatch, not that the caller's expected state previously existed. The factual expected/found values are sound; that suffix must not be cited as transition-history evidence. A future routine wording cleanup can omit it without a new policy choice. This does not change the bounded runtime verdict.

Complete terminal/proof/reporting duties, correction-origin and ended-audience refinements, merged-survivor mapping, stale-task reconciliation and authorized handling of legacy violations remain **release dependencies**. No standalone guard, complete early-not-campus workflow, fold/seal proof, all-caller authorization qualification, full oracle, served-model or landing claim follows from these probes. No UI/provider/browser/service work ran. Writes were confined to this reviewer directory. Review stops here.

Evidence: `probes.py` `14075d02c987c4949950ea122f4b4138ea663cbaa79e34a3465a92a527f3dfb3`; `pg-owned.txt` `24c58d3b63d09bcc2f6fc58345bb09c3573f332a643fa4fc8342bcf5b75db0ea`; `pg-results.json` `1d21571942956435863212fccf5eb6b7407b64f748ad80bde26e3b8c5759f72f`; independent `verification.json` `44ac1844c6d80962772624f1039e6dafbef8b6bd7125b1ef2e8490b99d541966`.
