# Independent own-record successor review

Reviewer: `/root/member_binding_review_one`, nonauthor of both product changes. T0, off-cliff, exchange-only. This is source and root-evidence review; **reviewer runtime executions: zero**. No application was imported, no API/database/browser process ran, and no implementation or earlier capture was changed.

The exact successor resolves my original cursor refusal for bounded preparation. The original `review-one/REVIEW.md` remains unchanged at SHA-256 `6b132000e85f3f16a7788504a53e8866dd10fe3c8274df31e03231fdc10d7051`; this new report records its disposition rather than rewriting that refusal.

## Narrow changes and discrimination

The API changes exactly one exception tuple: `_cursor` now converts `OverflowError` into the existing `CursorRejected` path. Scope checks, date ordering, UUID validation, SQL ownership, privacy projections, transaction boundaries and audit-before-response behavior are byte-unchanged. The cure rejects the malformed cursor; it does not clamp its timestamp, invent a continuation position, suppress database failures or release a page.

Root's two unchanged probes authenticate a fictional member, obtain a valid page/cutoff, and vary only the cursor's aware timestamp to cross either UTC datetime bound. They require 409, no-store, no items and no additional successful-read audit. Root's preserved baseline records **14 passes and two `OverflowError` errors out of 16**. These are TestClient-propagated exceptions, not measured HTTP 500 responses. Its cursor candidate records **16/16 passing**. This supplies actual API/PostgreSQL evidence for the previously source-derived defect and its cure; it is root execution, not independent reviewer execution.

The app changes exactly two statements: import `member_record` and include its router next to `member_session.router`. Inclusion precedes all later decorators and the final optional SPA mount. The new module has no dependency on `api.app`, so this change introduces no app-import cycle. Unrelated app code is byte-unchanged; it has not been newly qualified by this review.

The assembly probe is first in the exact selected suite and uses a fresh client with no session. It imports the actual candidate app and does not call `include_router`. The base fixture adds a router only inside its later `setUp`; importing the base test module does not itself insert it. This makes the new probe discriminate real app assembly from fixture assembly. Root's assembly baseline records **16 passes and one 404-versus-401 failure out of 17**; its assembled successor records **17/17 passing**, including 401, no-store, Vary Cookie and no items on the first request.

The 14 carried cases continue to cover retained authenticated ownership, cross-person/tenant exclusion, old logout, comparison retirement, immutable origin disposition, scoped keysets, synthetic-only notice mapping, signed guidance/correction checks, live-state pagination wording, and audit insert/commit failure. Their source and selected methods were not weakened or replaced.

## Verified inputs and evidence

I read the complete assembled harness, the cursor module and relevant app registration/mount code, both exact diffs and both new tests, the fixture setup ordering, and root's preserved result/log evidence. The first combined app display was truncated; exact whole-file comparisons independently establish that only the stated import/inclusion changed. No peer report was read.

All **246** current manifest input hashes match. Five selected Python sources parse as ASTs. The four captured suites' selected-method lists match their own captured manifests; their recorded loaded module paths/hashes match those bindings. The baseline/candidate harness variants differ only in manifest selection and drift-report naming. Every root capture records no input drift, a terminated child and absence of the owned worker. I did not inspect live containers to re-establish those historical cleanup observations.

| Input | SHA-256 |
| --- | --- |
| Cursor-cured API | `0deb56f9185dea033b9324b4c55176e2e94346b6fa6688b630fe94fa39db8535` |
| Assembled app | `619dfc007bb6b1739434bf4c7ba84f3070d8c756cc3dd5bf745cdec5a92747eb` |
| Cursor probes | `583d199f9290330381f57cc90334efe19a14516ffd9d936937fd18fa299c60cd` |
| Assembly probe | `89990d54498099029fbc7298190a983e0a9c8106de963f88b133445f3692bd45` |
| Assembled manifest | `eeb3356e4bee47404d2a298c9a2b13e49b78f05322f2f070f99d8fc6503acadc` |
| Assembled harness | `86607d536c8297394b4fb500be40e3687d977a4419cdcde41b30cc6326674e0a` |
| Reviewer evidence | `f068c3985b1dd2823a38c2642015bbabbccbc1be934a69ac2b99e8fa18fbd434` |

`EVIDENCE.json` contains all input hashes, exact-delta checks and the four root captures' source/result/log hashes.

## Limits

This acceptance covers the prospective retained-record foundation and these narrow cures. The actual ASGI/fictional PostgreSQL evidence retains its historical SQL, inherited application-role privileges, direct synthetic notice fixtures and report-intake safety-posture fixture. It does not establish current migration integration, a read-only database role, real identity ingestion, actual notice production/send, post-retirement ownership, general redaction, inbox/appeal/departed-member journeys, native/browser/AT behavior or the assembled built-SPA route journey. Existing session snapshot and live-read limits remain. No stopped investigation, protected source or parked package has been reopened or advanced. This is neither landing permission nor full-platform qualification.

APPROVED FOR BOUNDED PREPARATION
