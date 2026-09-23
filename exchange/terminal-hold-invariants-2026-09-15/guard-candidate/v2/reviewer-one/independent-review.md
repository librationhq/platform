# Independent recheck — terminal guard discovery cure

2026-09-15. **T0/off-cliff/report-only. Bounded approval: v2 resolves my v1 P2 test-discovery finding.** No remaining material correction was found in this one-file successor. This verdict covers the test integration delta; it is not a fresh runtime, deployment, full-oracle or door-identity approval. The predecessor review and its limitations remain unchanged.

Exact reviewed bindings:

- Cumulative34 patch: `a376e07e8c4c6a19d0fe872e1260b7016f53c8e697f93aeafe61354b1a09c306`.
- One-target delta: `6e81fd2cf3c3d0922c1b80712a4730f148b266d09aa74f48ed0f981f2d0b682d`.
- Source manifest: `d18664ea7d0f388fcf9160d8bf95cb6da8ec2f8e6f4ee95a479fc86e17475c87`.
- README: `306629e7d713d99496aa25fd2132abc8b922234e42c63d1c4219ab268d61148e`.
- Test source: `f47db5ada605716ee67a8c74a26b416e912e2d6079a1abad2c5028cdb5fab880`.

My own checker, using Python3.12.14 and an independent finite import overlay, measured ordinary `TestLoader.loadTestsFromName` and exact-file `TestLoader.discover`. Both select exactly **33 unique intended methods**, with no missing or additional cases: Storage26, ReviewLocks2, NoticeLocks4 and CorrectionDependency1. Ordinary loading of the preserved v1 module still selects223, including the190 unwanted cases. No test method, class fixture, database, Docker or network operation was executed; the checker blocked those runtime boundaries and recorded zero attempted calls.

The [module imports](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/terminal-hold-invariants-2026-09-15/guard-candidate/v2/files/packages/spine/tests/test_terminal_holds.py:6>) no longer expose imported TestCase classes. [NoticeLocks](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/terminal-hold-invariants-2026-09-15/guard-candidate/v2/files/packages/spine/tests/test_terminal_holds.py:341>) and [CorrectionDependency](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/terminal-hold-invariants-2026-09-15/guard-candidate/v2/files/packages/spine/tests/test_terminal_holds.py:391>) inherit only unittest.TestCase. Borrowed helper/setup functions are the same function objects as before; classmethod functions are unchanged and bind to the new test class. The correction fixture retains its zero-initialized per-class counter. The transitive direct self-method inventory found no omitted callable helper.

All33 test names are preserved. Thirty-two bodies are fully AST-identical; the [legacy test](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/terminal-hold-invariants-2026-09-15/guard-candidate/v2/files/packages/spine/tests/test_terminal_holds.py:301>) changes only its first assignment to select the exact0126 filename from db_util.MIGRATIONS. Its remaining statements and assertions are AST-identical. The selected migration is unique and matches the frozen0126 hash. I independently reconstructed the cumulative34 outputs and narrow one-file output in finite exchange copies; every output matches its manifest, and the other33 source targets are unchanged.

I inspected the maker's preserved initial failure and final evidence. The initial lifetime assertion produced three setup errors after seven executed methods. The unchanged Holds teardown closes its connections without calling stop_db; the corrected runner accounts for that established behavior and label-checks cleanup before restarting. The final maker capture reports80 passing methods in115.193s,80 unique IDs and six completed fixture lifetimes. That is **maker PG evidence**, not my rerun; it does not turn the initial capture green. The discovery defect is settled by the independent checks above without repeating unchanged database behavior.

Evidence: `check_discovery.py`, `check-output.txt`, `results.json`, and the two patch reconstruction logs. The current correction constructor, actual-axis preservation, task/flag reconciliation, complete terminal performers and legacy reconciliation remain unqualified dependencies; this correction neither solves them nor weakens the guards to avoid them. No standalone-deployment claim is approved.

Explicit stop: only this reviewer-one directory was written. Maker/v1 source and evidence, actual product/canon, Git, protected/vault material and parked packages were untouched. No PG worker was started or left running by this recheck.
