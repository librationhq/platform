# Independent review two — D10 wording candidate

Status: review in progress; no landing approval. Reviewer made none of the candidate. T0 report and finite scratch only; no cliff act performed. Candidate authority/safeguard/CI enactment remains reserved, including cliffs 6 and 8, T3.

Reviewed inputs match the requested SHA-256 values: candidate `74893ad2e694835e0ebf8f72d71a033c652363e3144222519b472fe833b4a344`; product `961f10d863a8a30dff329e862f7a5f8d8527a43fb57a766f653e927af9b9da5a`; founder packet `2ec9dda0a3a1a5e6c3e52f0b84558a6fdf78e1ed9ba7547acb6973dc8ce8bff9`.

Scratch: `/tmp/d10-review-two-lortv0vu`. Both patches applied with exact old-line assertions, only to explicitly copied public/source files in scratch. No live source/guard or Git mutation.

## Preliminary blocking finding

**P1 — local fixed copy can still disappear behind ordinary syntax.** The candidate extractor returns `[]` for each of these valid TSX programs:

```tsx
const msg = 'Unreviewed words.'; function V(){return <p>{`${msg}`}</p>}
const {msg} = {msg:'Unreviewed words.'}; function V(){return <p>{msg}</p>}
const copy = ['Unreviewed words.']; function V(){return <p>{copy[0]}</p>}
const msg = 'Unreviewed words.'; function V(){return <p {...{'aria-label':msg}}/>}
function sentence(){return 'Unreviewed words.'}; function V(){return <p>{sentence()}</p>}
```

The direct JSX and ordinary `copy.msg` controls both return `Unreviewed words.`. In a separate integration probe I added the template/local-constant form beside ConsoleShell’s wordmark, preserving all existing strings. `TheRuledSurfacesHaveNoOTHERSentences.test_NO_UNRATIFIED_SENTENCE_renders_on_ANY_RULED_SURFACE` returned `Ran 1 test ... OK`, and the shell census stayed 48 before and after. This is fixed local copy on the very surface governed by the tooth, not imported or runtime data. The founder packet expressly forbids hiding copy in variables. The candidate’s bounded-runtime disclaimer does not describe these ordinary local escapes.

Cure the extraction or fail closed on unresolved local syntax at a copy sink, and add committed negative witnesses for these forms. In particular, resolve template interpolations, array/object binding and element access, JSX spread attributes, and bind the lexicon exemption to the actual imported symbol instead of any function named `sentence`. Do not broaden an exemption or merely change the census. The source hot spots are `tools/console_strings.cjs::values`, `children`, and `visit`.

## Independent product test evidence so far

All runs used an explicit scratch copy and the existing local dependencies, with Vite cache redirected under that scratch. No Docker or full oracle was run. Candidate ConsoleShell suite: `56 passed (56)`, `26.13s`. Same new tests with only ConsoleShell.tsx restored from the pre-cure working source: `22 failed | 3 passed | 31 skipped (56)`, `31.41s`. The selected 25 cases are 21 malformed successful-body cases, three unavailable-read cases, and one switch-error case; all 21 malformed-body cases and the switch case fail before the cure, while the three already-correct unavailable reads pass. This is a finite reviewer reproduction, not evidence of committed red-before-green history.

## Final verdict on the frozen candidate

**DO NOT LAND.** P1 scanner blindness above remains a substantive refusal. The seven semantic copy approvals below are separate, narrow judgments about the frozen entries and their behavioral bases; they do not approve the safeguard, CI act, enactment, or any future cure. No maker README, generator rationale, other review, or maker capture was read to form this judgment.

**P1 — two spellings of one record satisfy the distinct-review-path check.** `validate_entry` normalizes a `PurePosixPath` for filesystem access but inserts the original `review["path"]` into `paths`. Consequently `evidence/doors/x.md` and `evidence/doors/./x.md` count as two paths although they resolve to one file. The identity-header test also only asks whether the requested header occurs; it admits both requested headers in that same file. An in-memory negative fixture, clearly labeled synthetic, supplied that one body through a patched `Path.read_bytes`: `same resolved path: True`, then `validate_entry: ACCEPTED two spellings of one synthetic record`. No synthetic approval was written to an artifact or catalog. Normalize the paths before distinctness accounting, reject multiple reviewer identities per ordinary review artifact, and retain a regression showing this fixture refuses.

Even after that cure, hashing a maker-referenced file authenticates its bytes, not its author. The current check establishes two distinct *claimed* identities and paths with matching text/digest, not cryptographic reviewer identity or real independence. Actual maker/checker separation and the independent landing review must verify provenance; do not describe these local checks as making forgery impossible. The exact-byte binding, maker-name inequality, positive review wording, and path containment are useful constraints within that honest limit.

## Fidelity, scope and dependency assessment

The appended A43/A44 authority text faithfully preserves the founder packet’s routine classes and reserved consequential categories, identifies adoption separately from original founder authorship, and preserves the initial founder-reserved act. W1–W6 in the product patch match the adopted words and existing value bindings. W3 is unconditional in the expanded review section, rather than exposing a protected-case branch. The patches neither implement untimed confirmation nor change the separate server stale-review sentence. The seven newly revealed entries have empty review lists: there is no grandfathering or invented founder citation. Existing named historical surface/docket debts remain named debts.

The parser recognizes direct JSX, tested prose attributes, Error fallbacks, local scalar constants, direct helper returns, useState setter literals, simple assignments and array push/join. In a before-source probe the former scanner returned `[]` for the new Error fallback, local constant, helper return, state setter and JSX URL examples; the candidate’s corresponding tests pass. This supports a real parser cure, but does not neutralize the P1 unhandled forms. The new guard has 21 unittest methods (16 inherited methods plus one catalog-authority and four syntax-boundary methods). The proposed permanent tests do not cover the reproduced syntax escapes or the duplicate canonical path.

Independent complete candidate guard run: `Ran 21 tests in 8.053s`, `FAILED (failures=7)`. The seven failures are exactly the seven pending routine entries, each refusing `routine copy requires two independent semantic approvals`; the remaining checks pass. This is an expected pending state, not a successful qualification. The source-unit census is CaseRoom 64 + ConsoleShell 48 + Escalations 26 + Quarantine 30 = **168**, equal to fixed baseline 155 + catalog units 13. These are extractor source units, not visible strings counted per render or proof that every runtime route is understood. Catalog `scan_units` is supplied accounting, bound by the review digest and checked as an aggregate; the guard does not independently assign and verify each entry’s occurrence count. An exact total is therefore a tripwire, not evidence of completeness.

The TypeScript compiler is already in the web lockfile, locked to 5.9.3. The patch retains the Python unittest/oracle tooth and adds setup-node 22 plus `npm ci` before each Python shard’s oracle. Missing Node/compiler, parser failure, invalid JSON/response shape and subprocess failure propagate to a red result; there is no optional skip. CI execution itself was not performed. Independent local probes ran Node v26.0.0 and Python 3.14.3, whereas the patch keeps existing CI Python 3.12 and adds Node 22, so these results are not CI equivalence evidence.

The actual workflow patch has no accompanying §22 mirror/reseal. That is expressly excluded in the brief, so I treat it as an outstanding required enactment step, not a claim this candidate completes. The initial safeguard/authority/workflow act, reserved merge, complete oracle, constitutional review loop and genuine landing door remain owed. No protected or parked-package contents were consulted.

## Product behavior and limits of the tests

The malformed-seat cure maps only HTTP 401 to the signed-out state. Other failed responses, invalid JSON, transport failures, null/primitive/array/empty successful bodies, and missing/non-string/invisible required fields become unavailable. The existing authenticated-seat and 401 tests continue to pass. This is a browser response-shape check; it does not authenticate identity independently of the server session.

The switch fallback now reports the observed non-OK response and its HTTP status. It makes no claim that the operation had no effect. The new test waits through the actual timer, asserts the exact 503 fallback, one POST, and the retained last-known posture. It proves the rendering and lack of automatic retry under the mocked response; it does not prove the server did not apply the switch before failing. The prior rail snapshot remains on screen and is not a newly verified state. The patch introduces no new retry policy or changed hold duration.

After restoring the cured source, the 25 new cases returned `25 passed | 31 skipped (56)` in `4.19s`. Together with the full 56-test pass and the before-source failures above, this is a finite regression witness for the product cure. It does not replace production/browser-layout checks, backend integration, full web suite/build, the complete oracle, or the required history ceremony.

## Independent routine-copy decisions

I independently canonicalized each entry by removing only `reviews`, serializing its remaining object with sorted keys, UTF-8, `ensure_ascii=False`, and compact separators `(',', ':')`, then SHA-256 hashing the bytes. The digests below bind the frozen exact source text, surface, class, maker, behavioral basis and scan units. None is approval of an unseen patch revision.

D10-REVIEWER codex-d10-review-two

- **seat:out — APPROVE**, `loading-empty-retry`. Exact text `no operator signed in` describes the current console session’s explicit 401 state; the corrected parser no longer infers it from a null/false/zero successful response. It neither grants access nor claims no operators exist on campus.
- **seat:unavailable — APPROVE**, `loading-empty-retry`. Exact text `the seat could not be read` fits an unsuccessful or malformed seat read without inventing an authentication state or a cause. All the proposed malformed-body cases and unavailable branches substantiate this meaning.
- **posture:minutes — APPROVE**, `navigation-or-field-label`. Exact source `${mins}m ago` labels the nonnegative whole-minute value already computed by `since`; it introduces no health judgment or activation threshold. Its clock is the browser’s and this is quantized formatting, not synchronized-clock assurance.
- **posture:hours — APPROVE**, `navigation-or-field-label`. Exact source `${hours}h ago` labels the existing whole-hour value on the 60-minute to under-24-hour branch. It changes no threshold or safety meaning.
- **posture:days — APPROVE**, `navigation-or-field-label`. Exact source `${Math.floor(hours / 24)}d ago` labels the existing whole-day value after 24 hours. It adds no deadline or health verdict.
- **posture:error — APPROVE**, `loading-empty-retry`. Exact source `The switch returned an error response (${r.status}).` describes the response actually received and avoids the old unsupported refusal/no-effect implication. This approval does not treat retained posture as current or retry as safe.
- **signin:retired — APPROVE**, `existing-interface-instruction`. Exact text `This campus signs in through its identity provider.` describes the existing replacement path when the login endpoint returns 410 without string detail. `packages/spine/api/session.py::login` raises `_PASSWORD_RETIRED` when `oidc.provider()` exists; the copy changes neither access rights nor the sign-in flow.

D10-COPY-REVIEW seat:out ef4e90c8b80513d21718a0c4fd4e7973aa2533642fa4b9d35ea76531f170dd0c APPROVE classification-and-truthfulness
D10-COPY-REVIEW seat:unavailable deb3ed260e656c8554bfce761f0888d81b029fdfd123c97199414ff6f62c81d8 APPROVE classification-and-truthfulness
D10-COPY-REVIEW posture:minutes 096f9f0fad562b9b2703ade6ed1d1611de2367fe562cbdf419148373d26e07f4 APPROVE classification-and-truthfulness
D10-COPY-REVIEW posture:hours d651c432ea972b265a87bdc001636c8cdfd7daa54d7c33a1cff93ffe570da2cc APPROVE classification-and-truthfulness
D10-COPY-REVIEW posture:days ae3d615000b168eb3345df2df49c08816a49ae6a51a1647d937a9b40e7dab6ef APPROVE classification-and-truthfulness
D10-COPY-REVIEW posture:error f104fbf3781f0a9fc1e3bb6fdb1f623ca30cab845be4b6ab51835eca989b7170 APPROVE classification-and-truthfulness
D10-COPY-REVIEW signin:retired 18a3522aafb0102dc4696cf3d99424447e55109dded2622e6899f5a484c0ff5e APPROVE classification-and-truthfulness

## Accounting and stop

Read START_HERE, AGENTS, the Card and applicable constitution text, THE_HANDOFF whole, the Codex adapter, the last handoff entry, permitted A43/A44 law and standing authority, founder packet, source and patches. Pins matched the requested values, including the Card constant and Vision file digest. I made no product, safeguard, workflow, Git, provider or activation change. My writes are this report and finite scratch.

One scope mistake is disclosed: following START_HERE’s instruction to invoke `tools/session.py status` caused that instrument to attempt `gh auth status` and a checkpoint `git fetch`. The fetch was denied by the filesystem sandbox before updating FETCH_HEAD. I did not anticipate those remote-related operations from the status command, notified the coordinator, and made no further remote-related calls. No credential was printed or changed. This run must not be described as containing zero remote attempts.

No full oracle, Docker run, external research, live credential action, source deployment, §22 mirror/reseal, protected-content read, subagent delegation, formal constitutional loop or landing door occurred. The served-model/effort metadata is not independently exposed by this reviewer’s tools, so I do not certify a model identity or effort from the dispatch description.

**Explicit stop:** this frozen candidate is refused on the two P1 findings; the next action is the original maker’s bounded cure and an independent review of its actual revised bytes. The semantic entry approvals above remain limited to the frozen entries and do not override that refusal.

**Accounting clarification:** “no live credential action” in the preceding exclusion list means no credential mutation or new authentication setup. The instrument did perform the disclosed read-only `gh auth status` check; that earlier check is not erased by the exclusion list.
