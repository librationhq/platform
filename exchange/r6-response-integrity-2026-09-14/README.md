# Response integrity — Dispatch and contact candidate

T0/off-cliff exchange-only maker preparation. Product implications concern governed named acts and require appropriate independent review; this packet supplies no approval verdict, gate, enactment or landing. All fictional tests use existing local dependencies. Actual product/canon/Git state, notice-client source, shared ReviewConfirm/CSS, server, protected material and parked packages are unchanged.

The frozen Dispatch and contact candidates trusted a status code plus an arbitrary error body too readily. Three failing-before cases demonstrate **two actual final POSTs** after malformed errors: Dispatch accepted `422 {detail:[{}]}`, and contact accepted both that array and `422 null`. A fresh review did not resolve the first unknown attempt. Parent retention and server CAS cannot justify permitting a second intended act on that evidence.

The finite shared `actionResponse.ts` now recognizes only visible string detail on a declared application status; an issue array is admitted only at **422**, must be nonempty, and every issue needs a nonempty path of visible string or nonnegative safe-integer segments plus visible `msg` and `type`. Optional actual Pydantic metadata can remain in the received object; the validator neither mutates nor renders it. Empty, arbitrary, mixed, malformed or wrong-status arrays remain unknown. Callers keep their own status sets: Dispatch includes 403; contact does not. Current 401 revocation still happens immediately, before body parsing/validation.

All five Dispatch final acts and contact close now use that classification. Dispatch preparation reuses the same helper for its existing application-detail fallback. Contact preparation/read semantics are unchanged. Valid structured 422 responses preserve existing generic refusal copy and permit a fresh reviewed attempt. No raw issue array or input metadata reaches the interface. Unknown outcomes remain locked after dismissal; no new copy, authority or automatic reconciliation is introduced.

## Frozen delivery

`source-manifest.json` binds every original, predecessor, candidate and unchanged dependency. The authoritative source files are under `candidate/web/src/console/`; `predecessor/` preserves the exact named inputs.

| Patch | SHA256 |
| --- | --- |
| Dispatch cumulative | `e7244cc149d7a107514b37373cabcec827d7cc283d9659ed07e4047618744db4` |
| Dispatch delta from v4 | `727ed20b21eb52c33e09ea8a4434b4a0b947dd2e2d0177e07a5f6315e3f8b16f` |
| Contact cumulative | `9de1d9c6dfef4e556bd27eafeb99b1cf8144f33e86641923de22ef71aadaa09c` |
| Contact delta from retention cure | `567d8c3902b0a350d2919485a6ec334d3f7d024f507f87d02e3bee86fea5b339` |
| Separate shared response module/tests | `5a6c869553668d3b5c95a2f51987ee4047b4edce5f11c8704894b0bd301876f5` |

Both adapters require the separate shared response patch. Cumulative adapter patches contain their three product/test targets each, **excluding** the already separately qualified `ReviewConfirm` and CSS dependencies; they are not standalone complete product landings. Deltas preserve all earlier candidate history. Both cumulative and predecessor-delta compositions reconstruct the eight named target files exactly without touching product originals.

API for the separately owned notice adapter:

```
isActionRefusal(status: number, body: unknown): body is { detail: string | unknown[] }
```

The helper source is frozen at `f248f5ded7020663985728f51b8c0beda14b54635df64c200a9049f9a0a5653d`; its test source is `8744c29f3dd4d462b9373f4cb60b975d9ed1cc3b6e9573e7bb67b0aa73f4c28a`. The notice maker received these exact bytes as a dependency. I neither changed nor qualify their separate notice candidate here.

## Finite evidence

- `red01.txt`: three failures observed a second final POST in the unchanged predecessors; 257 established cases were intentionally skipped in that focused run.
- `helper01.txt`: 41 validation-envelope cases passed.
- `final01.txt`: **309/309** passed: 129 Dispatch, 104 Escalations, 17 contact retention, 18 unchanged shared confirmation, 41 response-helper cases. This includes all 257 prior component cases, all five malformed-error Dispatch paths, contact malformed array/null, valid422 fresh-review behavior/no raw input rendering, and malformed401 revocation. Dispatch's deferred401 body witnesses redaction before parsing settles.
- `final01-types.txt`: strict finite TypeScript exit 0.
- Two disposable reconstructions match every expected candidate hash; actual originals and predecessor inputs remain unchanged.

`verification.json` binds the capture hashes and distinguishes prior runs. The first integrated run's two harness failures are preserved: the self-ack fixture used another assignee, and a contact retry assertion ran before its asynchronous POST. Correcting only those tests yielded 307 passes; the two subsequent 401 witnesses bring the final population to 309.

Reproduce a fresh overlay from repository root with `python3 exchange/r6-response-integrity-2026-09-14/prepare.py <new-name> candidate`, then run the verified Node22 executable with `web/node_modules/vitest/vitest.mjs run --configLoader native --config <overlay>/vitest.config.mjs`, and TypeScript with `web/node_modules/typescript/bin/tsc --project <overlay>/web/tsconfig.json`. `freeze.py` only patches disposable reconstruction directories and refuses existing ones. No installations are needed.

There is no new interface wording to classify. The existing generic validation refusals and unknown/result limits are preserved, with a stricter evidence condition for using them. Earlier approvals are not transferred to these changed bytes. Two independent reviews must include the new shared module and affected adapters. Real browser/API/database behavior, AT, full oracle and durable reconciliation beyond the mounted parents remain separate unfinished acceptance work.
