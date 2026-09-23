# Independent response-integrity review — 2026-09-14

**ACCEPT for the bounded helper + Dispatch/Contact cure scope on the exact bytes below. No material defect established.** I authored none of the candidate/dependency changes. This is report-only T0/off-cliff review evidence, not a transferred prior approval, a door identity, full R6 qualification, enactment or landing approval.

| Bound artifact | SHA-256 |
|---|---|
| `README.md` | `cb9b4c2d8d9c95d690e1b03c74ffd2fe5bac8e1c05b42bbad429dbb1c595ecb1` |
| `source-manifest.json` | `d5c2abd4bac7dcc924e252cea5d7a6615f957679dd15007d793f42bb8070afd7` |
| Shared response patch | `5a6c869553668d3b5c95a2f51987ee4047b4edce5f11c8704894b0bd301876f5` |
| `actionResponse.ts` | `f248f5ded7020663985728f51b8c0beda14b54635df64c200a9049f9a0a5653d` |
| Dispatch cumulative patch | `e7244cc149d7a107514b37373cabcec827d7cc283d9659ed07e4047618744db4` |
| Dispatch delta from v4 | `727ed20b21eb52c33e09ea8a4434b4a0b947dd2e2d0177e07a5f6315e3f8b16f` |
| Contact cumulative patch | `9de1d9c6dfef4e556bd27eafeb99b1cf8144f33e86641923de22ef71aadaa09c` |
| Contact delta from retention cure | `567d8c3902b0a350d2919485a6ec334d3f7d024f507f87d02e3bee86fea5b339` |
| `Dispatch.tsx` | `26e57206b7020d27954ae476d156875395efbf73937152ac644b39b48b29d77c` |
| `dispatchReview.ts` | `e8ee7747d3c302cdb9ca8c2148c8434756067acbffb1710b93239a544b435f7e` |
| `Escalations.tsx` | `5d2658c1a04580aa95a35a233e1e957625afe574720438da4104f931dae9f8d8` |

Both adapters require the shared response module and the unchanged external dependencies in the manifest. In particular, this verdict uses `ReviewConfirm.tsx` `ea36ea82e30dc681d9ece82eee894f2640a28f2b00cdce1d7a0ee96ed5e272e1`, its test `aa954bab043c1a85fe67cc4e441b2906209033a2c1b0de05be4235815c1e6421`, `reason.ts` `80ecdabe6461e70fceef5e512f6f96db783285ca43cfa896545dbea83a3b76b9`, plus the manifest's lexicon and two CSS files. Adapter patches alone are not a complete composition.

I read the actual narrow production/test deltas, helper, consumer classification/revocation/retention paths and finite harness. Independently applied both cumulative and predecessor-delta patches with zero fuzz in owned reconstructions; all eight target files matched the candidate hashes. Verified the six external dependencies and original/predecessor hashes. Post-test checks confirmed the named originals, candidates and external sources remained unchanged. No peer review was used as an assessment basis.

The source supports the intended stricter boundary:

- `candidate/web/src/console/actionResponse.ts:4–22` requires a declared status and visible string detail, or a nonempty structured issue array specifically at 422. Every issue needs its nonempty valid path and visible message/type. Optional Pydantic metadata is neither modified nor rendered. This is validation of the expected application envelope, not authentication of arbitrary network content.
- `Dispatch.tsx:139–154` defaults to unknown, retains complete-success validation and changes to refused only under both its status list and the helper. Preparation's fallback at `dispatchReview.ts:159–166` also uses the stricter predicate. `Escalations.tsx:283–292` retains its narrower list, excluding 403, before invoking the helper. The shared union therefore does not silently widen Contact's retry permissions.
- Both final paths perform 401 revocation before awaiting JSON. An unreadable or pending body cannot postpone removal of the current private rows/actions. Malformed outcomes preserve existing unknown-attempt locks; valid 422 refusal releases only for a new reviewed attempt. No automatic reconciliation or retry was added.

**Independent execution: 340/340 tests passed, six files, Vitest exit 0; strict finite TypeScript exit 0.** The split is 129 submitted Dispatch + 104 submitted Escalations + 17 unchanged retention + 18 unchanged shared confirmation + 41 helper + **31 independent probes**. This is my execution, not the maker's 309 or root's composed count. The run completed in 7.29 seconds on the supplied Node 22 executable and existing `web/node_modules`; no installs/services were used.

The independent probes cover unsafe/nonfinite path numbers and invisible strings; immutable optional metadata; actual final responses with wrong-status issue arrays, mixed malformed issues, invalid numeric paths, invisible detail and undeclared 400; both consumers' unknown locks after Back and identity A→B→A; Dispatch-refused versus Contact-unknown behavior for the same visible 403; valid422 requiring a second preparation before a second final; no raw validation input display; and immediate 401 redaction before a deferred body rejects, with a detached final button unable to send again. The submitted cases additionally exercise the malformed final across all five Dispatch acts. No failed run was omitted in this review: its first test and type-check runs passed.

`tests-1.txt`, `types-1.txt`, `reconstruction.txt`, `prepare.py` and `probes.test.tsx` are preserved here and bound by `evidence-hashes.json`. All generated overlays/caches are confined to reviewer-one's directory; no product/Git/canon/protected/parked files were changed.

**Wording classification:** no new displayed literal was introduced by the deltas. On these new source hashes, the existing generic refusal and unknown/recovery sentences remain truthful under the now-stricter condition for choosing them; issue metadata is not substituted into those sentences. This semantic check does not enact D10 authority or its safeguards.

The verdict excludes the separate notice adapter, real browser/API/database behavior, native assistive-technology verification, provider behavior, full oracle and served model identity. Durable reconciliation after losing the mounted parent remains unfinished; dismissal/identity-visit retention tests are not navigation durability. Earlier refusals and approvals remain intact and do not become blanket acceptance of this or later compositions.
