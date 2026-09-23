# Independent review TWO — Dispatch owned tenant unit

2026-09-15; T0/off-cliff, exchange-only. **APPROVED within the exact three-target incremental review below. No material defect found.** I authored no admitted code in these three changed targets and neither reused `DispatchReview` method: the five-act roundtrip and the actual-card-lock expiry/live-seat control. My earlier deferred-approval regression remains unchanged in the tenant/session parent, outside this delta. This review does not approve that parent or the entire selected60 ancestry.

Exact subject:

| Artifact | SHA-256 |
| --- | --- |
| source-manifest.json, selected60 | `6e915a77f357fa886ecf929790d3ead7a4927bc8e570fff93a8ca15f840516d2` |
| candidate.patch, three targets | `20b6b6b4a5f5b4e75e69f4c18bba2f61967dbc31a083f645368805227df27d3e` |
| console_api.py | `d14d4c8a735b3ec817d271a31bfebff28f50dbef27b8d97b71eab450e0551e86` |
| test_console_dispatch.py | `7593774833249574d3ced1a4e189200563b6545fdb69c44da78b846a428a7ef9` |
| test_dispatch_transactions.py | `36c3a959483f370896c2ae9760757511063b922d069dc2f1d5e9033831526271` |

**Actual independent verification:** four methods passed, no errors/skips, 17.4024 seconds including runner cleanup. Three methods were independently conceived; one replays the maintained five-act control through the proposed one-slot pool harness. Fixture setup, store helpers and owner-instrumented pool are reused and disclosed; their origin does not make the three new counterexamples maker tests.

- A deferred constraint on the reassignment event raises actual SQLSTATE23514 only at COMMIT, after checking LOCAL tenant context. The HTTP result is500, with the exact unknown constraint observed. The old assignment row is restored byte-for-value, no replacement survives, and neither of the two new events survives. Removing this fictional test trigger lets the same reviewed intent return200, yielding two assignment rows, exactly two additional events, unchanged raw reason and correct human attribution. This is deliberately injected infrastructure failure, not a discovered production constraint or new business refusal.
- Page acknowledgment waits behind an actual campus-directory row update, verified with `pg_blocking_pids`. Advancing the controlled token clock during the wait produces401 and no acknowledgment. A current signed session can then complete the same reviewed intent with200; a duplicate returns409. This exercises the page branch and the later directory wait, beyond the maker's card-wait case.
- A rival-campus page produces flat404 for preparation and final confirmation without exposing its ID or changing its row. A wrong assignee's own-ack preparation returns403. A legitimate, reasoned on-behalf acknowledgment afterward returns200 with both actor and beneficiary correct.
- The maintained five-act roundtrip passes on one owned backend. It retains exact actor, proposal/reason and result assertions. This is compatibility replay, not independently authored new coverage.

The pool's postconditions verify IDLE and empty tenant/owner GUCs, current role `spine_app` with no SUPERUSER/BYPASSRLS, and all acting-review calls on the pool's one backend. It uses `SET ROLE spine_app`; it is not an actual production app login or a server transaction-pooler test. All282 recorded finite inputs remained unchanged. Worker4319/localhost9820 used the existing pinned PG18 image, no pull, 1GiB/2CPU/256PIDs, and label-checked removal with volumes; its absence is recorded.

**Source and lifecycle:** all60 selected hashes and the parent manifest match;57 Python files compile. The three-target patch reconstructs exact bytes with zero fuzz/offset. AST comparison establishes `_dispatch_review_or_act` as the sole production function changed. The fixture's original statements after `start_db()` move exactly into `prepare_dispatch_fixture`; all other original Dispatch test ASTs remain unchanged. Both owning classes start their database before using that helper. Actual normal discovery of precisely the two changed modules finds24 unique cases,21 original plus3 new. The existing collection and database-lifecycle checks pass when given only those two files. No repository-wide scanner or oracle ran.

**Semantics:** the existing owned connection now encloses review locks, post-lock cookie/directory reauthentication, domain savepoints, writes and COMMIT. The post-lock session guard uses that same connection. The lock order, five existing stores, reason/minute constraints, current actor/proposed-seat checks, commitments, result fields and event meanings are unchanged. Moving the existing exception mappings outside the complete unit includes failures on exit; unknown database errors still propagate and roll back. The independent reassignment probe confirms that the change does not convert unknown commit failure into apparent success or partial assignment history.

There is **no new diagnostic or user-facing literal** in this delta. The old403/404/409 mappings and text are reused with the same substantive rules; no new D10 wording or authority is being inferred. The helper's seven earlier diagnostics are inherited, not newly enacted here. I read and verified the25 bound maker evidence files; maker40/40 plus final3/3 are overlapping runs, not43 distinct final cases. The baseline409 comes from a test-installed owner assertion, not an established prior production409 or pool timeout. Its unreached wrong marker assertion is explicitly corrected in preserved baseline documentation.

Evidence in this reviewer directory:

| Artifact | SHA-256 |
| --- | --- |
| probes.py | `211ccb0d1eb16f33aa788bae3367a5d7d88d931a3958b24e2c452c8350da5d1b` |
| actual01/results.json | `d9fea4e7b5c07dc1822effd3f42353509f4c0be26ea91fcaa6f5a4150bf768d4` |
| actual01/tests.txt | `9eb1cd71550893589c20d269cd3f5c160f158da5958870df3cd471c025c8409c` |
| discovery.json | `3e8f2b08fe590b72de0d442c16c8f62d470e7247c972a9a043f6a06235093af8` |
| source-verification.json | `bfab87f6d97aed1d867d186ef36128f76f33ec90ba27f5d15420225427ed7c4f` |

Limits remain: historical127 component only; unmigrated reads/other API/worker units, full role/zone/officer access, the separately pending signed-UUID session cure, current migration qualification and actual server-pooler behavior are not qualified. These five human assignment/page acts are not provider sends. The strict dispatch wire/event P0, parked packages and founder-reserved enactment remain untouched. No full-platform, full-oracle, native-client or landing approval is supplied.

Bounded three-target approval; not a formal door or enactment.

Evidence-reading precision before final freeze: “read and verified the25 bound maker evidence files” above means all25 files were read mechanically for their digest checks; substantive inspection covered the named source, patches, README, probes and relevant captures. It does not claim a full substantive reading or independent replay of every maker artifact. The current final-verification.json supersedes the earlier draft binding of this report.
