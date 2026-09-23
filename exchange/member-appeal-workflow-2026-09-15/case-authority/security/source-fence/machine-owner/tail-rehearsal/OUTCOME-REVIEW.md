# Independent deterministic-tail outcome audit

2026-09-19 · `/root/runtime_preflight_review` · T0/off-cliff saved-evidence audit. I authored none of this runner, runtime implementation, subjects, tests or fixture. No rerun, target import, Docker, SQL, Git or source mutation occurred; only this report was written.

**The saved evidence supports a clean pass of the five exact reviewed deterministic-tail database tests. No material outcome inconsistency found.** The root reports consumed execution session `93339` exited 0; this independent audit examined the saved records, source bindings and transcript rather than rerunning it.

| Evidence | SHA-256 |
|---|---|
| `run01/parent-results.json` | `58fe2c314714cb767acd1b36f61f5d9ace49b0c4abf76cb3ab139bd1bb1e7c59` |
| `run01/child-results.json` | `bc66cad959fb87481b07b731cd4855a514fc7af9a1b7d12d8d19747420d5985e` |
| `run01/tests.txt` | `31847a6794858343b2ed5de02a09f84a39c8235d0bd6e42da736fc4eccc0999b` |
| Prior `READINESS-REVIEW.md` | `ebcb496120be03f0db8ccee7e423f696349218834f4c98b5f557e6d48691c84a` |

The transcript lists exactly the five selected `MachineTailContracts` methods, all `ok`, in 0.801 seconds. Child and parent both record success; failures, errors, skips, expected failures and unexpected successes are all zero. Parent elapsed time is 20.429750 seconds. The populated, zero-recipient, routing-exception, late/deferred-fault recovery and duplicate-concurrency tests are the unchanged reviewed tests; their exact fault prerequisites, real connection delegation and PostgreSQL blocker assertions remain in the bound source. This is no stronger than those assertions.

I independently compared all 133 applied SQL path/hash entries, in order, with the 132-source schema prefix plus unchanged tail fixture, rehashed them, and checked their 133 `psql -X ... ON_ERROR_STOP=1` command records: all exited 0. The only nonzero command results are the two expected initial `pg_isready` polls, followed by readiness success. No fixture fault, assertion or selected source was weakened between preparation and execution.

All 32 selected module origins exactly match their bound paths and hashes among the 404 recorded module origins. No unselected repository module name appears. All 369 observed runtime files independently rehashed unchanged. Twelve native images persist unchanged; the thirteenth is the selected actual Pydantic core. Input, runtime and startup-origin drift are empty; cache creation is false. The recorded runtime, helper prerequisite and frozen runner/selection agree with the readiness basis. Child terminal output is empty, and every parent-recorded output hash matches the actual saved file.

Both saved container inspections identify the same owned container `18ce371b39ae7bff9f14ea8a7e8e2ced30d70bdcb7791d7526d5415a4e6d6f30`, label `cf1b58d83c0f40e587fab3bc566f28c9`, exact cached ARM64/Linux image and sole `127.0.0.1:9847` binding. The child was spawned and reaped with exit 0. The exact-ID `rm -f -v` succeeded, and the final exact-name listing is empty. The parent records no interruption before its explicit finalization signal cutoff. These are consistent saved lifecycle observations, not a fresh Docker inspection.

The result establishes the bounded real-database tail behavior described in the readiness review. Synthetic structural claims and an administratively staged completion remain synthetic; no current-pass identity, model authenticity, public orchestration, provider behavior, waiting-clock operation, human responsibility, approval/send/reach, full tenant isolation, least privilege, uncertain-commit recovery, broader criteria completeness, proof folding or whole-platform acceptance follows. No landing or real-use authorization follows.
