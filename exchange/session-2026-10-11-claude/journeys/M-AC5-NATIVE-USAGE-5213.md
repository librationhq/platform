Saved by the accountable hand, 2026-10-16. Verbatim returned agent report follows.

Maker 5213 — T2, off-cliff. Candidate complete for independent source review. **All runtime verification is UNRUN. No acceptance or ready-to-land claim.**

Artifacts under `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5213`:

- [Complete report](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5213/REPORT.md)
- [Candidate patch](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5213/candidate.patch)
- [Base/post hash manifest](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5213/MANIFEST.json)
- Three positive file copies under `candidate/`: `provider.py`, `pipeline.py`, `test_provider.py`.

Exact base: `f97e1c88b4b3584b5dadf40bdeb7f2a28b3dd5e4`.

Verified pin output:

```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  1_Vision.md
```

The registered brief, resolved round4 fixture and 5205 r3/r2 report digests matched. I read round4 DESIGN/DELTA, targeted native cases and accounting contracts, 5198’s whole reuse assessment, candidate ruling 307, relevant public architecture/AC5 sections and permitted source. Candidate ruling 307 was treated as a selected private instruction, never as already on MAIN.

The first root cause is that native Anthropic refusal metadata is discarded after successful transport. `message_delta.delta.stop_reason` does not reach validation. Empty refusal consequently becomes `invalid_output`; complete-looking claim JSON followed by native refusal could survive as a claim.

The candidate adds one provider-local reader for the exact native reason `refusal`. After transport successfully requires `message_stop`, it produces the existing typed `Abstained(cause="refusal")`, retaining usage and model in the unchanged four-field `CallResult`. It never searches model text for refusal. Usage-only deltas preserve the reason; a later explicit reason replaces it.

The existing parser already preserves typed `Abstained` while rejecting model-authored refusal dictionaries. Existing pipeline threading therefore needs no new metadata/result schema. HTTP failures, protocol errors, truncation and watchdog behavior retain their transport meaning. OpenAI-compatible factories and their `content_filter` distinction are unchanged. Native refusal follows the existing health rule for typed refusal; that rule was not redefined.

The second root cause is the missing-input estimation branch unconditionally replacing output usage. The candidate estimates output only when output usage is also absent. F007 retains actual output `3` while input is estimated and flagged. Actual zero remains actual. F002 remains `17 / None / tokens_estimated=false`. No estimator, second meter, schema or migration was added.

U5’s structural skip remains before admission/dispatch. It still contributes no provider call, latency, tokens, health sample or degraded cause.

Nine meaningful tests are prepared, all **UNRUN**:

- Native refusal preserves five wire metadata profiles: omitted usage/model, input-only, cumulative 17/7, output-only 3 and model-only.
- Native refusal overrides empty, incomplete and complete-looking claim text.
- Model-authored refusal and protocol-shaped JSON under ordinary `end_turn` remain `invalid_output`.
- Normal responses retain claim, cumulative usage and model.
- Actual HTTP503, in-band provider error and missing terminal retain failure meaning.
- Native refusal passes through the pipeline into triage and a flagged `3/3` ledger with actual model echo; U1 gates downstream rows.
- Accounting profiles retain actuals, unknowns and flags.
- Real U2 native refusal and forged U3 sibling remain distinct through pipeline/sealing, with separate 17/3 and 19/5 usage; U5 stays structural.
- A normal response with missing input usage retains actual output 3, isolating the accounting defect independently of refusal.

The existing single-shot local HTTP/SSE fake gained explicit event-list and HTTP-status inputs. Its defaults retain the previous two text deltas, timing and usage. Existing DB lifecycle support is reused.

Qualified red/green execution plan:

```text
python3 -m unittest packages.spine.tests.test_provider.ProviderAssemblyTest -v
python3 -m unittest packages.spine.tests.test_provider.ProviderTokenFlowTest -v
```

First stage candidate tests alone on exact MAIN. Predicted red outcomes: native tests fail their native-cause assertions; the normal missing-input test fails because actual output 3 seals as 0. Forgery, normal-response and transport controls should pass. These are predictions, not observations. Apply the two source edits and rerun identical targets, preserving both outputs.

After focused success, run the existing regression modules in one qualified process:

```text
python3 -m unittest packages.spine.tests.test_provider packages.spine.tests.test_client packages.spine.tests.test_pipeline packages.spine.tests.test_provider_health -v
```

Those DB fixtures start Docker and must wait for separately granted runtime ownership.

Actual verification performed:

- Three base files equal their exact MAIN blobs.
- All three candidate Python files parse with `ast.parse`.
- Existing test method names remain; nine methods were added.
- AST comparison confines provider changes to new `_anthropic_refused` and changed `make_anthropic_call`; pipeline changes affect only `_run_pass`.
- Existing text/usage assemblers, OpenAI factory and output-character estimator are AST-identical.
- `git apply --check candidate.patch` against exact MAIN exited 0.
- MAIN’s `git status --short` remained empty.

Artifact identities:

```text
candidate.patch
b118f11fb553af2213923bc9480c584dfc0f5e138327b6610d5240e9ec61ef4e

MANIFEST.json
fa9d0ea70aee5fca680fa3297bd99e3bc3d672ae739e072a5e293ed2ad4ea9df

REPORT.md
cc38fe8908f99e242ecf471d913af6b28366eebbd709e34e5cffc2fe65949ee9
```

Remaining limitations: completed calls without output usage may still receive a flagged zero output estimate; input-present/output-absent asymmetry and existing accounting races remain. `contracts.py`’s historical statement that native refusal has no producer becomes stale if this candidate lands; it was outside the permitted edit set and remains unchanged.

Reporter-facing emergency delivery, actual triage rank/order, authentic actionable operator Q, health histories, timings, resource/network shaping, recovery and the three 260-report runs remain unverified.

No runtime/project imports/helpers/tests, network, Docker, installation, live provider call, protected reads, source-tree edits, commits, merges, publication or subagents occurred.

**Recorded stop:** independent source review is next, followed by separately qualified red/green execution after runtime ownership permits it.
