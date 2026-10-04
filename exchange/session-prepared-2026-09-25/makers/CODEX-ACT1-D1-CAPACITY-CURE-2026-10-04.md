# ACT1 D1 — finite capacity cure maker handback

T2 fictional apparatus, off activation cliff. D authored this correction under `briefs/CODEX-ACT1-D1-CAPACITY-CURE-2026-10-04.md` (6148 bytes; SHA256 `115d5cac5ef6b263625fa718693390e1f5acdd90537ff522419c2b8453195a51`). This is a source freeze for a different checker and root, not self-acceptance or native evidence. All ten selectors and 47 contexts remain UNRUN.

## Frozen changes

The assigned worktree remains on `codex/act1-consent-completion-20261004`, HEAD `c6297f32da78781be19946ffc97b98d7c00aad98`, committed tree `e8efe1fb1b5cae2383b1ad9d4f8f323a830e034b`. Original history is intact. Exactly five existing support files are modified and uncommitted; the index is empty. The three witness files are byte-identical to that commit. Root will commit an accepted correction; D has made no Git mutation.

Paths below are relative to `source/act1-sender-consent-completion-native-2026-10-04/`.

| File | Bytes | SHA256 |
| --- | ---: | --- |
| fixture.py | 32786 | `3922e76e940c880a1714f03e88ecf07b320cbc7620cbac0cdf83f8be7dea0e06` |
| case_caller.py | 59645 | `5d7231b71b1287f4f24e59485fc98db38f0275d9f3d3a4223a208d363b5bd118` |
| operate.py | 55902 | `d86b4523a4958b2caa92bca77b93d5cd43c7f2633295031230b4728ebad67370` |
| HANDOFF.md | 9559 | `5b2dd6f49919ee94af3f54af96cf40a6ebae48abb664dc5ab3ae2125a9eb0fc9` |
| MANIFEST.json | 43849 | `80f43813760c120c2c444fa2266a60906b59f85f961a0bd827a9d9df14ab224a` |

The original support HANDOFF's complete 7156-byte prefix is preserved, followed by a 2403-byte correction. The manifest retains the original five-file identities in its correction history, updates four output pins and the fixture input, and states the new capacity contract. Original full manifest bytes remain in committed history. Witness code, manifest and handoff are unchanged; no witness pin propagation was needed.

## Exact capacity and preallocation contract

The immutable context/handle contract has a maximum of 12 campuses and ten nonprivileged runtime handles per campus: 120 simultaneous runtime connections. One creator remains open, conservatively charged against ordinary capacity. Required usable slots are therefore 121. The fixture selects `max_connections=124`, `superuser_reserved_connections=3`, and `reserved_connections=0`: 124 minus the two reserved pools equals 121. These are provisional, unmeasured fixture values selected to satisfy that arithmetic; they select no platform or real-campus capacity floor. Root owns their ordinary registration and later invocation acceptance.

`fixture.py:21` declares the exact settings. New `connection_capacity` at line329 checks actual PreparedSources, creator, owner/database and selector/context membership, then queries the same owner connection for effective PostgreSQL version, all three settings, creator PID and the count of client backends. It requires PostgreSQL18, exact effective settings, internally consistent maximum demand, exactly one current client backend and sufficient usable/headroom slots for the selected context. Reserved slots are excluded rather than used to seat runtime principals. This query makes no new connection.

The returned receipt retains declared/effective operands, all context counts, maximum and selected demand, reserved-slot calculation, observed occupancy, creator/database identity and actual observation clocks. `case_caller.py:349–352` stores that receipt before deciding admission, and before seating_attempted, runtime role creation, eager connection allocation or case execution. A REFUSED receipt raises the fixed capacity-precondition error through the existing apparatus classification; no test runs and it is neither a behavioral red nor a pass. A native query exception remains apparatus failure under the existing complete error/cleanup path.

`operate.py:25,540,557–559` declares the identical settings, retains them in each case result and passes the three explicit PostgreSQL startup parameters before the unchanged timeout parameters. The controller CALLER_PIN and both closed fixture-input tuples match actual successor bytes. Effective settings are still owed from a future run; startup argv alone is not proof.

No principal, grant, isolation, native PID comparison, race schedule, wait bound, stream cap, retry, image, resource name/port, cluster count, test selector, classification, codec or nonce/CID cleanup mechanism was redesigned. No runtime privileged-slot bypass was added.

## Inert verification actually performed

Stdlib AST parsing and compile-to-code checks passed for all three Python files without importing them or writing bytecode. Complete old callable AST comparison found only caller `main` and controller `run_case` changed; fixture added only `connection_capacity` and removed or changed no prior callable. All other old literals are equal except necessary INPUTS/CALLER_PIN propagation. Witness bytes are exactly unchanged. Ten selectors, 47 contexts, ten handles and the maximum12 arithmetic remain exact.

All 40 closed input tuples match the manifest; the only input identity change is fixture.py. The 158-file graph, 128 migration bindings, nine overlays and eight codec record_fields are unchanged. All four manifest output pins match actual files; controller CALLER_PIN is exact; fixture/controller/manifest settings agree. Static ordering confirms receipt capture before refusal, before seating_attempted, before eager allocation and before case.run. The complete changed-callable/diff comparison was read. Diffstat is five files, 135 insertions and 16 deletions. Actual status contains only the five modified support paths listed above; HEAD is unchanged and staged diff is empty.

Two earlier inert authoring attempts (`445c2d`, `db6458`) raised AssertionError before any write because the insertion needle also matched FIRST_WITNESS. Direct comparison confirmed all originals unchanged. Narrowing the needle to the WITNESS line corrected authoring; write `cf0876` used upfront scoped escalation and exited0. These were authoring assertions, not harness refusals or native failures. No test, subject import, connection, SQL, Docker, process/socket observation, acquisition or network operation was performed.

## Remaining obligations

Different source review and root acceptance of these actual bytes come first. Registration of the new fixture settings, accepted eight-file installation and exact final invocation/source admission, exclusive resource reservation, once-only dispatch, effective server/occupancy receipt and actual 121-slot seating are all separate and UNRUN. No exhaustion or successful configuration is claimed. Native errors and incomplete cleanup must retain their existing apparatus classifications. Actual result and custody require a different checker.

The original source review `doors/CODEX-ACT1-D1-COMPLETE-SOURCE-INDEPENDENT-DOOR-2026-10-04.md` (15052 bytes; SHA256 `f695cf92f6fe82851dd66d6f0498d38a632d47c5a6a45d75394c2d0fe734d279`) remains evidence about the original subject, not acceptance of D's correction. Broader sender S/pool/caller/SEC7b, migration/landing gates and stranger obligations remain open at their existing scopes. All unrelated holds survive. Frozen for different review; no further edits or execution are armed by this handback.
