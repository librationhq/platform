# Independent consolidated machine outcome audit

2026-09-19 · runtime_preflight_review · T0/off-cliff saved-evidence review.
I authored none of the selected subjects, tests, dependency selection or
launcher. Only this report was written. No target import, rerun, SQL, Docker
or live container inspection occurred.

**Confirmed: the six unchanged fictional journey tests pass against the new
61-module/137-SQL composition. No material evidence discrepancy found.** Root
reports consumed execution session 30900, exit 0; this audit independently checks
the saved records, not a second execution.

| Saved artifact | SHA-256 |
|---|---|
| run01/parent-results.json | `b601a5c2f381038f14ee3c6427806c54341359ebb098dcfe4234588e272d4486` |
| run01/child-results.json | `ea07d3638652070371cb6dc4cbdbc866d79df6bfb8a3de79301ba02778818c84` |
| run01/tests.txt | `48e10f92d6d05dba5e099002207a22878ed760825d3d663969a46a182867a2be` |
| run01/child-terminal.txt, empty | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

The full transcript names exactly the six selected methods, each `ok`, followed
by `Ran 6 tests in 9.055s` and `OK`. Child counts agree: six run, zero failures,
errors, skips, expected failures or unexpected successes. Both records report
passed true; child exit 0. Parent elapsed 30.275040s and child 10.148346s are within
the reviewed bounds. All parent output hashes match current files.

Runner `337ca8d5b52f23462745b3e5392577b9fa1fa4b05ceb2ce93b6e96c3418a6fd4`,
selection `de855a514a579914ebcc1dca9f3a003add95efcc50f7825f0926f94be766b277`,
base preparation and overlay still match readiness. All 62 selected origins
(61 actual product/package files plus test module) match actual final origins
and their source hashes, with no extra repository-namespace import. All 401
observed runtime files were independently rehashed; all 436 origin records
with files agree with those observations. The runtime's 279 bound files and
seven wheels also match; these populations overlap. Native images grow from
12 to 13 with only the required actual Pydantic core added, and every image
digest matches. Input/runtime/startup drift lists are empty; both cache flags
are false and cache directories remain absent.

All 137 recorded SQL sources match the exact prepared order/hashes: base 132,
four overlay additions, unchanged journey fixture. Exactly 137 corresponding
`psql -X ... ON_ERROR_STOP=1 -q` commands target the owned full container ID;
each returned 0 with empty stderr. The only nonzero command results are three
initial pg_isready return 2 observations, followed by readiness success.

Both saved inspections identify container
`ca4040f17fc20df69293959e122bfcc81a72b631ef028f93e84e5f7037d51c0d`,
owner label `6085937ad2a94ad8b74a2551d289994d`, the pinned image and sole
loopback binding 127.0.0.1:9848. Memory/CPU/PID bounds match; no host binds.
The record shows child reaped, no interruption, exact-ID removal exit 0, and
subsequent exact-name listing empty. Finalization cutoff is recorded. This
supports cleanup at that recorded point, not a new live census.

The pass covers these six assertions on the consolidated selection: actual
machine claims/draft completion without duplicate work; not-campus and slow
paths retaining human responsibility; genuine late/commit tail refusals
preserving pipeline completion; bounded recovery without replay or drafting;
and minimized prompt/recovery failure diagnostics. The model seam is scripted
fiction. Newly imported expiration, stale, dispatch, receipt and logger code
is not behaviorally qualified merely by loading successfully. This does not
establish whole heartbeat, human ratification, fold/checkpoint/proof, provider
identity/quality, outward delivery, production grants, retention, landing or
complete-platform acceptance. Earlier failed and passed journey runs remain
separate evidence; no failure was rewritten.

SIX CONSOLIDATED LOCAL JOURNEYS CONFIRMED — NO WHOLE-HEARTBEAT OR LANDING VERDICT
