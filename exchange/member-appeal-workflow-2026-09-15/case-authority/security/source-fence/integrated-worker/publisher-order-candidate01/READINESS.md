# Independent readiness for the paired publisher-order runs

T0/off-cliff. Reviewer `/root/retention_schedule_review` made neither subjects,
tests nor launchers. No target import, SQL, test or Docker execution. Only this
report is written. Source basis is this directory's `SOURCE-REVIEW.md`, SHA256
`49998584a7c25355fda85767e92d88c559eb44f41e0b8f4942bf1c6fb4f8d149`,
including its final-binding addendum.

**READY for one baseline run followed by one separate cure run, sequentially,
each with a fresh owned database on loopback 9855.** Preserve every actual RED;
no expected failure exemption, source cure acceptance or landing is implied.

| Exact final input | SHA256 |
| --- | --- |
| publisher-order-baseline-rehearsal/run_db.py | `acd37fb26b9f1bb4738a7dbb50b29b40bed4eb6bec543b26c1d5c656d3499825` |
| baseline SELECTION.json | `cc622181e41008c3d4b50227a017587577560f2224da8fd6c2c6bab8e03ad487` |
| PREPARATION-v3-baseline.json | `9a6d2ae228580474f20a3e7ca607b3c7e4c16545ab8ffd21651f2190a8f5818b` |
| publisher-order-cure-rehearsal/run_db.py | `f69c7da3cc5a244a277a0538f03febc1d6512359211bd769e6bcf934596f1fe9` |
| cure SELECTION.json | `27df0479e9a78bbfff5b6bc25ff603f84d4fdf558bfdacb8939ca4e6e9b66772` |
| PREPARATION-v3-cure.json | `c532ac89f77b9509d20bd9a478ed73c0d18fb8b7d5d151a88883f856e6392458` |

I reused the already reviewed and actually exercised publisher lifecycle/runtime
basis, inspected the complete successor differences and both selections, and
materialized/rehashed 484 binding references to 223 unique paths. All launcher
functions are identical between the pair. Against the executed publisher-v2
launcher, only the binding function changes: the query-source reference is
renamed and the exact method count becomes eight. Other text changes are the
description and selection pin. The real-file loader, `main`, exact parent/child
extraction, result accounting and cleanup are unchanged.

Both actual selected maps contain 63 modules (61 product, human-v3 helper, test).
Their sole selected-module difference is fold: baseline
`5fb4da854c874d358a07299a61e9d512944b1479f625bf430344196b2693f8c7`
versus candidate `21c59e7467230273aaad0cd31fd1c734b3ac0312fa1ea733b622b924a235675e`.
Both use the identical test file
`b6d72743b1216d2bde14e0b9ed09a30c1d91cfe674d01a6c6125fc6b895b3d60`,
eight identical method IDs, actual helper, credentials and exactly the same
138 ordered SQL files. I reproduced both module-map digests and the unchanged
SQL digest, and checked the source METHODS constant against both inventories.
Runtime discovery must match exactly; inherited methods remain excluded.

The original 132-file base schema recipe, four existing schema additions and
two fixtures remain unchanged. The actual baseline/cure product-helper map
digests are `7c17e6f6259636c6a9ba734e0e7a3095ce57ae70301901101da5132070340a67`
and `e3587d8a062bc3e40911dc8a202addc4e93f8db51f93b5ef423d39e3fc232010`;
ordered SQL digest is
`5dbfe0a79ebc0ea539b9d7cff5164a8a634c7ae1d2be2abdb4d69a6710e857d4`.

The same hash-bound passed dependency preflight, isolated interpreter/import
gate, exact cached ARM image, no-pull/no-host-bind-mount launch, 1 GiB/two CPU/
256 PID limits, 360-second parent and 150-second child work deadlines apply.
Each fresh output directory and container is separately owned. Exact name/ID/
label checks, child reaping, removal and verified absence must complete before
reusing 9855 for the next run. The existing pre/post drift/cache checks, actual
origin/native observations and strict test-result accounting remain mandatory.
No new runtime package, provider action or broader native qualification is
introduced.

The same reviewed publisher/current-human guards and bounded real SQL jobs
apply to both tests. The changed B observation records an actual wait-chain
blocker, not universal row ownership. Actual no-deadlock, publication order,
current actor/clock and exact-effect assertions remain strict. No outcome is
presumed, no earlier pass replaces these runs, and no provider/send, signing,
checkpoint, recovery, parked-package or full-platform acceptance is admitted.
