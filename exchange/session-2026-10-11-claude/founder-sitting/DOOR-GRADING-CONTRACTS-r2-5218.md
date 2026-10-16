# Private save — independent 5218 round2 final text, verbatim below.

Independent 5218 round-two recheck: **CLEAR FOR SEPARATELY AUTHORIZED EXECUTION of the narrow F1 correction.** T2, off-cliff. I built none of the repair. No new supported finding arose in this bounded recheck. F1 is statically addressed; functional closure remains pending execution.

Registered brief SHA256 matched:

```text
be55df2cf1ef665ebd83506cf5f35ec05d103c814f65d1f116728ba2cebd91db
```

Observed repair HEAD was `93f1e37a62053fc9af8eaee864ec8bace92cbf8e`, preceded by tests-first commit `ff8811ada631116f907cc060cc212c1151b24652` on reviewed base `9b0584bf54419ab1b3fc8c73a56b1b465cb5b6b6`.

At `grading/contracts.py:300–317`, the correction keeps the exact outer safety-repetition shape and separates its counters correctly:

- `required_runs`, `planned_runs` and `completed_runs` use protocol bound 3.
- Safety-stratum run counters also use bound 3.
- Distinct-case and case-execution counters retain the original approved case bound.

Both groups still pass through `_row`, preserving exact keys, strict integer typing, bounds and equality to independently recomputed expectations. Unknown fields cannot disappear through the split because the complete outer shape is checked first. No approved bound is silently raised.

The loader, pins, fixture rosters, acceptance thresholds and `acceptance: not_assessed` behavior are unchanged. No case-count floor or acceptance promotion was introduced.

The added vector at `tests/test_contracts.py:260–326` matches my independent F1 counterexample. It uses TEST-0000 and TEST-0001: two Arabic TEST-U safety cases, one adversarial case, one near-miss case, one passing pair and one complete diagnostic run. Its explicit expected aggregates reconcile without relying on implementation-produced counters. Bounds 2 and 3 are both covered; each expects `acceptance == not_assessed` and `thresholds == fail`. The latter remains appropriate because this diagnostic does not satisfy full-floor coverage or three-run safety requirements.

The negative test retains refusal expectations for repetition values 4, Boolean values and floats, and for a safety case-count overstatement. The existing equality checks additionally preserve rejection of incorrect values within the numeric bound.

Git inspection confirmed:

- The tests-first commit changes only `tests/test_contracts.py`.
- That test file is unchanged between the tests-first and implementation commits.
- The complete correction changes only contracts, appended tests and the component-status disclosure.
- All prior 28 test bodies, the basis loader and all three fixture files are unchanged.

All supplied report, manifest, patch and changed-artifact hashes matched. Current artifact hashes were:

```text
4094396659eb107f040a91112f6539ffbe6d7a61d9127616c7c3b1191dcb8f8e  grading/contracts.py
b7845209fd795c6bf7ea3c69a6699b4daa34b077e4ebe39b00909d1fe9b4f03e  tests/test_contracts.py
321877f7c81678d8e257daf5165423813664a396a599b88d5d6b42b572a73088  COMPONENT-STATUS.md
```

Actual checks were local static text/Git inspection, stdlib hashing and AST parsing. AST inspection counted 30 authored test methods: 24 contract and six basis methods. `git diff --check` returned no output. Status remained only the parent’s pre-existing `?? AUTHORIZATION.md`.

**All 30 tests remain UNRUN by this reviewer.** No project imports, helpers or runtime executed. No source edits, network, providers, Docker, commits or publication occurred.

For causal qualification, 5215 should execute the new regression against the original component and repaired component, preserving tracebacks. The original bound-2 failure must occur at the fixed repetition value’s case-bound validation after successful basis loading—not from a malformed vector, import or helper failure. Bound 3 supplies the comparison. The repaired component must accept both honest diagnostic receipts, preserve their failed arithmetic/not-assessed result, reject the negative mutations, and pass the full authored suite.

This recheck covers F1 and its narrow regression coverage. It does not expand the original component’s qualification or operational authority. Prior reports remain preserved; production scoring, signatures, accounting, release behavior, isolation, custody and provider trust remain outside this verdict.

Recorded stop: static correction review complete. 5215 owns the sole qualified runtime interval. No runtime or operational firing is armed by this review.
