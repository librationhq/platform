Saved by root 2026-10-16T22:32:07.844438+05:30; complete returned text follows unchanged. Private campaign record.

Maker 5217 round 3 delivered a **static repair candidate for the five reviewed P1 findings**, ready for independent re-review. T2, off-cliff. **All observation/scoring tests and module execution remain UNRUN.** This is not component qualification, platform acceptance or completion of the prototype.

The registered brief matched SHA256 `0a6426aff21465dff04697743877d7d8ffa9e27d159c1ba0117e0eabdc6194ae`. Independent 5218's whole review was read and matched `99e88d988521c4d32a4500db4f335362b010b9eb8bc8e1e996e1a20bee5bd207`. Its refusal remains the current independent disposition until re-review.

Private branch `codex/grading-prototype` history is:

- Starting checkpoint: `f35b3c7b081fd365a6e0b6db48c168b16bf45571`
- Repair tests first: `4331fb9ed564ce8feb5de219432b2f8eb49647e5`
- Implementation: `c74c9787a37f017bdaf44a3f1e1903298f6a5e9f`

Before mutation, HEAD matched the required starting checkpoint. The tests-first commit modifies only `tests/test_observe.py` and `tests/test_score.py`, adding fifteen regression methods before implementation. Two further methods—metaclass/forged-snapshot admission and symmetric monotone-true reconciliation—were added during static review afterward. Three earlier scorer tests were updated to use applicable returned evidence or a valid ordinary fixture rather than treating pipeline-null evidence or a gate-invalid setup as a passing reference. All additions and adaptations are disclosed in SOURCE-PARITY.md. Existing configured Git identity and the established per-command disabled-hook private-commit convention were used; no configuration change, amend, reset, rebase, push or publication occurred.

The five implemented repair areas are:

1. **Admission before candidate methods.** Exact recursive plain-data screening now precedes observation and expectation discriminator/key/cause/kind/assertion comparisons. Subclasses, arbitrary mappings, non-string keys and proxy-wrapped custom mappings are rejected before their equality, hashing, string or iteration hooks can run. Type admission uses identity comparisons, including for supplied classes with custom metaclass equality. The owned immutable `FrozenMap` snapshot remains revalidatable and usable by the scorer; arbitrary `MappingProxyType` inputs are intentionally no longer accepted. Even forged snapshot storage is screened before mapping operations. Authored tripwire tests assert zero method calls; those assertions have not run.
2. **Returned/stored missing evidence.** Field unions replace intersection-only comparison. A one-sided field or step contributes `not_established`; differing observed values fail. Null returned claims are applicable only to successful `walk` results with route `continue`. Pipeline null, triage-walk null and unqualified worker omission remain `not_established`; a missing mandatory claims key is a schema error. Withheld prose is never filled with guessed nulls or empty values.
3. **Exact structural skip.** U5 requires the production pair `cause=not_dispatched` and `failure_kind=no_recall_producer`, together with an abstention. Wrong-cause and wrong-kind mutations are separate full-result regressions. The historical harness's weaker kind-only predicate is documented as a source gap.
4. **Publication source conflict preserved.** Production and historical-harness publication outcomes are computed separately. A real U2 dispatch failure may lawfully publish `not_dispatched` and degrade U2 while U5 remains structurally skipped; U5 alone cannot publish that cause. Production/harness disagreement contributes the named `source_conflict_u5_publication=not_established`. `ScoreResult.source_outcomes` retains both source-labelled Boolean family outcomes outside acceptance aggregation. No production, harness, floor or canon policy was selected or edited.
5. **Monotone tri-state reconciliation.** The required shield expectation admits exactly true, false, null or explicit `unchecked`. Null now asserts known no determination rather than skipping the check. Any observed true is conclusive despite another missing field. Without a true, missing applicable evidence stays unknown; complete negative evidence yields false; known all-abstained/proved-nonexecuted evidence yields null. Gating establishes that U4 did not run; an ungated missing U4 projection remains unknown. Field-level `expect_model` null still means unspecified and is documented separately.

Causal tests assert whole results for one-sided projections, explicit null/missing/empty distinctions, lawful versus inapplicable returned omission, wrong structural cause/kind, U2's real failure versus U5-only false publication, asserted null versus known false/true, all-abstained no determination, true from either input plus another missing field, false plus unknown and explicit unchecked. The U2 source-conflict vector explicitly expects production true, harness false and whole status `not_established`, with no unrelated failed check.

The ordinary fictional fixture supplies all eight step projections, separate stored run metadata and the seven expected broker-dispatched steps, excluding U5. The U2 dispatch-failure variant removes U2's broker dispatch and obligation while retaining its stored abstention/run record. The breaker-open U1 variant has no broker dispatch. These are source-derived PUBLIC TEST projections, not measured production observations or authenticated provenance.

The final diff modifies exactly five previously owned paths:

- [observe.py](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/isolated-grading-prototype/grading/observe.py)
- [score.py](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/isolated-grading-prototype/grading/score.py)
- [test_observe.py](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/isolated-grading-prototype/tests/test_observe.py)
- [test_score.py](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/isolated-grading-prototype/tests/test_score.py)
- [SOURCE-PARITY.md](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/isolated-grading-prototype/SOURCE-PARITY.md)

Scoped `git diff --exit-code` produced no differences for qualified contracts, basis, package initializer, contract/basis tests, all three earlier fixtures or the two round-2 public observation fixtures. Final own Git status contains only the parent's pre-existing `?? AUTHORIZATION.md`, untouched. No MAIN/canon/sister repository source was edited.

Actual static evidence: AST parsing succeeded for the four observation/scoring Python files; JSON syntax parsing succeeded for the two unchanged public fixtures; staged/unstaged whitespace checks were clean; Git history/tree/scope checks established the sequence and five-path diff; SHA256 measurements bind the brief, review, seven positive artifact paths, eight named public source files and full repair patch. Static AST enumeration counts **49 authored methods: 14 observation and 35 scorer**. This is a method count, not an execution or pass count. No qualified contract test was repeated.

The investigation skill's source-trace/root-cause/minimal-repair workflow was applied within the registered static-only limits. Runtime reproduction, skill helpers, scope-state writes, network research and telemetry were not run. Durable lessons and the five specific root causes are recorded in SOURCE-PARITY.md. Status is **DONE_WITH_CONCERNS for static preparation only**: the repair is not functionally verified.

Remaining obligations are independent static re-review and separately authorized serial execution, plus the existing production-origin/collector/role/custody, prompt-response-to-sealed-claim provenance, lawful prose recovery, complete consumer/composer/assertion mapping, rich confusion, scorer-to-witness integration, runner/broker/ledger/recovery/release/signing/verifier work. The publication conflict itself remains unresolved and blocks a component pass for that source-conflicting vector. Permanent platform acceptance remains `not_assessed`; real guest isolation, custody and provider trust remain **UNQUALIFIED**.

No project module import, test, project helper, Docker/process fixture, network/provider, installation, hidden material/storage, secret, real person-data authoring, spending, host change or publication occurred. No concealed release policy or new runtime interval was selected.

Durable evidence:

- [ARTIFACT-MANIFEST.json](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5217/round3/ARTIFACT-MANIFEST.json): exact commit identities, positive paths/bytes/hashes, source pins and review/brief bindings. SHA256 `c8c2f28cf5d5be7ea3652ed79c3c1af06610d4807ca5b90619f9c98fa6af8e31`.
- [REPAIR.patch](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5217/round3/REPAIR.patch): full five-path patch against f35b3c7. SHA256 `09e7bf2a39ea442274cda1d19ee832b0074093160be67bfe11ef28fdf827bf91`.
- This complete text is saved identically as [FINAL-TEXT.md](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5217/round3/FINAL-TEXT.md), without a self-hash.

Recorded stop: `c74c978` is delivered for independent re-review. All runtime remains UNRUN and belongs to the root or assigned qualified executor after review. No runtime, hidden or paid firing is armed.
