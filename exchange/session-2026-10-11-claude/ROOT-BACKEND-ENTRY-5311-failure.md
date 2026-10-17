# 5311 actual runtime STOP

T2 off-cliff; root sole executor. Recorded 2026-10-17T00:30:10.854808+00:00.

Actual entry-baseline quiet/load4.07 passed; work tool125, child1,10tests:7assertionFAIL,3pass,zeroERROR. Exactplan predicted6failures and refused7. Extra failure is test_new_cleanup_signal_remains_separate_from_original_work_cause at line142, because recorded outer_cleanup.pending_signals is empty. Fullraw shows six anticipated causal assertion failures too; no successful diagnostic verdict claimed. Final/native/resource397 allUNRUN. Root static tracing finds cleanup creates pending_signals=[] and separate cleanup_pending=[], so retain writes the latter but evidence record retains the former in both old5293 and new5311; this is a concrete hypothesis requiring independent source judgment/cure, not license to change expected failures.

All actual tool and complete raw/metadata reader envelopes are retained with start/end clocks. No returned runtime session remained. Outer direct child was reaped, direct group empty, no actual sent signal, timeout, cleanup/probe debt or later error; restored normal handlers. Injected inner failures are test data, not real resource actions. Frozen attempts stay unchanged. No next firing/retry automatically selected.

Evidence index covers 21 files. INDEX_SHA256: 17ea91cb77d9c90d147199dd8529e832013f322ae6828e058b69010d947dd12c. Independent actual evidence judgment remains owed.
