# Independent reviewer two — response-integrity cure

2026-09-14. T0/off-cliff, report-only. I authored none of this candidate. I inspected the shared helper and adapter deltas before the maker's reasoning, then read the affected caller paths, tests and README. No material refusal found in the exact bounded cure below. This assessment is independent of the maker's reported 309 tests and is not an oracle, door, enactment or landing decision.

## Frozen subject

| Artifact | SHA-256 |
|---|---|
| README | `cb9b4c2d8d9c95d690e1b03c74ffd2fe5bac8e1c05b42bbad429dbb1c595ecb1` |
| Source manifest | `d5c2abd4bac7dcc924e252cea5d7a6615f957679dd15007d793f42bb8070afd7` |
| Dispatch cumulative patch | `e7244cc149d7a107514b37373cabcec827d7cc283d9659ed07e4047618744db4` |
| Dispatch delta | `727ed20b21eb52c33e09ea8a4434b4a0b947dd2e2d0177e07a5f6315e3f8b16f` |
| Contact cumulative patch | `9de1d9c6dfef4e556bd27eafeb99b1cf8144f33e86641923de22ef71aadaa09c` |
| Contact delta | `567d8c3902b0a350d2919485a6ec334d3f7d024f507f87d02e3bee86fea5b339` |
| Required shared response patch | `5a6c869553668d3b5c95a2f51987ee4047b4edce5f11c8704894b0bd301876f5` |
| New `actionResponse.ts` | `f248f5ded7020663985728f51b8c0beda14b54635df64c200a9049f9a0a5653d` |
| New helper test | `8744c29f3dd4d462b9373f4cb60b975d9ed1cc3b6e9573e7bb67b0aa73f4c28a` |
| Final `Dispatch.tsx` | `26e57206b7020d27954ae476d156875395efbf73937152ac644b39b48b29d77c` |
| Final `dispatchReview.ts` | `e8ee7747d3c302cdb9ca8c2148c8434756067acbffb1710b93239a544b435f7e` |
| Final `Escalations.tsx` | `5d2658c1a04580aa95a35a233e1e957625afe574720438da4104f931dae9f8d8` |

Both adapter patches require the separate shared response patch. They also rely on unchanged shared `ReviewConfirm.tsx` at `ea36ea82e30dc681d9ece82eee894f2640a28f2b00cdce1d7a0ee96ed5e272e1` and CSS at `f04a743e14ab2163ba16b7ee4e34e73fafbb64295b789cd11908c0b08f6dffe0`; this report does not silently make the adapter patches standalone.

I independently reconstructed cumulative and predecessor-delta compositions with `/usr/bin/patch` in two reviewer-owned directories. Both matched all eight manifest target hashes. The six named external dependency sources/copies also matched. The full measured map is `source-verification.json`, SHA-256 `8889bad47501389e196801307e692c0e7497056aa8f3cf7a4692656dd41b6a83`. Actual named originals were read/hashed but never written; no Git operation was used.

## Cause and cure assessment

The defect was classification: a nominal refusal status plus an arbitrary array, and in Contact even a null body, could produce a definite refusal. That released the retained uncertainty barrier and permitted another final request without establishing the first result. A fresh review did not supply missing outcome evidence.

The helper now requires a declared application status and visible textual detail, or status 422 with a nonempty list in which **every** issue has a nonempty path, valid path segments, and visible string `msg`/`type`. Boolean, negative, fractional, invisible, empty or object path segments do not qualify. Optional Pydantic issue metadata is admitted but not displayed. This is structural recognition of the declared response protocol, not proof that an arbitrary server claim is true.

The callers retain their own narrower status checks. Dispatch may recognize 403; Contact still may not. Thus a shared helper's union of statuses has not widened Contact authority. The generic validation-array messages are used only after successful classification. Unqualified bodies remain uncertain, preserving the existing synchronous and parent-held no-repeat barriers.

All five Dispatch final acts pass through the single changed `commit` classification branch. Its default outcome remains uncertain, success still uses the existing strict receipt validator, and a current 401 revokes the captured visit before body parsing. Dispatch preparation also uses the helper solely to decide whether to carry an existing textual detail; preparation never authorizes a final act.

Contact's changed final branch keeps its own status list and adds the missing validated-body check. Its transport and success handling are unchanged. It calls current-visit revocation immediately on a 401, before awaiting body JSON. Contact preparation and public read paths are unchanged in this narrow cure; no completion or reconciliation evidence is inferred from preparation. The change neither transforms an unknown result into success nor changes the business request payload, actor/review binding, expected success fields, or existing reason semantics.

I found no new interface copy in the deltas. The existing refusal, unknown, attribution and recovery sentences remain in place with stricter evidence requirements for the refusal branch. Under the selected D10 boundary this is a correction to truthful use of existing factual response wording, not new policy, safety instructions, authority or a founder-authored sentence. The shared validator is product response validation, not an oracle/checker exemption.

## Independent discriminating probes

Existing Node22 executable and local dependencies only; no installation, service, database or browser session. Reviewer assertions run against reconstructed exact sources using jsdom and fictional fetch responses. The small fixture helpers were extracted from existing candidate tests; the checks themselves are independently authored, and no maker test suite was imported or replayed.

```text
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node web/node_modules/vitest/vitest.mjs run --config exchange/r6-response-integrity-2026-09-14/reviewer-two/runtime/vitest.config.mjs --configLoader runner
```

**8/8 passed**, Vitest 4.1.10, total reported duration 1.46 s:

| Independent scenario | Result |
|---|---|
| Dispatch receives a structurally valid validation array at the wrong status, 409 | Unknown status displayed; Back does not unlock another preparation/final; one final POST. |
| Dispatch receives a 422 list combining a valid issue with an invisible-message issue | Entire list remains unknown; one final POST after dismissal. |
| Contact receives a visible 403 string | Remains unknown despite helper-level recognition; Contact status set stays narrower; one final POST. |
| Contact receives a valid issue array at 409 | Remains unknown and locked after Cancel; one final POST. |
| Contact receives a mixed 422 list whose second path contains boolean `true` | Remains unknown and locked; one final POST. |
| Both adapters receive valid nested-path 422 issues with input/ctx/url metadata | Existing generic refusal remains; fresh review is possible; raw input metadata is not rendered; no second final occurs merely by reopening review. |
| Current Contact 401 has a delayed body | Private member/reason context disappears and controls are removed before body settles. After focus moves to a separate recovery field, late body settlement cannot steal focus or restore controls. |
| Dispatch receives the same visible 403 class that Contact excludes | Proper definite refusal and fresh-review availability remain; one final POST. |

I also ran two of those exact probes against a separate reviewer-owned overlay containing the unchanged predecessor Dispatch/Contact runtime sources. The shared new helper could remain present but those old callers did not use it. The selected wrong-status 409-array probes **both failed**, with six unselected cases skipped, because the predecessor produced definite refusal rather than unknown. Their matching pass on the candidate shows the checks discriminate the changed behavior. The negative capture remains evidence; it is not a refusal of the cured bytes.

```text
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node web/node_modules/vitest/vitest.mjs run --config exchange/r6-response-integrity-2026-09-14/reviewer-two/negative-runtime/vitest.config.mjs --configLoader runner -t 'Dispatch preserves unknown status=409|Contact keeps its narrower boundary at status=409'
```

| Reviewer evidence | SHA-256 |
|---|---|
| `runtime/web/src/console/reviewer-two.test.tsx` | `c7e97baefb9369643a6f7c301dc041c13a9ae27611ba59983dc5ef6a01feb235` |
| `probe-results.txt` | `fd97b8c9c09fcf00f382e8ed959186438cd9215351d2ab95d0f8b3fa76b3b351` |
| `negative-results.txt` | `5049ddc14d1bf4104bb8e9efa0d2b5e43721f4519c75a1fb10d3bb20a12f67d4` |
| `prepare-runtime.py` | `7cce36286bff9e9e78c263296f6d49e7cc41a23447ee9a320d915c69c4537b81` |

The maker's 309-test and strict-TypeScript results were read as claims with their stated scope. I did not rerun that matrix or claim its results as my own. The finite independent tests supplement source review; they do not establish all browser timing, every possible response, or full-platform behavior.

## Limits and verdict

This review covers the helper plus the affected Dispatch/Contact paths and their exact composition dependencies. It does not review or accept a notice-client successor. My prior notice-client v3 refusal and its F1/F2 evidence remain preserved; incorporating this helper elsewhere requires checking that caller's actual bytes and behavior.

The earlier parent-lifetime memory, full-page navigation/reload and durable reconciliation gaps remain. No server business behavior, historical proof of the outer review, whole ConsoleShell identity flow, real browser/native accessibility, provider, delivery, production data, full oracle, protected scanner, adversarial pass, enactment or landing is established by this result. No new service was started; all writes stayed under this reviewer directory. Product/canon, Git/index/refs/remotes, protected/vault/parked material, secrets and external systems were untouched.

**Bounded verdict for the exact response-integrity candidate and dependencies above: SAFE TO LAND**
