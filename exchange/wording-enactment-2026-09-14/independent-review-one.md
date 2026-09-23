# D10 independent review one — 2026-09-14

Report-only, off-cliff T0 review of a T3 authority/safeguard proposal and its separate product cure. I made none of the reviewed artifacts and edited no live product, canon, safeguards, Git state, or remote state. This is a bounded review, not a constitutional loop, gate verdict, or landing permission. No subagents. Model/effort are inherited from the parent; this interface does not provide a served-model attestation.

Basis: `START_HERE.md`, root `AGENTS.md`, Card/E2/E3/E4, campaign doctrine and Codex adapter; relevant A43/A44 public authority, actual patch bytes, current source, and the founder-selected D10 packet. I did not inspect the maker's reasoning, README, captures, or another review before reaching my source judgment. All restricted sources in the brief remain unopened. I omitted `session.py status` because it searches the explicitly excluded `sheets` tree for counts; the restricted brief takes precedence. I read the newest handoff entry and current ledger tail directly.

Measured inputs:

```
8cdf05d test: expose restricted audience flags in approval preview
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
19c6fc0a82a088af9187140b6eb7cd487ab3a40eaf833ab08d9e736ec1838ac0  1_Vision.md
74893ad2e694835e0ebf8f72d71a033c652363e3144222519b472fe833b4a344  candidate.patch
961f10d863a8a30dff329e862f7a5f8d8527a43fb57a766f653e927af9b9da5a  product-cure.patch
2ec9dda0a3a1a5e6c3e52f0b84558a6fdf78e1ed9ba7547acb6973dc8ce8bff9  BUILDOUT-WORDING-DECISION-2026-09-14.md
```

The packet was read at the exact permitted off-tree path supplied by the parent. The founder's actual selection is supplied by the dispatch and corroborated by the current handoff; I did not open protected answer files. The candidate remains subject to reserved authority/guard/workflow enactment and §22 mirror/reseal. R6 and stale-review server wording remain separate.

## Source judgment and blocking findings

**DO NOT LAND this guard candidate.** Its authority boundary broadly follows the selected delegation, but its implementation permits false acceptance on supported-looking local-copy paths and does not establish distinct review records.

**P1 — fixed local copy can disappear from the syntax census.** `tools/console_strings.cjs::values` returns a raw template expression without walking its interpolation values. The Python prose filter then strips the only identifier. A valid component `function V(){const words='Unreviewed words.';return <p>{\`${words}\`}</p>}` renders those words, but `human_strings` returns `[]`. The direct identifier form returns `['Unreviewed words.']`. Appending the template component to the copied production `ConsoleShell.tsx` leaves its measured census **48 → 48** without any catalog/marker/count edit. The same family includes literal bracket property access and JSX spread props: `{copy['message']}` for a local object and `<p {...props}/>` for a local title both return no copy. A local function named `sentence` is unconditionally exempted by spelling and can also return new ungoverned prose invisibly. These are local declarations, not imported/runtime uncertainty. Add adversarial witnesses for these paths and either analyze them or refuse unsupported copy-bearing syntax; do not merely widen the documented ceiling to excuse fixed local strings.

**P1 — one physical review can masquerade as two independent records.** `validate_entry` checks `len(paths)` on raw strings, after resolving a different object for the containment test. Two references `evidence/doors/same.md` and `evidence/doors/./same.md` therefore count as two. A single synthetic report containing two `D10-REVIEWER` lines and one correct exact-entry approval line was accepted for two different reviewer labels. The body is deliberately an adversarial fixture, not an approval. Canonicalize record identity, enforce one unambiguous reviewer identity per report, reject maker identity after normalization, and test canonical aliases/symlinks. The mechanism can validate evidence shape and byte binding; it cannot prove an independent human/agent event merely because names were typed into a document. Preserve that distinction in its claims.

## Verification checkpoint

I copied only finite permitted source/config/authority files to `/tmp/d10-review-one-wxht_0xb`, linked the installed TypeScript dependency read-only for the scanner, and applied both patches with `patch -p1` there. Both applied at exit 0. The actual candidate Python module then reported:

```
Ran 21 tests in 8.044s
FAILED (failures=7)
```

The seven failures are catalog subcases, one per pending routine entry, all at `routine copy requires two independent semantic approvals`. This is the correct red for missing reviews, not seven unrelated broken tests. The other checks ran. The copied surface census is **64 CaseRoom + 48 ConsoleShell + 26 Escalations + 30 Quarantine = 168**, equal to **155 baseline + 13 catalog scan_units**. This agrees arithmetically; per-entry provenance and mutation resistance are examined separately below.

The four new syntax test methods exercise projection/type/comment exclusion, local direct helper/state/assignment paths, prose attributes/branches, and malformed TSX refusal. They do not exercise the bypasses above or adversarial catalog validation. Existing Python discovery remains in place; Node/compiler absence fails rather than skips. The CI hunk installs Node 22 and `npm ci` before each Python shard's oracle using the existing lockfile. That is an appropriate explicit dependency, but it is not enacted or §22-resealed by these scratch results. No Docker/full oracle or actual gate was run.

## Additional driven finding

**P1 — occurrence accounting is global and can be charged to the wrong authority entry.** The exact-entry digest includes `scan_units`, which is good, but no check derives those units per entry or binds each governed occurrence to that entry's marker. I appended a second `no operator signed in` occurrence in the copied shell, kept `seat:out.scan_units = 1` and its digest unchanged, and raised the unrelated founder entry `review:summary.scan_units` from 1 to 2. With deliberately synthetic, correctly shaped fixture reports installed solely to reach all validator branches, the entire copied module returned **21 test methods, OK**. No marker was needed at the extra occurrence. This does not constitute any real approval: it demonstrates that genuine approval of one occurrence could later be reused while the accounting for the new occurrence was placed elsewhere. Recompute per-entry occurrence contributions from source, bind occurrences to their local authority, and make wrong-owner counts refuse. The test must not accept arbitrary `scan_units` just because the global arithmetic matches.

The template bypass also passed the complete production census method `TheRuledSurfacesHaveNoOTHERSentences.test_NO_UNRATIFIED_SENTENCE_renders_on_ANY_RULED_SURFACE`, without fixture approvals, catalog changes, or count changes. An exact reproduction (the earlier inline Markdown escaped the template backticks for display) is:

```tsx
function UnreviewedLocal() {
  const words = 'Unreviewed words.'
  return <p>{`${words}`}</p>
}
```

Scratch commands and results are in `probe.py`, `attacks.py`, and `attacks.txt` under the finite scratch directory named above. The report carries the durable conclusions; the scratch files are optional reproduction aids.

Static citation-path concern, not driven against any protected file: the validator rejects only uppercase `DOSSIER` and an exactly named `.env` path component. It does not implement the campaign's case-insensitive/sub-string wall. Its resolution-based containment compares against the resolved `evidence/doors` directory, so a symlink of that directory itself would move the accepted root. A citation reader should enforce the actual protected-path policy before reading; this review did not create, search, open, or hash a forbidden-name fixture to demonstrate it.

## Product verification and semantic decisions

The frozen product cure preserves the signed-out positive case and introduces a real shape check for the five required `WhoAmI` string fields. Non-401 non-OK responses, malformed successful responses, JSON errors and transport errors remain unavailable. It neither invents a named seat nor changes server authority. The switch fallback now reports the observed non-OK HTTP response; it does not infer refusal, no side effect, or safe retry. The broader freeze interaction is unchanged.

Independent product command, in the scratch `web` directory:

```
node node_modules/vitest/vitest.mjs run --config vitest.review.mjs --configLoader native src/console/ConsoleShell.test.tsx src/console/ApprovalReview.test.tsx --reporter dot
Test Files  2 passed (2)
Tests       58 passed (58)
Duration    26.16s
```

The scratch config retains the actual Vitest configuration and points only its cache to scratch. It does not change a test assertion. This is **Node v26.0.0**, not the proposed CI Node 22. jsdom emitted its existing `Window.scrollTo` not-implemented messages. There was no real browser, layout check, full-web-suite run, production build, Python full oracle, Docker run, or gate.

To establish that the new product witnesses really bite, I replaced only the copied `ConsoleShell.tsx` with the uncured live source, retained the candidate tests, and ran the same command with only `ConsoleShell.test.tsx -t 'D10'`. Result:

```
Test Files  1 failed (1)
Tests       22 failed | 3 passed | 31 skipped (56)
Duration    31.29s
```

The selected set is **25 D10 cases = 21 malformed-seat cases + 3 existing failure-state cases + 1 switch-error case**. The 21 malformed-seat cases and switch case fail before the cure; the three ordinary failure cases already pass. The 31 unselected tests are intentionally outside this red-before witness, not skipped by the candidate. I restored the copied cured source afterward. The positive run above exercises all 56 shell tests plus both approval-review tests. This supports the cure; it is not permission to omit the full oracle later.

Dependency negative: a fresh scanner request with only the child process PATH emptied raised `FileNotFoundError` for Node. Missing Node fails closed, with no skip. The module's own malformed-TSX test also executed in the independent module run. I did not destroy or rename dependencies to test compiler absence; the unconditional `require.resolve('typescript', ...)` and nonzero-subprocess check supply that static failure path.

For elapsed formatting I extracted the actual `since` declaration from the copied patched TypeScript AST and executed the transpiled function under a fixed clock. Missing and invalid timestamps returned blank; 59 elapsed seconds → `0m ago`, 59 minutes → `59m ago`, 60 minutes → `1h ago`, 1,439 minutes → `23h ago`, 1,440 minutes → `1d ago`; a future minute → `0m ago`. This establishes the actual flooring/clamping convention. It does not establish clock synchronization or continuously refreshing age: the current component recomputes on render and has no age timer. These routine formatting approvals make no additional freshness claim.

The seven decisions below concern the exact frozen catalog entries and the product behavior supplied by `product-cure.patch`. **All seven are APPROVE for classification and truthfulness; none supplies a founder-exact-wording cite, a guarantee about arbitrary runtime detail, or approval of the guard candidate.** Existing shortcomings elsewhere are not made acceptable by this review.

| Entry | Decision | Classification and truthfulness basis |
|---|---|---|
| `seat:out` | APPROVE | Ordinary empty/session state. In the cured `useSeat`, only the explicit 401 response enters `out`; `session.py::whoami` uses `require_operator` and `_UNWITNESSED` for an unwitnessed console session. This describes this browser's console session, not campus staffing or an IdP-wide login state. The valid authenticated, 401 signed-out, and malformed branches were exercised. |
| `seat:unavailable` | APPROVE | Ordinary read-failure state. The patched runtime shape check keeps unknown/malformed responses in `error`; it does not present them as signed out or authenticated. The text states only that this read did not produce a usable seat. The candidate regression cases verify that distinction. |
| `posture:minutes` | APPROVE | Ordinary relative-time label using the existing formatting convention. It displays the nonnegative floored local-clock minute calculation; missing/invalid timestamps remain blank. It introduces no new calibrated threshold, safety verdict, or activation deadline. |
| `posture:hours` | APPROVE | The same formatting class for whole hours, entered after 60 minutes and before 24 hours. Actual source-function boundary checks support the entry; no stronger timing assurance is adopted. |
| `posture:days` | APPROVE | The same formatting class for whole 24-hour periods. The function crosses to `1d ago` at the existing boundary; no deadline or policy meaning changes. |
| `posture:error` | APPROVE | Ordinary error state. The patched fallback runs for an observed non-OK switch HTTP response without a truthy detail. Its exact words say only what was observed and preserve uncertainty about effects. The new response-503 witness fails against the old refusal text and passes with the cure; the test also checks no automatic retry. |
| `signin:retired` | APPROVE | Existing-interface instruction, with the same already-authorized identity-provider flow. The local fallback appears within the login 410 branch. `session.py::login` raises `_PASSWORD_RETIRED` when `oidc.provider()` is configured, before password authentication; the existing link targets `OIDC_START`. This describes the configured sign-in path, not successful sign-in, entitlement to a seat, or provider availability. Existing tests exercise the 410 server-detail/link behavior; the exact fallback itself was source-reviewed rather than claimed as a dedicated runtime test. |

The source check for `signin:retired` does not claim every malformed 410 body is gracefully handled: a successful JSON `null` would still throw on `body.detail`, and an empty string detail produces no fallback. That is existing recovery behavior, not evidence that the fallback's sentence is false when rendered. No approval here ratifies those separate error-handling outcomes.

W1–W6 also match the founder-selected source packet: summary label, ownership/version attribution, unconditional restricted-detail limit, reload action, invalid-review recovery, and unavailable fallback. The CaseRoom edits are limited to those exact strings and their D10 markers. Existing authenticated-review binding behavior remains covered by the two approval-review tests. The changed marker/catalog mechanism still needs the guard cures above. I did not approve the separate stale-review server text or apply R6.

Digest construction was independently reproduced, then compared to `entry_digest`: SHA-256 of UTF-8 `json.dumps(entry_without_reviews, sort_keys=True, separators=(',', ':'), ensure_ascii=False)`. All fields other than `reviews` participate, including behavioral basis and scan units. Therefore any cure that changes an entry requires a newly bound row decision; these lines must not be transferred to changed entry digests.

D10-REVIEWER codex-d10-review-one
D10-COPY-REVIEW seat:out ef4e90c8b80513d21718a0c4fd4e7973aa2533642fa4b9d35ea76531f170dd0c APPROVE classification-and-truthfulness
D10-COPY-REVIEW seat:unavailable deb3ed260e656c8554bfce761f0888d81b029fdfd123c97199414ff6f62c81d8 APPROVE classification-and-truthfulness
D10-COPY-REVIEW posture:minutes 096f9f0fad562b9b2703ade6ed1d1611de2367fe562cbdf419148373d26e07f4 APPROVE classification-and-truthfulness
D10-COPY-REVIEW posture:hours d651c432ea972b265a87bdc001636c8cdfd7daa54d7c33a1cff93ffe570da2cc APPROVE classification-and-truthfulness
D10-COPY-REVIEW posture:days ae3d615000b168eb3345df2df49c08816a49ae6a51a1647d937a9b40e7dab6ef APPROVE classification-and-truthfulness
D10-COPY-REVIEW posture:error f104fbf3781f0a9fc1e3bb6fdb1f623ca30cab845be4b6ab51835eca989b7170 APPROVE classification-and-truthfulness
D10-COPY-REVIEW signin:retired 18a3522aafb0102dc4696cf3d99424447e55109dded2622e6899f5a484c0ff5e APPROVE classification-and-truthfulness

Scratch capture digests:

```
4a06aa4622dad391fb7174008665af114f2b494c770be22f2142dd3a0572bb0f  product-tests.txt
61ae433959ae6366e77d963dec2ddf19ebc5aa34ab67a31bce4e521f347b739f  product-before.txt
a32b65cacd563fd5ee2883efb36211839caf13388c5b43a50d554c1b04fa0e64  attacks.txt
```

Explicit stop for this bounded review: return this frozen-version report to the accountable hand. Next action is a versioned maker cure and independent re-review of the actual new guard bytes, followed by the reserved enactment/verification path. Do not treat the seven semantic row approvals as whole-candidate SAFE or landing permission. No future cure is pre-approved.
