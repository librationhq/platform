# Independent Q5 unread-frame fixture correction review

2026-09-23 · `/root/whole_pass_independent_review` · T0/off-cliff, static-only. **APPROVED for a separately reviewed enabling successor and prospective bounded unit run.** No target import, SQL, tests, launcher or Docker execution occurred.

| Artifact | SHA-256 |
| --- | --- |
| `tests/test_evidence_unit_v3.py` | `7f875a03f43a67054c88b4f0169c8c082ad5f1fe225c38f6235210d6b2dbedd7` |
| `tests/evidence-unit-unread-error-v3.patch` | `c81b0f26cbd3d004e799d9ebe1a17563bb43f3eff9262568ab7d9523e6c36005` |
| `tests/UNIT-PREPARATION-v4.json` | `c257754f4dbee293610d7e323a64f658b56b76feb93ba2cf5395dfc1a1d366eb` |
| `run_db.py` | `a719e42ab9c575b5005f063f5feeafd7d05295406de601a66741f7b02b05e12f` |
| `SELECTION.json` | `5c48940ba97b5faf9ec63c5846eb5cd79f5e1f6a53dd1d43681823dc126c51ac` |
| `launcher.patch` | `9ced72299789c4eb0400544537c5ef7a700611711af726f2e209878b2ac6ee75` |

The preserved unit-v3 failure (`OUTCOME-run01.md`, `b69a908aee6e2beabb9d5c24bb46785f697a906744c904b73c7d8b1a69c636e4`) establishes the wrong expected error tuple. The selected client publishes actual frame 3's refusal, then its progress check raises the already selected first-progress timeout before any frame-4 read. The corrected helper now requires actual final frame 3 and `(first_progress, None)`. The final publication assertion demands exactly added frame count, stream bytes and refusal marker, explicitly excluding changed exit/error fields. The prior terminal and later observation remain distinct in time/facts while sharing the timeout outcome. No unread provider error is asserted.

The independent ordinary `error_refusal` dispatch and original transport-error/refusal cause-union assertions remain unchanged. Sixteen test-method ASTs, all other helpers and all other top-level ASTs are identical. The real publication barrier, exact-ID retries, actual folds, ACK relay and cleanup assertions are preserved. The correction changes neither product behavior nor a policy/qualification floor; it corrects the fixture to the observed and statically traced read order.

Both patches reproduce. I verified 569 structured reference occurrences across 295 paths, all 83 module ASTs, eleven empty packages, the unchanged 163-input SQL inventory and seventeen IDs. Only the test alias changes; module/SQL digests reproduce. Source08, Q5 candidate03, configuration, runtime, instrument contract and parent remain exact. The runner changes only its selector digest; all six operational functions and the remaining module AST are identical. Guards, actual fold scope, audits, clocks, 480/600 bounds and owned cleanup retain their prior review.

The prior combined readiness (`45f516047aca74afd0ab9c5c12118b65077026ac4636c606e05c2bea7f3c0035`) supplies unchanged scope and mechanism detail, with the incorrect frame-4 expectation explicitly superseded here and by the failed outcome. Execution remains disabled, review references are empty and no run directory exists. No concrete defect remains in this exact delta. All seventeen actual assertions, guards/origins and cleanup must pass before this unit cohort is qualified; prior sixteen passes are not a substitute for the corrected final method. Full Q5 integration, attempted-use production and responsible-human delivery remain outside this review.
