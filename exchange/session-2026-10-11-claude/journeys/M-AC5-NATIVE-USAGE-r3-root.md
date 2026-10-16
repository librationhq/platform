Root-authored private candidate report, saved 2026-10-16 21:40:00 IST.

Root maker — T2, off-cliff. New immutable round3-root package; all earlier candidates and failed evidence remain unchanged.

The independent 5215 round2 test run failed at one newly authored assertion: it demanded seven actual provider calls, but the unmodified circuit breaker correctly opened after two failures among four health samples. The fixed F012 scenario requires actual native refusal U2 and forged refusal U3 with healthy U1/U4; it does not require dispatch past that breaker.

Only that test method changes. It now requires exactly U1–U4 actual calls and, for U6–U8, typed breaker_open, degraded membership and persisted breaker_open with NULL tokens/latency. Existing native-vs-forged causes and measured token checks stay. All U5 structural no_recall_producer/no-token/no-latency and non-degraded assertions remain and must now actually execute. No production code or fixture semantics changes. No breaker bypass or injected health state.

Actual verification: positive four-file hashes; exact one-anchor replacement; changed-test AST parse; focused and full patch construction from the pinned MAIN public paths; final manifest hashes. No project imports, helpers or tests executed. Source candidates provider, pipeline and contracts retain their exact reviewed round2 bytes. Prior candidate successes remain evidence only at their exact source and test scope. This revised method and remaining regression modules require independent review and qualified execution. No acceptance or full AC-5 result is claimed.

Recorded stop: root-authored correction frozen for an independent reviewer. Runtime remains with 5211; no window, gate, publication or commit performed here.
