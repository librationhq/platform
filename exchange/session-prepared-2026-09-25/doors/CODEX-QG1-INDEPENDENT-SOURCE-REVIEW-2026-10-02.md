# QG-1 independent source review

**Verdict: the committed changes support the four protected-read guards and the bounded observed-session UI behavior at source level. One inherited refusal-contract defect remains open. Ordinary records and the full unit are not accepted by this review.**

T0/off cliff, read-only review of the existing T3 unit. I authored neither its product changes nor its witnesses. Requested GPT-6.1 Sol High; no serving-telemetry claim. No runtime, import, test execution, write or Git mutation occurred.

## 1. Revision and evidence identity

At the `2026-10-02 10:05:10 UTC` check:

- Candidate HEAD: `9af00f68464b22a6a066f31b8e5426199b9acdbc`.
- Independent witness predecessor: `438d4acfd2364fcbd132190d2e2e5a16bafa74b3`.
- C’s local `origin/main`: `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`.
- Candidate worktree clean; no fetch or current remote-state assertion.

Complete accepted plan/errata/recheck and maker/root-check records retained their previously verified identities. The complete review brief matched **8,666 bytes**, SHA256 `5e9be514271e42ca614e87ef5df9501e7461babdfb7a9cbf117d617fbbd1d20c`.

The four candidate source hashes match the committed manifest:

| Source | SHA256 |
|---|---|
| `packages/spine/api/app.py` | `bec586bfcfdfee4e46da3f53943efbf68b67b840a687845ff7c23bca3236134b` |
| `packages/spine/api/console_api.py` | `477a5509009f757c7c8a95ff0343760bc9c09f38f7509bba715843eb6ced23c7` |
| `web/src/console/ConsoleShell.tsx` | `903b73615113d07787108396f3109a2ce8574cb6f1f3c716be30fc2aff2841ab` |
| `packages/spine/tests/test_console_route_guard.py` | `9781be2ebeae43425328776846d52a80f2c616dcc284cb1d7096613d71d44459` |

Manifest: **2,748 bytes**, SHA256 `95d7a49f383eaf49e2a8c08af0388e9c04034e7455ffeb06758a545ad9d26541`.

Candidate diff: **9,249 bytes**, SHA256 `a1b4c61c978ad75d20270b88f65b17a5351228d19f536ad4d75f6b4165aecd3f`.

Eight separate witness files are byte-identical to `438…`. In the shared census file, bytes outside `_resolved` are identical: **36,446 bytes**, SHA256 `35f98626e33d93079e72199700a47a2fc585d8cc1afdd719cc8ee8245c9ac45b`.

## 2. Concrete finding

### P2 — inherited malformed message half raises before the flat refusal

In committed `packages/spine/api/session.py`:

- `_verify_token:327–330` splits an arbitrary two-part cookie into message and signature.
- At **336**, it evaluates `_sign(msg)` before entering the decoding `try` at **338**.
- `_sign:307` calls `msg.encode("ascii")`.

Consequently, a non-ASCII **message half** reaches an uncaught `UnicodeEncodeError` instead of `_verify_token` returning `None` and `require_operator:546–548` producing the flat 401.

This is a static exception-path finding. I did not invoke the function or observe an HTTP result. It occurs before directory resolution and protected readers; **no private-data disclosure is established**.

It is inherited: the candidate session module equals the prescribed main baseline, SHA256 `ab8445136da275c9b52d4a88192ecf3e5498cc37b89a1481b3138802ce532192`.

Existing witnesses do not cover this exact input:

- `test_session.py:240–253` tests a non-ASCII **signature**, with an ASCII message.
- `255–273` tests `oidc.ct_eq` directly.
- The new refusal matrix’s malformed case at **70** is `not-a-token`, which exits on part count.

The falsifiable consequence is that a two-part malformed input with non-ASCII in its message raises at `_sign`, rather than returning `None`. Exact engineering ownership remains for root adjudication; I established no already assigned owner or permanent witness for this edge.

## 3. Upheld source checks

### Protected server reads

The complete changed handlers declare the incumbent dependency before their protected body:

- `app.py:567–593` — queue.
- `app.py:596–629` — card evidence.
- `console_api.py:403–432` — send posture.
- `console_api.py:980–1011` — card notices.

Their tenant selection, reader calls, response models and notice-miss mapping remain unchanged. Authentication adds no caller-supplied identity authority.

The dependency resolves the signed cookie and active directory row. Foreign-tenant rejection occurs before its directory connection. Protected read connections are distinct from that directory lookup.

Static decorator/signature inspection identifies **18 console data/identity GETs** with the guard, including `whoami:697–704`. The exact public pairs remain:

```text
POST /api/console/session/login
POST /api/console/session/logout
GET /api/console/session/oidc/start
GET /api/console/session/oidc/callback
```

The census independently pins these four pairs and an empty docket at `test_console_route_guard.py:540–595`. This is source inspection, not a newly observed resolved route count.

The refusal matrix at `test_session.py:31–124` meaningfully distinguishes:

- Absent credentials across all 18 reads.
- Seven credential conditions across the four newly guarded reads.
- Expected directory lookup counts.
- Zero protected connections and reader invocations on refusal.
- Body/query identity forgery, successful authenticated controls and subsequent cookie removal.

The authenticated evidence, queue-shield, notice-miss and journey assertions retain substantive positive observations. They do not pass merely by returning empty results.

### Observed-session UI lifetime

Complete `ConsoleShell` inspection confirms:

- `SessionRead:77–83` admits children only for `in`.
- Its key binds tenant, operator, handle and optional card.
- Storm, CaseRoom and ThisSeat use the actual owner at **881–883**, **909–914** and **961–963**.
- Equivalent identity values preserve children; changed identity/card keys replace their context.
- Sign-in remains outside the private owner.

Actual effect cleanup in Storm, CaseRoom and ThisSeat rejects retired read successes/rejections. Cleanup **does not cancel the underlying fetch**.

Adjacent LateDisposition independently refuses private reads outside `in`, matches identity/card during rendering and ignores retired responses. It does not expose private facts merely because it is outside `SessionRead`.

The private rail’s identity-transition tests at `ConsoleShell.test.tsx:1260–1265` wrap the **whole shell in an outer owner**. They do not prove an internal `useSeat` refresh transition. Actual-router tests separately cover initial loading/out/error and ordinary sign-in.

No continuous expiry detection, general refresh-race repair or in-flight action cancellation is established.

### Census change

The complete instrument preserves occurrence/context handling, branch ancestry, duplicate rows, unknown remainder and existing exemption/docket controls. Exhaustion yields an explicit refusal rather than complete-green from partial reach.

The 10,000/256 settings remain provisional and unmeasured. They cannot interrupt nonreturning resolver code. F’s separate bypass verdict remains necessary.

## 4. Historical evidence correspondence

Every run-index digest matches its saved capture.

The first UI capture records **75 passes/one failure**, bound to shell hash `ff17543c…`: DRAFT text altered the exact sandbox sentence. The corrected capture records **76 passes**, bound to current shell hash `903b736…`, where DRAFT is a separate note at **744**. The witness file stayed unchanged.

Earlier Python captures bind unchanged Python bytes while carrying the earlier shell hash. They are not relabeled as tests of the corrected UI. Final type checking and corrected UI capture bind current source.

These remain historical maker results. The UI capture explicitly reports incomplete color-contrast judgment and simulated DOM limitations; it is not a visual browser acceptance.

## 5. Records, dependencies and remaining doors

The record write was rejected before process creation. Root subsequently reported founder **R234** authorizing B’s redispatched record work. No final committed record candidate was supplied for this review. **Record review remains unperformed**, including RED row/ID geometry, prefixes, settings, words and evidence-map claims.

Additional admitted dependencies inspected:

- `oidc.py::ct_eq`: SHA256 `2da5c13290a320587d0cc5972a6666d954282942981fe8334b8b22896c7e8134`.
- `tenancy.py::assert_session_tenant`: SHA256 `8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24`.
- Storm: `9725f333c8b0accff71accbcaeae3675a446cd80a34ce3554f8cecdc641b0cf9`.
- CaseRoom: `7697c8ae21ca4ea624b26bd5fef21c84942e71b4ee37ac7e3fc72aa4eb57c1d0`.
- LateDisposition: `affd9e9ef66d5f48ab3fe6eb91855cecb69f0fc53fc5d1fcedc4b55b08d954c2`.

Underlying reader/database enforcement, runtime framework resolution and applied schema remain outside this static verdict. Held inputs were not opened.

Full ordinary/unit, sabotage membership and restoration, bypass-runtime, design-rendering, physical binding, map generation, oracle/CI, stranger-clone and two-final-checker gates remain owed.

**Disclosure:** one inert session comparator used W’s fixed main object instead of C’s prescribed `origin/main` route. That comparator is excluded; the subsequent prescribed read independently established baseline equality. No refusal or write occurred in this review.

Cost remains paused. Worker219, Q33, stale bindings and every held-source/runtime boundary remain unchanged. **STOP for preservation and root adjudication.**