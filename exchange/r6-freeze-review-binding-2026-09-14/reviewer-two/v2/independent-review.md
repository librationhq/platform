# Independent freeze core v2 recheck

2026-09-14. Reviewer two, delegated report-only T0/off-cliff; I authored neither the initial core nor root's v2 correction. **SAFE TO LAND within this explicitly bounded core review only.** This does not approve the composed freeze release, the separate posture cure, an actual landing, a door identity, or enactment.

The original refusal at `../independent-review.md` remains unchanged, SHA-256 `dca81308d45e167a96f6f596bd0dbdb93e2caae6c07dd951cb4f8609f68367c7`. Its uppercase failure capture and original tests are preserved. This successor establishes the narrow F1 cure on new bytes; it does not rewrite the predecessor verdict.

## Exact subject

| Artifact | SHA-256 |
|---|---|
| v2 cumulative 21-target candidate.patch | `2da52926728fad3a1dcb3a4af71406d1c1cf77728c19a242ee2a84881ae7480e` |
| core-v2-only.patch, two targets | `f2cd4137fdb06a77c2f5fb06ef266c04ebde72b74720ebafa202c7c4a9f2fc05` |
| v2 freeze-only.patch, cumulative from notice base | `19d1e375e0f4206c29441ea2580c385c19f661d53987e038c75295237674bc27` |
| v2 source-manifest.json | `f6bee08db51647e8c7009f497fb77af9ed4f1f29a9b5dee4d756184a190216e4` |
| v2 freeze_review.py | `5a78ff5faed0d233c0624a9e46812342e6621c3dea2270d6594518fd054793d8` |
| v2 test_freeze_review.py | `ed7af00b2720790336a3fc0cc020e3903d775a624cbbe07fa9557d4e6d20ee48` |
| Unchanged console_api.py | `6b963dfd1e44e6c4a4c00b7d6d9e4d8156802d72184964c86bfbb4ab46a86ddc` |
| v2 README.md | `220d91fd28b9773e33efe6fb063a90977ee8358f49d320724ddd289c1578f952` |
| Exact preceding freeze core patch | `0752a314671243cf0aa620ca05d2398266efa79a24340a527b2dc97333e93ed1` |
| Exact preceding notice server patch | `5275a42863a2b676c16e1c26a9c5126cf2e631067d0bae23f4a095dabbb27827` |

I inspected the actual two-file delta and final helper before the final maker README. Independent reconstruction from all three available bases—actual originals plus cumulative patch, frozen first core plus narrow v2 delta, and notice base plus cumulative freeze delta—reproduced all 21 final hashes. Exactly the helper and its regression test differ from the first core. The finite runtime/dependency checks were also repeated by my runner before the PostgreSQL run. `source-verification.json` records the complete source map and reconstructions. No result from root's 15-test suite or another reviewer substitutes for my checks.

## Cause and cure assessment

F1 is cured. The actual database episode tenant is compared as a UUID value against `UUID(tenant_id)` rather than comparing its canonical string spelling with the configured string. Only after that typed equality and all existing episode checks succeed does the result serialize `episode.tenant_id` using the exact reviewed configured spelling. This is a different representation of the verified same UUID, not an invented target or an unverified copied value.

The API, current actor, session token, raw reason, commitment generation, lock acquisition, version advance, episode count/scope/action/actor/reason/time checks, and transaction boundaries are unchanged. The cure preserves the full existing identity comparison; it does not normalize one field of that identity behind the operator's review. The initial report's broader suggestion to establish a canonical boundary is not required to cure this defect: the narrower typed-comparison correction avoids changing the existing identity and wire representation. Root's separately preserved first attempt is not part of this review subject.

No new material finding arose. A different database UUID still fails the receipt check. Changing configuration spelling does not silently migrate a live cookie or old review: with the old cookie it remains unauthorized, and after signing in under the new spelling the old review remains stale. This conservative identity behavior is inherited and not widened by v2.

## Independent verification

Command, from the repository root:

```
/private/tmp/libration-r6-py312-olh27u7l/bin/python exchange/r6-freeze-review-binding-2026-09-14/reviewer-two/v2/run.py --worker 4287
```

**7 tests passed in 16.405 seconds**, Python 3.12.14, existing local dependencies, real disposable PostgreSQL. One assigned container only: worker 4287, loopback 9788, label `r6-freeze-review-two`, existing pg18 image with no pull, 1 GB / 2 CPU / 256 PID bounds. The process exited 0 and its capture records label-checked removal and verified absence. No service remains owned by this review.

The seven methods are:

- The exact original uppercase acceptance probe, source copied byte-for-byte: sign-in/review now succeed and final returns 200; the actual campus row and one episode exist. It failed with final 500 against the predecessor.
- The four original control methods, source copied byte-for-byte: multi-episode first-insert rollback and retry across consumed sequence gaps; expired preparation/final requests receive 401 rather than private already-there details; a tenant-name change during first-insert wait invalidates review; and both scope writers remain blocked through the actual final's receipt/posture construction.
- New receipt-integrity fault probe for both freeze and lift: a narrowly wrapped cursor substitutes a genuinely different UUID into the actual just-read episode tuple, leaving the actual row and all other values intact. Both finalizations return 500 and roll back the real attempted act. Removing the injected fault lets the same still-current review succeed; the stored UUID, action, actor and raw reason match the exact receipt, and its tenant string matches the reviewed spelling. This tests defensive validation under an injected query-result inconsistency; it is not a claim that the normal tenant-filtered SQL returns another campus's row.
- New configuration-spelling boundary probe: prepare under lowercase, change configuration to uppercase. The old cookie returns 401; a newly signed-in current cookie with the old review returns 409 and creates no row. A fresh review has a different commitment and succeeds. The UUID equality cure has not silently weakened actor/session or stale-review checks.

The two-act fault method is one test, not two independent tests. The existing Starlette/httpx deprecation warning remains in the capture and did not fail execution; nothing was installed or changed to suppress it.

## Wording and authority

There is **no new product copy** in this delta. The first report's independent D10 classification of the existing new core mismatch sentence remains: “This review cannot be used for this campus send change. This attempt did not record a campus send change. Review it again before confirming.” It is maker-authored delegated routine recovery wording supported by attempt-local precondition checks and rollback, not a founder-authored policy or blanket claim about uncertain requests. The typed UUID correction changes none of its conditions. The selected D10/Q6 basis is not proof of enacted authority or a completed safeguard/door process.

## Composed-release limits remain

The preexisting nested posture attribution defect and standalone mixed-snapshot defect remain **release dependencies**. This core recheck has not inspected, integrated, accepted, or waived the separately moving posture/schema cure. Although the core's own final transaction protects relevant supported-writer fence values, its nested old posture reader is not thereby made a complete truthful standing-history representation.

No full oracle, real browser/client, ConsoleShell composition, assistive-technology qualification, navigation-surviving reconciliation, historical full-actor/review snapshot, global freeze control, two-human correction mechanism, provider deployment, real data, reserved enactment, or door identity was established. All earlier trust and lock boundaries remain: supported writers only; arbitrary DDL, direct fabricated episode writes and arbitrary multi-scope caller compositions are outside the guarantee. A current aggregate state is still not proof of an uncertain request's outcome.

Only this `reviewer-two/v2/` lane and assigned disposable database resources were written. Product/canon, Git/index/refs/remotes, protected scans, vault/hold-close material, parked packages, accounts and provider resources were not changed or advanced.

## Evidence and stop

`evidence-manifest.json` binds the exact own scripts, copied predecessor probes, measurements and capture. Key digests:

- Independent source/reconstruction verification: `1f1e472e4b14919f62378895e3283aeff11d886be237f58e429410980a32c010`.
- Original four-control probe source, unchanged: `b014a44706c574f25d272f5dd2260807fa728281075d2bf8f67655ea0a8f17e6`.
- Original uppercase failure probe source, unchanged: `87cf1fc134fad9337b0865709b78d1d8147adbb3790445f7d102286c61f5565b`.
- New v2 integrity/boundary probe source: `73a448f4ae84aae283226ead83e93edbed17b3563f50fd42d7fe3120ed17ddef`.
- Seven-test capture: `6e082141faddd8d1c715b957a96bd8efc94aa7d9f34c2a30315d3d0acb2fb9e9`.
- New integrity/boundary observations: `844f4aa0f7c6ebd69e537857775f88ba4b72734936c4a0c2971e73d90da58f95`.

Explicit stop: bounded core recheck and owned cleanup complete; predecessor refusal retained, no further action armed by this report. The following verdict applies only to the exact v2 core subject and named unchanged dependencies, subject to all stated composed-release limitations.

**SAFE TO LAND**
