# Private save — independent 5216 round3 final text verbatim below.

Independent reviewer 5216, round three — T2, off-cliff, static-only.

**R2-1 is corrected. R2-2’s exact examples are corrected, but one P2 temporal-ordering defect remains. I do not clear the common core yet.** NOT_READY remains unconditional; no acceptance escape was established.

The registered brief matched:

```text
38ef92b43609e2e102c079fcc3d99b3f337987993804f43c69daf37467ee9f03
```

Report, manifest, focused patch, instrument, tests and fixture matched all supplied pins. The saved round-two review matched `f02e8c15…fbcbc07b`. The fixture compares byte-identical to round two.

**R2-1 — closed statically.** The global reference traversal is removed. Consumed IDs now come from actual receipt, snapshot state/cause and `_row260.event()` consumers. Extra counted-row `state_id`, receipt `evidence_ids` and registry aliases cannot adopt the known-health counterexamples. The two new tests assert the specific unreferenced-event reason using the unchanged `_run` envelope.

**R2-2 — partially closed.** Each snapshot selects its own owned state. Source/provider joins and conservative state/cause timing reject the prior future-fact examples. One owner can now retain ordinary-to-native-refusal and degradation transitions. Registry aliases no longer impose final state on earlier observations.

**R3-1 — P2: equal-time conflicting states bypass ambiguity and supersession checks.**

In round-three `candidate/evals/ac5_campaign.py:847–855`, another state enters the supersession/overlap checks only when:

```python
newer["t"] > state["t"]
```

Distinct conflicting reads with equal nominal timestamps are therefore ignored, including when their uncertainty leaves their causal order unproved.

Falsifiable witness using the authored ordinary transition control:

1. Create `_transition(run, "AC5-O060", False)`.
2. Set both returned state records to `t=4.0`, `uncertainty_s=0.01`.
3. Retain the first state’s `degraded=False`, second state’s `degraded=True`, their respective snapshot selections, and Q times 4.5/5.5.

Both states are consumed by actual frames. Each selected state precedes its Q conservatively, and each frame matches its selected fields. But neither conflicting state satisfies the strict nominal-time comparison, so neither supersession nor ambiguous-transition reason is emitted. The source trace predicts common-core acceptance of an unproved state order; this was **not executed**.

Require a source-grounded causal/version order, or refuse conflicting reads whose ordering remains ambiguous. Do not manufacture order from IDs or ledger position. Add this tied-clock negative witness alongside the existing disjoint-time transition positives.

**Preservation and tests**

The prior global inversion, routed-health/re-trip, snapshot identity, cross-report call identity and actual-DAG/U5 checks remain present. No regression in those exact fixes was established within this bounded recheck.

Text comparisons confirmed the inherited tests, `_run`, and all thirty prior pure test bodies remain unchanged. `_peer` adds observation-specific references while retaining old aliases as compatibility metadata.

I read all ten new tests. The wrong-slot, future-state/cause, wrong-owner/provider and missing-reference negatives generally isolate their intended reasons with round-two-compatible inputs. The transition positives properly exercise the former overrejection. The superseded-state test uses an increasing timestamp and does not cover R3-1.

For 5215’s qualification, retain detector-specific old-source/new-source results. Distinguish old-source transition/envelope incompatibility from a causal detector red. Add the tied/uncertain-state witness, demonstrate its specific failure before correction, then verify corrected refusal plus lawful transition controls. No test execution is claimed here.

**Limits and recorded stop**

I read the new report/manifest whole, focused patch whole, complete touched functions and changed tests. I performed no broader product or whole-population semantic audit.

All forty authored pure tests remain UNRUN in this review. All260 semantic bindings, real producers, operator Q/action/paging, clock/resource/network/cadence integration and three counted runs remain unfinished. Synthetic evidence establishes no measured timing or acceptance.

For this round, **5215 owns sole qualified runtime**. The maker’s root-runtime-owner statement is historical; its report remains unchanged.

No imports, helpers, tests, runtime, Docker, network, edits, commits, publication or subagents were used.

Recorded stop: round-three static recheck complete; R3-1 correction and 5215’s qualified checks are next. **No acceptance signature.**
